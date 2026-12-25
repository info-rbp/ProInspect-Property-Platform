"""Offline tests for the ProInspect Connect technical foundation. No Frappe site required."""
from __future__ import annotations

import ast
import base64
import hashlib
import hmac
import json
from pathlib import Path
import sys
import unittest

APP_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = APP_ROOT.parents[2]
sys.path.insert(0, str(APP_ROOT))

from proinspect_connect.adapters.base import IntegrationDisabledError, IntegrationError, JsonAdapter, validate_base_url
from proinspect_connect.adapters.documenso import (
    DocumensoAdapter, parse_webhook_v1, verify_webhook_v1, verify_webhook_v2,
)
from proinspect_connect.adapters.keycloak import KeycloakAdapter, build_authorization_url, validate_discovery
from proinspect_connect.core.contracts import (
    ApiError, InMemoryRateLimiter, error_envelope, error_response, idempotency_fingerprint,
    redact, resolve_request_id, success_envelope, validate_idempotency_key,
)
from proinspect_connect.core.feature_flags import (
    DEFAULT_FEATURE_FLAGS, default_flag_map, is_enabled, resolve_flags,
)


class ContractTests(unittest.TestCase):
    def test_envelopes_and_errors(self):
        request_id = resolve_request_id(None, generator=lambda: "req_0123456789abcdef")
        ok = success_envelope({"status": "ok"}, request_id)
        self.assertEqual(ok["apiVersion"], "v1")
        self.assertEqual(ok["requestId"], request_id)
        failure = error_envelope("VALIDATION_FAILED", "Invalid input", request_id)
        self.assertEqual(failure["error"]["code"], "VALIDATION_FAILED")
        response = error_response("FORBIDDEN", "Denied", request_id)
        self.assertEqual(response["status"], 403)
        self.assertEqual(response["headers"]["x-request-id"], request_id)
        self.assertEqual(resolve_request_id("req_existing123", generator=lambda: "req_ignored12345"),
                         "req_existing123")
        with self.assertRaises(ValueError):
            error_envelope("NO_SUCH_CODE", "x", request_id)
        error = ApiError("CONFLICT", "Duplicate", request_id=request_id)
        self.assertEqual(error.status, 409)

    def test_idempotency_and_rate_limit(self):
        self.assertEqual(validate_idempotency_key("idem-12345678"), "idem-12345678")
        with self.assertRaises(ValueError):
            validate_idempotency_key("short")
        left = idempotency_fingerprint("post", "/api/v1/x", {"a": 1, "b": 2})
        right = idempotency_fingerprint("POST", "/api/v1/x", {"b": 2, "a": 1})
        self.assertEqual(left, right)
        self.assertEqual(len(left), 64)
        now = {"value": 100.0}
        limiter = InMemoryRateLimiter(limit=2, window_seconds=10, clock=lambda: now["value"])
        self.assertTrue(limiter.consume("user").allowed)
        self.assertTrue(limiter.consume("user").allowed)
        self.assertFalse(limiter.consume("user").allowed)
        now["value"] = 111.0
        self.assertTrue(limiter.consume("user").allowed)

    def test_redaction(self):
        redacted = redact({"token": "value", "nested": {"password": "value", "safe": 1}})
        self.assertEqual(redacted, {"token": "[redacted]", "nested": {"password": "[redacted]", "safe": 1}})


class FeatureFlagTests(unittest.TestCase):
    def test_all_flags_default_off_and_unknown_keys_ignored(self):
        flags = default_flag_map()
        self.assertTrue(flags)
        self.assertTrue(all(value is False for value in flags.values()))
        resolved = resolve_flags([{"key": "core.api.v1", "enabled": 1}, {"key": "unknown", "enabled": 1}])
        self.assertTrue(resolved["core.api.v1"])
        self.assertNotIn("unknown", resolved)
        self.assertTrue(is_enabled(resolved, "core.api.v1"))
        self.assertEqual(len(DEFAULT_FEATURE_FLAGS), 5)
        self.assertEqual(default_flag_map().get("payments.stripe"), False)


class AdapterTests(unittest.TestCase):
    def test_disabled_adapter_refuses_requests(self):
        adapter = JsonAdapter(provider="example", base_url="https://example.invalid",
                              transport=lambda *args: (200, {}))
        with self.assertRaises(IntegrationDisabledError):
            adapter.request("/v1/test")

    def test_url_validation_rejects_credentials_and_unencrypted_remote(self):
        with self.assertRaises(ValueError):
            validate_base_url("http://example.invalid")
        with self.assertRaises(ValueError):
            validate_base_url("https://user:pass@example.invalid")
        self.assertEqual(validate_base_url("http://127.0.0.1:8081", allow_http_loopback=True),
                         "http://127.0.0.1:8081")

    def test_mutation_requires_idempotency_and_retry_is_bounded(self):
        calls = []
        def transport(method, url, headers, body, timeout):
            calls.append((method, url, headers))
            return 503, {"secret": "never show"}
        adapter = JsonAdapter(provider="example", base_url="https://example.invalid", enabled=True,
                              transport=transport, max_attempts=2)
        with self.assertRaises(ValueError):
            adapter.request("/v1/x", method="POST", body={})
        with self.assertRaises(IntegrationError) as caught:
            adapter.request("/v1/x")
        self.assertEqual(caught.exception.status, 503)
        self.assertNotIn("never show", str(caught.exception))
        self.assertEqual(len(calls), 2)

    def test_keycloak_discovery_and_pkce_url(self):
        def transport(method, url, headers, body, timeout):
            self.assertEqual(method, "GET")
            self.assertTrue(url.endswith("/realms/proinspect/.well-known/openid-configuration"))
            return 200, {
                "issuer": "https://test-auth.proinspect.systems/realms/proinspect",
                "authorization_endpoint": "https://test-auth.proinspect.systems/realms/proinspect/auth",
                "token_endpoint": "https://test-auth.proinspect.systems/realms/proinspect/token",
                "jwks_uri": "https://test-auth.proinspect.systems/realms/proinspect/jwks",
            }
        adapter = KeycloakAdapter(base_url="https://test-auth.proinspect.systems", enabled=True,
                                  transport=transport)
        discovery = adapter.discovery()
        self.assertIn("issuer", discovery)
        url = build_authorization_url(
            authorization_endpoint=discovery["authorization_endpoint"],
            client_id="proinspect-web", redirect_uri="https://test-admin.proinspect.systems/callback",
            state="state-value", nonce="nonce-value", code_challenge="challenge",
        )
        self.assertIn("code_challenge_method=S256", url)
        with self.assertRaises(ValueError):
            validate_discovery({"issuer": "https://x"})

    def test_documenso_webhook_v1_and_v2(self):
        secret = "synthetic-webhook-secret-value-long"
        self.assertTrue(verify_webhook_v1(expected_secret=secret, provided_secret=secret))
        self.assertFalse(verify_webhook_v1(expected_secret=secret, provided_secret=secret + "x"))
        self.assertFalse(verify_webhook_v1(expected_secret=None, provided_secret=secret))
        raw = json.dumps({"event": "DOCUMENT_COMPLETED",
                          "payload": {"id": 1, "envelopeId": "envelope_abcdefghijklmnop"}})
        event = parse_webhook_v1(raw)
        self.assertEqual(event.event_type, "DOCUMENT_COMPLETED")
        self.assertEqual(event.envelope_ref, "envelope_abcdefghijklmnop")
        self.assertEqual(len(event.event_id), 64)
        self.assertTrue(parse_webhook_v1('{"event":"FUTURE_EVENT","payload":{}}').ignored)
        key = b"0123456789abcdef0123456789abcdef"
        v2_secret = "whsec_" + base64.b64encode(key).decode()
        timestamp = 1_790_000_000
        body = '{"id":"evt_1","type":"recipient.external_2fa_requested"}'
        expected = base64.b64encode(hmac.new(key, f"evt_1.{timestamp}.{body}".encode(), hashlib.sha256).digest()).decode()
        self.assertTrue(verify_webhook_v2(secret=v2_secret, raw_body=body, webhook_id="evt_1",
                                          timestamp=str(timestamp), signature_header="v1," + expected,
                                          now=timestamp))
        self.assertFalse(verify_webhook_v2(secret=v2_secret, raw_body=body, webhook_id="evt_1",
                                           timestamp=str(timestamp), signature_header="v1," + expected,
                                           now=timestamp + 301))
        adapter = DocumensoAdapter(base_url="https://test-sign.proinspect.systems")
        with self.assertRaises(IntegrationDisabledError):
            adapter.get_envelope("envelope_test")


class DocTypeAndStructureTests(unittest.TestCase):
    def test_doctypes_are_valid_technical_foundations(self):
        folder = APP_ROOT / "proinspect_connect" / "proinspect_core" / "doctype"
        expected = {"pi_audit_event", "pi_idempotency_record", "pi_webhook_event", "pi_feature_flag", "pi_controlled_document", "pi_specification_snapshot"}
        self.assertEqual({p.name for p in folder.iterdir() if p.is_dir() and p.name != "__pycache__"}, expected)
        for name in expected:
            doc = json.loads((folder / name / f"{name}.json").read_text())
            self.assertEqual(doc["doctype"], "DocType")
            self.assertEqual(doc["module"], "ProInspect Core")
            field_names = {field["fieldname"] for field in doc["fields"]}
            self.assertEqual(doc["field_order"], [field["fieldname"] for field in doc["fields"]])
            self.assertTrue(any(permission["read"] for permission in doc["permissions"]))
            self.assertFalse(any("password" in field or "secret" in field for field in field_names))
            # Controllers are syntax-valid Python.
            tree = ast.parse((folder / name / f"{name}.py").read_text())
            # Frappe imports the controller class named after the DocType without spaces.
            self.assertIn(doc["name"].replace(" ", ""), {node.name for node in tree.body if isinstance(node, ast.ClassDef)})
        audit = json.loads((folder / "pi_audit_event" / "pi_audit_event.json").read_text())
        self.assertFalse(any(p["write"] or p["delete"] for p in audit["permissions"]))
        webhook = json.loads((folder / "pi_webhook_event" / "pi_webhook_event.json").read_text())
        fields = {field["fieldname"] for field in webhook["fields"]}
        self.assertNotIn("raw_payload", fields)

    def test_hooks_and_patch_targets_exist(self):
        hooks = (APP_ROOT / "proinspect_connect" / "hooks.py").read_text()
        self.assertIn('app_name = "proinspect_connect"', hooks)
        self.assertIn("after_install", hooks)
        patches = (APP_ROOT / "proinspect_connect" / "patches.txt").read_text()
        self.assertIn("proinspect_connect.patches.v0_1.ensure_defaults", patches)
        self.assertTrue((APP_ROOT / "proinspect_connect" / "patches" / "v0_1" / "ensure_defaults.py").is_file())
        api_v1 = APP_ROOT / "proinspect_connect" / "api" / "v1.py"
        webhooks = APP_ROOT / "proinspect_connect" / "api" / "webhooks.py"
        for path in (api_v1, webhooks):
            ast.parse(path.read_text())
        self.assertIn("allow_guest=True", webhooks.read_text())
        self.assertIn("verify_webhook_v1", webhooks.read_text())

    def test_no_credentials_committed_in_app(self):
        suspicious = ("-----BEGIN PRIVATE KEY-----", "client_secret =", "password =")
        for path in APP_ROOT.rglob("*"):
            if path.is_file() and path.suffix in {".py", ".json", ".md", ".toml", ".txt"}:
                text = path.read_text()
                for marker in suspicious:
                    if marker in text and path.name != "test_foundation.py":
                        self.fail(f"Potential credential marker in {path}: {marker}")


if __name__ == "__main__":
    unittest.main()

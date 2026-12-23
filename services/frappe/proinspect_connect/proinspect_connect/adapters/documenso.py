"""Documenso technical adapter and webhook verification. Disabled by default."""
from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
import hmac
import json
import time
from typing import Any

from .base import JsonAdapter

KNOWN_V1_EVENTS = {
    "DOCUMENT_CREATED", "DOCUMENT_SENT", "DOCUMENT_OPENED", "DOCUMENT_SIGNED",
    "DOCUMENT_COMPLETED", "DOCUMENT_REJECTED", "DOCUMENT_CANCELLED", "DOCUMENT_DELETED",
    "DOCUMENT_RECIPIENT_COMPLETED", "DOCUMENT_RECIPIENT_REJECTED",
    "DOCUMENT_RECIPIENT_SIGNED", "DOCUMENT_RECIPIENT_OPENED",
}


def verify_webhook_v1(*, expected_secret: str | None, provided_secret: str | None) -> bool:
    if not isinstance(expected_secret, str) or len(expected_secret) < 24:
        return False
    if not isinstance(provided_secret, str) or not provided_secret:
        return False
    expected_digest = hashlib.sha256(expected_secret.encode("utf-8")).digest()
    provided_digest = hashlib.sha256(provided_secret.encode("utf-8")).digest()
    return hmac.compare_digest(expected_digest, provided_digest)


def verify_webhook_v2(
    *,
    secret: str | None,
    raw_body: str,
    webhook_id: str | None,
    timestamp: str | None,
    signature_header: str | None,
    tolerance_seconds: int = 300,
    now: int | None = None,
) -> bool:
    if not isinstance(secret, str) or not secret.startswith("whsec_") or len(secret) <= 10:
        return False
    if not raw_body or not webhook_id or not timestamp or not signature_header:
        return False
    try:
        timestamp_int = int(timestamp)
        key = base64.b64decode(secret[len("whsec_"):], validate=True)
    except (ValueError, TypeError):
        return False
    if not key:
        return False
    current = int(time.time()) if now is None else now
    if abs(current - timestamp_int) > tolerance_seconds:
        return False
    signed = f"{webhook_id}.{timestamp}.{raw_body}".encode("utf-8")
    expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode("ascii")
    expected_digest = hashlib.sha256(expected.encode("ascii")).digest()
    for entry in signature_header.split():
        version, _, signature = entry.partition(",")
        if version != "v1" or not signature:
            continue
        provided_digest = hashlib.sha256(signature.encode("ascii")).digest()
        if hmac.compare_digest(expected_digest, provided_digest):
            return True
    return False


@dataclass(frozen=True)
class WebhookEvent:
    provider: str
    event_type: str
    event_id: str
    envelope_ref: str | None
    ignored: bool = False


def parse_webhook_v1(raw_body: str) -> WebhookEvent:
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid webhook JSON") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("event"), str):
        raise ValueError("Webhook event missing")
    event_type = payload["event"]
    digest = hashlib.sha256(raw_body.encode("utf-8")).hexdigest()
    if event_type not in KNOWN_V1_EVENTS:
        return WebhookEvent("documenso", event_type, digest, None, ignored=True)
    data = payload.get("payload")
    if not isinstance(data, dict):
        raise ValueError("Webhook payload missing")
    envelope_id = data.get("envelopeId")
    if not isinstance(envelope_id, str) or not envelope_id:
        legacy_id = data.get("id")
        if isinstance(legacy_id, (str, int)):
            envelope_id = str(legacy_id)
    if not envelope_id:
        raise ValueError("Webhook envelope identifier missing")
    return WebhookEvent("documenso", event_type, digest, envelope_id[:128])


class DocumensoAdapter(JsonAdapter):
    def __init__(self, *, base_url: str, api_token: str | None = None, enabled: bool = False,
                 allow_http_loopback: bool = False, **kwargs: Any):
        self.api_token = api_token
        super().__init__(
            provider="documenso", base_url=base_url, enabled=enabled,
            headers_provider=self._authorization_header,
            allow_http_loopback=allow_http_loopback, **kwargs,
        )

    def _authorization_header(self) -> dict[str, str]:
        if not self.api_token:
            raise ValueError("Documenso API token is not configured")
        return {"authorization": f"Bearer {self.api_token}"}

    def get_envelope(self, envelope_id: str) -> Any:
        if not envelope_id or not all(ch.isalnum() or ch in "_-" for ch in envelope_id):
            raise ValueError("Invalid envelope identifier")
        return self.request(f"/api/v2/envelopes/{envelope_id}").data

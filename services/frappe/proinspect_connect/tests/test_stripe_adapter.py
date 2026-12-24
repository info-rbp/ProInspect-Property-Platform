"""Offline tests for the Stripe payment adapter. No network, Stripe account or Frappe site required."""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
import sys
import unittest

APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))

from proinspect_connect.adapters import stripe as st

SECRET = "whsec_" + "t" * 32
NOW = 1_800_000_000


def sign(body: str, secret: str = SECRET, timestamp: int = NOW, scheme: str = "v1") -> str:
    digest = hmac.new(secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256).hexdigest()
    return f"t={timestamp},{scheme}={digest}"


def event(event_type: str, obj: dict, event_id: str = "evt_1Test0001") -> str:
    return json.dumps({"id": event_id, "type": event_type, "data": {"object": obj}})


PAYMENT = {"id": "pi_1Test0001", "amount_received": 15000, "amount": 15000, "currency": "aud"}


class SignatureTests(unittest.TestCase):
    def verify(self, body, header, secret=SECRET, now=NOW, tolerance=300):
        return st.verify_signature(payload=body, signature_header=header, secret=secret,
                                   tolerance_seconds=tolerance, now=now)

    def test_valid_signature_is_accepted(self):
        body = event("payment_intent.succeeded", PAYMENT)
        self.assertTrue(self.verify(body, sign(body)))

    def test_tampered_body_is_rejected(self):
        body = event("payment_intent.succeeded", PAYMENT)
        self.assertFalse(self.verify(body.replace("15000", "1"), sign(body)))

    def test_wrong_secret_is_rejected(self):
        body = event("payment_intent.succeeded", PAYMENT)
        self.assertFalse(self.verify(body, sign(body, secret="whsec_" + "x" * 32)))

    def test_stale_and_future_timestamps_are_rejected(self):
        body = event("payment_intent.succeeded", PAYMENT)
        self.assertFalse(self.verify(body, sign(body, timestamp=NOW - 301)))
        self.assertFalse(self.verify(body, sign(body, timestamp=NOW + 301)))
        self.assertTrue(self.verify(body, sign(body, timestamp=NOW - 300)))

    def test_rotated_secret_accepts_any_matching_v1_signature(self):
        body = event("payment_intent.succeeded", PAYMENT)
        header = sign(body, secret="whsec_" + "x" * 32) + ",v1=" + sign(body).split("v1=")[1]
        self.assertTrue(self.verify(body, header))

    def test_malformed_and_missing_inputs_are_rejected(self):
        body = event("payment_intent.succeeded", PAYMENT)
        for header in [None, "", "garbage", f"t={NOW}", f"v1=abc", f"t=abc,v1=abc"]:
            self.assertFalse(self.verify(body, header), header)
        self.assertFalse(self.verify(body, sign(body), secret=None))
        self.assertFalse(self.verify(body, sign(body), secret="short"))
        self.assertFalse(self.verify("", sign(body)))

    def test_unexpected_scheme_is_rejected(self):
        body = event("payment_intent.succeeded", PAYMENT)
        self.assertFalse(self.verify(body, sign(body, scheme="v0")))


class ParseTests(unittest.TestCase):
    def test_succeeded_event_maps_to_paid_with_minor_units(self):
        parsed = st.parse_event(event("payment_intent.succeeded", PAYMENT))
        self.assertEqual((parsed.status, parsed.amount, parsed.currency, parsed.ignored),
                         ("paid", 15000, "aud", False))
        self.assertEqual(parsed.object_id, "pi_1Test0001")

    def test_failed_and_cancelled_events_map_to_status(self):
        failed = st.parse_event(event("payment_intent.payment_failed", PAYMENT))
        cancelled = st.parse_event(event("payment_intent.canceled", PAYMENT))
        self.assertEqual((failed.status, cancelled.status), ("failed", "cancelled"))

    def test_refund_uses_amount_refunded(self):
        refund = {"id": "ch_1Test0001", "amount": 15000, "amount_refunded": 5000, "currency": "AUD"}
        parsed = st.parse_event(event("charge.refunded", refund))
        self.assertEqual((parsed.status, parsed.amount, parsed.currency), ("refunded", 5000, "aud"))

    def test_unknown_event_type_is_ignored_without_object_checks(self):
        parsed = st.parse_event(json.dumps({"id": "evt_2", "type": "customer.created", "data": {}}))
        self.assertTrue(parsed.ignored)
        self.assertIsNone(parsed.status)

    def test_invalid_payloads_are_rejected(self):
        bad = [
            "", "not json", "[]", json.dumps({"type": "payment_intent.succeeded"}),
            json.dumps({"id": "ev_wrong_prefix", "type": "x"}),
            json.dumps({"id": "evt_1", "type": ""}),
            event("payment_intent.succeeded", {"currency": "aud", "amount": 1}),
            event("payment_intent.succeeded", {"id": "pi_1", "amount": -1, "currency": "aud"}),
            event("payment_intent.succeeded", {"id": "pi_1", "amount": True, "currency": "aud"}),
            event("payment_intent.succeeded", {"id": "pi_1", "amount": 1}),
        ]
        for body in bad:
            with self.assertRaises(st.StripeWebhookError, msg=body[:60]):
                st.parse_event(body)

    def test_oversized_payload_is_rejected(self):
        with self.assertRaises(st.StripeWebhookError):
            st.parse_event("x" * (st.MAX_PAYLOAD_BYTES + 1))

    def test_payload_digest_is_stable_and_no_raw_payload_in_summary(self):
        body = event("payment_intent.succeeded", PAYMENT)
        parsed = st.parse_event(body)
        self.assertEqual(parsed.payload_sha256, hashlib.sha256(body.encode()).hexdigest())
        summary = st.describe(parsed)
        self.assertNotIn("amount", summary)
        self.assertNotIn("card", json.dumps(summary).lower())


class AmountAndStatusTests(unittest.TestCase):
    def test_amount_and_currency_must_match(self):
        st.validate_amount(expected_amount=100, expected_currency="AUD",
                           received_amount=100, received_currency="aud")
        with self.assertRaisesRegex(ValueError, "Amount mismatch"):
            st.validate_amount(expected_amount=100, expected_currency="aud",
                               received_amount=99, received_currency="aud")
        with self.assertRaisesRegex(ValueError, "Currency mismatch"):
            st.validate_amount(expected_amount=100, expected_currency="aud",
                               received_amount=100, received_currency="usd")

    def test_zero_decimal_currency_is_identified(self):
        self.assertTrue(st.is_zero_decimal("JPY"))
        self.assertFalse(st.is_zero_decimal("aud"))

    def test_out_of_order_events_do_not_regress(self):
        self.assertEqual(st.next_status("refunded", "paid"), ("refunded", False))
        self.assertEqual(st.next_status("cancelled", "paid"), ("cancelled", False))
        self.assertEqual(st.next_status("paid", "pending"), ("paid", False))
        self.assertEqual(st.next_status("paid", "failed"), ("paid", False))

    def test_forward_transitions_apply(self):
        self.assertEqual(st.next_status(None, "pending"), ("pending", True))
        self.assertEqual(st.next_status("pending", "paid"), ("paid", True))
        self.assertEqual(st.next_status("paid", "refunded"), ("refunded", True))
        self.assertEqual(st.next_status("failed", "paid"), ("paid", True))

    def test_replayed_terminal_event_is_idempotent(self):
        self.assertEqual(st.next_status("refunded", "refunded"), ("refunded", True))
        self.assertEqual(st.next_status("paid", "paid"), ("paid", False))

    def test_unknown_statuses_are_refused(self):
        with self.assertRaises(ValueError):
            st.next_status("paid", "bogus")
        with self.assertRaises(ValueError):
            st.next_status("bogus", "paid")


class ConfigurationTests(unittest.TestCase):
    def test_provider_identifier_and_tolerance_are_pinned(self):
        self.assertEqual(st.PROVIDER, "stripe")
        self.assertEqual(st.DEFAULT_TOLERANCE_SECONDS, 300)


if __name__ == "__main__":
    unittest.main()

"""Stripe webhook verification and payment event mapping. Disabled by default.

Pure functions only: no network calls and no Frappe imports. Raw card data is
never accepted or stored; only the Stripe event identifier, type, object
reference, amount, currency and status are retained.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import json
import time
from typing import Any

PROVIDER = "stripe"
SIGNATURE_SCHEME = "v1"
DEFAULT_TOLERANCE_SECONDS = 300
MAX_PAYLOAD_BYTES = 262_144

# Event types ProInspect acts on. Unknown types are acknowledged and ignored.
PAYMENT_EVENT_STATUS: dict[str, str] = {
    "payment_intent.succeeded": "paid",
    "payment_intent.payment_failed": "failed",
    "payment_intent.canceled": "cancelled",
    "charge.refunded": "refunded",
}

# Status ranks prevent a stale event from moving a payment backwards.
# A failed attempt may be retried and succeed; a cancelled or refunded payment is terminal.
STATUS_RANK: dict[str, int] = {"pending": 0, "failed": 1, "paid": 2, "refunded": 3, "cancelled": 3}
TERMINAL_STATUSES = frozenset({"refunded", "cancelled"})

# Zero-decimal currencies (ISO 4217) are expressed in whole units by Stripe.
ZERO_DECIMAL_CURRENCIES = frozenset({"bif", "clp", "djf", "gnf", "jpy", "kmf", "krw", "mga",
                                     "pyg", "rwf", "ugx", "vnd", "vuv", "xaf", "xof", "xpf"})


class StripeWebhookError(ValueError):
    """Raised for malformed or unverifiable webhook input."""


def _compute_signature(signed_payload: str, secret: str) -> str:
    return hmac.new(secret.encode("utf-8"), signed_payload.encode("utf-8"),
                    hashlib.sha256).hexdigest()


def verify_signature(*, payload: str, signature_header: str | None, secret: str | None,
                     tolerance_seconds: int = DEFAULT_TOLERANCE_SECONDS,
                     now: int | None = None) -> bool:
    """Verify a Stripe-Signature header against the raw request body.

    Returns False rather than raising so callers can respond with a uniform 401.
    The signing secret must be configured out of band and never stored in Git.
    """
    if not isinstance(secret, str) or len(secret) < 16:
        return False
    if not isinstance(signature_header, str) or not signature_header or not payload:
        return False
    if len(payload.encode("utf-8")) > MAX_PAYLOAD_BYTES:
        return False
    timestamp: int | None = None
    signatures: list[str] = []
    for item in signature_header.split(","):
        key, _, value = item.strip().partition("=")
        if key == "t" and timestamp is None:
            try:
                timestamp = int(value)
            except ValueError:
                return False
        elif key == SIGNATURE_SCHEME and value:
            signatures.append(value)
    if timestamp is None or not signatures:
        return False
    current = int(time.time()) if now is None else now
    if abs(current - timestamp) > tolerance_seconds:
        return False
    expected = _compute_signature(f"{timestamp}.{payload}", secret)
    expected_digest = hashlib.sha256(expected.encode("ascii")).digest()
    matched = False
    for candidate in signatures:
        candidate_digest = hashlib.sha256(candidate.encode("utf-8")).digest()
        # Compare every candidate so the loop does not leak the matching position.
        matched = hmac.compare_digest(expected_digest, candidate_digest) or matched
    return matched


@dataclass(frozen=True)
class PaymentEvent:
    event_id: str
    event_type: str
    object_id: str | None
    status: str | None
    amount: int | None
    currency: str | None
    ignored: bool
    payload_sha256: str


def parse_event(raw_body: str) -> PaymentEvent:
    """Parse a Stripe event into a minimal, non-sensitive record.

    The raw body is hashed for audit correlation and is not retained.
    """
    if not isinstance(raw_body, str) or not raw_body:
        raise StripeWebhookError("Webhook payload required")
    if len(raw_body.encode("utf-8")) > MAX_PAYLOAD_BYTES:
        raise StripeWebhookError("Webhook payload too large")
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise StripeWebhookError("Invalid webhook JSON") from exc
    if not isinstance(payload, dict):
        raise StripeWebhookError("Webhook payload must be an object")
    event_id = payload.get("id")
    event_type = payload.get("type")
    if not isinstance(event_id, str) or not event_id.startswith("evt_") or len(event_id) > 128:
        raise StripeWebhookError("Webhook event identifier missing")
    if not isinstance(event_type, str) or not event_type:
        raise StripeWebhookError("Webhook event type missing")
    digest = hashlib.sha256(raw_body.encode("utf-8")).hexdigest()
    status = PAYMENT_EVENT_STATUS.get(event_type)
    if status is None:
        return PaymentEvent(event_id, event_type[:128], None, None, None, None, True, digest)

    data = payload.get("data")
    obj = data.get("object") if isinstance(data, dict) else None
    if not isinstance(obj, dict):
        raise StripeWebhookError("Webhook object missing")
    object_id = obj.get("id")
    if not isinstance(object_id, str) or not object_id:
        raise StripeWebhookError("Webhook object identifier missing")
    amount = obj.get("amount_received") if event_type == "payment_intent.succeeded" else obj.get("amount")
    if event_type == "charge.refunded":
        amount = obj.get("amount_refunded")
    if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
        raise StripeWebhookError("Webhook amount invalid")
    currency = obj.get("currency")
    if not isinstance(currency, str) or not currency.strip():
        raise StripeWebhookError("Webhook currency missing")
    return PaymentEvent(event_id, event_type, object_id[:128], status, amount,
                        currency.strip().lower(), False, digest)


def validate_amount(*, expected_amount: int, expected_currency: str,
                    received_amount: int, received_currency: str) -> None:
    """Reject any event whose amount or currency differs from the recorded payment.

    Amounts are integer minor units. A mismatch must never change the payment
    status; the caller records it for reconciliation instead.
    """
    if not isinstance(expected_amount, int) or expected_amount < 0:
        raise ValueError("Expected amount invalid")
    if not isinstance(received_amount, int) or received_amount < 0:
        raise ValueError("Received amount invalid")
    if expected_currency.lower() != received_currency.lower():
        raise ValueError("Currency mismatch")
    if expected_amount != received_amount:
        raise ValueError("Amount mismatch")


def is_zero_decimal(currency: str) -> bool:
    return currency.lower() in ZERO_DECIMAL_CURRENCIES


def next_status(current: str | None, incoming: str) -> tuple[str, bool]:
    """Return (resulting_status, applied) for an incoming payment event.

    Events are applied only when they do not regress a payment. Out-of-order
    delivery therefore cannot undo a refund, cancellation or successful payment.
    """
    if incoming not in STATUS_RANK:
        raise ValueError("Unknown payment status")
    if current is None:
        return incoming, True
    if current in TERMINAL_STATUSES:
        return current, current == incoming
    if current not in STATUS_RANK:
        raise ValueError("Unknown current payment status")
    if STATUS_RANK[incoming] < STATUS_RANK[current]:
        return current, False
    return incoming, incoming != current


def describe(event: PaymentEvent) -> dict[str, Any]:
    """Return a log-safe summary. Never includes the raw payload."""
    return {
        "provider": PROVIDER,
        "event_id": event.event_id,
        "event_type": event.event_type,
        "object_id": event.object_id,
        "ignored": event.ignored,
    }

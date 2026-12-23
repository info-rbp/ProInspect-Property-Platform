"""Canonical API contracts and technical primitives without Frappe imports."""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import os
import re
import threading
import time
from typing import Any, Callable

API_VERSION = "v1"

ERROR_CATALOG: dict[str, dict[str, Any]] = {
    "VALIDATION_FAILED": {"status": 400, "retryable": False},
    "UNAUTHENTICATED": {"status": 401, "retryable": False},
    "FORBIDDEN": {"status": 403, "retryable": False},
    "NOT_FOUND": {"status": 404, "retryable": False},
    "METHOD_NOT_ALLOWED": {"status": 405, "retryable": False},
    "CONFLICT": {"status": 409, "retryable": False},
    "IDEMPOTENCY_CONFLICT": {"status": 409, "retryable": False},
    "RATE_LIMITED": {"status": 429, "retryable": True},
    "DEPENDENCY_UNAVAILABLE": {"status": 503, "retryable": True},
    "INTERNAL_ERROR": {"status": 500, "retryable": False},
}

REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$")
IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,199}$")
_SENSITIVE_KEY = re.compile(r"authorization|token|secret|password|cookie", re.I)


class ApiError(Exception):
    def __init__(self, code: str, message: str, *, request_id: str, details: Any = None,
                 status: int | None = None, retryable: bool | None = None):
        if code not in ERROR_CATALOG:
            raise ValueError("Unknown API error code")
        super().__init__(message)
        self.code = code
        self.message = message
        self.request_id = request_id
        self.details = details
        self.status = status if status is not None else ERROR_CATALOG[code]["status"]
        self.retryable = retryable if retryable is not None else ERROR_CATALOG[code]["retryable"]


def valid_request_id(value: str | None) -> bool:
    return isinstance(value, str) and bool(REQUEST_ID_PATTERN.fullmatch(value))


def resolve_request_id(incoming: str | None = None, *, generator: Callable[[], str] | None = None) -> str:
    if valid_request_id(incoming):
        return str(incoming)
    if generator is None:
        generator = lambda: "req_" + os.urandom(16).hex()
    value = generator()
    if not valid_request_id(value):
        raise ValueError("Generated request identifier is invalid")
    return value


def success_envelope(data: Any, request_id: str, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    if not valid_request_id(request_id):
        raise ValueError("Valid request identifier required")
    return {"apiVersion": API_VERSION, "requestId": request_id, "data": data, "meta": dict(meta or {})}


def error_envelope(code: str, message: str, request_id: str, details: Any = None,
                   retryable: bool | None = None) -> dict[str, Any]:
    if code not in ERROR_CATALOG:
        raise ValueError("Unknown API error code")
    if not valid_request_id(request_id):
        raise ValueError("Valid request identifier required")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Error message required")
    error: dict[str, Any] = {
        "code": code,
        "message": message.strip(),
        "retryable": ERROR_CATALOG[code]["retryable"] if retryable is None else bool(retryable),
    }
    if details is not None:
        error["details"] = details
    return {"apiVersion": API_VERSION, "requestId": request_id, "error": error}


def error_response(code: str, message: str, request_id: str, details: Any = None) -> dict[str, Any]:
    status = ERROR_CATALOG.get(code, {}).get("status", 500)
    return {
        "status": status,
        "headers": {
            "content-type": "application/json; charset=utf-8",
            "cache-control": "no-store",
            "x-content-type-options": "nosniff",
            "x-request-id": request_id,
        },
        "body": error_envelope(code, message, request_id, details=details),
    }


def validate_idempotency_key(value: str | None) -> str:
    if not isinstance(value, str) or not IDEMPOTENCY_KEY_PATTERN.fullmatch(value):
        raise ValueError("Invalid idempotency key")
    return value


def idempotency_fingerprint(method: str, path: str, body: Any = None) -> str:
    canonical = json.dumps(
        {"method": method.upper(), "path": path, "body": body},
        sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


@dataclass
class RateLimitDecision:
    allowed: bool
    remaining: int
    reset_at: float


class InMemoryRateLimiter:
    """Fixed-window limiter for technical tests and single-process use.

    Distributed deployments must provide a shared store (for example D1 or Redis)
    implementing the same consume(key) contract.
    """

    def __init__(self, limit: int = 60, window_seconds: float = 60.0,
                 clock: Callable[[], float] = time.monotonic):
        if limit < 1 or window_seconds <= 0:
            raise ValueError("Invalid rate limit configuration")
        self.limit = limit
        self.window_seconds = window_seconds
        self.clock = clock
        self._buckets: dict[str, tuple[int, float]] = {}
        self._lock = threading.Lock()

    def consume(self, key: str) -> RateLimitDecision:
        if not isinstance(key, str) or not key:
            raise ValueError("Rate limit key required")
        now = self.clock()
        with self._lock:
            count, reset_at = self._buckets.get(key, (0, now + self.window_seconds))
            if reset_at <= now:
                count, reset_at = 0, now + self.window_seconds
            count += 1
            self._buckets[key] = (count, reset_at)
            allowed = count <= self.limit
            return RateLimitDecision(
                allowed=allowed,
                remaining=max(0, self.limit - count),
                reset_at=reset_at,
            )


def redact(value: Any, depth: int = 0) -> Any:
    if depth > 4:
        return "[truncated]"
    if isinstance(value, dict):
        return {
            str(key): "[redacted]" if _SENSITIVE_KEY.search(str(key)) else redact(item, depth + 1)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact(item, depth + 1) for item in value]
    return value

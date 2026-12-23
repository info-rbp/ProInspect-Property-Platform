"""Provider-independent adapter primitives. No network calls at import time."""
from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any, Callable
from urllib.parse import urlsplit, urlunsplit


class IntegrationDisabledError(RuntimeError):
    def __init__(self, provider: str):
        super().__init__(f"{provider} integration is disabled until configured and approved")
        self.provider = provider
        self.code = "INTEGRATION_DISABLED"


class IntegrationError(RuntimeError):
    def __init__(self, message: str, *, provider: str, status: int | None = None,
                 retryable: bool = False):
        super().__init__(message)
        self.provider = provider
        self.status = status
        self.retryable = retryable
        self.code = "RATE_LIMITED" if status == 429 else (
            "DEPENDENCY_UNAVAILABLE" if retryable else "INTEGRATION_FAILED"
        )


def validate_base_url(value: str, *, allow_http_loopback: bool = False) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Integration base URL required")
    parsed = urlsplit(value)
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in URLs")
    if parsed.query or parsed.fragment:
        raise ValueError("Integration base URL must not contain query or fragment")
    loopback = parsed.hostname in {"127.0.0.1", "localhost", "::1"} or (
        (parsed.hostname or "").endswith(".localhost")
    )
    if parsed.scheme != "https":
        if not (allow_http_loopback and parsed.scheme == "http" and loopback):
            raise ValueError("Integration base URL must use HTTPS")
    if not parsed.hostname:
        raise ValueError("Integration base URL requires hostname")
    path = parsed.path.rstrip("/")
    return urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))


@dataclass
class AdapterResponse:
    status: int
    data: Any


class JsonAdapter:
    """Narrow JSON adapter with explicit opt-in, timeouts and bounded retries.

    Mutating calls require an explicit idempotency key before retries are allowed.
    Error messages exclude response bodies so credentials or private data do not
    leak through logs.
    """

    RETRYABLE_STATUS = {429, 502, 503, 504}

    def __init__(
        self,
        *,
        provider: str,
        base_url: str,
        enabled: bool = False,
        transport: Callable[..., tuple[int, Any]] | None = None,
        headers_provider: Callable[[], dict[str, str]] | None = None,
        timeout: float = 8.0,
        max_attempts: int = 2,
        retry_delay: float = 0.0,
        allow_http_loopback: bool = False,
    ):
        if not provider:
            raise ValueError("Provider name required")
        if max_attempts < 1 or max_attempts > 3:
            raise ValueError("Attempts must be between one and three")
        self.provider = provider
        self.base_url = validate_base_url(base_url, allow_http_loopback=allow_http_loopback)
        self.enabled = enabled is True
        self.transport = transport
        self.headers_provider = headers_provider or (lambda: {})
        self.timeout = timeout
        self.max_attempts = max_attempts
        self.retry_delay = retry_delay

    def _require_enabled(self) -> None:
        if not self.enabled:
            raise IntegrationDisabledError(self.provider)
        if self.transport is None:
            raise IntegrationError("Integration transport is not configured", provider=self.provider)

    def request(self, path: str, *, method: str = "GET", body: Any = None,
                headers: dict[str, str] | None = None,
                idempotency_key: str | None = None) -> AdapterResponse:
        self._require_enabled()
        if not path.startswith("/") or path.startswith("//") or "\n" in path or "\r" in path:
            raise ValueError("Invalid adapter path")
        verb = method.upper()
        if verb not in {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"}:
            raise ValueError("Unsupported adapter method")
        if verb not in {"GET", "HEAD"} and not idempotency_key:
            raise ValueError("Mutating adapter calls require an explicit idempotency key")
        attempts = self.max_attempts if verb in {"GET", "HEAD"} or idempotency_key else 1
        request_headers = {str(k).lower(): v for k, v in self.headers_provider().items()}
        request_headers.update({str(k).lower(): v for k, v in (headers or {}).items()})
        if body is not None:
            request_headers["content-type"] = "application/json"
        if idempotency_key:
            request_headers["idempotency-key"] = idempotency_key
        last_error: IntegrationError | None = None
        for attempt in range(1, attempts + 1):
            try:
                status, data = self.transport(
                    verb, self.base_url + path, request_headers, body, self.timeout,
                )
            except Exception as exc:  # transport errors are normalised without leaking details
                last_error = IntegrationError(
                    "Integration dependency unavailable", provider=self.provider,
                    retryable=True,
                )
                last_error.__cause__ = exc
                if attempt < attempts:
                    if self.retry_delay:
                        time.sleep(self.retry_delay * attempt)
                    continue
                raise last_error from None
            if status < 200 or status >= 300:
                retryable = status in self.RETRYABLE_STATUS
                error = IntegrationError(
                    f"Integration request failed ({status})", provider=self.provider,
                    status=status, retryable=retryable,
                )
                if retryable and attempt < attempts:
                    last_error = error
                    if self.retry_delay:
                        time.sleep(self.retry_delay * attempt)
                    continue
                raise error
            return AdapterResponse(status=status, data=data)
        raise last_error or IntegrationError("Integration request failed", provider=self.provider)

"""Technical feature flags. Every flag defaults off."""
from __future__ import annotations

from .contracts import redact  # noqa: F401  (re-exported for convenience)

DEFAULT_FEATURE_FLAGS: tuple[dict[str, object], ...] = (
    {"key": "core.api.v1", "enabled": 0, "description": "Versioned ProInspect Connect API"},
    {"key": "integrations.keycloak", "enabled": 0, "description": "Keycloak OIDC integration"},
    {"key": "integrations.documenso", "enabled": 0, "description": "Documenso signing integration"},
    {"key": "specifications.read", "enabled": 0, "description": "Scoped approved specification retrieval"},
    {"key": "payments.stripe", "enabled": 0, "description": "Stripe payment integration"},
)


def default_flag_map() -> dict[str, bool]:
    return {str(item["key"]): False for item in DEFAULT_FEATURE_FLAGS}


def resolve_flags(records: list[dict[str, object]]) -> dict[str, bool]:
    """Resolve known flags from stored records; unknown keys never enable features."""
    flags = default_flag_map()
    known = set(flags)
    for record in records:
        key = record.get("key")
        if key in known:
            flags[str(key)] = record.get("enabled") in (1, True)
    return flags


def is_enabled(flags: dict[str, bool], key: str) -> bool:
    return flags.get(key) is True

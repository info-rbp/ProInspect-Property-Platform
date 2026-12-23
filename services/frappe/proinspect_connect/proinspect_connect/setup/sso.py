from __future__ import annotations

from typing import Any


def build_keycloak_settings(
    *,
    base_url: str,
    client_id: str,
    client_secret: str,
    redirect_url: str,
) -> dict[str, Any]:
    """Build the native Frappe Social Login Key settings for Keycloak.

    Frappe uses custom_base_url for Keycloak and appends the standard OIDC
    protocol paths. Sign-ups are denied; identity mapping remains explicit.
    """
    if not isinstance(base_url, str) or not base_url.startswith("https://"):
        raise ValueError("Keycloak base_url must use HTTPS")
    if not client_id or not isinstance(client_id, str):
        raise ValueError("OIDC client_id required")
    if not client_secret or not isinstance(client_secret, str) or len(client_secret) < 24:
        raise ValueError("OIDC client_secret required")
    if not isinstance(redirect_url, str) or not redirect_url.startswith("https://"):
        raise ValueError("OIDC redirect_url must use HTTPS")
    return {
        "doctype": "Social Login Key",
        "social_login_provider": "Keycloak",
        "provider_name": "Keycloak",
        "enable_social_login": 1,
        "custom_base_url": 1,
        "base_url": base_url.rstrip("/"),
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_url": redirect_url,
        "api_endpoint": "/protocol/openid-connect/userinfo",
        "authorize_url": "/protocol/openid-connect/auth",
        "access_token_url": "/protocol/openid-connect/token",
        "user_id_property": "preferred_username",
        "auth_url_data": '{"response_type": "code", "scope": "openid"}',
        "sign_ups": "Deny",
    }


def configure(
    *,
    base_url: str,
    client_id: str,
    client_secret: str,
    redirect_url: str,
) -> dict[str, Any]:
    """Create or update the single Keycloak Social Login Key.

    Call only on an explicitly authorised site. The secret is stored in the
    site database as a Frappe Password field and is never returned.
    """
    import frappe

    settings = build_keycloak_settings(
        base_url=base_url,
        client_id=client_id,
        client_secret=client_secret,
        redirect_url=redirect_url,
    )
    frappe.set_user("Administrator")
    existing = frappe.db.exists("Social Login Key", {"social_login_provider": "Keycloak"})
    if existing:
        doc = frappe.get_doc("Social Login Key", existing)
    else:
        doc = frappe.new_doc("Social Login Key")
        doc.get_social_login_provider("Keycloak", initialize=True)
    for key, value in settings.items():
        if key != "doctype":
            setattr(doc, key, value)
    if existing:
        doc.save(ignore_permissions=True)
    else:
        doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"configured": True, "provider": "Keycloak", "name": doc.name, "sign_ups": "Deny"}

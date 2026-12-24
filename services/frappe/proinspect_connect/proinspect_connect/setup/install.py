from __future__ import annotations

from .defaults import ensure_default_flags, ensure_document_roles


def after_install() -> None:
    ensure_default_flags()
    ensure_document_roles()


def after_migrate() -> None:
    ensure_default_flags()
    ensure_document_roles()

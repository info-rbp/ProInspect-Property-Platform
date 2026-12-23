from __future__ import annotations

from .defaults import ensure_default_flags


def after_install() -> None:
    ensure_default_flags()


def after_migrate() -> None:
    ensure_default_flags()

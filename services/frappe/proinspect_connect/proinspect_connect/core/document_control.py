"""Controlled-document publication rules for ProInspect Connect. No Frappe imports.

Statuses follow the Draft -> Under Review -> Approved -> Published -> Superseded/Archived
workflow. Only a Published, non-superseded revision is authoritative. Approved content
is locked; any change requires a new revision. Separation of duties: the document owner
cannot approve or publish their own revision except for the expressly configured single owner.
"""
from __future__ import annotations

import re
import hashlib
import hmac
from typing import Any, Mapping, Sequence

AUTHOR_ROLE = "PI Document Author"
REVIEWER_ROLE = "PI Document Reviewer"
APPROVER_ROLE = "PI Document Approver"
DOCUMENT_ROLES: tuple[str, ...] = (AUTHOR_ROLE, REVIEWER_ROLE, APPROVER_ROLE)

DRAFT = "Draft"
UNDER_REVIEW = "Under Review"
APPROVED = "Approved"
PUBLISHED = "Published"
SUPERSEDED = "Superseded"
ARCHIVED = "Archived"
STATUSES: tuple[str, ...] = (DRAFT, UNDER_REVIEW, APPROVED, PUBLISHED, SUPERSEDED, ARCHIVED)

TRANSITIONS: dict[str, frozenset[str]] = {
    DRAFT: frozenset({UNDER_REVIEW}),
    UNDER_REVIEW: frozenset({DRAFT, APPROVED}),
    APPROVED: frozenset({DRAFT, PUBLISHED}),
    # Published -> Superseded happens only through supersede(), never directly.
    PUBLISHED: frozenset({ARCHIVED}),
    SUPERSEDED: frozenset({ARCHIVED}),
    ARCHIVED: frozenset(),
}

ACCESS_CLASSES: tuple[str, ...] = ("Restricted", "Internal", "Client", "Tenant", "Contractor")
DEFAULT_ACCESS_CLASS = "Restricted"  # Private by default.

CATEGORIES: dict[str, str] = {
    "01": "Business Source of Truth",
    "02": "Corporate Governance",
    "03": "Operational Procedures",
    "04": "Client Knowledge Base",
    "05": "Tenant Knowledge Base",
    "06": "Contractor Knowledge Base",
    "07": "Training and Accreditation",
    "08": "Finance and Compliance",
    "09": "Systems and Technology",
    "10": "Document Control",
}

DOCUMENT_ID_PATTERN = re.compile(r"^PI-(0[1-9]|10)-[0-9]{4}$")
SPECIFICATION_ID_PATTERN = re.compile(r"^SOT-[0-9]{3}$")
_EVIDENCE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/#-]{2,199}$")

# Fields that define approved content. They are immutable once a revision is Approved or later.
CONTENT_FIELDS: tuple[str, ...] = (
    "document_title", "category", "document_owner", "approver", "effective_date", "review_date",
    "source_reference", "change_summary", "related_requirements", "implementation_phase",
    "access_class", "wiki_page_ref", "repository_ref", "approval_evidence_ref",
    "approved_by", "approved_at", "approved_snapshot", "content_sha256", "approval_reason", "approval_mode",
)
IDENTITY_FIELDS: tuple[str, ...] = ("document_id", "version", "specification_id")
SERVER_FIELDS = ("approved_by", "approved_at", "approval_mode", "approved_snapshot", "content_sha256", "superseded_by")
LOCKED_STATUSES: frozenset[str] = frozenset({APPROVED, PUBLISHED, SUPERSEDED, ARCHIVED})


class DocumentControlError(ValueError):
    """Raised when a controlled-document rule is violated. The message is safe to show."""


def category_for(document_id: str) -> str:
    match = DOCUMENT_ID_PATTERN.fullmatch(document_id or "")
    if not match:
        raise DocumentControlError("Document ID must match PI-<category 01-10>-<4 digits>.")
    return CATEGORIES[match.group(1)]


def _single_owner(record, actor, roles, configured_owner):
    return bool(configured_owner and actor == configured_owner == record.get("document_owner") == record.get("approver")
                and actor not in ("Guest", "Administrator")
                and AUTHOR_ROLE in roles and APPROVER_ROLE in roles and SPEC_READER_ROLE not in roles)


def validate_specification_id(record):
    spec = record.get("specification_id")
    if spec and (not SPECIFICATION_ID_PATTERN.fullmatch(str(spec)) or not record["document_id"].startswith("PI-01-")):
        raise DocumentControlError("Specification ID must match SOT-<3 digits> and belong to a Business Source of Truth document.")


def validate_specification_family(record, related):
    """One stable business identifier per PI document family; do not reuse an alias."""
    spec = record.get("specification_id") or ""
    for other in related:
        other_spec = other.get("specification_id") or ""
        if other.get("document_id") == record.get("document_id") and other_spec and other_spec != spec:
            raise DocumentControlError("A document family must retain its specification ID.")
        if spec and other_spec == spec and other.get("document_id") != record.get("document_id"):
            raise DocumentControlError("Specification ID belongs to another document family.")


def validate_server_fields(before, after):
    for key in SERVER_FIELDS:
        if (before.get(key) or None) != (after.get(key) or None):
            raise DocumentControlError("Approval and snapshot fields are server-managed.")


def validate_new_record(record: Mapping[str, Any], configured_owner=None, actor=None, roles=()) -> None:
    """Validate metadata for a new revision. Status must start at Draft."""
    document_id = str(record.get("document_id") or "")
    category_code = DOCUMENT_ID_PATTERN.fullmatch(document_id)
    if not category_code:
        raise DocumentControlError("Document ID must match PI-<category 01-10>-<4 digits>.")
    if record.get("category") != CATEGORIES[category_code.group(1)]:
        raise DocumentControlError("Category must match the Document ID prefix.")
    if not str(record.get("document_title") or "").strip():
        raise DocumentControlError("Document title is required.")
    version = record.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise DocumentControlError("Version must be a positive integer.")
    if record.get("access_class", DEFAULT_ACCESS_CLASS) not in ACCESS_CLASSES:
        raise DocumentControlError("Unknown access classification.")
    if record.get("status", DRAFT) != DRAFT:
        raise DocumentControlError("New revisions must start in Draft.")
    for name in ("document_owner", "approver", "source_reference", "change_summary"):
        if not str(record.get(name) or "").strip():
            raise DocumentControlError(f"{name.replace('_', ' ').capitalize()} is required.")
    validate_specification_id(record)
    if record.get("approver") and record.get("approver") == record.get("document_owner") and not _single_owner(record, actor, roles, configured_owner):
        raise DocumentControlError("Approver must differ from the document owner.")


def is_authoritative(status: str, superseded_by: str | None = None) -> bool:
    return status == PUBLISHED and not superseded_by


def consumer_state(status: str, access_class: str = DEFAULT_ACCESS_CLASS,
                   superseded_by: str | None = None) -> dict[str, Any]:
    """Classify a revision for consumers: draft, approved, current, superseded, archived, restricted."""
    if status in (DRAFT, UNDER_REVIEW):
        state = "draft"
    elif status == APPROVED:
        state = "approved"
    elif status == PUBLISHED and not superseded_by:
        state = "current"
    elif status == PUBLISHED or status == SUPERSEDED:
        state = "superseded"
    else:
        state = "archived"
    return {
        "state": state,
        "authoritative": is_authoritative(status, superseded_by),
        "restricted": access_class != "Internal",
    }


def _require_role(roles: Sequence[str], role: str, message: str) -> None:
    if role not in roles:
        raise DocumentControlError(message)


def authorise_transition(record: Mapping[str, Any], target: str, actor: str,
                         roles: Sequence[str], configured_owner=None) -> None:
    """Raise DocumentControlError unless actor may move the record to target status."""
    current = str(record.get("status") or DRAFT)
    if target not in STATUSES:
        raise DocumentControlError("Unknown status.")
    if target not in TRANSITIONS.get(current, frozenset()):
        raise DocumentControlError(f"Cannot move from {current} to {target}.")
    if target in (APPROVED, PUBLISHED) and SPEC_READER_ROLE in roles:
        raise DocumentControlError("Specification reader identities cannot approve or publish.")
    owner = record.get("document_owner")
    single_owner = _single_owner(record, actor, roles, configured_owner)
    if target == UNDER_REVIEW:
        _require_role(roles, AUTHOR_ROLE, "Only document authors can submit for review.")
        if actor != owner:
            raise DocumentControlError("Only the document owner can submit for review.")
        if not str(record.get("source_reference") or "").strip():
            raise DocumentControlError("A source reference is required before review.")
    elif target == DRAFT:
        if current == UNDER_REVIEW:
            if REVIEWER_ROLE not in roles and APPROVER_ROLE not in roles:
                raise DocumentControlError("Only reviewers or approvers can return a review.")
        else:
            _require_role(roles, APPROVER_ROLE, "Only approvers can withdraw approval.")
    elif target == APPROVED:
        _require_role(roles, APPROVER_ROLE, "Only approvers can approve content.")
        if actor == owner and not single_owner:
            raise DocumentControlError("Separation of duties: the owner cannot approve their own revision.")
        if single_owner and not str(record.get("approval_reason") or "").strip():
            raise DocumentControlError("Single-owner approval requires a recorded reason.")
        if not _EVIDENCE_PATTERN.fullmatch(str(record.get("approval_evidence_ref") or "")):
            raise DocumentControlError("Approval evidence reference is required.")
    elif target == PUBLISHED:
        _require_role(roles, APPROVER_ROLE, "Only approvers can publish content.")
        if actor == owner and not (single_owner and record.get("approval_mode") == "Single Owner" and record.get("approved_by") == actor):
            raise DocumentControlError("Separation of duties: the owner cannot publish their own revision.")
        if not record.get("approved_by") or not record.get("approved_at"):
            raise DocumentControlError("Publication requires recorded approval.")
        if record.get("approved_by") == owner and not (single_owner and record.get("approval_mode") == "Single Owner"):
            raise DocumentControlError("Separation of duties: the owner cannot be the recorded approver.")
        if not record.get("effective_date"):
            raise DocumentControlError("Publication requires an effective date.")
        if not str(record.get("wiki_page_ref") or "").strip():
            raise DocumentControlError("Publication requires a Wiki page reference.")
    elif target == ARCHIVED:
        _require_role(roles, APPROVER_ROLE, "Only approvers can archive content.")


def changed_content_fields(before: Mapping[str, Any], after: Mapping[str, Any]) -> list[str]:
    return [name for name in CONTENT_FIELDS + IDENTITY_FIELDS if before.get(name) != after.get(name)]


def validate_update(before: Mapping[str, Any], after: Mapping[str, Any]) -> None:
    """Locked revisions keep their content; identity never changes after creation."""
    changed = changed_content_fields(before, after)
    if before.get("status") in LOCKED_STATUSES and changed:
        raise DocumentControlError(
            "Locked revisions cannot change content; create a new revision instead: " + ", ".join(changed))
    if any((before.get(k) or None) != (after.get(k) or None) for k in IDENTITY_FIELDS):
        raise DocumentControlError("Document ID, specification ID and version are immutable.")


def plan_supersession(new_record: Mapping[str, Any], existing: Sequence[Mapping[str, Any]]) -> list[str]:
    """Return names of earlier Published revisions of the same document that the new one supersedes."""
    if new_record.get("status") != PUBLISHED:
        return []
    superseded = []
    for other in existing:
        if other.get("document_id") != new_record.get("document_id"):
            continue
        if other.get("name") == new_record.get("name"):
            continue
        if other.get("status") != PUBLISHED or other.get("superseded_by"):
            continue
        if int(other.get("version", 0)) >= int(new_record.get("version", 0)):
            raise DocumentControlError("A newer revision must have a higher version number than the published one.")
        superseded.append(str(other["name"]))
    return superseded


SPEC_READER_ROLE = "PI Specification Reader"

def content_digest(content: str) -> str:
    if not isinstance(content, str) or not content.strip():
        raise DocumentControlError("Wiki content is empty.")
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def require_snapshot(record: Mapping[str, Any], snapshot: Mapping[str, Any]) -> str:
    """Return exact frozen markdown only when identity and checksum agree."""
    for key in ("document_id", "version", "wiki_page_ref"):
        if record.get(key) != snapshot.get(key):
            raise DocumentControlError("Approved content identity mismatch.")
    if (record.get("specification_id") or "") != (snapshot.get("specification_id") or ""):
        raise DocumentControlError("Approved specification ID mismatch.")
    if not record.get("approved_snapshot") or record.get("approved_snapshot") != snapshot.get("name"):
        raise DocumentControlError("Approved snapshot reference mismatch.")
    digest = content_digest(snapshot.get("content"))
    if not all(isinstance(value, str) and hmac.compare_digest(digest, value)
               for value in (record.get("content_sha256"), snapshot.get("content_sha256"))):
        raise DocumentControlError("Approved content checksum mismatch.")
    return snapshot["content"]

def reader_authorised(user: str, roles: Sequence[str], scopes: Any, document_id: str) -> bool:
    if not user or user == "Guest" or SPEC_READER_ROLE not in roles or not isinstance(scopes, dict):
        return False
    allowed = scopes.get(user)
    return (isinstance(allowed, list) and document_id in allowed
            and bool(DOCUMENT_ID_PATTERN.fullmatch(document_id) or SPECIFICATION_ID_PATTERN.fullmatch(document_id)))

def require_current_spec(record: Mapping[str, Any], snapshot: Mapping[str, Any], today: str) -> str:
    if not is_authoritative(record.get("status"), record.get("superseded_by")):
        raise DocumentControlError("No current specification.")
    if record.get("access_class") != "Internal" or not record.get("approved_by") or not record.get("approved_at"):
        raise DocumentControlError("No current specification.")
    if not record.get("effective_date") or str(record["effective_date"]) > today:
        raise DocumentControlError("No current specification.")
    return require_snapshot(record, snapshot)

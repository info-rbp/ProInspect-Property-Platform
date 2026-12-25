"""Offline tests for controlled-document publication rules. No Frappe site required."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

APP_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_ROOT))

from proinspect_connect.core import document_control as dc
from proinspect_connect.core.document_control import DocumentControlError


def new_record(**overrides):
    record = {
        "document_id": "PI-03-0001",
        "document_title": "Inspection procedure",
        "category": "Operational Procedures",
        "version": 1,
        "status": "Draft",
        "document_owner": "author@example.test",
        "approver": "approver@example.test",
        "access_class": "Restricted",
        "source_reference": "SRC-0001",
        "change_summary": "Initial draft",
    }
    record.update(overrides)
    return record


AUTHOR = ["PI Document Author"]
APPROVER = ["PI Document Approver"]
REVIEWER = ["PI Document Reviewer"]


class CategoryAndNewRecordTests(unittest.TestCase):
    def test_category_follows_document_id_prefix(self):
        self.assertEqual(dc.category_for("PI-01-0001"), "Business Source of Truth")
        self.assertEqual(dc.category_for("PI-10-9999"), "Document Control")
        for bad in ("PI-11-0001", "PI-00-0001", "PI-03-001", "pi-03-0001", "", None):
            with self.assertRaises(DocumentControlError, msg=bad):
                dc.category_for(bad)

    def test_valid_new_record_passes(self):
        dc.validate_new_record(new_record())

    def test_new_record_must_be_draft(self):
        with self.assertRaises(DocumentControlError):
            dc.validate_new_record(new_record(status="Published"))

    def test_category_must_match_prefix(self):
        with self.assertRaises(DocumentControlError):
            dc.validate_new_record(new_record(category="Client Knowledge Base"))

    def test_rejects_bad_version_title_and_access(self):
        for overrides in ({"version": 0}, {"version": True}, {"version": "1"},
                          {"document_title": "  "}, {"access_class": "Public"}):
            with self.assertRaises(DocumentControlError, msg=overrides):
                dc.validate_new_record(new_record(**overrides))

    def test_owner_and_approver_must_be_distinct(self):
        with self.assertRaises(DocumentControlError):
            dc.validate_new_record(new_record(approver="author@example.test"))

    def test_default_access_is_restricted(self):
        self.assertEqual(dc.DEFAULT_ACCESS_CLASS, "Restricted")


class TransitionTests(unittest.TestCase):
    def test_author_submits_own_draft_for_review(self):
        dc.authorise_transition(new_record(), "Under Review", "author@example.test", AUTHOR)

    def test_non_owner_cannot_submit(self):
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(new_record(), "Under Review", "other@example.test", AUTHOR)

    def test_submission_needs_source_reference(self):
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(new_record(source_reference=""), "Under Review",
                                    "author@example.test", AUTHOR)

    def test_illegal_jump_is_refused(self):
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(new_record(), "Published", "approver@example.test", APPROVER)

    def test_unknown_target_is_refused(self):
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(new_record(), "Deleted", "author@example.test", AUTHOR)

    def test_reviewer_can_return_review_to_draft(self):
        record = new_record(status="Under Review")
        dc.authorise_transition(record, "Draft", "reviewer@example.test", REVIEWER)

    def test_author_cannot_return_review_to_draft(self):
        record = new_record(status="Under Review")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Draft", "author@example.test", AUTHOR)

    def test_approval_requires_approver_role(self):
        record = new_record(status="Under Review", approval_evidence_ref="EVID-0001")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Approved", "approver@example.test", REVIEWER)

    def test_owner_cannot_approve_own_revision(self):
        record = new_record(status="Under Review", approval_evidence_ref="EVID-0001",
                            document_owner="approver@example.test", approver="approver@example.test")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Approved", "approver@example.test", APPROVER)

    def test_approval_requires_evidence_reference(self):
        record = new_record(status="Under Review", approval_evidence_ref="")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Approved", "approver@example.test", APPROVER)
        record["approval_evidence_ref"] = "bad value with spaces"
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Approved", "approver@example.test", APPROVER)

    def _approved(self, **overrides):
        record = new_record(status="Approved", approved_by="approver@example.test",
                            approved_at="2026-12-23T09:00:00", effective_date="2026-12-24",
                            wiki_page_ref="wiki/inspection-procedure")
        record.update(overrides)
        return record

    def test_publication_requires_recorded_approval_and_metadata(self):
        dc.authorise_transition(self._approved(), "Published", "approver@example.test", APPROVER)
        for missing in ("approved_by", "approved_at", "effective_date", "wiki_page_ref"):
            record = self._approved(**{missing: ""})
            with self.assertRaises(DocumentControlError, msg=missing):
                dc.authorise_transition(record, "Published", "approver@example.test", APPROVER)

    def test_publisher_cannot_be_the_owner_or_recorded_approver(self):
        record = self._approved(document_owner="approver@example.test", approver="other@example.test")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Published", "approver@example.test", APPROVER)
        record = self._approved(document_owner="owner@example.test", approved_by="owner@example.test", approver="approver@example.test")
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Published", "approver@example.test", APPROVER)

    def test_archiving_requires_approver(self):
        record = self._approved(status="Published")
        dc.authorise_transition(record, "Archived", "approver@example.test", APPROVER)
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition(record, "Archived", "author@example.test", AUTHOR)


class OwnerPolicyTests(unittest.TestCase):
    def test_exact_owner_and_dedicated_roles_required(self):
        owner = "owner@example.test"
        roles = AUTHOR + APPROVER
        record = new_record(document_owner=owner, approver=owner, approval_reason="Owner decision",
                            approval_evidence_ref="OWNER-001")
        dc.validate_new_record(record, owner, owner, roles)
        reviewing = {**record, "status": dc.UNDER_REVIEW}
        dc.authorise_transition(reviewing, dc.APPROVED, owner, roles, owner)
        approved = {**record, "status": dc.APPROVED, "approved_by": owner,
                    "approved_at": "2026-12-25 12:00:00", "effective_date": "2026-12-25",
                    "wiki_page_ref": "wiki-name", "approval_mode": "Single Owner"}
        dc.authorise_transition(approved, dc.PUBLISHED, owner, roles, owner)
        for config, actor_roles in ((None, roles), ("someone@example.test", roles),
                                    (owner, APPROVER), (owner, roles + [dc.SPEC_READER_ROLE])):
            with self.assertRaises(DocumentControlError):
                dc.authorise_transition(reviewing, dc.APPROVED, owner, actor_roles, config)
        for override in ({"approval_reason": ""}, {"approval_evidence_ref": ""}, {"approver": "other@example.test"}):
            with self.assertRaises(DocumentControlError):
                dc.authorise_transition({**reviewing, **override}, dc.APPROVED, owner, roles, owner)
        with self.assertRaises(DocumentControlError):
            dc.authorise_transition({**approved, "approval_mode": None}, dc.PUBLISHED, owner, roles, owner)
        with self.assertRaises(DocumentControlError):
            dc.validate_server_fields({}, {"approved_by": owner})

    def test_stable_specification_ids(self):
        record = new_record(document_id="PI-01-0001", category="Business Source of Truth", specification_id="SOT-001")
        dc.validate_new_record(record)
        dc.validate_specification_family(record, [{"document_id": "PI-01-0001", "specification_id": "SOT-001"}])
        for other in ({"document_id": "PI-01-0002", "specification_id": "SOT-001"},
                      {"document_id": "PI-01-0001", "specification_id": "SOT-002"}):
            with self.assertRaises(DocumentControlError):
                dc.validate_specification_family(record, [other])
        with self.assertRaises(DocumentControlError):
            dc.validate_update(record, {**record, "specification_id": "SOT-002"})
        with self.assertRaises(DocumentControlError):
            dc.validate_new_record(new_record(specification_id="SOT-001"))
        roles = [dc.SPEC_READER_ROLE]
        scopes = {"reader@example.test": ["SOT-001"]}
        self.assertTrue(dc.reader_authorised("reader@example.test", roles, scopes, "SOT-001"))
        self.assertFalse(dc.reader_authorised("reader@example.test", roles, scopes, "PI-01-0001"))


class LockedContentTests(unittest.TestCase):
    def test_draft_content_may_change(self):
        before = new_record()
        after = {**before, "document_title": "Revised title"}
        dc.validate_update(before, after)

    def test_approved_content_is_locked(self):
        before = new_record(status="Approved")
        after = {**before, "document_title": "Changed after approval"}
        with self.assertRaises(DocumentControlError) as ctx:
            dc.validate_update(before, after)
        self.assertIn("document_title", str(ctx.exception))

    def test_published_approval_evidence_is_locked(self):
        before = new_record(status="Published", approval_evidence_ref="EVID-0001")
        after = {**before, "approval_evidence_ref": "EVID-0002"}
        with self.assertRaises(DocumentControlError):
            dc.validate_update(before, after)

    def test_identity_is_immutable(self):
        before = new_record()
        for change in ({"document_id": "PI-03-0002"}, {"version": 2}):
            with self.assertRaises(DocumentControlError):
                dc.validate_update(before, {**before, **change})

    def test_status_change_alone_is_not_content_change(self):
        before = new_record(status="Approved")
        dc.validate_update(before, {**before, "status": "Published"})


class SupersessionTests(unittest.TestCase):
    def _published(self, name, version, **overrides):
        return {"name": name, "document_id": "PI-03-0001", "version": version,
                "status": "Published", "superseded_by": None, **overrides}

    def test_new_publication_supersedes_older_published(self):
        new = new_record(name="v2", version=2, status="Published")
        existing = [self._published("v1", 1), self._published("other", 1, document_id="PI-03-0002")]
        self.assertEqual(dc.plan_supersession(new, existing), ["v1"])

    def test_drafts_and_archived_are_not_superseded(self):
        new = new_record(name="v3", version=3, status="Published")
        existing = [
            {"name": "d", "document_id": "PI-03-0001", "version": 2, "status": "Draft", "superseded_by": None},
            {"name": "a", "document_id": "PI-03-0001", "version": 1, "status": "Archived", "superseded_by": None},
        ]
        self.assertEqual(dc.plan_supersession(new, existing), [])

    def test_older_version_cannot_be_published_over_newer(self):
        new = new_record(name="v1", version=1, status="Published")
        with self.assertRaises(DocumentControlError):
            dc.plan_supersession(new, [self._published("v2", 2)])

    def test_non_published_revision_plans_nothing(self):
        new = new_record(name="v2", version=2, status="Draft")
        self.assertEqual(dc.plan_supersession(new, [self._published("v1", 1)]), [])

    def test_only_current_revision_is_authoritative(self):
        self.assertTrue(dc.is_authoritative("Published"))
        self.assertFalse(dc.is_authoritative("Published", superseded_by="v2"))
        for status in ("Draft", "Under Review", "Approved", "Superseded", "Archived"):
            self.assertFalse(dc.is_authoritative(status), status)

    def test_consumer_states(self):
        self.assertEqual(dc.consumer_state("Draft")["state"], "draft")
        self.assertEqual(dc.consumer_state("Approved")["state"], "approved")
        current = dc.consumer_state("Published")
        self.assertEqual((current["state"], current["authoritative"]), ("current", True))
        old = dc.consumer_state("Published", superseded_by="v2")
        self.assertEqual((old["state"], old["authoritative"]), ("superseded", False))
        self.assertEqual(dc.consumer_state("Archived")["state"], "archived")
        self.assertTrue(dc.consumer_state("Published")["restricted"])
        self.assertFalse(dc.consumer_state("Published", "Internal")["restricted"])


class SpecificationSnapshotTests(unittest.TestCase):
    def setUp(self):
        content = '# Approved synthetic example\nExact bytes.\n'
        self.record = dict(document_id='PI-01-0001', version=1, wiki_page_ref='wiki-name',
                           approved_snapshot='snapshot-name', content_sha256=dc.content_digest(content),
                           status='Published', access_class='Internal', effective_date='2026-12-24',
                           approved_by='approver@example.test', approved_at='2026-12-24 12:00:00')
        self.snapshot = dict(name='snapshot-name', content=content, content_sha256=dc.content_digest(content),
                             document_id='PI-01-0001', version=1, wiki_page_ref='wiki-name')

    def test_exact_approved_content(self):
        self.assertEqual(dc.require_current_spec(self.record, self.snapshot, '2026-12-25'), self.snapshot['content'])
        record = {**self.record, 'specification_id': 'SOT-001'}
        self.assertEqual(dc.require_snapshot(record, {**self.snapshot, 'specification_id': 'SOT-001'}), self.snapshot['content'])
        with self.assertRaises(DocumentControlError):
            dc.require_snapshot(record, {**self.snapshot, 'specification_id': 'SOT-002'})

    def test_tamper_and_wrong_document_are_refused(self):
        for overrides in ({'content': 'Changed'}, {'content_sha256': '0'*64}, {'name': 'wrong'},
                          {'document_id': 'PI-01-0002'}, {'version': 2}, {'wiki_page_ref': 'wrong'}):
            with self.assertRaises(DocumentControlError):
                dc.require_snapshot(self.record, {**self.snapshot, **overrides})

    def test_not_published_not_internal_future_or_superseded_refused(self):
        for overrides in ({'status': s} for s in ('Draft', 'Under Review', 'Approved', 'Superseded', 'Archived')):
            with self.assertRaises(DocumentControlError):
                dc.require_current_spec({**self.record, **overrides}, self.snapshot, '2026-12-25')
        for overrides in ({'access_class': 'Restricted'}, {'superseded_by': 'later'},
                          {'effective_date': '2027-01-01'}, {'approved_by': ''}, {'approved_snapshot': None}):
            with self.assertRaises(DocumentControlError):
                dc.require_current_spec({**self.record, **overrides}, self.snapshot, '2026-12-25')

    def test_scopes_are_exact_and_no_guest_or_wildcard(self):
        r = [dc.SPEC_READER_ROLE]
        d = {'agent@example.test': ['PI-01-0001']}
        self.assertTrue(dc.reader_authorised('agent@example.test', r, d, 'PI-01-0001'))
        for user, roles, scopes, spec in [('Guest', r, d, 'PI-01-0001'), ('other@example.test', r, d, 'PI-01-0001'),
                                         ('agent@example.test', [], d, 'PI-01-0001'), ('agent@example.test', r, d, 'PI-01-0002'),
                                         ('agent@example.test', r, {'agent@example.test':['*']}, 'PI-01-0001')]:
            self.assertFalse(dc.reader_authorised(user, roles, scopes, spec))


if __name__ == "__main__":
    unittest.main()

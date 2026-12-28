"""Synthetic regression coverage for the isolated source-matched retrieval scope."""
import os
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch

import app
from schema_profiles import apply_profile_migrations


ROOT = Path(__file__).resolve().parents[1]
TODAY = "2026-11-29"
ORIGINAL_HASH = "a" * 64
COPY_HASH = "b" * 64
APPROVED_USES = (
    "collection", "storage", "text_extraction", "indexing",
    "commercial_product_use", "excerpt_display",
)


class SourceMatchedCandidateRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        apply_profile_migrations(self.db, "legal_corpus", ROOT / "migrations")
        self._insert_source("SYNTHETIC-SOURCE-1")
        self._insert_source("SYNTHETIC-INDEPENDENT-COPY")
        self.db.execute(
            "INSERT INTO legal_documents(document_id,source_id,official_title,document_type) "
            "VALUES(?,?,?,?)",
            ("synthetic-doc-1", "SYNTHETIC-SOURCE-1", "Synthetic test instrument", "legislation"),
        )
        self.db.execute(
            "INSERT INTO legal_document_versions("
            "version_id,document_id,version_label,source_url,original_sha256,publication_date,"
            "effective_date,gazette_issue,gazette_pages,legal_status,review_status,"
            "authenticity_verified,status_verified,amendment_history_verified,permission_evidence"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "synthetic-doc-1", "synthetic-v1", "https://example.test/source",
             ORIGINAL_HASH, "2025-05-03", "2025-09-01", "Synthetic Gazette 1", "1-2",
             "under_review", "pending_source_review", 0, 0, 0,
             "Synthetic version-level permission evidence."),
        )
        self.db.execute(
            "INSERT INTO chunks(ref,article,page,text,norm,document_version_id,in_force,verified) "
            "VALUES(?,?,?,?,?,?,?,?)",
            ("SYNTHETIC-ARTICLE-1", "1", "1",
             "The fictional employer must give written notice.",
             "the fictional employer must give written notice", 101, 0, 0),
        )
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-SOURCE-1", 1, 1, ORIGINAL_HASH,
             "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH, "2025-05-03", "2025-09-01",
             "Synthetic rights evidence", "https://example.test/rights", 1, 1, 1, 1, "synthetic-test"),
        )
        evidence_id = self.db.execute(
            "SELECT evidence_id FROM legal_source_match_evidence WHERE version_id=101"
        ).fetchone()[0]
        for use in APPROVED_USES:
            self.db.execute(
                "INSERT INTO legal_source_match_evidence_uses(evidence_id,approved_use) VALUES(?,?)",
                (evidence_id, use),
            )
        self.db.commit()
        self.register = {
            "source_permission_register_match": True,
            "source_permission_register_collection_permission": "allowed",
            "source_permission_register_commercial_reuse_permission": "allowed",
            "permission_evidence_url": "https://example.test/collection-terms",
            "commercial_reuse_evidence_url": "https://example.test/commercial-terms",
            "terms_checked_on": TODAY,
            "commercial_terms_checked_on": TODAY,
        }
        self.env = {
            "COPILOT_ENV": "test",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED": "1",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID": "42",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED": "1",
        }

    def tearDown(self):
        self.db.close()

    def _insert_source(self, source_id):
        self.db.execute(
            "INSERT INTO legal_sources(source_id,authority,source_page,collection_permission,"
            "commercial_reuse_permission,permission_evidence,source_class) "
            "VALUES(?,?,?,?,?,?,?)",
            (source_id, "Synthetic authority", "https://example.test/source",
             "allowed", "allowed", "Synthetic source rights", "legislation"),
        )

    def _search(self, env=None):
        env = self.env if env is None else env
        with patch.dict(os.environ, env, clear=True), patch.object(
            app, "_central_source_permission_evidence", return_value=self.register
        ):
            return app._search_source_matched_candidates(
                self.db, "fictional employer written notice", 42, TODAY, 5
            )

    def test_permission_cleared_synthetic_candidate_is_returned_only_as_unreviewed(self):
        hits = self._search()
        self.assertEqual(len(hits), 1)
        hit = hits[0]
        self.assertEqual(hit["source_status"], "source_matched_unreviewed")
        self.assertEqual(hit["scope"], "firm_test_source_matched")
        self.assertEqual(hit["document_version_id"], 101)
        self.assertEqual(hit["source_id"], "SYNTHETIC-SOURCE-1")
        self.assertFalse(hit["verified"])
        self.assertFalse(hit["in_force"])
        self.assertFalse(hit["applies_as_of"])
        self.assertEqual(hit["source_match_evidence"]["version_id"], 101)
        self.assertEqual(hit["source_match_evidence"]["source_id"], "SYNTHETIC-SOURCE-1")

    def test_feature_flag_policy_and_exact_firm_are_required(self):
        for env in (
            {},
            {**self.env, "COPILOT_ENV": "production"},
            {**self.env, "LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID": "43"},
            {**self.env, "LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID": "042"},
            {**self.env, "LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED": "0"},
        ):
            with self.subTest(env=env):
                self.assertEqual(self._search(env), [])

    def test_evidence_for_one_version_is_not_reused_for_another_version(self):
        self.db.execute(
            "INSERT INTO legal_document_versions("
            "version_id,document_id,version_label,source_url,original_sha256,publication_date,"
            "effective_date,gazette_issue,gazette_pages,legal_status,review_status,"
            "authenticity_verified,status_verified,amendment_history_verified,permission_evidence"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (102, "synthetic-doc-1", "synthetic-v2", "https://example.test/source-v2",
             "c" * 64, "2025-06-03", "2025-10-01", "Synthetic Gazette 2", "3-4",
             "under_review", "pending_source_review", 0, 0, 0,
             "Synthetic version-level permission evidence."),
        )
        self.db.execute(
            "INSERT INTO chunks(ref,article,page,text,norm,document_version_id,in_force,verified) "
            "VALUES(?,?,?,?,?,?,?,?)",
            ("SYNTHETIC-ARTICLE-2", "1", "3",
             "The fictional employer must give written notice.",
             "fictional employer written notice", 102, 0, 0),
        )
        self.db.commit()
        hits = self._search()
        self.assertEqual([hit["document_version_id"] for hit in hits], [101])

    def test_matter_linked_chunk_is_excluded_even_when_its_version_has_candidate_evidence(self):
        # The dedicated legal_corpus profile omits case_id because matter chunks
        # live in a different database. Exercise the legacy combined-schema guard
        # explicitly by adding the optional linkage column to this synthetic fixture.
        self.db.execute("ALTER TABLE chunks ADD COLUMN case_id INTEGER")
        self.db.execute(
            "UPDATE chunks SET case_id=7 WHERE ref='SYNTHETIC-ARTICLE-1'"
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_verified_chunk_never_enters_source_matched_candidate_scope(self):
        self.db.execute("UPDATE chunks SET verified=1 WHERE document_version_id=101")
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_adapter_rejects_latest_packet_when_any_evidence_gate_failed(self):
        # The adapter is independently fail-closed: callers must not receive a
        # packet whose validator, inventory, primary-source, date, or rights gate
        # failed, even if the six use rows are present.
        failed_flags = (
            "validator_passed", "article_inventory_complete",
            "differences_resolved_against_primary",
            "publication_and_effective_dates_verified", "reuse_rights_allowed",
        )
        for revision, failed_flag in enumerate(failed_flags, start=2):
            with self.subTest(failed_flag=failed_flag):
                values = {
                    "validator_passed": 1,
                    "article_inventory_complete": 1,
                    "differences_resolved_against_primary": 1,
                    "publication_and_effective_dates_verified": 1,
                    "reuse_rights_allowed": 1,
                }
                values[failed_flag] = 0
                self.db.execute(
                    "INSERT INTO legal_source_match_evidence("
                    "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
                    "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
                    "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
                    "differences_resolved_against_primary,publication_and_effective_dates_verified,"
                    "reuse_rights_allowed,recorded_by"
                    ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (101, "SYNTHETIC-SOURCE-1", revision, values["validator_passed"],
                     ORIGINAL_HASH, "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH,
                     "2025-05-03", "2025-09-01", "Synthetic rights evidence",
                     "https://example.test/rights", values["article_inventory_complete"],
                     values["differences_resolved_against_primary"],
                     values["publication_and_effective_dates_verified"],
                     values["reuse_rights_allowed"], "synthetic-test"),
                )
                evidence_id = self.db.execute(
                    "SELECT evidence_id FROM legal_source_match_evidence "
                    "WHERE version_id=101 AND evidence_revision=?", (revision,)
                ).fetchone()[0]
                # The schema correctly forbids approved-use rows when the
                # top-level reuse-rights flag is denied. For the other four
                # evidence gates, retain the complete six-use packet.
                if values["reuse_rights_allowed"] == 1:
                    for use in APPROVED_USES:
                        self.db.execute(
                            "INSERT INTO legal_source_match_evidence_uses(evidence_id,approved_use) "
                            "VALUES(?,?)", (evidence_id, use),
                        )
                self.db.commit()
                self.assertIsNone(app.load_source_match_evidence(
                    self.db, 101, "SYNTHETIC-SOURCE-1"
                ))

    def test_adapter_rejects_byte_identical_independent_copy(self):
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-SOURCE-1", 2, 1, ORIGINAL_HASH,
             "SYNTHETIC-INDEPENDENT-COPY", ORIGINAL_HASH, "2025-05-03", "2025-09-01",
             "Synthetic rights evidence", "https://example.test/rights", 1, 1, 1, 1,
             "synthetic-test"),
        )
        evidence_id = self.db.execute(
            "SELECT evidence_id FROM legal_source_match_evidence "
            "WHERE version_id=101 AND evidence_revision=2"
        ).fetchone()[0]
        for use in APPROVED_USES:
            self.db.execute(
                "INSERT INTO legal_source_match_evidence_uses(evidence_id,approved_use) "
                "VALUES(?,?)", (evidence_id, use),
            )
        self.db.commit()
        self.assertIsNone(app.load_source_match_evidence(
            self.db, 101, "SYNTHETIC-SOURCE-1"
        ))

    def test_incomplete_rights_use_list_is_not_retrieved(self):
        # Append-only evidence is not edited or deleted: a later revision with
        # incomplete approved-use rows must supersede, and invalidate, revision 1.
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-SOURCE-1", 2, 1, ORIGINAL_HASH,
             "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH, "2025-05-03", "2025-09-01",
             "Synthetic rights evidence revision 2", "https://example.test/rights-v2",
             1, 1, 1, 1, "synthetic-test"),
        )
        self.db.commit()
        self.assertEqual(self._search(), [])
        # The provenance adapter is independently fail-closed, not merely
        # protected by the downstream candidate/answer-tier classifier.
        self.assertIsNone(app.load_source_match_evidence(
            self.db, 101, "SYNTHETIC-SOURCE-1"
        ))

    def test_adapter_rejects_each_nonaffirmative_evidence_gate_directly(self):
        flags = (
            "validator_passed", "article_inventory_complete",
            "differences_resolved_against_primary",
            "publication_and_effective_dates_verified", "reuse_rights_allowed",
        )
        for revision, failed_flag in enumerate(flags, start=2):
            with self.subTest(failed_flag=failed_flag):
                values = {flag: 1 for flag in flags}
                values[failed_flag] = 0
                self.db.execute(
                    "INSERT INTO legal_source_match_evidence("
                    "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
                    "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
                    "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
                    "differences_resolved_against_primary,publication_and_effective_dates_verified,"
                    "reuse_rights_allowed,recorded_by"
                    ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (101, "SYNTHETIC-SOURCE-1", revision, values["validator_passed"],
                     ORIGINAL_HASH, "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH,
                     "2025-05-03", "2025-09-01", "Synthetic rights evidence",
                     "https://example.test/rights", values["article_inventory_complete"],
                     values["differences_resolved_against_primary"],
                     values["publication_and_effective_dates_verified"],
                     values["reuse_rights_allowed"], "synthetic-test"),
                )
                evidence_id = self.db.execute(
                    "SELECT evidence_id FROM legal_source_match_evidence "
                    "WHERE version_id=101 AND evidence_revision=?", (revision,)
                ).fetchone()[0]
                if values["reuse_rights_allowed"] == 1:
                    for use in APPROVED_USES:
                        self.db.execute(
                            "INSERT INTO legal_source_match_evidence_uses(evidence_id,approved_use) "
                            "VALUES(?,?)", (evidence_id, use),
                        )
                self.db.commit()
                self.assertIsNone(app.load_source_match_evidence(
                    self.db, 101, "SYNTHETIC-SOURCE-1"
                ))

    def test_failed_or_lawyer_review_event_blocks_candidate(self):
        self.db.execute(
            "INSERT INTO legal_review_events(version_id,reviewer,review_type,outcome,notes,evidence_url) "
            "VALUES(?,?,?,?,?,?)",
            (101, "synthetic-reviewer", "lawyer_approval", "pending",
             "Synthetic pending review", "https://example.test/review"),
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_future_publication_date_is_not_retrieved(self):
        self.db.execute(
            "UPDATE legal_document_versions SET publication_date='2099-01-01',effective_date='2099-01-02' "
            "WHERE version_id=101"
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def _public_search(self, separate_runtime, case_id=None, env=None):
        env = self.env if env is None else env
        with patch.dict(os.environ, env, clear=True), patch.object(
            app, "_central_source_permission_evidence", return_value=self.register
        ), patch.object(
            app, "_separate_runtime_enabled", return_value=separate_runtime
        ), patch.object(app, "corpus_conn", return_value=self.db):
            return app.search(
                self.db, "fictional employer written notice", case_id=case_id,
                k=5, firm_id=42, as_of=TODAY, scope="firm_test_source_matched",
            )

    def test_public_search_dispatches_in_both_runtime_modes(self):
        for separate_runtime in (False, True):
            with self.subTest(separate_runtime=separate_runtime):
                hits = self._public_search(separate_runtime)
                self.assertEqual([hit["document_version_id"] for hit in hits], [101])
                self.assertEqual(hits[0]["scope"], "firm_test_source_matched")
                self.assertFalse(hits[0]["verified"])
                self.assertFalse(hits[0]["in_force"])

    def test_public_search_scope_rejects_matter_documents_in_both_runtime_modes(self):
        for separate_runtime in (False, True):
            with self.subTest(separate_runtime=separate_runtime):
                with self.assertRaises(ValueError):
                    self._public_search(separate_runtime, case_id=7)

    def test_adapter_rejects_effective_date_before_publication_date(self):
        # Match the exact registry dates so this exercises the adapter's own
        # chronology gate rather than only the SQL candidate query.
        self.db.execute(
            "UPDATE legal_document_versions SET publication_date='2025-09-01',effective_date='2025-05-03' "
            "WHERE version_id=101"
        )
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-SOURCE-1", 2, 1, ORIGINAL_HASH,
             "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH, "2025-09-01", "2025-05-03",
             "Synthetic rights evidence", "https://example.test/rights-reversed",
             1, 1, 1, 1, "synthetic-test"),
        )
        evidence_id = self.db.execute(
            "SELECT evidence_id FROM legal_source_match_evidence "
            "WHERE version_id=101 AND evidence_revision=2"
        ).fetchone()[0]
        for use in APPROVED_USES:
            self.db.execute(
                "INSERT INTO legal_source_match_evidence_uses(evidence_id,approved_use) "
                "VALUES(?,?)", (evidence_id, use),
            )
        self.db.commit()
        self.assertIsNone(app.load_source_match_evidence(
            self.db, 101, "SYNTHETIC-SOURCE-1"
        ))
        self.assertEqual(self._search(), [])

    def test_registry_date_mismatch_fails_closed_after_query_match(self):
        self.db.execute(
            "UPDATE legal_document_versions SET effective_date='2025-09-02' WHERE version_id=101"
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_latest_rights_denied_revision_supersedes_earlier_allowed_packet(self):
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-SOURCE-1", 2, 1, ORIGINAL_HASH,
             "SYNTHETIC-INDEPENDENT-COPY", COPY_HASH, "2025-05-03", "2025-09-01",
             "Synthetic rights evidence revision 2 denied", "https://example.test/rights-v2",
             1, 1, 1, 0, "synthetic-test"),
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_latest_mismatched_source_revision_supersedes_older_packet(self):
        # Imported legacy corpora may lack the write-time trigger. Exercise the
        # adapter's independent read-time boundary with that trigger disabled.
        triggers = self.db.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger' "
            "AND tbl_name='legal_source_match_evidence'"
        ).fetchall()
        for (trigger_name,) in triggers:
            self.db.execute('DROP TRIGGER "' + trigger_name.replace('"', '""') + '"')
        # A newer evidence row for this version must invalidate the older packet
        # even when the newer row claims a different registered source identity.
        self.db.execute(
            "INSERT INTO legal_source_match_evidence("
            "version_id,source_id,evidence_revision,validator_passed,original_capture_sha256,"
            "independent_copy_source_id,independent_copy_sha256,publication_date,effective_date,"
            "reuse_rights_evidence,reuse_rights_evidence_url,article_inventory_complete,"
            "differences_resolved_against_primary,publication_and_effective_dates_verified,"
            "reuse_rights_allowed,recorded_by"
            ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (101, "SYNTHETIC-INDEPENDENT-COPY", 2, 1, ORIGINAL_HASH,
             "SYNTHETIC-SOURCE-1", COPY_HASH, "2025-05-03", "2025-09-01",
             "Synthetic conflicting-source evidence", "https://example.test/rights-conflict",
             1, 1, 1, 1, "synthetic-test"),
        )
        self.db.commit()
        self.assertIsNone(app.load_source_match_evidence(
            self.db, 101, "SYNTHETIC-SOURCE-1"
        ))
        self.assertEqual(self._search(), [])

    def test_document_source_id_mismatch_blocks_candidate(self):
        self.db.execute(
            "UPDATE legal_documents SET source_id='SYNTHETIC-INDEPENDENT-COPY' "
            "WHERE document_id='synthetic-doc-1'"
        )
        self.db.commit()
        self.assertEqual(self._search(), [])

    def test_verified_corpus_query_remains_separately_strict(self):
        self.assertIn("chunks.verified=1", app._CORPUS_SEARCH_SQL)
        self.assertIn("v.review_status='verified'", app._CORPUS_SEARCH_SQL)

    def test_ask_production_override_still_fails_before_model_call(self):
        env = {
            "COPILOT_ENV": "production",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED": "1",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID": "42",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED": "1",
        }
        with patch.dict(os.environ, env, clear=True), patch.object(
            app, "_separate_runtime_enabled", return_value=False
        ), patch.object(app, "LLM") as llm:
            result = app.ask(
                self.db, "fictional employer written notice",
                firm_id=42, as_of=TODAY, scope="firm_test_source_matched",
            )
        self.assertFalse(result["found"])
        self.assertEqual(result["sources"], [])
        llm.assert_not_called()

    def test_ask_non_allowlisted_firm_fails_before_model_call(self):
        env = {
            "COPILOT_ENV": "development",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED": "1",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID": "42",
            "LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED": "1",
        }
        with patch.dict(os.environ, env, clear=True), patch.object(
            app, "_separate_runtime_enabled", return_value=False
        ), patch.object(app, "LLM") as llm:
            result = app.ask(
                self.db, "fictional employer written notice",
                firm_id=43, as_of=TODAY, scope="firm_test_source_matched",
            )
        self.assertFalse(result["found"])
        self.assertEqual(result["sources"], [])
        llm.assert_not_called()

    def test_ask_positive_candidate_returns_explicit_unreviewed_label(self):
        answer = "The fictional employer must give written notice [1]."
        with patch.dict(os.environ, self.env, clear=True), patch.object(
            app, "_separate_runtime_enabled", return_value=False
        ), patch.object(
            app, "_central_source_permission_evidence", return_value=self.register
        ), patch.object(
            app, "LLM", return_value=answer
        ), patch.object(
            app, "has_unsupported_claims", return_value=False
        ):
            result = app.ask(
                self.db, "fictional employer written notice",
                firm_id=42, as_of=TODAY, scope="firm_test_source_matched",
            )
        self.assertTrue(result["found"])
        self.assertEqual(result["trust_tier"], "source_matched")
        self.assertEqual(result["trust_tier_label"], "source-matched, not lawyer-verified")
        self.assertEqual(result["sources"][0]["trust_tier"], "source_matched")
        self.assertFalse(result["sources"][0]["verified"])
        self.assertFalse(result["sources"][0]["in_force"])


if __name__ == "__main__":
    unittest.main()

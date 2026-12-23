import json
import os
import stat
import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest
from pathlib import Path

from claus0.store import Store, StoreError


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "test.sqlite3"
        self.store = Store(self.path)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def test_add_search_and_get(self):
        record = self.store.add("Architecture decision", "Use SQLite for local durable memory.", kind="decision", tags=["design"])
        self.assertEqual(self.store.get(record["id"])["title"], "Architecture decision")
        self.assertEqual(len(self.store.search("sqlite")), 1)
        self.assertEqual(len(self.store.search("sqlite", kind="finding")), 0)

    def test_source_provenance_and_confidence(self):
        record = self.store.add("Reference", "Primary documentation", kind="source",
                                source_uri="https://example.org/docs", confidence=0.9)
        self.assertEqual(self.store.get(record["id"])["source_uri"], "https://example.org/docs")

    def test_reject_invalid_records(self):
        with self.assertRaises(StoreError):
            self.store.add("", "content")
        with self.assertRaises(StoreError):
            self.store.add("x", "y", kind="unknown")
        with self.assertRaises(StoreError):
            self.store.add("x", "y", confidence=1.1)

    def test_export_import_is_portable_and_idempotent(self):
        self.store.add("A", "first record", tags=["one"])
        payload = self.store.export_data()
        other = Store(Path(self.temp.name) / "other.sqlite3")
        try:
            self.assertEqual(other.import_data(payload), 1)
            self.assertEqual(other.import_data(payload), 0)
            self.assertEqual(other.search("first")[0]["title"], "A")
            self.assertTrue(other.verify()["valid"])
        finally:
            other.close()

    def test_integrity_rejects_modified_export(self):
        record = self.store.add("A", "original")
        payload = self.store.export_data()
        payload["records"][0]["content"] = "tampered"
        other = Store(Path(self.temp.name) / "tampered.sqlite3")
        try:
            with self.assertRaises(StoreError):
                other.import_data(payload)
        finally:
            other.close()

    def test_audit_chain_verifies_and_delete_does_not_keep_content(self):
        record = self.store.add("Private note", "sensitive body")
        self.assertTrue(self.store.delete(record["id"]))
        self.assertIsNone(self.store.get(record["id"]))
        audit = self.store.db.execute("SELECT payload_json FROM audit ORDER BY sequence DESC LIMIT 1").fetchone()[0]
        self.assertNotIn("sensitive body", audit)
        self.assertTrue(self.store.verify()["valid"])

    def test_audit_chain_detects_tampering(self):
        self.store.add("A", "content")
        self.store.db.execute("UPDATE audit SET action='forged'")
        self.store.db.commit()
        self.assertFalse(self.store.verify()["valid"])

    def test_import_rejects_conflicting_existing_record_id(self):
        record = self.store.add("Original", "trusted content")
        payload = self.store.export_data()
        payload["records"][0]["title"] = "Changed title"
        from claus0.store import digest
        payload["records"][0]["content_sha256"] = digest(self.store._record_payload(payload["records"][0]))
        with self.assertRaisesRegex(StoreError, "Record ID conflict"):
            self.store.import_data(payload)

    def test_import_rejects_malformed_tags(self):
        record = self.store.add("Original", "trusted content")
        payload = self.store.export_data()
        payload["records"][0]["tags"] = "not-a-list"
        with self.assertRaisesRegex(StoreError, "invalid tags"):
            self.store.import_data(payload)

    def test_add_rejects_invalid_python_inputs(self):
        invalid_calls = [
            lambda: self.store.add(None, "body"),
            lambda: self.store.add("title", None),
            lambda: self.store.add("title", "body", confidence=True),
            lambda: self.store.add("title", "body", confidence=float("nan")),
            lambda: self.store.add("title", "body", confidence=10 ** 10000),
            lambda: self.store.add("title", "body", tags="single-tag"),
            lambda: self.store.add("title", "body", tags=[1]),
            lambda: self.store.add("title", "body", metadata=[]),
            lambda: self.store.add("title", "body", metadata={"bad": float("nan")}),
            lambda: self.store.add("title", "body", source_uri=123),
        ]
        for call in invalid_calls:
            with self.subTest(call=call), self.assertRaises(StoreError):
                call()

    def test_search_treats_sql_wildcards_as_literal_text(self):
        self.store.add("Percent 100%", "literal wildcard")
        self.store.add("Ordinary entry", "unrelated")
        self.assertEqual(len(self.store.search("%")), 1)
        self.assertEqual(len(self.store.search("_")), 0)

    def test_search_uses_unicode_casefold(self):
        self.store.add("Straße research", "Unicode case folding")
        self.assertEqual(len(self.store.search("STRASSE")), 1)

    def test_get_and_delete_reject_invalid_record_ids(self):
        for operation in (self.store.get, self.store.delete):
            with self.subTest(operation=operation), self.assertRaises(StoreError):
                operation(None)

    @unittest.skipUnless(os.name == "posix", "POSIX permission semantics")
    def test_database_file_is_private_to_current_user(self):
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_claus_home_environment_override(self):
        custom_home = Path(self.temp.name) / "custom-home"
        previous = os.environ.get("CLAUS_HOME")
        try:
            os.environ["CLAUS_HOME"] = str(custom_home)
            store = Store()
            try:
                self.assertEqual(store.path, custom_home / "memory.sqlite3")
            finally:
                store.close()
        finally:
            if previous is None:
                os.environ.pop("CLAUS_HOME", None)
            else:
                os.environ["CLAUS_HOME"] = previous

    def test_export_import_round_trip_exceeds_search_page_limit(self):
        for index in range(520):
            self.store.add(f"Bulk record {index}", f"Payload {index}")
        payload = self.store.export_data()
        self.assertEqual(len(payload["records"]), 520)
        other = Store(Path(self.temp.name) / "bulk-restore.sqlite3")
        try:
            self.assertEqual(other.import_data(payload), 520)
            self.assertEqual(other.verify()["records_checked"], 520)
        finally:
            other.close()

    def test_concurrent_independent_writers_do_not_lose_records_or_audit_events(self):
        shared_path = Path(self.temp.name) / "concurrent.sqlite3"
        bootstrap = Store(shared_path)
        bootstrap.close()

        def write_batch(worker_id):
            with Store(shared_path) as worker:
                for index in range(25):
                    worker.add(f"worker-{worker_id}-{index}", f"payload {worker_id}:{index}")

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(write_batch, range(4)))

        with Store(shared_path) as result:
            self.assertEqual(len(result.list_records(limit=500)), 100)
            verification = result.verify()
            self.assertTrue(verification["valid"])
            self.assertEqual(verification["records_checked"], 100)
            self.assertEqual(verification["events_checked"], 100)

    def test_search_rejects_invalid_query_kind_and_limit(self):
        for kwargs in ({"query": None}, {"query": "x", "kind": "unknown"},
                       {"query": "x", "limit": True}, {"query": "x", "limit": 501}):
            with self.subTest(kwargs=kwargs), self.assertRaises(StoreError):
                self.store.search(**kwargs)

    def test_import_rejects_non_object_and_non_finite_metadata(self):
        with self.assertRaisesRegex(StoreError, "JSON object"):
            self.store.import_data([])
        payload = self.store.export_data()
        payload["records"] = [{
            "id": "id", "kind": "note", "title": "title", "content": "body",
            "created_at": "now", "content_sha256": "0" * 64,
            "metadata": {"nan": float("nan")}
        }]
        with self.assertRaisesRegex(StoreError, "non-JSON metadata"):
            self.store.import_data(payload)

    def test_verify_reports_malformed_record_json_as_invalid(self):
        record = self.store.add("A", "body")
        self.store.db.execute("UPDATE records SET tags_json='not-json' WHERE id=?", (record["id"],))
        self.store.db.commit()
        result = self.store.verify()
        self.assertFalse(result["valid"])
        self.assertEqual(result["scope"], "records")

    def test_import_conflict_rolls_back_prior_records_in_same_batch(self):
        existing = self.store.add("Existing", "local version")
        other = Store(Path(self.temp.name) / "source.sqlite3")
        try:
            other.add("New first", "should roll back")
            other.add("Existing", "different version")
            payload = other.export_data()
            changed = next(item for item in payload["records"] if item["title"] == "Existing")
            changed["id"] = existing["id"]
            from claus0.store import digest
            changed["content_sha256"] = digest(self.store._record_payload(changed))
            first = next(item for item in payload["records"] if item["title"] == "New first")
            payload["records"] = [first, changed]
            with self.assertRaisesRegex(StoreError, "Record ID conflict"):
                self.store.import_data(payload)
            self.assertEqual(self.store.search("should roll back"), [])
        finally:
            other.close()


if __name__ == "__main__":
    unittest.main()

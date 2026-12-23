import json
import tempfile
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


if __name__ == "__main__":
    unittest.main()

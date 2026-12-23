"""End-to-end tests for the public command-line interface."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from claus0.cli import build_parser, run


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = self.root / "user.sqlite3"
        self.parser = build_parser()

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, *argv):
        args = self.parser.parse_args(["--db", str(self.db), *argv])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = run(args)
        return code, output.getvalue()

    def test_new_user_lifecycle_add_search_show_export_import_delete_verify(self):
        code, output = self.invoke("add", "First decision", "Keep the evidence local.", "--kind", "decision", "--tag", "privacy")
        self.assertEqual(code, 0)
        record = json.loads(output)
        record_id = record["id"]

        code, output = self.invoke("search", "evidence")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)[0]["id"], record_id)

        code, output = self.invoke("list", "--kind", "decision")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)[0]["title"], "First decision")

        code, output = self.invoke("show", record_id)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["content"], "Keep the evidence local.")

        backup = self.root / "backup.json"
        code, output = self.invoke("export", str(backup))
        self.assertEqual(code, 0)
        self.assertTrue(backup.is_file())

        # Restore into a clean database, as a new user moving machines.
        second_db = self.root / "restored.sqlite3"
        args = self.parser.parse_args(["--db", str(second_db), "import", str(backup)])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run(args), 0)
        args = self.parser.parse_args(["--db", str(second_db), "verify"])
        restored_output = io.StringIO()
        with contextlib.redirect_stdout(restored_output):
            self.assertEqual(run(args), 0)
        self.assertTrue(json.loads(restored_output.getvalue())["valid"])

        code, output = self.invoke("delete", record_id)
        self.assertEqual(code, 0)
        code, output = self.invoke("verify")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(output)["valid"])

    def test_missing_record_returns_nonzero(self):
        args = self.parser.parse_args(["--db", str(self.db), "show", "missing-id"])
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(run(args), 1)
        self.assertIn("Record not found", errors.getvalue())

    def test_invalid_import_json_is_reported_by_parser_layer(self):
        bad = self.root / "bad.json"
        bad.write_text("{not json", encoding="utf-8")
        args = self.parser.parse_args(["--db", str(self.db), "import", str(bad)])
        with self.assertRaises(json.JSONDecodeError):
            run(args)

    def test_export_refuses_to_overwrite_live_database(self):
        args = self.parser.parse_args(["--db", str(self.db), "export", str(self.db)])
        with self.assertRaisesRegex(ValueError, "cannot be the active database"):
            run(args)
        # The original database remains readable after the refused operation.
        args = self.parser.parse_args(["--db", str(self.db), "verify"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run(args), 0)


if __name__ == "__main__":
    unittest.main()

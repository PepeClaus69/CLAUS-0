"""Command-line interface for CLAUS-0."""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any

from . import __version__
from .store import Store, StoreError


def _print(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="claus", description="Local-first persistent project intelligence.")
    parser.add_argument("--db", help="Database path (default: $CLAUS_HOME/memory.sqlite3 or ~/.local/share/claus-0/memory.sqlite3).")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Add a durable knowledge record.")
    add.add_argument("title")
    add.add_argument("content")
    add.add_argument("--kind", choices=["note", "source", "decision", "experiment", "finding"], default="note")
    add.add_argument("--source", dest="source_uri")
    add.add_argument("--source-label")
    add.add_argument("--confidence", type=float)
    add.add_argument("--tag", action="append", default=[])

    search = sub.add_parser("search", help="Search saved records.")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--kind", choices=["note", "source", "decision", "experiment", "finding"])
    search.add_argument("--limit", type=int, default=20)

    listing = sub.add_parser("list", help="List recent records.")
    listing.add_argument("--kind", choices=["note", "source", "decision", "experiment", "finding"])
    listing.add_argument("--limit", type=int, default=50)

    show = sub.add_parser("show", help="Show a record by ID.")
    show.add_argument("record_id")

    delete = sub.add_parser("delete", help="Delete a record; the audit log retains no deleted content.")
    delete.add_argument("record_id")

    export = sub.add_parser("export", help="Export portable JSON.")
    export.add_argument("path")

    imp = sub.add_parser("import", help="Import and integrity-check a CLAUS-0 JSON export.")
    imp.add_argument("path")

    sub.add_parser("verify", help="Verify record hashes and the append-only audit chain.")
    return parser


def run(args: argparse.Namespace) -> int:
    with Store(args.db) as store:
        if args.command == "add":
            record = store.add(args.title, args.content, args.kind, args.source_uri,
                               args.source_label, args.confidence, args.tag)
            _print(record)
        elif args.command == "search":
            _print(store.search(args.query, args.kind, args.limit))
        elif args.command == "list":
            _print(store.list_records(args.kind, args.limit))
        elif args.command == "show":
            record = store.get(args.record_id)
            if record is None:
                print("Record not found.", file=sys.stderr)
                return 1
            _print(record)
        elif args.command == "delete":
            if not store.delete(args.record_id):
                print("Record not found.", file=sys.stderr)
                return 1
            print("Deleted. The audit log retains only the record ID and deletion event.")
        elif args.command == "export":
            path = Path(args.path).expanduser()
            if path.resolve() == store.path.resolve():
                raise StoreError("Export destination cannot be the active database file.")
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=path.parent,
                    prefix=f".{path.name}.", suffix=".tmp", delete=False
                ) as handle:
                    temporary_path = Path(handle.name)
                    json.dump(store.export_data(), handle, ensure_ascii=False, indent=2, allow_nan=False)
                    handle.write("\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary_path, path)
            except Exception:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)
                raise
            print(f"Exported to {path}")
        elif args.command == "import":
            data = json.loads(Path(args.path).expanduser().read_text(encoding="utf-8"))
            print(f"Imported {store.import_data(data)} new record(s).")
        elif args.command == "verify":
            result = store.verify()
            _print(result)
            return 0 if result["valid"] else 2
    return 0


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        raise SystemExit(run(args))
    except (StoreError, OSError, UnicodeError, sqlite3.Error, json.JSONDecodeError) as exc:
        parser.exit(2, f"claus: error: {exc}\n")


if __name__ == "__main__":
    main()

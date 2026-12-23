"""SQLite-backed local knowledge store with content hashes and a chained audit log."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SCHEMA_VERSION = 1
KINDS = {"note", "source", "decision", "experiment", "finding"}
GENESIS = "0" * 64


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class StoreError(ValueError):
    """Raised for invalid records or incompatible exports."""


class Store:
    def __init__(self, path: str | Path | None = None):
        home_override = os.environ.get("CLAUS_HOME")
        default = Path(home_override).expanduser() if home_override else Path.home() / ".local" / "share" / "claus-0"
        if path is None:
            default.mkdir(parents=True, exist_ok=True)
            if os.name == "posix":
                os.chmod(default, 0o700)
            self.path = default / "memory.sqlite3"
        else:
            self.path = Path(path).expanduser()
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        if os.name == "posix":
            os.chmod(self.path, 0o600)
        self.db.row_factory = sqlite3.Row
        self.db.create_function(
            "casefold", 1,
            lambda value: value.casefold() if isinstance(value, str) else "",
            deterministic=True,
        )
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA journal_mode = WAL")
        self.db.execute("PRAGMA busy_timeout = 5000")
        self._initialize()

    def close(self) -> None:
        self.db.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _initialize(self) -> None:
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS records (
            id TEXT PRIMARY KEY,
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            source_uri TEXT,
            source_label TEXT,
            confidence REAL,
            tags_json TEXT NOT NULL,
            metadata_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            content_sha256 TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS records_created ON records(created_at DESC);
        CREATE INDEX IF NOT EXISTS records_kind ON records(kind);
        CREATE TABLE IF NOT EXISTS audit (
            sequence INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT NOT NULL UNIQUE,
            action TEXT NOT NULL,
            record_id TEXT,
            occurred_at TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            previous_hash TEXT NOT NULL,
            event_hash TEXT NOT NULL
        );
        """)
        current = self.db.execute("SELECT value FROM metadata WHERE key='schema_version'").fetchone()
        if current is None:
            self.db.execute("INSERT INTO metadata(key,value) VALUES('schema_version',?)", (str(SCHEMA_VERSION),))
        elif int(current["value"]) != SCHEMA_VERSION:
            raise StoreError(f"Unsupported database schema {current['value']}; expected {SCHEMA_VERSION}.")
        self.db.commit()

    @staticmethod
    def _record_payload(record: dict[str, Any]) -> str:
        fields = {k: record.get(k) for k in (
            "id", "kind", "title", "content", "source_uri", "source_label",
            "confidence", "tags", "metadata", "created_at"
        )}
        return canonical_json(fields)

    def _audit(self, action: str, record_id: str | None, payload: dict[str, Any]) -> None:
        previous = self.db.execute("SELECT event_hash FROM audit ORDER BY sequence DESC LIMIT 1").fetchone()
        previous_hash = previous["event_hash"] if previous else GENESIS
        occurred = utc_now()
        event_id = str(uuid.uuid4())
        body = canonical_json({
            "event_id": event_id, "action": action, "record_id": record_id,
            "occurred_at": occurred, "payload": payload, "previous_hash": previous_hash
        })
        event_hash = digest(body)
        self.db.execute(
            "INSERT INTO audit(event_id,action,record_id,occurred_at,payload_json,previous_hash,event_hash) VALUES(?,?,?,?,?,?,?)",
            (event_id, action, record_id, occurred, canonical_json(payload), previous_hash, event_hash)
        )

    def add(self, title: str, content: str, kind: str = "note",
            source_uri: str | None = None, source_label: str | None = None,
            confidence: float | None = None, tags: Iterable[str] = (),
            metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(title, str) or not isinstance(content, str):
            raise StoreError("Title and content must be text.")
        title, content = title.strip(), content.strip()
        if not title or not content:
            raise StoreError("Title and content must not be empty.")
        if not isinstance(kind, str) or kind not in KINDS:
            raise StoreError(f"Kind must be one of: {', '.join(sorted(KINDS))}.")
        if source_uri is not None and not isinstance(source_uri, str):
            raise StoreError("Source URI must be text.")
        if source_label is not None and not isinstance(source_label, str):
            raise StoreError("Source label must be text.")
        if confidence is not None and (
            isinstance(confidence, bool) or not isinstance(confidence, (int, float))
            or not 0.0 <= confidence <= 1.0
        ):
            raise StoreError("Confidence must be a finite number between 0.0 and 1.0.")
        if isinstance(tags, (str, bytes)):
            raise StoreError("Tags must be an iterable of text values, not a single string.")
        try:
            tag_values = list(tags)
        except TypeError as exc:
            raise StoreError("Tags must be an iterable of text values.") from exc
        if not all(isinstance(tag, str) for tag in tag_values):
            raise StoreError("Every tag must be text.")
        clean_tags = sorted({tag.strip() for tag in tag_values if tag.strip()})
        if metadata is not None and not isinstance(metadata, dict):
            raise StoreError("Metadata must be a JSON object.")
        clean_metadata = metadata if metadata is not None else {}
        try:
            canonical_json(clean_metadata)
        except (TypeError, ValueError) as exc:
            raise StoreError("Metadata must contain finite, JSON-serializable values.") from exc
        record = {
            "id": str(uuid.uuid4()), "kind": kind, "title": title, "content": content,
            "source_uri": source_uri, "source_label": source_label, "confidence": confidence,
            "tags": clean_tags, "metadata": clean_metadata, "created_at": utc_now()
        }
        record["content_sha256"] = digest(self._record_payload(record))
        with self.db:
            self.db.execute(
                """INSERT INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (record["id"], kind, title, content, source_uri, source_label, confidence,
                 canonical_json(clean_tags), canonical_json(record["metadata"]),
                 record["created_at"], record["content_sha256"])
            )
            self._audit("record.added", record["id"], {"kind": kind, "content_sha256": record["content_sha256"]})
        return record

    def _decode(self, row: sqlite3.Row) -> dict[str, Any]:
        result = dict(row)
        result["tags"] = json.loads(result.pop("tags_json"))
        result["metadata"] = json.loads(result.pop("metadata_json"))
        return result

    def get(self, record_id: str) -> dict[str, Any] | None:
        if not isinstance(record_id, str) or not record_id:
            raise StoreError("Record ID must be non-empty text.")
        row = self.db.execute("SELECT * FROM records WHERE id=?", (record_id,)).fetchone()
        return self._decode(row) if row else None

    def search(self, query: str, kind: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
        if not isinstance(query, str):
            raise StoreError("Search query must be text.")
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1 or limit > 500:
            raise StoreError("Limit must be an integer between 1 and 500.")
        if kind is not None and (not isinstance(kind, str) or kind not in KINDS):
            raise StoreError(f"Kind must be one of: {', '.join(sorted(KINDS))}.")
        terms = [part for part in query.casefold().split() if part]
        if not terms:
            sql = "SELECT * FROM records"
            params: list[Any] = []
            if kind:
                sql += " WHERE kind=?"
                params.append(kind)
            sql += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
        else:
            clauses = ["(instr(casefold(title), ?) > 0 OR instr(casefold(content), ?) > 0 OR instr(casefold(tags_json), ?) > 0)"] * len(terms)
            where = " AND ".join(clauses)
            params = []
            for term in terms:
                params.extend([term, term, term])
            if kind:
                where += " AND kind=?"
                params.append(kind)
            sql = f"SELECT * FROM records WHERE {where} ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
        return [self._decode(row) for row in self.db.execute(sql, params).fetchall()]

    def list_records(self, kind: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        return self.search("", kind=kind, limit=limit)

    def delete(self, record_id: str) -> bool:
        if not isinstance(record_id, str) or not record_id:
            raise StoreError("Record ID must be non-empty text.")
        with self.db:
            row = self.db.execute("SELECT id,kind FROM records WHERE id=?", (record_id,)).fetchone()
            if row is None:
                return False
            self.db.execute("DELETE FROM records WHERE id=?", (record_id,))
            # Deliberately retain only the identifier and action, never deleted content.
            self._audit("record.deleted", record_id, {"kind": row["kind"], "content_retained": False})
        return True

    def export_data(self) -> dict[str, Any]:
        records = [self._decode(row) for row in self.db.execute("SELECT * FROM records ORDER BY created_at DESC").fetchall()]
        return {
            "format": "claus0-export",
            "schema_version": SCHEMA_VERSION,
            "exported_at": utc_now(),
            "records": records
        }

    def import_data(self, data: dict[str, Any]) -> int:
        if not isinstance(data, dict):
            raise StoreError("Export must be a JSON object.")
        if data.get("format") != "claus0-export" or type(data.get("schema_version")) is not int or data.get("schema_version") != SCHEMA_VERSION:
            raise StoreError("Unrecognized export format or schema version.")
        records = data.get("records")
        if not isinstance(records, list):
            raise StoreError("Export records must be a list.")
        imported = 0
        with self.db:
            for item in records:
                required = {"id", "kind", "title", "content", "created_at", "content_sha256"}
                if not isinstance(item, dict) or not required.issubset(item):
                    raise StoreError("Export contains a malformed record.")
                if not all(isinstance(item[key], str) and item[key].strip() for key in ("id", "kind", "title", "content", "created_at", "content_sha256")):
                    raise StoreError("Export contains invalid text fields.")
                if item["kind"] not in KINDS:
                    raise StoreError("Export contains an invalid record kind.")
                clean = {
                    "id": item["id"], "kind": item["kind"], "title": item["title"],
                    "content": item["content"], "source_uri": item.get("source_uri"),
                    "source_label": item.get("source_label"), "confidence": item.get("confidence"),
                    "tags": item.get("tags", []), "metadata": item.get("metadata", {}),
                    "created_at": item["created_at"]
                }
                if clean["source_uri"] is not None and not isinstance(clean["source_uri"], str):
                    raise StoreError("Export contains an invalid source URI.")
                if clean["source_label"] is not None and not isinstance(clean["source_label"], str):
                    raise StoreError("Export contains an invalid source label.")
                confidence = clean["confidence"]
                if confidence is not None and (isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1):
                    raise StoreError("Export contains invalid confidence.")
                if not isinstance(clean["tags"], list) or not all(isinstance(tag, str) for tag in clean["tags"]):
                    raise StoreError("Export contains invalid tags.")
                if not isinstance(clean["metadata"], dict):
                    raise StoreError("Export contains invalid metadata.")
                try:
                    expected = digest(self._record_payload(clean))
                except (TypeError, ValueError) as exc:
                    raise StoreError(f"Export record {item['id']} contains non-JSON metadata.") from exc
                if expected != item["content_sha256"]:
                    raise StoreError(f"Integrity check failed for record {item['id']}.")
                existing = self.db.execute(
                    "SELECT content_sha256 FROM records WHERE id=?", (clean["id"],)
                ).fetchone()
                if existing is not None:
                    if existing["content_sha256"] != item["content_sha256"]:
                        raise StoreError(f"Record ID conflict for {item['id']}; existing content differs.")
                    continue
                self.db.execute(
                    """INSERT INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                    (clean["id"], clean["kind"], clean["title"], clean["content"],
                     clean["source_uri"], clean["source_label"], clean["confidence"],
                     canonical_json(clean["tags"]), canonical_json(clean["metadata"]),
                     clean["created_at"], item["content_sha256"])
                )
                self._audit("record.imported", clean["id"], {"content_sha256": item["content_sha256"]})
                imported += 1
        return imported

    def verify(self) -> dict[str, Any]:
        records_checked = 0
        for row in self.db.execute("SELECT * FROM records"):
            try:
                record = self._decode(row)
                payload = self._record_payload(record)
                if digest(payload) != record["content_sha256"]:
                    return {"valid": False, "scope": "records", "failed_id": record["id"], "records_checked": records_checked}
            except (TypeError, ValueError, json.JSONDecodeError):
                return {"valid": False, "scope": "records", "failed_id": row["id"], "records_checked": records_checked}
            records_checked += 1
        previous = GENESIS
        events_checked = 0
        for row in self.db.execute("SELECT * FROM audit ORDER BY sequence"):
            try:
                payload = {
                    "event_id": row["event_id"], "action": row["action"], "record_id": row["record_id"],
                    "occurred_at": row["occurred_at"], "payload": json.loads(row["payload_json"]),
                    "previous_hash": row["previous_hash"]
                }
                valid_hash = digest(canonical_json(payload)) == row["event_hash"]
            except (TypeError, ValueError, json.JSONDecodeError):
                valid_hash = False
            if row["previous_hash"] != previous or not valid_hash:
                return {"valid": False, "scope": "audit", "failed_sequence": row["sequence"], "records_checked": records_checked, "events_checked": events_checked}
            previous = row["event_hash"]
            events_checked += 1
        return {"valid": True, "records_checked": records_checked, "events_checked": events_checked}

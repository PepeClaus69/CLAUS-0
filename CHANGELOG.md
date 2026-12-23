# Changelog

All notable changes to CLAUS-0 are documented here.

## 0.1.1 — 2026-12-23

Packaging and release-maintenance update.

- Advance package metadata and runtime version to 0.1.1.
- Align CI artifact naming and release documentation with the package version.
- Preserve the existing 25-test functional baseline and verify five environments: Python 3.10–3.13 on Ubuntu, plus Python 3.12 on Windows. macOS is excluded from this release gate because runner availability delayed publication.
- No new runtime feature is claimed in this maintenance release.


## 0.1.0 — 2026-12-23

First usable public release of the local-first persistence and provenance core.

- SQLite-backed local records for notes, sources, decisions, experiments, and findings.
- Search and inspect records through the `claus` command-line interface.
- Source URI, source label, confidence, tags, and metadata fields.
- Portable JSON export and integrity-checked import with conflict detection and transactional rollback.
- Atomic backup writes that cannot overwrite the active database.
- Strict input validation, literal wildcard-safe substring search, and Unicode case folding.
- Private POSIX database and default data-directory permissions.
- SHA-256 content hashes and a hash-linked activity ledger.
- Local deletion with audit events that do not retain deleted record content.
- 25 first-run, adversarial, bulk-data, and concurrent-writer regression tests, plus an automated Python 3.10–3.13 matrix, compile check, and installed CLI smoke test.
- No third-party runtime dependencies, model API, account, hosted service, telemetry, or background network calls.

### Known boundaries

- No distributed synchronization, peer-to-peer swarm, autonomous agents, model inference, embeddings, vector search, signed audit checkpoints, or hosted service.
- Hash chaining is tamper-evident, not a digital signature or proof against full database rewrite.

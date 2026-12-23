# CLAUS-0 v0.1.0

First usable public release of the PepeClaus local-first persistence and evidence-provenance core.

## What is included

- Local SQLite-backed knowledge store and `claus` command-line interface.
- Records for notes, sources, decisions, experiments, and findings.
- Source URI, source label, confidence, tags, and metadata fields.
- Search, list, inspect, and delete operations.
- Portable JSON export and integrity-checked import with conflict detection and transactional rollback.
- Atomic backup writes that cannot overwrite the active database.
- Strict input validation, literal substring search, and Unicode case folding.
- Private POSIX permissions for local database files and default data directories.
- SHA-256 record content hashes and a hash-linked activity ledger.
- Audit events that preserve deletion history without retaining deleted record content.
- 25 first-run, adversarial, bulk-data, and concurrent-writer regression tests.
- Python 3.10+ support and no third-party runtime dependencies.

## Why this release matters

CLAUS-0 gives project knowledge a portable local home. It can be cloned, installed, inspected, backed up, restored, and run without a model API, account, subscription, hosted service, telemetry, or background network activity.

## Install

```bash
git clone https://github.com/PepeClaus69/CLAUS-0.git
cd CLAUS-0
python -m venv .venv
source .venv/bin/activate
python -m pip install .
claus --version
```

## Verify

```bash
python -m unittest discover -s tests -v
claus verify
```

## Scope and limitations

This release is a local persistence and provenance foundation. It is not an autonomous agent, AI model, inference engine, peer-to-peer swarm, hosted synchronization service, semantic/vector search engine, or cryptographic identity system.

The audit hash chain is tamper-evident, not a digital signature and not proof against an attacker who can rewrite the entire database and recompute its hashes. Backups and the database are not encrypted automatically; protect them as private user data.

## License

MIT. No token, subscription, paid model API, or hosted service is required to use the software.

# Release checklist

## CLAUS-0 0.1.0

This release is a working local-first persistence tool, not the full PepeClaus distributed intelligence roadmap.

### Included and implemented

- [x] Python package and `claus` CLI
- [x] Local SQLite record store
- [x] Record kinds: note, source, decision, experiment, finding
- [x] Search, list, show, and delete
- [x] JSON export and integrity-checked import
- [x] Record content hashes and hash-linked audit verification
- [x] MIT license, security policy, contribution guide, architecture documentation
- [x] Automated test workflow on Python 3.10–3.13

### Verify from a clean checkout

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -e .
python -m unittest discover -s tests -v
claus --version
claus add "Release smoke test" "CLAUS-0 is running locally." --kind note
claus search "release smoke"
claus verify
claus export claus-backup.json
```

### Release boundaries

This version does not ship model inference, agent orchestration, peer-to-peer networking, remote execution, embeddings, vector search, or cryptographic signatures. Those capabilities must be implemented and independently tested before they are described as released.

### Maintainer release steps

1. Confirm the default-branch CI workflow is green.
2. Review the changelog and security limitations.
3. Create a Git tag `v0.1.0` on the verified default-branch commit.
4. Publish the GitHub release with the changelog as its release notes.
5. Attach source archives if a separately packaged artifact is required.

## Adversarial and first-run regression coverage

The test suite exercises the actual CLI lifecycle from a clean temporary database: add, search, list, show, export, restore into a second database, verify, and delete. It also checks malformed API inputs, non-finite metadata, oversized confidence values, literal wildcard searches, Unicode case folding, conflicting import IDs, transaction rollback, tampered records, malformed stored JSON, and protection against exporting over the live database.

The suite also round-trips 520 records (beyond the normal 500-result query page) and stress-tests 100 simultaneous writes from four independent SQLite connections. The CI workflow compiles the package and tests and invokes the installed `claus --version` entry point on each supported Python version.

# Release checklist

## CLAUS-0 v0.1.0

This is the first usable release of the local-first persistence and provenance core. It is deliberately narrower than the wider PepeClaus distributed-intelligence roadmap.

### Release contents

- [x] Python package and `claus` CLI (Python 3.10+)
- [x] SQLite-backed local record store
- [x] Notes, sources, decisions, experiments, and findings
- [x] Search, list, show, delete, JSON export, and integrity-checked import
- [x] Content hashes and hash-linked audit verification
- [x] Strict input validation, import conflict detection, and transactional rollback
- [x] Atomic export that refuses to overwrite the active database
- [x] POSIX private permissions for default data directories and database files
- [x] MIT license, security policy, architecture documentation, and contribution guide
- [x] 25 automated tests, including bulk export/import and concurrent writer coverage
- [x] Python 3.10–3.13 CI coverage; cross-platform matrix configured for Linux, macOS, and Windows
- [x] Wheel and source distribution built and installed in clean environments

### Download the built package

A verified wheel and source distribution are available as the GitHub Actions artifact named `claus-0-v0.1.0` from this successful package workflow:

https://github.com/PepeClaus69/CLAUS-0/actions/runs/51309996405

The artifact contains:

- `claus_zero-0.1.0-py3-none-any.whl`
- `claus_zero-0.1.0.tar.gz`

The artifact is retained by GitHub for 30 days from the workflow run. The workflow will rebuild the package on subsequent successful pushes.

### Install from source

```bash
git clone https://github.com/PepeClaus69/CLAUS-0.git
cd CLAUS-0
python -m venv .venv
source .venv/bin/activate
python -m pip install .
claus --version
```

Windows PowerShell activation:

```powershell
.venv\Scripts\Activate.ps1
```

### Verify from a clean checkout

```bash
python -m unittest discover -s tests -v
claus add "Release smoke test" "CLAUS-0 is running locally." --kind note
claus search "release smoke"
claus verify
claus export claus-backup.json
```

### Release publication

1. Confirm the latest `main` workflow is green, including the package job.
2. Create tag `v0.1.0` on the verified `main` commit.
3. Create a GitHub Release from that tag.
4. Paste the contents of [RELEASE-NOTES-v0.1.0.md](RELEASE-NOTES-v0.1.0.md) into the release description.
5. Attach the wheel and source distribution from the successful package workflow artifact if durable release assets are desired.

The GitHub Actions artifact is a downloadable build artifact, not itself a published GitHub Release. A GitHub Release should only be marked published after the tag and release assets are attached.

### Release boundaries

This version does not ship model inference, agent orchestration, peer-to-peer networking, remote execution, embeddings, vector search, signed audit checkpoints, or a hosted service. Those capabilities must be implemented and independently tested before they are described as released.

## Adversarial and first-run regression coverage

The test suite exercises the actual CLI lifecycle from a clean temporary database: add, search, list, show, export, restore into a second database, verify, and delete. It also checks malformed API inputs, non-finite metadata, oversized confidence values, literal wildcard searches, Unicode case folding, conflicting import IDs, transaction rollback, tampered records, malformed stored JSON, and protection against exporting over the live database.

The suite also round-trips 520 records (beyond the normal 500-result query page) and stress-tests 100 simultaneous writes from four independent SQLite connections. CI compiles the package and tests and invokes the installed `claus --version` entry point on supported Python versions.

<div align="center">

# CLAUS-0

### PORTABLE INTELLIGENCE. UNDER YOUR CONTROL.

**A local-first memory and evidence ledger for people building with AI.**

[Quick start](#quick-start) · [Capabilities](#what-it-does) · [Download](#download-v011) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

<sub>PEPECLAUS // OPEN INTELLIGENCE INITIATIVE // RELEASE 01</sub>

[![Tests](https://github.com/PepeClaus69/CLAUS-0/actions/workflows/tests.yml/badge.svg)](https://github.com/PepeClaus69/CLAUS-0/actions/workflows/tests.yml) [![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## The problem

Useful project knowledge is scattered across conversations, terminals, documents, agents, and repositories. Context gets repeated. Decisions lose their rationale. Findings become detached from their sources. A new session often starts with the same rediscovery.

CLAUS-0 gives that knowledge a portable local home.

It is a small, inspectable foundation: a SQLite-backed knowledge store, source and confidence fields, a searchable CLI, portable export/import, and a tamper-evident activity chain. It does not call a model, transmit data, start a server, or require an account.

## Release status

**CLAUS-0 v0.1.1 is published as a GitHub Release**, with a verified build, wheel, and source distribution. The CLI, SQLite storage, record search, source provenance, JSON backup/restore, and integrity verification are implemented. The release verification matrix covers Python 3.10–3.13 on Ubuntu and Python 3.12 on Windows. macOS is not included in this release gate. See [release notes](CHANGELOG.md) and the [release checklist](docs/RELEASE.md).

This release is intentionally narrow and dependable. It is not presented as a completed AI model, autonomous agent, or peer-to-peer swarm.

## Download v0.1.1

The v0.1.1 wheel and source distribution are published as [GitHub Release assets](https://github.com/PepeClaus69/CLAUS-0/releases/tag/v0.1.1). The release verification run is available [here](https://github.com/PepeClaus69/CLAUS-0/actions/runs/51389112592).

The artifact contains:

- `claus_zero-0.1.1-py3-none-any.whl`
- `claus_zero-0.1.1.tar.gz`

GitHub retains the Actions artifact for 30 days. For release scope and pending work, see [v0.1.1 release notes](docs/RELEASE-NOTES-v0.1.1.md) and the [release checklist](docs/RELEASE.md). The Actions artifact is a build download, not a published GitHub Release.

## What it does

- **Persistent records:** save notes, sources, decisions, experiments, and findings.
- **Evidence provenance:** attach source URLs, source labels, and confidence values.
- **Search:** retrieve records by terms, kind, and tags.
- **Decision continuity:** preserve the rationale behind project choices.
- **Portable data:** export and import JSON with content-integrity verification.
- **Audit integrity:** chain activity events with SHA-256 hashes and verify the chain.
- **Operator control:** local database, explicit deletion, and no background network activity.

CLAUS-0 is intentionally useful without a model or swarm. Future agent and node integrations can build on this stable local foundation rather than being prerequisites for it.

## Quick start

Requires Python 3.10 or newer. The core has no third-party runtime dependencies.

```bash
git clone https://github.com/PepeClaus69/CLAUS-0.git
cd CLAUS-0
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

On Windows PowerShell, activate with:

```powershell
.venv\Scripts\Activate.ps1
```

Save a decision:

```bash
claus add "Use SQLite for local memory" "A single-file database keeps the first release portable." --kind decision --tag architecture
```

Add a source-backed finding:

```bash
claus add "Python CLI guidance" "argparse is in the Python standard library." --kind source --source https://docs.python.org/3/library/argparse.html --source-label "Python documentation" --confidence 1.0
```

Search and inspect:

```bash
claus search sqlite
claus list --kind decision
claus show RECORD_ID
claus verify
```

Export and move your knowledge:

```bash
claus export claus-backup.json
claus import claus-backup.json
```

## Data location

Default database: `~/.local/share/claus-0/memory.sqlite3`. Override the directory with `CLAUS_HOME`, or pass `--db /path/to/file.sqlite3` before the command name.

Treat the database and exports as private user data. Back them up securely. Deletion removes the record content; the audit chain retains only the record identifier, event type, and non-content metadata so the deletion event remains verifiable.

## Architecture and integrity

The first release uses Python's standard-library SQLite and argparse modules. Records are hashed over canonical JSON. Audit events form a SHA-256 linked chain. This detects accidental or partial unauthorized changes to stored records and event sequence when checked against the current chain.

**This is tamper-evidence, not a digital signature or proof against an attacker who can rewrite the entire database and recompute every hash.** For stronger authenticity, signed checkpoints and external anchoring are future research, not claims of this release.

See [architecture](docs/ARCHITECTURE.md) for schema and boundaries.

## Current scope

CLAUS-0 v0.1 is a local persistence and provenance core. It is not yet:
- an autonomous agent or multi-agent swarm;
- a model, training framework, or inference engine;
- a hosted synchronization service;
- a semantic/vector search engine;
- a cryptographic identity or signed audit system.

These are explicit boundaries, not hidden features. The repository will distinguish shipped capabilities from planned work.

## Development

Run tests:

```bash
python -m unittest discover -s tests -v
```

No network access or model API is required for the test suite.

## Part of a larger gift

CLAUS-0 is the first technical release in the PepeClaus open-source program. The umbrella mission and release sequence live at [Pepe-Claus](https://github.com/PepeClaus69/Pepe-Claus).

No purchase is required. No subscription is required. No hosted service is required.

**Take the technology. Run it yourself. Fork it. Improve it. Give it forward.**


---

## Historical account closeout

**Status:** This repository is preserved as a historical source project. The PepeClaus identity was a secondary holiday-alt / holiday-gauntlet campaign identity and is retired as the active creator identity. The creator's primary public identity is [HuffmanMainNode](https://github.com/HuffmanMainNode). This fork is part of a documentation-only transition proposal; it is not a declaration that this repository has been transferred, renamed, archived, or placed under ongoing maintenance.

Repository-specific state at closeout: v0.1.1 is documented as a published GitHub Release, with the CLI, SQLite persistence, source provenance, JSON export/import, and hash-chain verification described above. The project is a deliberately narrow local memory and evidence ledger; it is not an autonomous agent, model, swarm, or hosted synchronization service. This closeout does not withdraw the existing release or change its artifacts.

The original PepeClaus roadmap was not fully published as planned. The current independent movement is [GateSmashers](https://github.com/HuffmanMainNode/GateSmashers); it is not represented as a direct code successor to this repository. No direct successor is designated for this repository by this notice. The original source repository remains at its existing URL unless its owner separately approves a transfer or rename. This README does not create a Git transport redirect.

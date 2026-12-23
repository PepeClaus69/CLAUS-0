# CLAUS-0 architecture

## Design objective

Provide a durable, inspectable, portable local memory and evidence layer before introducing model orchestration or distributed networking.

## Components

- **CLI:** argparse interface for add, search, list, show, delete, export, import, and verify.
- **Store:** SQLite database in the operator's local data directory.
- **Records:** typed knowledge objects with source metadata, tags, confidence, timestamps, and content hashes.
- **Audit chain:** append-only sequence of hash-linked activity events.
- **Portable export:** versioned JSON interchange format with per-record integrity checks.

## Record model

Each record contains a stable UUID; kind (note, source, decision, experiment, or finding); title and content; optional source URI and label; optional confidence from 0.0 to 1.0; tags and user metadata; UTC creation timestamp; and SHA-256 over canonicalized record fields.

## Audit model

Each event contains an event UUID, action, optional record ID, timestamp, metadata payload, previous event hash, and current event hash. The chain starts from a 64-character zero genesis value. The verifier recomputes every event in sequence and checks the previous-hash link.

The audit log deliberately does not retain deleted record content. Hash chaining detects modification within the database but does not protect against a privileged attacker rewriting the complete database and recomputing the chain. Signed checkpoints or external anchoring would be required for stronger authenticity.

## Data flow

1. The operator invokes a CLI command.
2. Input is validated before persistence.
3. A record is written in a SQLite transaction.
4. An audit event is appended in the same transaction.
5. Search returns local records only.
6. Export serializes records into a versioned JSON document.
7. Import validates schema and record hashes before insertion.
8. Verify checks record integrity and audit-chain continuity.

## Privacy and network behavior

The current implementation has no network client, telemetry, server, background process, or model dependency. Data remains in the local database unless the operator explicitly exports or copies it. Source URIs are metadata; CLAUS-0 does not fetch them.

## Extension boundaries

Future integrations should use stable record/export schemas and explicit adapters. Model calls, remote sync, agent execution, and peer-to-peer networking must remain opt-in. A remote coordinator must never gain implicit execution authority over a node.

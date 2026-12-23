# Security policy

## Scope

CLAUS-0 stores local notes, research, project decisions, and evidence metadata. It does not execute saved content, fetch source URLs, run agents, expose a network service, or transmit telemetry.

## Safe use

- Treat the database and exported files as private data.
- On POSIX systems, CLAUS-0 creates or restricts the data directory selected by the default path or `CLAUS_HOME` to mode 0700, and sets the database file to mode 0600. With an explicit `--db` path, the database file is set to mode 0600; its parent directory remains under the operator's control.
- Export files are created as private temporary files before atomic replacement; protect copied backups as sensitive data.
- Do not store passwords, API keys, private keys, session cookies, or other credentials.
- Review imported exports before trusting their contents.
- Keep backups encrypted and access-controlled where appropriate.
- Use filesystem permissions appropriate to the sensitivity of your research.

## Integrity limitations

Record hashes and the linked audit log provide tamper-evidence against partial or accidental modification. They are not signatures and do not prevent an attacker with full write access from replacing the database and recomputing hashes. Do not treat a successful local verification as proof of external authorship or truth.

## Reporting a vulnerability

Please do not publish exploitable details before maintainers have had a reasonable opportunity to investigate. Open a private GitHub Security Advisory for this repository where available, or contact the maintainer through the GitHub profile. Include affected version, impact, reproduction steps, and a suggested mitigation where possible.

## Security research boundaries

Testing must be limited to systems and data you own or are explicitly authorized to assess. This project does not grant permission to access third-party systems.

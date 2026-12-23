# CLAUS-0 v0.1.1

A packaging and release-maintenance update to the PepeClaus local-first persistence and evidence-provenance core.

## Changes

- Advances the Python package version to 0.1.1.
- Aligns the CI artifact name and public download documentation with the package version.
- Retains the existing local SQLite store, CLI, provenance fields, JSON export/import, and tamper-evident audit ledger.
- Release verification matrix covers Python 3.10–3.13 on Ubuntu and Python 3.12 on Windows.
- macOS is excluded from this release gate because runner availability delayed publication; this is not a claim that macOS is incompatible.
- No new runtime feature is claimed in this maintenance release.

## Downloads

The release must include the exact artifacts built and verified by the v0.1.1 package workflow:

- `claus_zero-0.1.1-py3-none-any.whl`
- `claus_zero-0.1.1.tar.gz`

Do not substitute or rename v0.1.0 packages. Publish only after all five matrix environments and clean-environment wheel/source installation checks pass.

## Install

```bash
python -m pip install claus_zero-0.1.1-py3-none-any.whl
claus --version
```

## Pending roadmap

The following remain future work and are not included in this release:

- Signed audit checkpoints and external authenticity anchoring.
- Local intelligence and agent integrations.
- Peer-to-peer synchronization and distributed node coordination.
- Semantic/vector retrieval and model integrations.
- Further independent reproduction and security review.
- Restore macOS CI coverage when dependable runner availability is available.

## Security and scope

CLAUS-0 remains a local-first persistence and provenance foundation. It is not an autonomous agent, AI model, inference engine, peer-to-peer swarm, hosted synchronization service, or cryptographic identity system. The audit chain is tamper-evident, not a digital signature. Database files and exports are not encrypted automatically.

## License

MIT. No token, paid model API, subscription, or hosted service is required.

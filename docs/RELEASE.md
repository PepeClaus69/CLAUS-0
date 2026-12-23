# CLAUS-0 v0.1.1 release checklist

## Release intent

v0.1.1 is a packaging and release-maintenance update to the v0.1.0 local persistence and provenance core. It does not claim new agent, model, swarm, or synchronization functionality.

## Release gates

- [ ] Confirm package metadata and runtime version are 0.1.1.
- [ ] Run the release verification matrix: Python 3.10–3.13 on Ubuntu and Python 3.12 on Windows.
- [ ] Build wheel and source distribution from the tested commit.
- [ ] Install the wheel in a clean environment and run the full test suite.
- [ ] Install the source distribution in a clean environment and verify the CLI.
- [ ] Confirm artifact filenames and embedded package metadata both say 0.1.1.
- [ ] Publish the GitHub Release with the exact verified artifacts and checksums.

## Test coverage and platform scope

The v0.1.1 release gate covers five environments: Ubuntu with Python 3.10, 3.11, 3.12, and 3.13; and Windows with Python 3.12. macOS is intentionally excluded from this release gate because runner availability delayed the release. No macOS compatibility claim is made from this matrix. macOS testing may be restored in a later workflow once reliable runner capacity is available.

## Expected distribution files

- `claus_zero-0.1.1-py3-none-any.whl`
- `claus_zero-0.1.1.tar.gz`

The workflow artifact is named `claus-0-v0.1.1`. Do not attach v0.1.0 files to this release or rename old files to make them appear current.

## Changes from v0.1.0

- Package version advanced to 0.1.1.
- Release workflow artifact name versioned to match the package.
- Release documentation and download guidance aligned to the new version.
- Release verification matrix scoped to five environments across Ubuntu and Windows, with independent job visibility (`fail-fast: false`).

No new runtime feature is claimed in this maintenance release. The existing 25-test suite remains the acceptance baseline.

## Pending after publication

These are roadmap items, not shipped features or release blockers for this maintenance release:

- Signed audit checkpoints and externally anchored authenticity.
- Local intelligence and agent integrations.
- Peer-to-peer synchronization and independent node coordination.
- Semantic/vector retrieval and model integrations.
- Additional independent reproduction and security review.
- Restore macOS CI coverage when dependable runner availability is available.

## Scope and security boundaries

The current release remains a local SQLite-backed persistence and provenance CLI. It does not include autonomous agents, model inference, peer-to-peer networking, remote execution, embeddings, vector search, signed audit checkpoints, or a hosted service.

The audit chain is tamper-evident, not a digital signature. Database files and exports are not encrypted automatically.

## Publication checklist

1. Confirm the package job completed successfully after all five matrix jobs passed.
2. Download the artifact from that exact workflow run.
3. Inspect wheel metadata and source distribution version.
4. Install and smoke-test both distributions in clean environments.
5. Attach the correctly named files to GitHub Release `v0.1.1`.
6. Include SHA-256 checksums in the release description.
7. Verify the published assets are downloadable.

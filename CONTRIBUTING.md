# Contributing to CLAUS-0

CLAUS-0 is part of the PepeClaus open-source gift program. Contributions are welcome regardless of token ownership, payment, or social following.

## Before opening a pull request

- Search existing issues and pull requests.
- Explain the problem and intended behavior.
- Include tests for behavior changes.
- Document schema or export-format changes.
- Preserve local-first behavior and avoid adding network calls by default.
- Disclose new dependencies and their licenses.
- Consider privacy, deletion, and migration implications.

## Engineering standards

- Keep the core installable with no third-party runtime dependencies unless a compelling case is documented.
- Use parameterized SQL and validate imported data.
- Do not execute stored content.
- Keep audit payloads free of record bodies and secrets.
- Make destructive behavior explicit.
- Add regression tests for integrity and import/export changes.
- Update documentation and known limitations.

## Review

Contributions are evaluated on correctness, clarity, reproducibility, security, maintainability, and alignment with the project's public principles. Token ownership, payment, and popularity do not confer special review rights.

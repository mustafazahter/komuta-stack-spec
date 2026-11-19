# Contributing

Short version (full guide: [docs/KATKI.md](docs/KATKI.md), Turkish with EN summary).

- Keep every manifest rule verified (Komuta server validation or the published manifest reference).
- Every validator rule needs one passing and one failing test.
- No secrets: build fake tokens at runtime inside tests; mark doc lines with `stack-spec: ignore-secret` only when unavoidable.
- Do not document Komuta internals; only the user-facing `komuta.yaml` fields.
- Local setup: `uv venv --python 3.12 && uv pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q tests`.
- Use only your own identity in commits.

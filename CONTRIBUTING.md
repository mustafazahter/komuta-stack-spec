# Contributing

Short version (full guide: [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md); Turkish: [docs/tr/CONTRIBUTING.md](docs/tr/CONTRIBUTING.md)).

- Keep every manifest rule verified (Komuta server validation or the published manifest reference).
- Every validator rule needs one passing and one failing test.
- No secrets: build fake tokens at runtime inside tests; mark doc lines with `stack-spec: ignore-secret` only when unavoidable.
- Do not document Komuta internals; only the user-facing `komuta.yaml` fields.
- Language: `README.md` and `docs/` are English with Turkish translations in `README.tr.md` and `docs/tr/`; agent files (`CLAUDE.md`, `AGENTS.md`, skills) are English only.
- Local setup: `uv venv --python 3.12 && uv pip install -r requirements-dev.txt && .venv/bin/python -m pytest -q tests`.
- Use only your own identity in commits.

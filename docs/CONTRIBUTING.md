English · [Türkçe](tr/CONTRIBUTING.md)

# Contributing guide

## What counts as a contribution?

- A new `examples/` manifest (run and verified)
- A new validator rule + test
- A docs fix (with verified information)
- A template improvement

## Rules

1. **No unverified rules.** When adding a new manifest rule, state that it was tried in Komuta's server-side validation or appears in the published reference.
2. **Tests are required.** A validator rule = at least one passing and one failing test.
3. **No secrets.** Build fake values at runtime inside tests (do not keep token-like strings in the repo); if needed, write `stack-spec: ignore-secret` on the line.
4. **Do not describe Komuta internals.** Only the user-facing `komuta.yaml` fields.
5. **Language rule.** `README.md` and every file in `docs/` are English; Turkish translations live in `README.tr.md` and `docs/tr/` (each doc's first line switches between them). Agent files (`CLAUDE.md`, `AGENTS.md`, skills) are English only. See [README-STANDARD.md](README-STANDARD.md).

## Local setup

```sh
uv venv --python 3.12
uv pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python tools/validate_stack.py template --allow-placeholders
for f in examples/*.yaml; do .venv/bin/python tools/validate_stack.py "$f" --allow-placeholders; done
```

## Sending a change

Small, single-purpose changes. In the description: what, why, how you verified it. In commit messages use only your own identity.

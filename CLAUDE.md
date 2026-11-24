# CLAUDE.md — komuta-stack-spec

The standard, template, examples and local validator for Komuta stacks.

## Map

- `docs/`       guides in English; Turkish translations in `docs/tr/` (each doc's first line switches language)
- `README.md`   English; `README.tr.md` is the Turkish translation
- `template/`   empty stack skeleton you copy and fill in (the layout WITH the optional komuta-stack-kit)
- `examples/`   working `komuta.yaml` examples (+ `n8n-ile-kopru.md`)
- `tools/validate_stack.py`  local pre-validator (PyYAML only; it never checks the kit's structure)
- `tests/`      validator tests
- `.claude/skills/`  `convert-project-to-stack`, `write-komuta-yaml`, `release-checklist`, `new-stack-from-template`

## Commands (all verified)

```sh
uv venv --python 3.12 && uv pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python tools/validate_stack.py template --allow-placeholders
.venv/bin/python tools/validate_stack.py examples/tek-servis.yaml --allow-placeholders
.venv/bin/python tools/validate_stack.py <stack-dir> --strict
```

## Rules

- Manifest rules only from verified information: `docs/KOMUTA-YAML.md`. No made-up fields.
- Do not describe Komuta internals; only the user-facing `komuta.yaml` fields.
- The Komuta console has no URL prefill; write "paste one file, approve the plan" instead of "one click".
- A new validator rule = a passing + a failing test.
- The komuta-stack-kit is OPTIONAL: a stack is deployable on Komuta with only `komuta.yaml` + `Dockerfile` (the validator also expects the READMEs, `LICENSE` and `.env.example`). Never make the validator, a doc or the README suggest the kit is mandatory.
- Language rule (this repo defines it for all stacks): `README.md` English + `README.tr.md` Turkish; docs English in `docs/` with Turkish in `docs/tr/`; agent files (`CLAUDE.md`, `AGENTS.md`, skills) English only.

## Never do

- Do not commit secrets, tokens, chat ids, emails or personal values (build fake values at runtime in tests).
- Do not add an `apply.createMissingProject: true` example.
- Do not write into docs a command you did not verify.
- Do not make the repo public without the user's approval; do not `git commit/push` (unless asked).

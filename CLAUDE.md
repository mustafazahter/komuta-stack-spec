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
.venv/bin/python tools/validate_stack.py <stack-dir>/komuta.yaml --allow-placeholders --console
```

## Rules

- Manifest rules only from verified information: `docs/KOMUTA-YAML.md`. No made-up fields.
- Do not describe Komuta internals; only the user-facing `komuta.yaml` fields.
- Console install flow (verified in the console source): pasting or uploading `komuta.yaml` and pressing **Create plan** first asks for what the file leaves open (project; Git/registry connection when a service builds from source; a repository holding `<...>`, picked from the Git connection; any other `<name>` as free text) and writes the answers into the YAML. `?template=<public GitHub komuta.yaml link>` opens the same flow (public files only, <= 1 MiB). Write "paste one file, approve the plan", never "one click" or "no approval". Placeholders the console recognises: `<` + an ASCII letter + letters/digits/space/`_`/`.`/`-` (<= 63) + `>`; never put `<...>` in a value line's trailing comment (the console asks it too). `tools/validate_stack.py --console` mirrors these rules; keep it in step with the console.
- A new validator rule = a passing + a failing test.
- The komuta-stack-kit is OPTIONAL: a stack is deployable on Komuta with only `komuta.yaml` + `Dockerfile` (the validator also expects the READMEs, `LICENSE` and `.env.example`). Never make the validator, a doc or the README suggest the kit is mandatory.
- Language rule (this repo defines it for all stacks): `README.md` English + `README.tr.md` Turkish; docs English in `docs/` with Turkish in `docs/tr/`; agent files (`CLAUDE.md`, `AGENTS.md`, skills) English only.

## Never do

- Do not commit secrets, tokens, chat ids, emails or personal values (build fake values at runtime in tests).
- Do not add an `apply.createMissingProject: true` example.
- Do not write into docs a command you did not verify.
- Do not make the repo public without the user's approval; do not `git commit/push` (unless asked).

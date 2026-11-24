# CLAUDE.md — <STACK-NAME>

<!-- Stack repos fill in this template. Keep it short; do not write unverified commands. -->

## Map

- `komuta.yaml`  the Komuta manifest (single file; no secrets)
- `src/app/`     core (`stack_kit.run()`)
- `stack_kit/`   VENDORED bridge from komuta-stack-kit (do not edit by hand); OPTIONAL: remove it with `plugins/` if you do not need tools/bridge/MCP
- `plugins/`     developer tools (loaded at startup)
- `tests/`       pytest
- `.claude/skills/`  skills specific to this repo

## Commands (all verified)

- Test: `python -m pytest -q tests`
- Bridge/plugin status: `python -m stack_kit doctor`
- Update the kit (in the kit repo): `scripts/sync-kit.sh <this-repo> --skills`
- Manifest/repo check: `python <stack-spec>/tools/validate_stack.py .`

## Never do

- Do not commit secrets, tokens, chat ids or emails.
- Do not remove or loosen the `confirm=True` protection.
- <STACK-SPECIFIC-PROHIBITIONS>

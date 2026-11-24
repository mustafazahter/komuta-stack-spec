---
name: new-stack-from-template
description: Start a new Komuta stack by copying template/ and filling its placeholders. Use when asked to "create a new stack".
---

# new-stack-from-template

One job: produce a new stack directory from the `template/` folder and pass the first validation.

1. Pick the target directory (outside this repo, must be empty) and copy the template:
   ```sh
   cp -R template/ ../<stack-dir>
   ```
   The template is the layout WITH the optional komuta-stack-kit (`stack_kit/`, `plugins/`). If the project does not need the kit, remove `stack_kit/`, `plugins/`, `src/` and the kit lines from the `Dockerfile` and `requirements.txt`; `komuta.yaml` + `Dockerfile` are enough (see `docs/WHAT-IS-A-STACK.md`).
2. Fill in the placeholders inside `../<stack-dir>`. Find them:
   ```sh
   grep -rn "<[A-Za-z]" ../<stack-dir>/komuta.yaml ../<stack-dir>/.env.example
   grep -rnE "<[[:upper:]][[:upper:]0-9 _-]+>" ../<stack-dir>/README.md ../<stack-dir>/README.tr.md ../<stack-dir>/LICENSE
   ```
   `<proje-adi>` and `<git-baglanti-adi>` in `komuta.yaml` are the user's own values; if you do not know them, leave the placeholder and tell the user, do not make them up.
3. Local setup and test (`stack_kit/` is vendored in the template; to update it run `scripts/sync-kit.sh <stack-dir> --skills` in the kit repo):
   ```sh
   cd ../<stack-dir> && sh scripts/setup.sh && uv venv --python 3.12 && uv pip install -r requirements.txt pytest && .venv/bin/python -m pytest -q tests
   ```
4. Validate (`--allow-placeholders` if placeholders remain):
   ```sh
   python tools/validate_stack.py ../<stack-dir> --allow-placeholders
   ```
5. More detail: `docs/ADAPT-YOUR-PROJECT.md`, `docs/README-STANDARD.md`.

Rule: do not write secrets, tokens, chat ids or personal values; do not remove the `confirm=True` protection.

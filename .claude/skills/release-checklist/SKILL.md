---
name: release-checklist
description: Run the pre-publication checklist for a stack repo (validator, tests, secret scan, README claims). Use before making a stack public or when asked whether it is ready to release.
---

# release-checklist

One job: before making a stack public, run the items in `docs/RELEASE-CHECKLIST.md` and report.

1. In the stack directory run the validator (without placeholders, strict):
   ```sh
   python tools/validate_stack.py <stack-dir> --strict
   ```
   The exit code must be `0`. Fix errors and warnings with `docs/KOMUTA-YAML.md` / `docs/SECURITY.md`. A legacy `README.en.md` layout shows a `README_LEGACY_LAYOUT` warning with migration steps (`README.md` English + `README.tr.md` Turkish); migrate it.
2. Run the stack's tests:
   ```sh
   cd <stack-dir> && python3 -m pytest -q
   ```
3. Check for secrets in git history by scanning the `git log -p` output for token/secret/password (scanning the working tree is not enough).
4. Verify that every command in the README was really run; write anything the reader must verify themselves as a step under "Good to know" (constructive wording, see docs/README-STANDARD.md).
5. Tick the list items and report plainly what was not verified (Docker build, real apply, live integration).

Rule: do not write something as verified that you did not verify; do not make the repo public without the user's approval.

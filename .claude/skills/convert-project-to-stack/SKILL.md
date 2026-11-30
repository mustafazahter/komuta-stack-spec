---
name: convert-project-to-stack
description: Convert an existing project into a Komuta stack (Dockerfile, health endpoint, env/secret split, komuta.yaml, README.md + README.tr.md, optionally the komuta-stack-kit). Use for "convert this project to a stack".
---

# convert-project-to-stack

One job: bring an existing project into the stack structure by following `docs/ADAPT-YOUR-PROJECT.md`.

1. Read first: `docs/ADAPT-YOUR-PROJECT.md`, `docs/KOMUTA-YAML.md`, `docs/SECURITY.md`, and `docs/WHAT-IS-A-STACK.md` (the kit is optional).
2. Pick the shape (the closest manifest under `examples/`: `tek-servis.yaml`, `servis-postgres.yaml`, `web-worker.yaml`, `cron-job.yaml`).
3. Add to the project: `Dockerfile` (linux/amd64 only, built from source), `GET /health`, `.env.example` (empty secrets), `komuta.yaml`, `README.md` (English) + `README.tr.md` (Turkish), `LICENSE`. Only `komuta.yaml` + `Dockerfile` are needed for a valid stack. Add `plugins/` (+ `ornek.py`, `README.md`) and the vendored `stack_kit/` only if the project wants tools, bridges, MCP or the confirm flow. The template files are under `template/`.
4. Classify every env variable: plain setting (`value`), generated secret (`secrets: generate`), external secret (`secrets: prompt`), addon value (`valueFrom.addon`). Never write an inline value on sensitive names (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`).
5. If a prebuilt image is needed, use it as the base of a thin Dockerfile that really runs it (`FROM <image>`); describe its scope under the README's "Good to know".
6. Validate:
   ```sh
   python tools/validate_stack.py <project-dir> --allow-placeholders
   ```
   For error codes see `docs/KOMUTA-YAML.md` section 9.
7. Before release run the `release-checklist` skill.

Rule: do not copy the user's real values (token, chat id, email, account) into the repo.

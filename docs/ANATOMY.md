English · [Türkçe](tr/ANATOMY.md)

# Stack anatomy

## Layout

The layout **with** the optional komuta-stack-kit (this is what `template/` gives you):

```
<stack>/
  README.md  README.tr.md         English main, Turkish translation
  LICENSE                         MIT
  komuta.yaml                     default install (single file)
  Dockerfile                      build from source
  .env.example                    environment variable example (no real values)
  docker-compose.yml              local run
  examples/                       manifests with options (postgres, domain, n8n bridge ...)
  plugins/                        developer tools (example + README)            [kit]
  src/<package>/                  core
  tests/                          pytest
  docs/                           SETUP, COMMANDS, DEVELOPER, BRIDGES, FAQ (English)
  docs/tr/                        Turkish translations of the docs
  scripts/                        setup.sh (sync-kit.sh lives in the kit repo)
  stack_kit/                      bridge vendored from komuta-stack-kit (do not edit)   [kit]
  stack_ui/                       OPTIONAL admin panel (komuta-stack-ui; see OPTIONAL-PANEL.md)
  .claude/skills/                 developer skills
  CLAUDE.md  AGENTS.md            agent rules (English only)
```

## Is the kit required? No.

**The kit is optional.** A stack is deployable on Komuta with only `komuta.yaml` + `Dockerfile`. The validator never checks the kit's structure (its secret scan still covers every file); to pass it a stack also carries both READMEs, `LICENSE` and `.env.example`.

The minimal layout, without the kit:

```
<stack>/
  README.md  README.tr.md         English main, Turkish translation
  LICENSE
  komuta.yaml
  Dockerfile
  .env.example
  src/ ...                        your own code, whatever the Dockerfile builds
```

Everything else (`docker-compose.yml`, `tests/`, `docs/`, `.gitignore`) is recommended, not required. The pieces marked `[kit]` above (`stack_kit/`, `plugins/`, and the `stack_kit` lines in `Dockerfile`/`requirements.txt`) are for projects that want tools/plugins, bridges, MCP, the confirm flow and the optional channel modules (Telegram/webhook); take only the modules you need. `template/` stays the layout with the kit and says so in its README. The shared contract, [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md), lives in this repo and the kit follows it. More: [WHAT-IS-A-STACK.md](WHAT-IS-A-STACK.md#is-the-kit-required-no).

## Required files

| File | Why | Validator code |
|---|---|---|
| `README.md` | the English main document; install, options, security, developer area | `FILE_MISSING` |
| `README.tr.md` | the Turkish translation of `README.md` (language-switch links at the top of both) | `FILE_MISSING` (a legacy `README.en.md` layout gives `README_LEGACY_LAYOUT`, a warning) |
| `komuta.yaml` | install with a single file | `FILE_MISSING`, `YAML_PARSE`, ... |
| `Dockerfile` (path in `build.dockerfile`) | Komuta builds the image from source | `DOCKERFILE_MISSING` |
| `LICENSE` | right of use (MIT recommended) | `FILE_MISSING` |
| `.env.example` | local run example; **contains no real values** | `FILE_MISSING`, `ENV_EXAMPLE_SECRET` |

## Recommended

| File | Why |
|---|---|
| `docker-compose.yml` | Try locally before going to Komuta |
| `tests/` | Tool and parser tests |
| `docs/` (English) + `docs/tr/` (Turkish) | Detailed guides |
| `.gitignore` | Keep `.env` out of the repo |
| `plugins/` (kit only) | Developer area (example file + README) |
| `.claude/skills/`, `CLAUDE.md`, `AGENTS.md` | Make development with Claude Code easier (English only) |

## How `komuta.yaml` connects to the other files

```mermaid
flowchart TD
  M[komuta.yaml] -->|build.dockerfile| D[Dockerfile]
  M -->|env value| E[settings in .env.example]
  M -->|secrets + valueFrom.secret| S[(Secure form / generated secret)]
  D --> C[src/ + plugins/ if you use the kit]
```

- Every **non-secret** env value in `komuta.yaml` is also in `.env.example` (the same setting locally).
- **Secret** values sit empty in `.env.example`; in Komuta they arrive with `secrets`.
- With the kit, the Dockerfile copies the `plugins/` folder into the image; a new tool = a new file = a new deploy.

## Validation

```sh
python tools/validate_stack.py <stack-dir>
```

The template and the examples contain placeholders, so they need `--allow-placeholders`. Details: [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md).

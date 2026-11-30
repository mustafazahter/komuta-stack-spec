<div align="center">

<img src="assets/komuta-stack-banner.svg" alt="Komuta Stack" width="100%">

# komuta-stack-spec

**Paste one file, approve the plan, you are live.**
The **standard**, **template**, **examples** and **local validator** for turning your own project into a **[Komuta](https://komuta.io) stack**.

[![Komuta Stack](https://img.shields.io/badge/Komuta-Stack-0A7EA4)](https://komuta.io/docs/stacks/stacks)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Validator](https://img.shields.io/badge/validator-validate__stack.py-0A7EA4)](tools/validate_stack.py)
[![Tests](https://img.shields.io/badge/tests-pytest-success)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

English · [Türkçe](README.tr.md) · [What is a stack](docs/WHAT-IS-A-STACK.md) · [komuta.yaml](docs/KOMUTA-YAML.md) · [Adapt your project](docs/ADAPT-YOUR-PROJECT.md) · [Setup with MCP](docs/SETUP-WITH-MCP.md) · [Security](docs/SECURITY.md) · [FAQ](docs/FAQ.md)

</div>

---

## Contents

[What is a stack](#what-is-a-stack) · [The kit is optional](#the-kit-is-optional) · [Your own stack in 5 minutes](#your-own-stack-in-5-minutes) · [Quick path](#quick-path) · [What each file is for](#what-each-file-is-for) · [Validator](#validator) · [Bridge contract](#bridge-contract) · [Security](#security) · [Good to know](#good-to-know) · [Docs](#docs)

> Language: `README.md` and `docs/` are English; Turkish translations are in `README.tr.md` and `docs/tr/`. Agent files (`CLAUDE.md`, `AGENTS.md`, skills) are English only.

## What is a stack

A **stack** is a public Git repo that carries everything needed to run one product on Komuta: a `komuta.yaml` (services, disks, databases, secrets), a `Dockerfile`, READMEs, and a small **bridge** contract that connects stacks to each other. If you use the optional komuta-stack-kit it also carries a developer area `plugins/`.
Fork it, change it (with the kit: add tools under `plugins/`), publish your own version on Komuta.

```mermaid
flowchart LR
  subgraph Stack[Stack repo]
    Y[komuta.yaml] ~~~ D[Dockerfile] ~~~ P[plugins/ - optional kit]
  end
  Stack -->|fork| F[Your copy]
  F -->|paste + approve the plan| K[Komuta]
  K <-->|bridge| O[Other stacks / n8n / MCP]
```

This repo is everything needed to **write** a stack: rules, an empty skeleton, working examples and a checker.

## The kit is optional

The komuta-stack-kit is optional. A stack is **deployable on Komuta with only `komuta.yaml` + `Dockerfile`** (the validator never checks the kit's structure; its secret scan still covers every file; to pass the validator a stack also carries both READMEs, `LICENSE` and `.env.example`). The kit (`stack_kit/`, vendored from komuta-stack-kit) is for projects that want tools/plugins, bridges, MCP, the confirm flow and optional channel modules (Telegram/webhook); you take only the modules you need. `template/` stays the layout with the kit and says so. The shared contract, [docs/BRIDGE-CONTRACT.md](docs/BRIDGE-CONTRACT.md), lives in this repo and the kit follows it. Details and the two layouts side by side: [docs/WHAT-IS-A-STACK.md](docs/WHAT-IS-A-STACK.md#is-the-kit-required-no).

## Your own stack in 5 minutes

```mermaid
flowchart LR
  A[copy template/] --> B[put your code under src/ and plugins/] --> C[fill in komuta.yaml]
  C --> D[validate_stack.py] --> E[try in a private repo] --> F[make it public]
```

```sh
git clone <this-repo> && cd komuta-stack-spec
uv venv --python 3.12 && uv pip install -r requirements.txt     # single dependency: PyYAML
cp -R template/ ../my-stack
.venv/bin/python tools/validate_stack.py ../my-stack --allow-placeholders
```

Then fill in the `<...>` placeholders in `komuta.yaml` and run again without `--allow-placeholders`.
No tools or bridge needed? Delete `stack_kit/`, `plugins/` and `src/` from the copy (and the kit lines in `Dockerfile` and `requirements.txt`); `komuta.yaml` + `Dockerfile` is enough.
Converting an existing project: [docs/ADAPT-YOUR-PROJECT.md](docs/ADAPT-YOUR-PROJECT.md).

## Quick path

Paste one file, answer what it leaves open, approve the plan. Nothing runs before you approve.

1. Fork the stack (or use the original repository). You do not have to edit `komuta.yaml`: the `<...>` values may stay.
2. Open [console.komuta.io/stacks/new](https://console.komuta.io/stacks/new).
3. In the **Source** step paste the contents of `komuta.yaml` (or upload the file) and press **Create plan**. The console first asks for whatever the file leaves open: the project, the Git and registry connections (picked from your own lists), the repository (picked from the Git connection's repositories) and any other `<...>` value. Your answers are written into the YAML. Details: [docs/KOMUTA-YAML.md](docs/KOMUTA-YAML.md); Komuta's own [komuta.yaml reference](https://komuta.io/docs/stacks/stack-manifest-reference).
4. **Review the plan**: what gets created, monthly cost, risks. A plan is valid for 30 minutes.
5. Enter prompt secrets in the one-time secure form, then **Publish**.

Install link: when the stack repository is **public**, `https://console.komuta.io/stacks/new?template=<GitHub link to its komuta.yaml>` opens the same flow with the file already loaded (GitHub `.yaml`/`.yml` links only, at most 1 MiB). For a private repository, paste `komuta.yaml` as in step 3.

Alternative: hand it to an MCP agent, see [docs/SETUP-WITH-MCP.md](docs/SETUP-WITH-MCP.md). The detail level (Quick and easy install / Controlled install / Let me manage all settings) only changes how much detail the plan shows, not security.

## What each file is for

```
komuta-stack-spec/
  docs/         guides (what a stack is, anatomy, komuta.yaml, security, bridge, conversion, FAQ ...), English
  docs/tr/      Turkish translations of the guides
  template/     empty stack skeleton you copy and fill in (the layout with the optional kit)
  examples/     working komuta.yaml examples
  tools/        validate_stack.py (local pre-flight validator)
  tests/        validator tests (pytest)
  .claude/skills/  Claude Code skills (convert, write, release check, start from template)
```

| Path | Purpose |
|---|---|
| [`docs/WHAT-IS-A-STACK.md`](docs/WHAT-IS-A-STACK.md) | the definition and the idea; the kit is optional |
| [`docs/ANATOMY.md`](docs/ANATOMY.md) | required/recommended files; minimal layout and layout with the kit |
| [`docs/KOMUTA-YAML.md`](docs/KOMUTA-YAML.md) | field-by-field guide + error table |
| [`docs/SECURITY.md`](docs/SECURITY.md) | secret rules, confirmation, access model, bridge gate |
| [`docs/OPTIONAL-PANEL.md`](docs/OPTIONAL-PANEL.md) | optional admin panel (komuta-stack-ui) |
| [`docs/BRIDGE-CONTRACT.md`](docs/BRIDGE-CONTRACT.md) | the HTTP/MCP contract that connects stacks |
| [`docs/ADAPT-YOUR-PROJECT.md`](docs/ADAPT-YOUR-PROJECT.md) | converting an existing project step by step |
| [`docs/RELEASE-CHECKLIST.md`](docs/RELEASE-CHECKLIST.md) | before going public |
| [`docs/COMMUNITY-VIDEO.md`](docs/COMMUNITY-VIDEO.md) | how to present a stack |
| [`examples/`](examples) | single-service, service+postgres, web+worker, cron job, two-stack bridge, n8n |

## Validator

`tools/validate_stack.py` checks a stack directory (or a single `komuta.yaml`) **locally**: required files (`README.md` English, `README.tr.md` Turkish, `komuta.yaml`, `LICENSE`, `.env.example`), manifest shape (root, list-vs-map, sensitive name with inline value, `createMissingProject`, probe types, job/cronjob restrictions, prebuilt image), leftover placeholders and secret leaks (token-like strings, Telegram bot token pattern, `sk-`/`ghp_`/`AKIA` prefixes, emails, chat id values). It **never prints the value** of a finding. It does not look at the kit (`stack_kit/`, `plugins/`) at all. A legacy layout (`README.md` Turkish + `README.en.md` English) is not an error: it gives a `README_LEGACY_LAYOUT` warning that tells how to migrate.

```sh
.venv/bin/python tools/validate_stack.py <dir|komuta.yaml> [--allow-placeholders] [--strict] [--format json]
```

Exit code: `0` no errors, `1` errors (or warnings with `--strict`), `2` usage error. It is a local pre-check; Komuta's server-side validation and the plan step have the final word.

## Bridge contract

Stacks expose tools over a shared HTTP contract: `GET /health`, `GET /bridge/manifest`, `POST /bridge/call/{name}`, `POST /hook/{name}`, `GET /bridge/events`, `POST /mcp`. Auth is `BRIDGE_TOKEN`; money-moving tools require two-step confirmation. Wiring one stack's address into another uses `valueFrom.service.stack`. Details: [docs/BRIDGE-CONTRACT.md](docs/BRIDGE-CONTRACT.md), n8n: [examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md).

## Security

- No secrets, tokens, chat ids or personal values in a public repo; `.env.example` ships with empty secrets.
- Sensitive names (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) never carry an inline value.
- Money/side-effect tools need two-step confirmation; defaults are safe (demo mode, private addons).

Full rules: [docs/SECURITY.md](docs/SECURITY.md).

## Good to know

- The install link (`?template=`) loads a public GitHub file; install a private stack by pasting `komuta.yaml`.
- Komuta builds every image from source with your Dockerfile, for `linux/amd64`. To use a prebuilt image, start your Dockerfile `FROM` it.
- Storage is per service: give each service its own disk, and keep shared data in an addon (a database).
- Create the project in the console first; the stack installs into the project you pick.
- `template/Dockerfile` builds with `docker build --platform linux/amd64 -t my-stack .`. The template's tests (with the vendored `stack_kit`) were run, and the bridge curl examples were executed against a real running stack.
- The validator is a local pre-check; Komuta's server-side validation and the plan have the final word. The validator reports unknown fields as warnings.
- The bridge contract is defined in this repo ([docs/BRIDGE-CONTRACT.md](docs/BRIDGE-CONTRACT.md)); the optional `stack-kit` implements it and is vendored into the template. `Bridges` and outgoing webhook signatures were tried against a real stack; try the n8n side in your own n8n ([examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md)).

## Docs

[What is a stack](docs/WHAT-IS-A-STACK.md) · [Anatomy](docs/ANATOMY.md) · [komuta.yaml](docs/KOMUTA-YAML.md) · [Security](docs/SECURITY.md) · [README standard](docs/README-STANDARD.md) · [Bridge](docs/BRIDGE-CONTRACT.md) · [Adapt your project](docs/ADAPT-YOUR-PROJECT.md) · [Optional panel](docs/OPTIONAL-PANEL.md) · [Setup with MCP](docs/SETUP-WITH-MCP.md) · [Release checklist](docs/RELEASE-CHECKLIST.md) · [Community/video](docs/COMMUNITY-VIDEO.md) · [Contributing](docs/CONTRIBUTING.md) · [FAQ](docs/FAQ.md)

Komuta: [What is Komuta?](https://komuta.io/docs/getting-started/concepts) · [Quick start](https://komuta.io/docs/getting-started/quick-start) · [Stacks](https://komuta.io/docs/stacks/stacks) · [All docs](https://komuta.io/docs)

License: [MIT](LICENSE).

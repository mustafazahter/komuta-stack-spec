<p align="center">
  <img src="assets/komuta-stack-banner.svg" alt="Komuta Stack" width="100%">
</p>

<h1 align="center">komuta-stack-spec</h1>

<p align="center">
  The <b>standard</b>, <b>template</b>, <b>examples</b> and <b>local validator</b> for turning your own project into a <b>Komuta stack</b>.<br>
  Paste one file, approve the plan, you are live.
</p>

<p align="center">
  <img alt="Komuta Stack v1" src="https://img.shields.io/badge/Komuta%20Stack-v1-096FF5?style=flat-square">
  <img alt="Python 3.12" src="https://img.shields.io/badge/python-3.12-16162E?style=flat-square">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-16162E?style=flat-square">
  <a href="README.md"><img alt="Türkçe" src="https://img.shields.io/badge/README-T%C3%BCrk%C3%A7e-555?style=flat-square"></a>
</p>

---

## Contents

[What is a stack](#what-is-a-stack) · [Your own stack in 5 minutes](#your-own-stack-in-5-minutes) · [Quick path](#quick-path) · [What each file is for](#what-each-file-is-for) · [Validator](#validator) · [Bridge contract](#bridge-contract) · [Security](#security) · [Known limits](#known-limits) · [Docs](#docs)

> The detailed guides in `docs/` are written in Turkish (primary) with a 3-line English summary at the top of each file.

## What is a stack

A **stack** is a public Git repo that carries everything needed to run one product on Komuta: a `komuta.yaml` (services, disks, databases, secrets), a `Dockerfile`, READMEs, a developer area `plugins/`, and a small **bridge** contract that connects stacks to each other.
Fork it, add tools under `plugins/`, publish your own version on Komuta.

This repo is everything needed to **write** a stack: rules, an empty skeleton, working examples and a checker.

## Your own stack in 5 minutes

```sh
git clone <this-repo> && cd komuta-stack-spec
uv venv --python 3.12 && uv pip install -r requirements.txt     # single dependency: PyYAML
cp -R template/ ../my-stack
.venv/bin/python tools/validate_stack.py ../my-stack --allow-placeholders
```

Then fill in the `<...>` placeholders in `komuta.yaml` and run again without `--allow-placeholders`.
Converting an existing project: [docs/PROJENI-UYARLA.md](docs/PROJENI-UYARLA.md).

## Quick path

The Komuta console has **no** URL prefill (`?repo=` and the like). "One click" means: paste one file, approve the plan.

1. Fork the stack and fill in the `<...>` values in `komuta.yaml` (project name, Git connection name, repo URL).
2. Open [console.komuta.io/stacks/new](https://console.komuta.io/stacks/new).
3. In the **Source** step paste the contents of `komuta.yaml`.
4. **Review the plan**: what gets created, monthly cost, risks. A plan is valid for 30 minutes.
5. Enter prompt secrets in the one-time secure form, then **Publish**.

Alternative: hand it to an MCP agent, see [docs/MCP-ILE-KURULUM.md](docs/MCP-ILE-KURULUM.md).

## What each file is for

| Path | Purpose |
|---|---|
| `docs/` | guides (what a stack is, anatomy, komuta.yaml, security, bridge, conversion, FAQ ...) |
| `template/` | empty stack skeleton you copy and fill in |
| `examples/` | working `komuta.yaml` examples: single service, service+postgres, web+worker, cron job, two-stack bridge, n8n |
| `tools/validate_stack.py` | local pre-flight validator |
| `tests/` | validator tests (pytest) |
| `.claude/skills/` | Claude Code skills (convert, write, release check, start from template) |

## Validator

`tools/validate_stack.py` checks a stack directory (or a single `komuta.yaml`) **locally**: required files, manifest shape (root, list-vs-map, sensitive name with inline value, `createMissingProject`, probe types, job/cronjob restrictions, prebuilt image), leftover placeholders and secret leaks (token-like strings, Telegram bot token pattern, `sk-`/`ghp_`/`AKIA` prefixes, emails, chat id values). It **never prints the value** of a finding.

```sh
.venv/bin/python tools/validate_stack.py <dir|komuta.yaml> [--allow-placeholders] [--strict] [--format json]
```

Exit code: `0` no errors, `1` errors (or warnings with `--strict`), `2` usage error. It is a local pre-check; Komuta's server-side validation and the plan step have the final word.

## Bridge contract

Stacks expose tools over a shared HTTP contract: `GET /health`, `GET /bridge/manifest`, `POST /bridge/call/{name}`, `POST /hook/{name}`, `GET /bridge/events`, `POST /mcp`. Auth is `BRIDGE_TOKEN`; money-moving tools require two-step confirmation. Wiring one stack's address into another uses `valueFrom.service.stack`. Details: [docs/KOPRU-SOZLESMESI.md](docs/KOPRU-SOZLESMESI.md), n8n: [examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md).

## Security

- No secrets, tokens, chat ids or personal values in a public repo; `.env.example` ships with empty secrets.
- Sensitive names (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) never carry an inline value.
- Money/side-effect tools need two-step confirmation; defaults are safe (demo mode, private addons).

Full rules: [docs/GUVENLIK.md](docs/GUVENLIK.md).

## Known limits

- No URL prefill in the Komuta console; install is "paste and approve the plan".
- No prebuilt-image strategy; everything is built from source with a Dockerfile. Images are `linux/amd64` only.
- Storage is per service; two services cannot share a disk.
- A stack cannot create a project; the project must already exist in the console.
- `template/Dockerfile` was **not built** with Docker here (Docker was not running on the dev machine); the template's tests (with the vendored `stack_kit`) were run and the bridge curl examples were executed against a real running stack.
- The validator does not replace server-side validation; unknown fields only produce warnings.
- The bridge contract is not implemented in this repo (it lives in `stack-kit` and is vendored into the template). `Bridges` and outgoing webhook signatures were tried against a real stack; the n8n side was not tried live.

## Docs

[What is a stack](docs/STACK-NEDIR.md) · [Anatomy](docs/ANATOMI.md) · [komuta.yaml](docs/KOMUTA-YAML.md) · [Security](docs/GUVENLIK.md) · [README standard](docs/README-STANDARDI.md) · [Bridge](docs/KOPRU-SOZLESMESI.md) · [Convert your project](docs/PROJENI-UYARLA.md) · [Optional panel](docs/PANEL-ISTEGE-BAGLI.md) · [Install via MCP](docs/MCP-ILE-KURULUM.md) · [Release checklist](docs/YAYIN-KONTROL-LISTESI.md) · [Community/video](docs/TOPLULUK-VIDEO.md) · [Contributing](docs/KATKI.md) · [FAQ](docs/SSS.md)

License: [MIT](LICENSE).

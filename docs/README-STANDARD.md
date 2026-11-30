English · [Türkçe](tr/README-STANDARD.md)

# README standard

Every stack ships an English **README.md** (primary) and a Turkish **README.tr.md** (translation) with the same structure and the same claims. At the top of each, as the first item of the navigation line, a language-switch link points at the other ("Türkçe" in README.md, "English" in README.tr.md).

## Language rule (this repo defines it for all stacks)

| What | Language | Where |
|---|---|---|
| `README.md` | English | repo root |
| `README.tr.md` | Turkish translation, same structure | repo root |
| Docs | English in `docs/`; Turkish translation of each in `docs/tr/` (same file name) | `docs/`, `docs/tr/` |
| Agent files: `CLAUDE.md`, `AGENTS.md`, every `SKILL.md` | English only, no Turkish copy | repo root, `.claude/skills/` |

- The first line of an English doc is `English · [Türkçe](tr/NAME.md)`; the first line of the Turkish one is `[English](../NAME.md) · Türkçe`.
- Code identifiers, commands, paths, YAML keys, env var names and error codes are never translated. Product output strings that are Turkish stay quoted as they are.
- Anchors in links follow the heading of the language of the file that links.

## Required sections (in order)

1. **Title block** (`<div align="center">`, the same layout in every stack):
   - Banner (`assets/komuta-stack-banner.svg`), a `#` heading (the name), a bold one-line promise, one or two sentences of description.
   - If the repo is **public**, a large **Install on Komuta** button above the badges (`style=for-the-badge`, the `?template=` link; see below). In README.tr.md its label is "Komuta'ya kur".
   - Badges only inform, in this order and these colours: `Komuta Stack` (0A7EA4, to the komuta.io Stacks docs), `python 3.12` (3776AB, Python logo), stack-specific badges (e.g. `MCP Streamable HTTP` 6E56CF), `tests pytest` (success, to `tests/`), `license MIT` (green, to `LICENSE`). Badge labels are English in both READMEs; the links follow the file's language (`docs/` or `docs/tr/`).
   - The language switch is a text link, not a badge, at the start of the navigation line: in README.md `English · [Türkçe](README.tr.md) · [Doc](docs/...) · ...`, in README.tr.md `[English](README.md) · Türkçe · [Belge](docs/tr/...) · ...`. Then the 3-8 most important docs.
2. **Contents**: links to the sections.
3. **What it is**: two or three sentences + a mermaid diagram.
4. **Install**: the "in 5 minutes" flow. Honest wording: the `komuta.yaml` contents are pasted (or loaded with a template link), **Create plan** asks for what the YAML leaves open, and the plan is approved; nothing runs before that.
   - `console.komuta.io/stacks/new` → Source → paste or upload `komuta.yaml` → **Create plan** → the "Choose where this Stack goes" dialog (project, connections, repo) → review the plan → Publish. The reader does not have to fill in the placeholders first; see [KOMUTA-YAML.md](KOMUTA-YAML.md#21-placeholders-and-the-consoles-questions).
   - If the repo is **public**, add an "Install on Komuta" link: `https://console.komuta.io/stacks/new?template=<GitHub file link>`, e.g. `https://console.komuta.io/stacks/new?template=https://github.com/<user>/<repo>/blob/main/komuta.yaml`. It opens the "Install from a template" card. It accepts public GitHub `.yaml`/`.yml` links (`github.com/.../blob|raw/...` or `raw.githubusercontent.com/...`), at most 1 MiB, fetched without credentials. It only fills the editor: the reader reviews the YAML and nothing runs before the plan is approved. For a private repo, the reader pastes `komuta.yaml`.
   - A link to installation with MCP.
5. **Options**: a table (field, default, description, monthly cost). Manifests with options live under `examples/`.
6. **Security**: secret handling, the confirm rule, safe defaults.
7. **Developer area**: if the stack uses the optional komuta-stack-kit: `plugins/`, an example tool, skills (`.claude/skills/`). A stack without the kit says how to build and extend it instead. Do not suggest the kit is mandatory.
8. **Bridges**: a summary of connecting another stack/n8n/MCP.
9. **Good to know**: scope and verification facts the reader needs, in constructive wording: how a thing is done, where something was tried (e.g. "The install link serves public repos; for a private repo paste `komuta.yaml`", "Verify the Docker build on your machine with `docker build .`").

## Rules

- **No command that does not work.** Every command in the README must have been run and verified. Write what was not verified as a step for the reader (e.g. "Verify the Docker build with `docker build .`").
- **No unverified claim.** To say "tested", run the test.
- **Positive, constructive wording.** Tell the reader how a thing is done, not what is missing: write "do it with Y" rather than "there is no X, use Y". Do not mention a missing feature at all unless the reader needs it. Security rules, risk warnings and limits that change a step the reader takes stay, written as "do this".
- Prices are written with the package name and as "approximate/monthly"; the Komuta plan shows the exact figure.
- Terms are as in the console: Source, komuta.yaml, Create plan, Publish; Secret is not translated.
- Code identifiers are English; the explanations follow the language of the file.
- No personal values, real tokens or real chat ids.
- The heading order and section names match between README.md and README.tr.md.

## Platform scope

Write a platform scope that affects the reader's steps (e.g. the install link serves public repos) under "Good to know", saying what the reader does. Suggestions for the Komuta team go to the team channel, not the README.

## Validator

`validate_stack.py` checks: that both READMEs exist (`README.md` and `README.tr.md`), that the key topics (README.md: install, security; README.tr.md: kurulum, komuta.yaml, güvenlik, geliştirici) appear, that each README links to the other near the top, and that no unfilled `<PLACEHOLDER>` is left. The legacy layout (`README.md` Turkish + `README.en.md` English) is not an error: the validator gives a `README_LEGACY_LAYOUT` warning that tells how to migrate (`git mv README.md README.tr.md`, `git mv README.en.md README.md`, then swap the language-switch links). Template: `template/README.md`.

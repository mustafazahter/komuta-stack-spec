English · [Türkçe](tr/WHAT-IS-A-STACK.md)

# What is a stack?

## Definition

A **stack** is a public Git repo that carries everything needed to run one product on Komuta:

- `komuta.yaml`: defines the services, disks, databases, secrets and domains **in a single file**.
- `Dockerfile`: Komuta builds the image from this file, from source.
- The READMEs: say plainly what it is, how it is installed and what is not verified (`README.md` English, `README.tr.md` Turkish).
- `plugins/`: the developer area, **if you use the optional komuta-stack-kit**. Whoever forks it adds tools here.
- The bridge: a small HTTP contract that exposes the stack's tools to other stacks, n8n and MCP. The kit implements it for you; you can also implement it yourself.

```mermaid
flowchart LR
  subgraph Repo[Stack repo]
    Y[komuta.yaml]
    D[Dockerfile]
    P[plugins/ - optional kit]
    R[README + docs]
  end
  Repo -->|fork| F[Your copy]
  F -->|komuta.yaml + code| K[Release on Komuta]
  K <-->|bridge| O[Other stacks, n8n, MCP]
```

## Is the kit required? No.

**No.** The komuta-stack-kit is optional.

- A stack is **deployable on Komuta with only `komuta.yaml` + `Dockerfile`**. `tools/validate_stack.py` additionally expects both READMEs, `LICENSE` and `.env.example`, but it never checks the kit's structure: `stack_kit/` and `plugins/` are optional. Its secret scan still reads every file, kit files included.
- The kit (`stack_kit/`, vendored from komuta-stack-kit) is for projects that want **tools/plugins, bridges, MCP, the confirm flow and optional channel modules (Telegram/webhook)**. You take only the modules you need.
- The shared contract that stacks speak to each other, [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md), **lives in this repo**; the kit follows it. A stack that does not use the kit can implement the same contract itself, or skip the bridge altogether.
- `template/` stays the layout **with** the kit and says so in its README, so a new stack starts with tools, bridge and MCP ready; delete what you do not need.

The minimal layout next to the layout with the kit:

```
Without the kit (minimal)            With the kit (what template/ gives you)
<stack>/                             <stack>/
  komuta.yaml                          komuta.yaml
  Dockerfile                           Dockerfile
  .env.example                         .env.example
  LICENSE                              LICENSE
  README.md  README.tr.md              README.md  README.tr.md
  src/ ... (your own code)             src/app/            core (stack_kit.run())
                                       stack_kit/          vendored kit (do not edit)
                                       plugins/            your tools
                                       tests/  docs/  scripts/  .claude/skills/
                                       CLAUDE.md  AGENTS.md
```

See [ANATOMY.md](ANATOMY.md) for the full list of required and recommended files.

## Why a stack?

| Problem | With a stack |
|---|---|
| "How do I install this?" | Paste one file, see the plan, approve. |
| "Can I change it to suit me?" | Fork it; with the kit add a tool under `plugins/`, without it change your own code. |
| "Can I connect two products?" | They speak the same bridge contract. |
| "Can my secrets leak into the repo?" | No: the secret value does not sit in the manifest, it is entered in the secure form. |

## What it is not

- It is not a package manager; installation is done by Komuta's plan/apply.
- It does not distribute prebuilt images; everything is built from source.
- It does not document Komuta's internals; it describes only the user-facing `komuta.yaml` fields.

## Overview of installation

The Komuta console (`console.komuta.io/stacks/new`) has no URL prefill. "One click" means: paste the contents of the repo's `komuta.yaml` into the **komuta.yaml** box, **Review the plan**, approve, **Publish**. Alternatively hand it to an MCP agent (see [SETUP-WITH-MCP.md](SETUP-WITH-MCP.md)).

Next: [ANATOMY.md](ANATOMY.md).

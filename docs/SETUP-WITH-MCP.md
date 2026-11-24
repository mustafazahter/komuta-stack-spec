English · [Türkçe](tr/SETUP-WITH-MCP.md)

# Install with an MCP agent

An agent connected to Komuta MCP (e.g. Claude Code) can prepare and publish the stack for you. You make the decisions; secrets are never written into chat.

## Flow

```mermaid
sequenceDiagram
  participant S as You
  participant A as MCP agent
  participant K as Komuta
  S->>A: "Install this stack: github.com/<user>/<repo>"
  A->>S: questions: project, package, public/private, auto deploy
  A->>A: writes/reads komuta.yaml
  A->>K: validate and plan
  K-->>A: plan (actions, cost, risks)
  A->>S: shows the plan, asks for approval
  A->>S: one-time secure form link for secrets
  S->>K: enters the secret values in the form
  S->>A: "saved"
  A->>K: apply and watch
```

## Steps

1. Give the agent the repo: *"Install the stack in this repo on Komuta."* The agent finds `komuta.yaml` at the repo root and keeps it unchanged.
2. Answer the questions (each is a separate question): which **project**, which **compute package** (with its price), is the service **public or private**, is **auto deploy** on.
3. The agent has the manifest validated. If there are errors it fixes them or asks you.
4. **Review the plan**: what will be created, the monthly cost, public/persistent resources, risks. A plan is valid for 30 minutes; if the time runs out it is planned again.
5. For prompt secrets the agent gives you a **one-time secure form** link. Enter the values only there; do not write them to the agent, to chat or to the repo. `generate` and `existing` secrets are not asked in the form.
6. Say "saved". At the approval gate the agent shows the summary; it does not apply until you give your **explicit approval**.
7. The agent watches the apply and the service's build/deploy status; at the end it gives the address, the health status and the package information.

## Prerequisites

- Create the project in the console **beforehand** (a stack does not create a project) or allow the agent to create it with your approval.
- Your Git connection and container image registry in Komuta must be ready; the repo must be open to the connection.
- The Dockerfile must exist on the repo branch; the agent does not run git commands or push, you do that.

## Security

- The agent does not ask for secrets in chat and does not write them into the manifest.
- A public service, a paid resource, a persistent disk, adopting an existing resource (Adopt) and security relaxations wait for your explicit answer.
- On error the agent shows the succeeded/failed/blocked resources separately and asks you before retrying.

## Preparing your own stack with an agent

If you want an agent to write `komuta.yaml` from scratch, give it the template (`template/`) and ask: *"Write komuta.yaml following the rules in KOMUTA-YAML.md, then run `python tools/validate_stack.py .`, then pass it through Komuta validation."* The skills in `.claude/skills/` of this repo describe the same steps.

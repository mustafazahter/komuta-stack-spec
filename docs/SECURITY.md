English · [Türkçe](tr/SECURITY.md)

# Security rules

These rules are binding for every stack that will be published. `tools/validate_stack.py` checks most of them automatically.

## 1. No secrets in the repo

A public repo **never** contains: tokens, API keys, passwords, private keys, chat ids, account numbers, personal emails.

- In Komuta a secret is defined with `secrets` and its value never sits in the manifest: `generate` (Komuta generates it), `prompt` (you enter it in the one-time secure form), `existing`.
- `.env.example` is only an example: secrets are **empty** (or `changeme`); the real value goes only into the local `.env`, and `.env` is in `.gitignore`.
- If you need a fake value in the README, tests and examples, make it plainly fake (`example.com`, `0000...`, `changeme`).

If a secret leaks: first **revoke/rotate it**, then clean it out of the git history. Deleting is not enough.

### The sensitive-name rule

A variable whose name reads like a credential (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) counts as sensitive: an inline `value` is forbidden, it is bound with `secrets` + `valueFrom.secret`, and `sensitive: true` is added.

```yaml
# WRONG
- name: BOT_TOKEN
  value: "<real token>"
# RIGHT
- name: BOT_TOKEN
  sensitive: true
  valueFrom:
    secret: bot-token
```

A password/connection string produced by an addon is bound with `valueFrom.addon` and carries `sensitive: true`; it is not made a `prompt` secret.

### Personal values

`ADMIN_CHAT_ID`, `ALLOWED_CHAT_IDS`, account numbers and user names are personal data: leave them empty in the manifest or make them a prompt secret, and leave them empty in `.env.example`.

## 2. Safe by default

| Area | Safe default |
|---|---|
| Products that move money/run transactions | Demo/dry mode by default; live only with an explicit, written acknowledgement (e.g. `LIVE_ACK=I-ACCEPT-THE-RISK`) |
| Addon network | `network.access: private-only` |
| Service access | `network.public: true` only if needed; write the reason in the README |
| Bridge | `BRIDGE_TOKEN` is required; without it an unauthenticated call is not accepted |
| Telegram | While `ALLOWED_CHAT_IDS` is empty only `/id` and `/start` answer |
| Access | A public service + the app's own password/token; unused bridge surfaces closed (sections 4-5) |

## 3. The confirmation rule (two steps)

Every tool that moves money or causes an irreversible side effect is defined with `confirm=True`:

1. The first call returns a **preview** + a single-use `confirm_id` and does nothing.
2. The second call with the `confirm_id` really runs.

Over MCP it is always two steps. On the HTTP bridge an authorized caller can run it in one step with `confirmed:true`; `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP=true` turns that off. Do **not loosen** this protection. Details: [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md).

## 4. Access and security model

**A service's address is public.** Anyone who knows the address of a service with `network.public: true` can send requests to it; do not rely on the address staying "secret". There are two protection layers:

| Layer | Where it is written | Who it applies to |
|---|---|---|
| 1. The app's own identity | App code: the panel password, `BRIDGE_TOKEN`, the `HOOK_SECRET` HMAC | Every request; **required in every stack** |
| 2. Komuta sign-in (optional) | `komuta.yaml` `access` + console/MCP | Selected paths or the whole site |

### What is and is not written in the manifest

`komuta.yaml` takes `access.signIn`, `access.organization`, `access.allowIps`, `access.forwardIdentity` and the per-path `access.paths` (only `signIn: true`) (details: [KOMUTA-YAML.md](KOMUTA-YAML.md#76-access)). These are **not** in the manifest and are set only from the Komuta console/MCP: paths open without sign-in and webhook signatures, pages open only to selected people, person shares, service tokens, private network permissions.

### `signIn: true` locks the whole site

`access.signIn: true` puts **all** paths of the service behind Komuta sign-in. Every client that cannot sign in is left at the door: n8n, an MCP client (Claude Desktop), sites that send webhooks, other stacks. Writing it on a service that has a panel + machine paths leaves it non-functional.

### Which model in which case

| Case | Right model |
|---|---|
| A panel/site used only by people | `access.signIn: true` (the whole site) |
| A service with a panel **and** machine paths (`/bridge`, `/mcp`, `/hook`) | A per-path rule: Komuta sign-in **only on the panel path** (e.g. `/ui`); machine paths are open with their own token/HMAC. Set via console/MCP; **not tried end-to-end in production**. Or Komuta sign-in is not used at all and the panel carries its own password |
| A bot that works outward, like Telegram | Not affected by Komuta protection (there is no incoming request, the bot calls the outside API) |
| In every case | The app's own identity stays on |

**Recommended default:** a public service + the app's own password (if there is a panel, see [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md)) + **unused machine paths closed** (turn off what you want with `BRIDGE_ENABLED=false`, `MCP_ENABLED=false`, `HOOKS_ENABLED=false`). Add Komuta sign-in as an extra layer, per path, if you need it. Bridge paths are never left without a password: `BRIDGE_TOKEN`/`HOOK_SECRET` are required.

### Connecting machines while Komuta sign-in is on

When Komuta sign-in (even per path) closes a path, there are three ways for machines that need to talk over that path. These are features offered by Komuta's access settings (console/MCP); their status:

| Way | What it does | Status |
|---|---|---|
| Open path without sign-in | Exempts specific paths (e.g. `/health`, `/bridge/`, `/mcp`, `/hook/`) from Komuta sign-in; these paths keep their own token/HMAC protection | App side (token/HMAC, 401/404 behavior) **verified** with kit tests and a local run; the rule in Komuta **not tried in production** |
| Komuta service token | Machines (n8n, a script) pass the gate with a service token Komuta gives | Exists as a Komuta feature; **not tried** with our stacks; must be tried in your own version where the client can send the required header |
| Private network permission | Lets specific services in the same Komuta reach each other over the private network | Exists as a Komuta feature; **not tried** |

So the model that can be safely documented today is: **the panel carries its own password, machine paths work with their own token/HMAC, Komuta sign-in is either absent or only for sites open to people.** Not being able to write the per-path rule in the manifest is a gap passed on to the Komuta team (see [KOMUTA-EKIBINE-NOTLAR.md](../../docs/KOMUTA-EKIBINE-NOTLAR.md), in the komuta-stack monorepo).

## 5. The bridge gate (`BridgeGate`)

The core `stack_kit` carries a **bridge gate** that can close the bridge surfaces separately: `/bridge/*`, `/mcp` and `/hook/*`. **A closed surface returns 404** (the same response as an unknown path, before any identity check).

| Env | Meaning |
|---|---|
| `BRIDGE_ENABLED` | turn `/bridge/*` on/off |
| `MCP_ENABLED` | turn `/mcp` on/off |
| `HOOKS_ENABLED` | turn `/hook/*` on/off |
| `DATA_DIR` | Persistent gate state (`bridge-gate.json`, mode 600) |

The order of the starting value: env → persistent state → default (all open, backward compatible). Manage the gate from the command line:

```sh
python -m stack_kit gate status
python -m stack_kit gate disable mcp            # bridge | mcp | hook | all
python -m stack_kit gate enable all
python -m stack_kit gate rotate                 # new bridge token: printed ONLY ONCE
python -m stack_kit gate rotate hook-secret
python -m stack_kit gate revoke token           # token | hook-secret
```

These commands were run and verified on a `template/` copy (after `disable mcp`, `/mcp` 404, `/bridge/manifest` 200). Rules:

- The token is shown **once**; only `sha256(salt:token)` is kept in the file. The old gate token becomes invalid with `rotate`; the env `BRIDGE_TOKEN` stays valid separately.
- Because the hook secret needs the key itself for HMAC, it sits in a file with mode 600 and is never returned in any output.
- If no surface is open and there is no env token, a random token is **not generated**.
- A change made in another process (the CLI) is applied without a restart.
- Management from a panel is with the optional komuta-stack-ui ([OPTIONAL-PANEL.md](OPTIONAL-PANEL.md)).

Contract details: [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md#10-bridge-gate).

## 6. Tools that fetch data from outside

Tools that read URLs cannot reach private/loopback/link-local IPs, nor those addresses after a redirect (SSRF protection), and carry size and time limits.

## 7. Logging

Do not write tokens, the `Authorization` header or chat content to the log. Do not reflect secrets in error messages.

## 8. Before release

1. `python tools/validate_stack.py .` is clean.
2. No secrets in git history (not only the working tree, `git log -p` too).
3. It was tried in Komuta while the repo was private, before making it public.

Full list: [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md).

## Container user and persistent disk (learned from a live trial)

The image of a stack that uses a persistent disk in Komuta must run as **uid/gid 1000 without root** and the disk directory must be owned by 1000 in the image (`useradd --uid 1000`, `chown 1000:1000 /data`, `USER 1000`). Do not start as root and `chown` the disk to another uid while running: the first release works healthily but the next update does not start and the rollout is cancelled (log: `can't create ... .komuta-seed.lock: Permission denied`). A working example: the `komuta-mt5-trader` image and this repo's `template/Dockerfile`.

English · [Türkçe](tr/BRIDGE-CONTRACT.md)

# Bridge contract (protocol v1)

The bridge is a small HTTP contract that exposes a stack's **tools** to other stacks, n8n, scripts and MCP clients (such as Claude Desktop). Every stack that speaks the same contract can be connected to each other. The contract is implemented by `stack_kit` (vendored into the stack; `stack_kit/VENDORED.txt` states the version); the stack author only defines tools. The kit's own reference: komuta-stack-kit `docs/PROTOCOL.md` and `docs/API.md`.

This document is the source of the contract and it lives in this repo (komuta-stack-spec); the optional komuta-stack-kit follows it. A stack can speak the same contract without the kit (see [Is the kit required? No.](WHAT-IS-A-STACK.md#is-the-kit-required-no)).

> The `curl` and signature commands in this document were run against a real stack (`python -m app.main`) brought up from `template/`, and their outputs were verified.

```mermaid
flowchart LR
  A[n8n / script / another stack] -->|POST /bridge/call/ornek.selam| S[Stack]
  C[Claude Desktop / MCP client] -->|POST /mcp| S
  X[External system] -->|POST /hook/ornek + signature| S
  S -->|emit: signed POST| W[WEBHOOKS_OUT addresses]
```

The examples below work with this environment (example values; do not write a real token into your command history):

```sh
BRIDGE_TOKEN=dev-token-change-me-0123456789 HOOK_SECRET=hook-secret-change-me \
HTTP_HOST=127.0.0.1 HTTP_PORT=18766 STACK_NAME=ornek PYTHONPATH=.:src python -m app.main   # in the template/ directory

export STACK=http://127.0.0.1:18766
export BRIDGE_TOKEN=dev-token-change-me-0123456789
export HOOK_SECRET=hook-secret-change-me
```

## 1. Environment variables

| Variable | Required | Meaning |
|---|---|---|
| `BRIDGE_TOKEN` | yes | The bridge identity key. If missing it is generated randomly and written to the log **once**. In Komuta `generate` it with `secrets`. |
| `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP` | no (false) | If `true`, confirmation on the HTTP bridge is also always two steps. |
| `HOOK_SECRET` | no | For the incoming webhook signature. |
| `WEBHOOKS_OUT` | no | Outgoing event addresses: `url\|secret,url2\|secret2`. |
| `WEBHOOKS_OUT_URL[_N]` + `WEBHOOKS_OUT_SECRET[_N]` | no | Split form (N = 2..9); appended to the end of the `WEBHOOKS_OUT` list. URL and secret must be given together. |
| `BRIDGES` | no | Bridges to connect to: `name=url\|token,name2=local`. |
| `BRIDGE_<NAME>_URL` + `BRIDGE_<NAME>_TOKEN` | no | Split form; merges with `BRIDGES`, **the split form wins** for the same name. `BRIDGE_<NAME>_URL=local` is a local registration (no token needed). The bridge name is the lowercase of `<NAME>`. |
| `PLUGINS_DIR` | no (`plugins`) | Plugin folder. |
| `HTTP_HOST`, `HTTP_PORT` | no (`0.0.0.0`, `8080`) | Listen address/port. |

### Why split variables?

Komuta does **not concatenate** env values (no interpolation); `valueFrom.service` gives only a URL/host, `valueFrom.secret` gives only a secret. Combined values such as `name=url|token` and `url|secret` cannot be produced from the manifest. `stack_kit` **reads the two parts directly**; no entrypoint script is needed:

| Split variables | What the kit builds |
|---|---|
| `BRIDGE_<NAME>_URL` + `BRIDGE_<NAME>_TOKEN` | a `name=url\|token` bridge (`BRIDGE_<NAME>_URL=local`: local registration) |
| `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET` (`_2` .. `_9` for several) | a `url\|secret` target |

The URL part is not secret (it can even come from another Stack with `valueFrom.service`); the token/secret part is bound with `secrets`. A half definition (URL present, no token/secret) is not silently skipped; the app fails at startup. Do **not write inline** a combined value with secret content (`WEBHOOKS_OUT`, `BRIDGES`) into `komuta.yaml`.

## 2. Identity

`Authorization: Bearer <BRIDGE_TOKEN>` **or** `X-Bridge-Token: <BRIDGE_TOKEN>`. The comparison is constant-time. The token is **not accepted** in the query string (`?token=`).
Only `GET /health` is open; every other endpoint, including `/bridge/manifest`, is protected. Surfaces can also be closed with the bridge gate (section 10). After many identity failures from one IP in a short time, `429 rate_limited` (+ `Retry-After`) is returned.

```sh
curl -s -o /dev/null -w "%{http_code}\n" "$STACK/bridge/manifest"          # 401
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/manifest"   # 200
```

## 3. Tool definition

```python
from stack_kit import tool

@tool(name, description=None, *, confirm=False, scope="read")   # scope: "read" | "trade" | "admin"
```

- The name is `<stack>.<action>`, lowercase, with a dot: `ornek.selam`, `mt5.buy`. In MCP the dot becomes an underscore (`ornek_selam`).
- The parameter schema is generated from type hints (pydantic). Synchronous tools run in a thread.
- `confirm=True`: money movement / irreversible side effect. It requires two-step confirmation (section 5).
- An error to the user: `raise ToolError("message", code="code")`.

`plugins/ornek.py` in the template: `ornek.selam` (read) and `ornek.gonder` (`confirm=True`).

## 4. Endpoints

### `GET /health`

```sh
curl -s "$STACK/health"
# {"ok":true,"stack":"ornek","version":"0.1.0"}
```

### `GET /bridge/manifest`

```sh
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/manifest"
```

The real response (field names untruncated):

```json
{"protocol":1,"stack":"ornek","version":"0.1.0",
 "tools":[{"name":"ornek.selam","description":"Selam verir / Says hello",
           "input_schema":{"additionalProperties":false,"properties":{"isim":{"default":"dünya","type":"string"}},"type":"object"},
           "confirm":false,"scope":"read"},
          {"name":"ornek.gonder","description":"...","input_schema":{"...":"..."},"confirm":true,"scope":"admin"}],
 "events":[],"commands":[],"hooks":["ornek"],"plugin_errors":[]}
```

`events`, `commands`, `hooks`, `plugin_errors` are informational; a client that does not know them can ignore them. A broken plugin does not take down the others; its error shows up in `plugin_errors`.

### `POST /bridge/call/{name}`

Body: `{"args": {...}, "confirmed": false, "confirm_id": null}` (all optional). Limit: 1 MiB.

```sh
curl -s -X POST "$STACK/bridge/call/ornek.selam" \
  -H "Authorization: Bearer $BRIDGE_TOKEN" -H "Content-Type: application/json" \
  -d '{"args": {"isim": "Ada"}}'
# {"ok":true,"result":{"mesaj":"merhaba Ada"}}
```

| Case | Response | HTTP |
|---|---|---|
| Success | `{"ok": true, "result": ...}` | 200 |
| Confirmation needed | `{"ok": false, "needs_confirmation": true, "confirm_id": "cf_...", "preview": ..., "expires_in": 120}` | 200 |
| Error | `{"ok": false, "error": {"code": "...", "message": "..."}}` | 400/401/404/409/422/429/500/504 |

### `POST /hook/{name}`: incoming webhook

Identity (one is enough): `X-Signature: sha256=<hmac(HOOK_SECRET, raw body)>`; or Bearer/`X-Bridge-Token`; or another stack's outgoing webhook headers (`X-Stack-Timestamp` + `X-Stack-Signature`, key `HOOK_SECRET`). For sources that cannot set headers (TradingView), `body_secret_field` can be chosen in the hook definition. In a plugin it is bound with `@hook("ornek")`. If the identity is wrong, it is 401 whether or not the hook exists.

```sh
body='{"sinyal":"al"}'
sig=$(printf '%s' "$body" | openssl dgst -sha256 -hmac "$HOOK_SECRET" | sed 's/^.* //')
curl -s -X POST "$STACK/hook/ornek" -H "X-Signature: sha256=$sig" -H "Content-Type: application/json" -d "$body"
# {"ok":true,"result":{"alindi":{"sinyal":"al"}}}
```

### `GET /bridge/events?since=<id>&limit=<n>`

An in-memory ring buffer (500 events by default). `since` returns those **after** the given id; keep polling with `last_id`. If the process restarts, the ids start again from 1.

```sh
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/events?since=0&limit=20"
# {"ok":true,"events":[{"id":1,"event":"ornek.selamlandi","ts":1795108697.494,"stack":"ornek","data":{"isim":"Ada"}}],"last_id":1}
```

### `POST /mcp`: MCP (Streamable HTTP, JSON-RPC 2.0)

A single endpoint, POST only; responses are `application/json` (no session/SSE; `GET /mcp` is 405). A Bearer token is required. Methods: `initialize`, `notifications/initialized` (202), `ping`, `tools/list`, `tools/call`. Tool name `.` → `_` (`ornek.gonder` ↔ `ornek_gonder`, `^[a-zA-Z0-9_-]{1,64}$`).

```sh
H=(-H "Authorization: Bearer $BRIDGE_TOKEN" -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')

curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'
# {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18","capabilities":{"tools":{"listChanged":false}},"serverInfo":{"name":"ornek","version":"0.1.0"},"instructions":"..."}}

curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
# {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"ornek_selam","title":"ornek.selam", ... "inputSchema":{...},"annotations":{...}}, ...]}}
```

## 5. The confirm flow

`confirm=True` tools take two steps:

```sh
# Step 1: preview. The tool does NOT run.
curl -s -X POST "$STACK/bridge/call/ornek.gonder" -H "Authorization: Bearer $BRIDGE_TOKEN" \
  -H "Content-Type: application/json" -d '{"args": {"hedef": "ali", "miktar": 5}}'
# {"ok":false,"needs_confirmation":true,"confirm_id":"cf_...","preview":{"tool":"ornek.gonder",...,"args":{"hedef":"ali","miktar":5}},"expires_in":120}

# Step 2: confirm with the same arguments + confirm_id.
curl -s -X POST "$STACK/bridge/call/ornek.gonder" -H "Authorization: Bearer $BRIDGE_TOKEN" \
  -H "Content-Type: application/json" -d '{"args": {"hedef": "ali", "miktar": 5}, "confirm_id": "cf_..."}'
# {"ok":true,"result":{"hedef":"ali","miktar":5,"durum":"tamam"}}

# Do not reuse the same confirm_id:
# {"ok":false,"error":{"code":"confirm_unknown","message":"confirm_id is unknown or was already used"}}
```

- The `confirm_id` is **bound to the tool name + the argument digest**, is **single-use** (a failed attempt burns it too), and is valid for 120 s. Error codes: `confirm_unknown`, `confirm_expired`, `confirm_mismatch`.
- On the HTTP bridge an authorized caller can run it in one step with `"confirmed": true` (`{"args": {"hedef": "veli"}, "confirmed": true}` → `{"ok":true,...}`). `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP=true` turns that off.
- In MCP it is **always two steps**: the first `tools/call` returns the text "CONFIRMATION REQUIRED - the tool was NOT executed" and `_confirm_id`; the second call is made with the same arguments + `"_confirm_id": "cf_..."`. MCP has no `confirmed` shortcut.

```sh
curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"ornek_gonder","arguments":{"hedef":"ali"}}}'
# ... "CONFIRMATION REQUIRED - the tool was NOT executed. ... again with exactly the same arguments plus \"_confirm_id\": \"cf_...\" ..."
```

- In Telegram `needs_confirmation` turns into an inline-button confirmation.

## 6. Events and the outgoing webhook

`emit("ornek.selamlandi", data)` writes the event to the in-memory log and POSTs it to every `WEBHOOKS_OUT` target.

Headers: `X-Stack-Event`, `X-Stack-Timestamp`, `X-Stack-Signature: sha256=<hmac(secret, timestamp + "." + body)>`.
Network errors, 408, 429, 5xx are retried with exponential backoff (at most 5 attempts); other 4xx are final failures. The queue is bounded; if it is full a new event is dropped for the webhook.

Signature verification at the receiver (Python; run and verified against the kit's outgoing webhook):

```python
import hmac, hashlib

def verify(secret: str, timestamp: str, body: bytes, header: str) -> bool:
    expected = "sha256=" + hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header)
```

Node / n8n Code node (the same algorithm; computed with Node and matched to the Python result):

```js
const crypto = require('crypto');
const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(timestamp + '.' + body).digest('hex');
const ok = crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(header));
```

Prevent replay attacks by rejecting old `timestamp` values (e.g. older than 5 minutes). The signature is over the **raw body**. The kit also has the helper `stack_kit.verify_signature(secret, body, timestamp, signature)`.

## 7. The client (calling another stack from a stack)

```python
from stack_kit import Bridges

bridges = Bridges.from_env()                 # BRIDGES and/or BRIDGE_<NAME>_URL + _TOKEN
tools = await bridges.tools()                # all remote/local tools (a "bridge" field in each entry)
res = await bridges.call("ornek.selam", {"isim": "Ada"})   # confirm_id= / confirmed= for confirmation
```

`name=local` / `BRIDGE_<NAME>_URL=local` uses the registration in the same process (a combined service). The remote manifest is cached for 60 s. Network problems are results, not exceptions (`timeout`, `unreachable`, `remote_error`); if two bridges offer the same tool name, `name_conflict`. Verified against a real stack: with `BRIDGE_ORNEK_URL=http://127.0.0.1:18766` + `BRIDGE_ORNEK_TOKEN=...` the `ornek.selam` call returned `{'ok': True, 'result': {'mesaj': 'merhaba Ada'}}`.

## 8. Connecting two stacks in Komuta

The provider service must have `network.public: true`; the consumer takes the address with `valueFrom.service.stack` and enters the token as a prompt secret. The kit reads the split variables directly:

```yaml
- name: BRIDGE_MT5_URL
  valueFrom:
    service:
      stack: mt5-trader
      name: mt5-trader
      property: url
- name: BRIDGE_MT5_TOKEN
  sensitive: true
  valueFrom:
    secret: mt5-bridge-token       # the provider's BRIDGE_TOKEN value, a prompt secret
```

Full example: `examples/iki-stack-kopru.yaml`.

## 9. Telegram infrastructure and the CLI

- Telegram: long polling; the `ALLOWED_CHAT_IDS` allow list (if empty only `/id` and `/start` answer); inline buttons for `needs_confirmation`. Variable: `TELEGRAM_BOT_TOKEN`.
- Kit CLI: `python -m stack_kit tools | call | doctor | new-plugin` (`tools` and `call` were run; `doctor` does not print secret values).

Steps for connecting n8n: `examples/n8n-ile-kopru.md`.

## 10. Bridge gate

The core `BridgeGate` closes three surfaces **separately**: the bridge (`/bridge/*`), MCP (`/mcp`) and the incoming webhook (`/hook/*`). A closed surface returns **404** (the same body as an unknown path, before any identity check); `/health` is always open.

| Env | Surface |
|---|---|
| `BRIDGE_ENABLED` | `/bridge/*` |
| `MCP_ENABLED` | `/mcp` |
| `HOOKS_ENABLED` | `/hook/*` |

```sh
python -m stack_kit gate status
python -m stack_kit gate disable mcp            # bridge | mcp | hook | all
python -m stack_kit gate enable all
python -m stack_kit gate rotate                 # new bridge token, printed ONLY ONCE
python -m stack_kit gate rotate hook-secret
python -m stack_kit gate revoke token           # token | hook-secret
```

The starting value: env, then persistent state (`DATA_DIR/bridge-gate.json`, mode 600), then the default (all open). The gate token is kept only as a digest and shown once; the env `BRIDGE_TOKEN` stays valid separately. It was tried on a stack where after `disable mcp`, `/mcp` returned 404 and `/bridge/manifest` returned 200. Close the surface you do not use; for the model see [SECURITY.md](SECURITY.md#5-the-bridge-gate-bridgegate). Management from a panel is optional: [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md).

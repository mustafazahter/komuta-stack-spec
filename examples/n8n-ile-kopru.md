# Bridge with n8n

Connect a stack to n8n in both directions: n8n calls stack tools over the bridge (HTTP Request node), and the stack pushes signed events to an n8n Webhook node (`WEBHOOKS_OUT`). Secrets are passed as separate parts (`WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`) that the stack reads directly (with the optional `stack_kit`, or with your own code that follows the contract).

Both directions use the same bridge contract ([docs/BRIDGE-CONTRACT.md](../docs/BRIDGE-CONTRACT.md)).

```mermaid
flowchart LR
  N[n8n] -->|HTTP Request: /bridge/call/name| S[Stack]
  S -->|WEBHOOKS_OUT: signed POST| W[n8n Webhook node]
```

## Direction 1: n8n calls a stack tool

1. Add an **HTTP Request** node in n8n.
2. Method `POST`, URL `https://<stack-address>/bridge/call/<tool-name>` (e.g. `.../bridge/call/mt5.price`).
3. Authentication: **Header Auth**; name `Authorization`, value `Bearer <BRIDGE_TOKEN>`. Put the token in an n8n credential, do not write it in plain text into the workflow JSON.
4. Body (JSON): `{"args": {"symbol": "XAUUSD"}}`.
5. For `confirm=True` tools the response returns `needs_confirmation: true`: ask a person/Telegram for approval and, if approved, send a second HTTP Request with **the same arguments + `confirm_id`**. Do not skip the confirmation automatically; do not run money-moving tools from n8n without confirmation.

An authorized caller can send `"confirmed": true` in a single step; use this only in deliberate and safe flows.

## Direction 2: the stack sends an event to n8n

1. Add a **Webhook** node in n8n (HTTP Method `POST`, pick a path, get the **Production URL**).
2. In the stack's `komuta.yaml` provide the two parts:

```yaml
secrets:
  - name: n8n-webhook-secret
    source: prompt            # the signing secret you will use on the n8n side
    required: true
services:
  - name: <service-name>
    # ...
    env:
      - name: WEBHOOKS_OUT_URL
        value: https://<your-n8n-address>/webhook/<path>
      - name: WEBHOOKS_OUT_SECRET
        sensitive: true
        valueFrom:
          secret: n8n-webhook-secret
```

stack_kit reads these two parts directly (`WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`; `_2` .. `_9` for several targets). Because Komuta does not concatenate env values, do not write the `WEBHOOKS_OUT="url|secret"` form in the manifest.

3. In n8n, after the Webhook, verify the signature with a **Code** node:

```js
const crypto = require('crypto');
const secret = $env.WEBHOOK_SECRET;   // give it to n8n as an environment variable; do not write it into the workflow
const h = $input.first().json.headers;
const ts = h['x-stack-timestamp'];
const body = JSON.stringify($input.first().json.body);   // must be identical to the raw body
const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(ts + '.' + body).digest('hex');
if (expected !== h['x-stack-signature']) throw new Error('invalid signature');
return $input.all();
```

> Warning: the signature is computed over the **raw body**. If n8n parses the body and serializes it again, the byte order can change; if that happens, turn on the "Raw Body" option on the Webhook node and use the raw text. This step must be tried in your own n8n version (it was not tried with a live n8n in this repo).

Header names: `X-Stack-Event`, `X-Stack-Timestamp`, `X-Stack-Signature`.

## If you also run n8n on Komuta

If n8n has its own Stack (a public service), the service's address appears in the console after release. `WEBHOOKS_OUT_URL` must be the **full** webhook address (path included); because Komuta does not concatenate env values, `/webhook/<path>` cannot be appended to the `valueFrom.service` address (`url`). So combine n8n's published address and the webhook path by hand and write it as `value:`. (`valueFrom.service.stack` is still only for variables that want **just an address**, like `BRIDGE_<NAME>_URL`.)

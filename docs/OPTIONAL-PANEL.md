English · [Türkçe](tr/OPTIONAL-PANEL.md)

# Optional admin panel (komuta-stack-ui)

The stack core (`stack_kit`) has **no panel**: it has tools, bridge, MCP, webhook and Telegram; it has no HTML/CSS/JS, password or session. Stacks that want to configure things from a browser add a separate, optional package: **komuta-stack-ui** (`stack_ui`, repo folder `stack-ui/`). `stack_ui` depends on `stack_kit`; not the other way round. That is why `template/` ships without a panel. (The kit itself is optional too, see [Is the kit required? No.](WHAT-IS-A-STACK.md#is-the-kit-required-no).)

## What it is for

| Feature | Description |
|---|---|
| Sign-in | The app's own password (first-run setup code + scrypt) or Komuta identity (`x-komuta-identity`) |
| Settings | Schema-based settings (override env), every change is written to the audit log |
| Secrets | A write-only secret store (the panel never shows the value back, only `…last4`) |
| Bridge gate | Turn the `/bridge`, `/mcp`, `/hook` surfaces on/off, show the token and the webhook secret once (the core `BridgeGate`) |
| Design language | Light/dark theme, mobile menu, strict CSP, CSRF |

## When you need it and when you do not

| You need it | You do not |
|---|---|
| A human will change settings (model, limit, mode) from a browser | Everything is done with env/`komuta.yaml` |
| You want the user to enter secrets (API keys) outside code/manifest | Secrets come from Komuta's secure form (`prompt`) |
| An admin will turn the bridge/MCP on and off and rotate the token | The bridge is managed with the CLI: `python -m stack_kit gate ...` |
| Status/audit log should be seen on a screen | Only machines (n8n, MCP, webhook) use it |

Bots that work **outward**, like Telegram, do not need the panel; they work without it.

## How to add it

1. Vendor the kit and the panel into the stack repo (run in the kit repo and the ui repo):

   ```sh
   ../stack-kit/scripts/sync-kit.sh <stack-repo>             # stack_kit/
   ../stack-ui/scripts/sync-ui.sh <stack-repo> --skills       # stack_ui/ + add-ui-page, configure-access skills
   ```

   An existing skill that has diverged is not overwritten; the new version is left next to it as `SKILL.md.ui-new`. In the output you see `stack_ui 1.0.0 -> ...`.
2. Add `cryptography>=42` to `requirements.txt` (for Komuta identity verification).
3. Add the line `COPY stack_ui ./stack_ui` to the Dockerfile.
4. Wire it into the app:

   ```python
   import os
   import uvicorn
   from stack_kit import configure, create_app
   from stack_ui import mount_ui

   configure(name=os.environ.get("STACK_NAME", "stack"), version="0.1.0")
   app = create_app()
   mount_ui(app, title="My stack", default_auth="password")

   if __name__ == "__main__":
       uvicorn.run(app, host=os.environ.get("HTTP_HOST", "0.0.0.0"), port=int(os.environ.get("HTTP_PORT", "8080")))
   ```

   This flow was run and tried on a `template/` copy: `/health` 200, `/ui/` redirected to the first-run setup page (`/ui/setup`), `/bridge/manifest` without credentials returned 401.

## Auth modes (`default_auth` / `UI_AUTH`)

| Mode | When |
|---|---|
| `password` | The app's own password. If there is no `UI_PASSWORD` it is **first-run setup**. Recommended start. |
| `komuta` | A deployment protected by Komuta sign-in (identity forwarding in the console is needed, see [SECURITY.md](SECURITY.md#4-access-and-security-model)) |
| `auto` | A valid Komuta identity if there is one, otherwise the password |
| `off` | Local trial only; requires `UI_ALLOW_INSECURE=1` |

The `UI_AUTH` environment variable always takes precedence over `default_auth`. A wrong configuration (unknown mode, no `cryptography`, `off` without `UI_ALLOW_INSECURE`) **closes** the panel, it never leaves it open.

## Safe defaults

- The panel is closed by default: 403 without identity (komuta) or sign-in/setup (password).
- CSRF + same-host `Origin` check, strict CSP, rate limits, constant-time comparisons.
- Password ≥ 10 characters, stored with scrypt in `DATA_DIR/ui-auth.json` (mode 600); plain text is never stored or logged.
- Give `UI_ALLOWED_HOSTS` the service's public host (the `aud` check for Komuta identity).

## First-run setup code

In password mode, if there is no `UI_PASSWORD`, the service writes a setup code to the log **once** at startup (`Kurulum kodu / setup code ...`). In Komuta: console → service → **Logs**. The code is single-use and changes at every restart; set your password with this code at `/ui/setup`. So that whoever finds the link first cannot take over the panel, only someone who can see the service's log (your Komuta account) knows the code. Set your password right after using the code. If you wish, give your own code with `UI_SETUP_CODE` (it is not written to the log).

If you forgot the password: **I forgot my password** (`/ui/reset`) on the sign-in page writes a single-use reset code to the service log; enter the code and the new password, old sessions are closed.

## Turning protection off (not recommended)

Panel → Access → the current password + the phrase `KORUMAYI KAPAT`. While it is off anyone who knows the link opens the panel; a red banner shows on every page, a log warning is written at every startup, the change goes into the audit log. `UI_FORCE_PROTECTION=1` forbids turning it off altogether. Consider it only on a trusted, closed network.

## Moving from the core (MIGRATION summary)

The admin panel used to be in the kit core (`stack_kit.ui`); it is now in `stack_ui`. Change the old `from stack_kit.ui import mount_ui, ...` imports to `from stack_ui import ...`; the names are the same. The file path `stack_kit/ui_assets/` became `stack_ui/assets/`; the `/ui/_kit/...` URLs did not change. With `UI_AUTH=password` and no `UI_PASSWORD` the panel is no longer closed, it opens first-run setup. Details: komuta-stack-ui `docs/MIGRATION.md`.

## Sources

komuta-stack-ui: `README.md`, `docs/UI.md`, `docs/SECURITY.md`, `docs/MIGRATION.md`. The full access model: [SECURITY.md](SECURITY.md#4-access-and-security-model).

## Do not forget to copy `stack_ui` in the Dockerfile (learned in production)

When you vendor the panel, also add the line `COPY stack_ui ./stack_ui` to the `Dockerfile` (like `stack_kit`). In local tests the repo root is on the Python path, so a missing line is invisible, but the image on Komuta fails to start with `ModuleNotFoundError: No module named 'stack_ui'` and the new version cannot go live (the old version keeps running). Put a small test in every stack that checks the Dockerfile copies the vendored directories (`ai-bot/tests/test_dockerfile_vendor.py` is an example).

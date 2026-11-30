English · [Türkçe](tr/ADAPT-YOUR-PROJECT.md)

# Turn your existing project into a stack

Steps for turning your own project (a bot, an API, a web app) into a stack that others can install and modify from a single file.

```mermaid
flowchart TD
  A[1 Pick a shape] --> B[2 Dockerfile] --> C[3 Health endpoint] --> D[4 Split env and secrets]
  D --> E[5 komuta.yaml] --> F[6 Add plugins/] --> G[7 README + docs] --> H[8 Validate] --> I[9 Try in a private repo] --> J[10 Publish]
```

## 1. Pick a shape

| Project | Shape |
|---|---|
| A single HTTP service | `examples/tek-servis.yaml` |
| Uses a database | `examples/servis-postgres.yaml` |
| Web + background worker | `examples/web-worker.yaml` |
| Scheduled job | `examples/cron-job.yaml` |
| Talks to another stack | `examples/iki-stack-kopru.yaml` |

Easy path: copy the `template/` folder into a new repo and put your own code under `src/`.

```sh
cp -R template/ ../my-stack && cd ../my-stack
```

The template includes the optional `stack_kit/` (see [The kit is optional](WHAT-IS-A-STACK.md#is-the-kit-required-no)). If you only need `komuta.yaml` + `Dockerfile`, delete `stack_kit/`, `plugins/` and the kit lines from the `Dockerfile` and `requirements.txt`; the validator does not look at the kit.

## 2. Dockerfile

- Komuta builds the image **from source** for `linux/amd64`. If a component ships as a prebuilt image, start your Dockerfile `FROM` it and add a thin layer on top. The image must really run the component; describe its scope in the README under "Good to know".
- Run as a non-root user.
- The listen address is `0.0.0.0`; the port is set by one `EXPOSE` and `HTTP_PORT`.
- Persistent data is written under `storage.mountPath` (e.g. `/data`).
- Try it locally: `docker build --platform linux/amd64 -t my-stack .`

## 3. Health endpoint

Add `GET /health` to the app (200 + a small JSON). The probes in `komuta.yaml` call it. For a heavy startup, raise `readiness.initialDelaySeconds` and `liveness.initialDelaySeconds`. For a worker that opens no HTTP, use an `exec` probe (e.g. the existence of a file).

## 4. Split env and secrets

Put every environment variable of the project into one of four buckets:

| Bucket | Example | In `komuta.yaml` |
|---|---|---|
| Non-secret setting | `LOG_LEVEL`, `TZ`, `HTTP_PORT` | `env[].value` (literal) |
| Secret you can generate | `BRIDGE_TOKEN`, `HOOK_SECRET`, a signing key | `secrets: source: generate` + `valueFrom.secret` |
| Secret that comes from outside | Bot token, third-party API key | `secrets: source: prompt` + `valueFrom.secret` |
| Value produced by an addon | database host/password | `valueFrom.addon` |

Rules: values are literal (one value per variable); a sensitive name (`...TOKEN` etc.) is bound with `valueFrom.secret`; an addon password is `sensitive: true`. If you need a combined value, provide the parts as separate variables and combine them in your app; for bridge variables, `stack_kit` reads the split variables directly (`BRIDGE_<NAME>_URL` + `BRIDGE_<NAME>_TOKEN`, `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`).

`.env.example`: a realistic default for the non-secrets, **empty** secrets.

## 5. komuta.yaml

Copy `template/komuta.yaml` or the matching example:

1. The `name`, `target.project`, `target.connections.git`, `services[].source.repository` placeholders do not have to be filled in: leave them and the console asks for them in a dialog when the plan is created ([KOMUTA-YAML.md](KOMUTA-YAML.md#21-placeholders-and-the-consoles-questions)). Still validate before release; placeholders stay in the repo only for what the reader supplies.
2. `compute.plan`: `dz-nano` is free and sized for very light services; `dz-dev` is enough for most services. Heavy work (Wine/MT5 and the like) takes `dz-premium`.
3. `network.public` only if needed.
4. `apply.createMissingProject: false`.

Field-by-field guide: [KOMUTA-YAML.md](KOMUTA-YAML.md).

## 6. Add plugins/ (only if you use the kit)

If you use the optional kit, `plugins/` is the developer area: every `*.py` is loaded at startup. Add an example tool (`ornek.py`) and a README. Tool names are `<stack>.<action>`; anything with side effects or money movement uses `confirm=True`. For the bridge see [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md).

The Dockerfile must copy the `plugins/` folder into the image (it does in the template).

## 7. README and docs

`README.md` (English) + `README.tr.md` (Turkish) following [README-STANDARD.md](README-STANDARD.md). Docs go in `docs/` (English) with Turkish translations in `docs/tr/`: SETUP, DEVELOPER, FAQ. Under "Good to know", write the scope facts and how the reader verifies what you could not try (e.g. "Verify the Docker build with `docker build .`").

## 8. Validate

```sh
python tools/validate_stack.py ../my-stack --allow-placeholders   # if placeholders remain
python tools/validate_stack.py ../my-stack                          # before release: lists every placeholder still left
```

Fix errors with the error table in [KOMUTA-YAML.md](KOMUTA-YAML.md). If you use an agent with Komuta MCP, also have the manifest validated on the server side ([SETUP-WITH-MCP.md](SETUP-WITH-MCP.md)).

## 9. Try in a private repo

Because Komuta builds from source, first open the repo as **private**, publish it in your own account (Review the plan → Publish), and watch until the service is healthy. Then follow [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md).

## 10. Publish

When the checklist is done, make the repo public and present it with [COMMUNITY-VIDEO.md](COMMUNITY-VIDEO.md).

## Common mistakes

| Mistake | Fix |
|---|---|
| Writing a secret into `.env.example` or `komuta.yaml` with a real value | Leave it empty / use `secrets` |
| Writing a map instead of a list | A `- name: ...` list |
| Leaving `createMissingProject` set | Write `false`, create the project in the console |
| One disk for two services | A disk per service, or an addon |
| `http` probe type | `httpGet` |
| Prebuilt image | Dockerfile + build from source |

English · [Türkçe](tr/KOMUTA-YAML.md)

# komuta.yaml writing guide

This document describes only the user-facing `komuta.yaml` fields. Every rule: what it says, a wrong example, a right example.
Complete working examples are under `examples/`; use `tools/validate_stack.py` for a pre-check.

Contents: [Root](#1-root) · [target](#2-target) · [apply](#3-apply) · [secrets](#4-secrets) · [addons](#5-addons) ·
[uses](#6-uses) · [services](#7-services) · [domains](#8-domains) · [Error table](#9-error-code--fix-table) · [What cannot be expressed](#10-what-cannot-be-expressed-right-now)

The console does not check the YAML by itself; the server validates and plans, and the issues found (`issues`) appear in the side panel.
Only an **Error** blocks the plan; Warning and Info do not. The file name is `.yaml`/`.yml`, at most 1 MiB, and it cannot be empty.

## 1. Root

The root is a flat map: `version: 1` and `name:` sit at the top. There is no `stack:` wrapper.

```yaml
version: 1
name: ornek-stack
target: {...}
apply: {...}
secrets: [...]
addons: [...]
uses: {addons: [...]}
services: [...]
domains: [...]
```

Allowed root keys: `version name target apply secrets addons uses services domains`. Anything more is an "unknown field" error.
There must be a single YAML document: a second document with `---`, `&anchor`/`*alias`, `!!tag` and duplicate keys are rejected.

**Critical rule: `secrets`, `addons`, `services`, `domains` are LISTS, not maps.**

```yaml
# WRONG: a map by name
secrets:
  bridge-token:
    source: generate

# RIGHT: every entry carries its own name field
secrets:
  - name: bridge-token
    source: generate
```

The same holds for `env`, `ports`, `storage`.

## 2. target

| Field | Required | Description |
|---|---|---|
| `project` | yes | The name of a project **already created** in the console. A stack does not create a project. |
| `region` | yes | Region name, e.g. `Germany-East`. |
| `deploymentTarget` | no | `paas` |
| `connections.git` | yes | The **name** of the Git connection in Komuta (not the repo URL). It is specific to the user. |
| `connections.registry` | yes | The name of the container image registry where the built image is stored (`komuta` in most accounts). |
| `envGroup` | no | Only if you picked an env group yourself. |

Every reference is a **name** (project, region, connection, plan, addon, service, secret). A platform GUID cannot be written anywhere.

```yaml
# WRONG
target:
  project: 3a24ba41-2958-e941-1aae-da3f50af1abd   # GUID is forbidden

# RIGHT
target:
  project: my-project
  region: Germany-East
  connections:
    git: my-github-connection
    registry: komuta
```

In a repo that someone else will use, `project` and `connections.git` are placeholders (`<project-name>`) or are not written at all: everyone's own name is different, and the console asks for them (see 2.1).

### 2.1 Placeholders and the console's questions

You do not have to fill in a shared stack's own values by hand. Whether you paste, upload or type a `komuta.yaml` in the console, **Create plan** first asks for the values the YAML leaves open, in a dialog titled "Choose where this Stack goes" (Turkish console: "Stack'in nereye kurulacağını seç"). The answers are written into the YAML before the plan is created, and the editor shows the text that was planned. Nothing runs until you approve the plan. So a published stack does not have to write a project or connection name: keep placeholders, or leave `target` values out.

| In the YAML | The console asks | Becomes |
|---|---|---|
| `<name>` under `target.project` | A project picker. The project is always the reader's choice; a stack never creates a project. | The chosen project |
| `<name>` under `target.connections.git` | A Git connection picker | The chosen Git connection |
| `<name>` under `target.connections.registry` | A container registry connection picker | The chosen registry connection |
| `<name>` anywhere else | Free text. If left blank, the placeholder stays as it is. | The text you typed |
| `<name>` inside `services[].source.repository` (e.g. `https://github.com/<user>/<repo>.git`) | One repo, picked from the Git connection's repo list. Services that share the same repo share one choice; an exact match in the list is selected automatically; if Komuta cannot list the repos, type the URL. | The chosen repo |
| `target.project` not written | Always asked | Added under `target` |
| `target.connections.git` / `.registry` not written | Asked only when some service is built from source (a service whose `build.strategy` is not `image`) | Added under `target` |

If the account has only one Git or one registry connection, it is filled in automatically.

What the console treats as a placeholder:

- `<`, then a letter, then letters, digits, spaces, `_`, `.` or `-` (at most 63 characters), then `>`. ASCII letters only.
- Content with a Turkish letter (ı, ş, ğ ...), a `/`, or a leading digit is **not** a placeholder: the console does not ask for it.
- Placeholders in a full comment line (starting with `#`) are not asked. But a `<name>` in a comment at the **end of a value line** (`value: x  # /hook/<name>`) is asked by mistake: do not use `<...>` in value-line comments.
- Lines inside a `|` or `>` block text count as text, not keys; placeholders there are asked as plain values (free text).

Also in the console:

- The plan review shows the spending limit and the cost per resource.
- After a successful apply the console shows the "Setup notes" and outputs (see [7.6.1](#761-notes-and-outputs)).
- A secret Komuta generated (`source: generate`) can be shown once from the Stack page.
- A Stack can be deleted from the Stack page.

Install link for a README: [README-STANDARD.md](README-STANDARD.md).

## 3. apply

```yaml
apply:
  prune: false
  createMissingProject: false
  maxParallel: 3
```

- **Always write `createMissingProject: false` explicitly.** The default is `true` and the plan produces a "create the project" step; but apply has no project-creating adapter, so the run falls at that step and everything else is blocked. Use `false` so that if the project is missing it stops with a clean error at the plan stage.
- `prune: false` turns off the automatic deletion of managed resources that were removed from the manifest.
- `maxParallel`: the number of steps applied at the same time.

```yaml
# WRONG: if the project is missing it blows up mid-run
apply:
  createMissingProject: true

# RIGHT
apply:
  createMissingProject: false
```

## 4. secrets

A secret **value** never sits in the manifest. Only how it will be provided is written.

| `source` | Meaning | Extra field |
|---|---|---|
| `generate` | Komuta generates it randomly and stores it. You do not enter it in the form. | `length` (e.g. 48) |
| `prompt` | Before apply, **you** enter it in a one-time secure form (`/stacks/secrets/...`). | `required: true` |
| `existing` | A secret previously stored in Komuta. Not entered in the form. | |

```yaml
secrets:
  - name: bridge-token
    source: generate
    length: 48
  - name: bot-token
    source: prompt
    required: true
```

Secrets appear under the name **Secret** (not translated). Do not use `existing` to copy another Stack's secret value; every new Stack enters its own prompt secrets fresh.

You bind a secret to a service with `env[].valueFrom.secret` (see [env](#79-env)).

## 5. addons

Managed data services: `postgres`, `valkey`, `rabbitmq` (no OpenSearch yet).

```yaml
addons:
  - name: ornek-db
    type: postgres
    plan: postgres-512m
    network:
      access: private-only
```

- `plan`: the catalog name. PostgreSQL: `postgres-512m` (≈6.51 USD/month), `postgres-1g`, `postgres-2g` (≈22.49), `postgres-4g`...; Valkey: `valkey-1g` (≈11.71), `valkey-2g`... For the current list and prices see the console's plan screen.
- `network.access`: `private-only` (the safe default), `public`. A public database is a deliberate decision; do not open it just to get around a placement mistake.
- Addon fields apply at creation. Changing an existing addon from the manifest means deleting and recreating it (the data goes); a plan change is made from the addon's own screen.
- Bind the values the addon produces (host, password...) with **`valueFrom.addon`**; do not make them a `prompt` secret (see [7.9](#79-env)).

## 6. uses

Only to **connect to** an existing addon owned by another Stack (or a shared one in the account). The entry carries only `name` and `type`.

```yaml
uses:
  addons:
    - name: ortak-db
      type: postgres
```

The same name cannot be under both `addons` and `uses.addons`. The connecting service gets the addon's **existing** connection details (the same user/password/database); while it is in use the addon cannot be deleted and the credentials cannot be rotated. Make sure this capability is open on the target; if it is closed the plan gives `CAPABILITY_NOT_AVAILABLE`.

## 7. services

Every service is a list entry. The sub-headings below follow in order.

### 7.1 workload

`workload: service | job | cronjob`. Always write it explicitly. A background worker is also a `service`; you just do not give `ports` and `network.public`.

### 7.2 source

```yaml
source:
  repository: https://github.com/<user>/<repo>.git
  branch: main
  root: api            # optional: a subfolder inside the repo
```

### 7.3 build

```yaml
build:
  strategy: dockerfile
  dockerfile: Dockerfile
  context: .
```

Only `strategy: dockerfile` exists; the image is built **from source** and only `linux/amd64` is produced. There is no prebuilt (published) image strategy.

```yaml
# WRONG: a prebuilt image
build:
  strategy: image
  image: nginx:latest

# RIGHT: from source with a thin Dockerfile
build:
  strategy: dockerfile
  dockerfile: Dockerfile
```

A component distributed only as a prebuilt image cannot enter this Stack; say so plainly, do not make up a fake wrapper Dockerfile.

### 7.4 compute

```yaml
compute:
  plan: dz-dev          # package NAME
  replicas:             # service only
    mode: autoscale     # fixed (count) or autoscale (min, max, cpuTargetPercent, memoryTargetPercent)
    min: 1
    max: 3
```

| Package | CPU / RAM | Monthly |
|---|---|---|
| `dz-nano` | 0.1 / 256 Mi | free |
| `dz-dev` | 0.5 / 1 Gi | 9 USD |
| `dz-standard` | 1 / 2 Gi | 18 USD |
| `dz-premium` | 2 / 4 Gi | 36 USD |

```yaml
# WRONG
compute:
  package: dz-dev

# RIGHT
compute:
  plan: dz-dev
```

If `replicas` is not given a single replica runs. `1 <= min <= max` must hold. `replicas` is forbidden on job/cronjob.

### 7.5 ports and network

```yaml
ports:
  - name: http
    containerPort: 8080
    primary: true
network:
  public: true
```

- `ports` is a list. With more than one port exactly one is `primary: true`.
- `network.public: true` opens the service to the internet; always a deliberate decision. A service made public needs at least one port.
- The address of a private (non-public) service is written **literally** into another service; `valueFrom.service` binds only to public services.

### 7.6 access

```yaml
access:
  signIn: false                   # false: the site is open; true: Komuta sign-in is required for the WHOLE site
  forwardIdentity: true           # forward the identity of whoever signed in to the app
  paths:                          # only these paths require Komuta sign-in
    - path: /ui
      signIn: true
  # organization: false           # true (default) = everyone in the organization; false = only you
  # allowIps: ["203.0.113.0/24"]  # only these public addresses
```

- Only for a `network.public: true` service; forbidden on job/cronjob. `allowIps`: a public IPv4/IPv6 address or a CIDR with no host bits; private/loopback/documentation ranges are rejected (`ACCESS_ALLOW_IP_NOT_PUBLIC`). If `signIn` and `allowIps` are written together both are required.
- **Per-path protection (recommended).** Leave `signIn: false` and lock only the panel path with `paths`; machine paths such as `/health`, `/bridge/`, `/mcp`, `/hook/`, `/channels/` stay open and carry their own token/signature protection. When the whole site is `signIn: true` a path entry is redundant (`ACCESS_PATH_REDUNDANT`). `organization` and `forwardIdentity` require sign-in on the site or on a path.
- If `paths` or `forwardIdentity` is not written, the console manages them; `paths` written for the first time are rejected as `ACCESS_DRIFT` if they differ from the path rules in the console.
- Not writing the block at all leaves the protection decision to the console and the organization's default; with `signIn: false` and no `allowIps`: the service is explicitly open to everyone.
- Protection is applied when a new service is created; it is not applied when adopting an existing service (Adopt), adopt first and write it in the next version. On an existing service only an `access` change is applied in place.

**Not in the manifest**, set only from the console/MCP: paths open without sign-in and webhook signatures, pages open only to selected people, person/organization shares, service tokens for machines, private network permissions.

### 7.6.1 notes and outputs

```yaml
notes: |
  Add /ui/ to the end of the service address to reach the panel.
outputs:
  - label: Panel
    value: "{{services.web.url}}ui/"
```

When a release finishes successfully the console shows these under "Setup notes". Plain text; do not put secrets. `notes` is at most 4000 characters; `outputs` at most 20 entries (`label` ≤ 80, `value` ≤ 500). Only the `{{services.<name>.url}}` and `{{services.<name>.host}}` placeholders exist; the service must be in this manifest and `network.public: true`.

> **Warning: `signIn: true` locks the WHOLE site.** n8n, an MCP client (Claude Desktop), sites that send webhooks and other stacks are left at the door. Do not write it on a service that has a panel + machine paths (`/bridge`, `/mcp`, `/hook`). The right model: a per-path rule (Komuta sign-in only on the panel path; machine paths open with their own token/HMAC; set via console/MCP, **not tried in production**) or the app's own password. Bots that work outward, like Telegram, are not affected by this protection. The full model, the ways to connect machines and which of them were verified: [SECURITY.md](SECURITY.md#4-access-and-security-model).

```yaml
# WRONG: a service that receives webhooks and talks to n8n/MCP
access:
  signIn: true

# RIGHT: do not write access; the app's own identity (BRIDGE_TOKEN, HOOK_SECRET, panel password) protects
```

### 7.7 storage

```yaml
storage:
  - name: ornek-data
    mountPath: /data
    plan: Free
```

- Plans (the display name in the catalog): `Free` (1 GB, free), `Small` (10 GB), `Medium` (50 GB), `Large` (200 GB). Working manifests such as tradegram use this display name.
- Storage is **per service**. Two services cannot share a disk; declare separate disks (each at its own path) or keep shared data in an addon.
- `storage` is forbidden on job/cronjob.

```yaml
# WRONG: the same disk on two services
services:
  - name: web
    storage: [{name: shared, mountPath: /d, plan: Free}]
  - name: worker
    storage: [{name: shared, mountPath: /d, plan: Free}]

# RIGHT: a separate disk per service (or keep the data in the database)
```

### 7.8 health

```yaml
health:
  readiness:
    type: httpGet
    path: /health
    port: 8080
  liveness:
    type: exec
    command: ["curl", "-fsS", "http://127.0.0.1:8080/health"]
  startup:
    type: tcpSocket
    port: 8080
```

- Keys: `readiness`, `liveness`, `startup`. `type`: `httpGet`, `tcpSocket`, `exec` (**not `http`**).
- `httpGet`: both `path` **and** `port` are required. `tcpSocket`: `port`. `exec`: a `command` list.
- Optional: `initialDelaySeconds`, `periodSeconds`, `timeoutSeconds`, `successThreshold`, `failureThreshold`, `scheme`, `enabled`.
- Forbidden on job/cronjob.

```yaml
# WRONG                       # RIGHT
readiness:                    readiness:
  type: http                    type: httpGet
  port: 8080                    path: /health
                                port: 8080
```

### 7.9 env

```yaml
env:
  - name: LOG_LEVEL            # plain value
    value: info
  - name: BRIDGE_TOKEN         # secret
    sensitive: true
    valueFrom:
      secret: bridge-token
  - name: DB_HOST              # addon value
    valueFrom:
      addon:
        name: ornek-db
        property: host
  - name: WEB_URL              # another service's address
    valueFrom:
      service:
        name: web
        property: url
```

Rules:

1. `env` is a **list**. Entry: `name` + (`value` **or** `valueFrom`). Both together is an error.
2. Values are **literal**: no interpolation, concatenation or templating. If you need a combined address (`redis://user:pass@host:6379/0`), bind the parts separately and combine them inside the app. For bridge variables `stack_kit` reads the split variables directly (`BRIDGE_<NAME>_URL` + `BRIDGE_<NAME>_TOKEN`, `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`).
3. **The sensitive-name rule:** a variable whose name reads like a credential (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) **cannot carry an inline `value`**; it is bound with `secrets` + `valueFrom.secret`. Even a "publishable key" embedded in a frontend cannot be expressed in a Stack if it is written with these names; change the name or state plainly that this is not available.
4. An addon `password` or `connectionString` binding requires **`sensitive: true`**. `host/port/user/database` do not.
5. `valueFrom.addon`: `{name, property, endpoint, database}`. `property`: `host port database user password connectionString caCert`. `endpoint`: `private` (default) or `public`. The `connectionString` format is decided by Komuta, do not rely on the format; bind the parts and combine them in the app. A value the addon produces is **never** made a `prompt` secret.
6. `valueFrom.service`: `{name, property: url|host}`. The target service must be `network.public: true`. Another Stack's service: `{stack, name, property}`; that the Stack exists, runs the service and that it is public is checked in the plan.
7. `buildTime: true` also gives the value to the image build (what bundlers embed, like `NEXT_PUBLIC_*`, `VITE_*`). Only non-secret values are allowed.

```yaml
# WRONG: a sensitive name + an inline value
- name: OPENAI_API_KEY
  value: abc123

# RIGHT
secrets:
  - name: openai-api-key
    source: prompt
    required: true
...
- name: OPENAI_API_KEY
  sensitive: true
  valueFrom:
    secret: openai-api-key
```

```yaml
# WRONG: an addon password without sensitive
- name: DB_PASSWORD
  valueFrom: {addon: {name: ornek-db, property: password}}

# RIGHT
- name: DB_PASSWORD
  sensitive: true
  valueFrom: {addon: {name: ornek-db, property: password}}
```

### 7.10 autoDeploy

```yaml
autoDeploy:
  enabled: true
```

Rebuild and deploy on a push to the branch. It can also be given for job/cronjob. The wait-time and commit-message-skip fields are currently rejected in the plan.

### 7.11 Job and CronJob

A job/cronjob receives no traffic and does not scale replicas. That is why these are **forbidden**: `storage`, `health`, `ports`, `compute.replicas`, `rollout`, `network.public: true`, routes, `access`.

```yaml
- name: nightly-cleanup
  workload: cronjob
  source: {...}
  build: {...}
  compute: {plan: dz-nano}
  schedule:
    cron: "0 3 * * *"          # REQUIRED for cronjob
    timeZone: Europe/Istanbul
  execution:
    restartPolicy: OnFailure   # or Never
    backoffLimit: 2
    command: ["python"]
    args: ["-m", "app.temizlik"]
```

- `schedule` only on a cronjob, `execution` only on a job/cronjob. `schedule.concurrencyPolicy` is currently rejected in the plan (do not use it).

## 8. domains

```yaml
domains:
  - hostname: app.example.com
    service: web
```

The target service must be `network.public: true`. After release the console tells you the DNS records. Instead of writing the domain in the manifest you can also add it from the console after release.

## 9. Error code → fix table

The console side panel shows `path` + `code` + `message`. The first 14 codes below were observed in Komuta MCP validation; the rest were taken from the manifest reference Komuta published. `tools/validate_stack.py` produces most of the same codes locally.

| Code | Meaning | Fix |
|---|---|---|
| `UNKNOWN_OR_INVALID_FIELD` | Unknown field or wrong type; the message has the line/column. Writing a map instead of a list also gives this. | Change the field on the given line to the name in this guide; check list vs map. |
| `HTTP_PROBE_TARGET_REQUIRED` | No `path` or `port` on an `httpGet` probe. | Write both. |
| `PROBE_TYPE_INVALID` | `type` is invalid (`http` was written). | `httpGet`, `tcpSocket` or `exec`. |
| `SECRET_VALUE_NOT_ALLOWED` | An inline `value` on a sensitive-named variable. | `secrets` + `valueFrom.secret`. |
| `ADDON_REFERENCE_NOT_FOUND` | `valueFrom.addon.name` is undefined. | Define/fix the name under `addons` or `uses.addons`. |
| `ADDON_PASSWORD_MUST_BE_SENSITIVE` | An addon password/connectionString without `sensitive: true`. | Add `sensitive: true`. |
| `SECRET_REFERENCE_NOT_FOUND` | `valueFrom.secret` points to an undefined secret. | Add it to the `secrets` list or fix the name. |
| `ENV_VALUE_CONFLICT` | `value` and `valueFrom` together. | Delete one. |
| `STORAGE_WORKLOAD_UNSUPPORTED` | `storage` on a job/cronjob. | Delete it; if you need persistent data use a service or an addon. |
| `HEALTH_WORKLOAD_UNSUPPORTED` | `health` on a job/cronjob. | Delete it. |
| `PORTS_WORKLOAD_UNSUPPORTED` | `ports` on a job/cronjob. | Delete it. |
| `REPLICAS_WORKLOAD_UNSUPPORTED` | `compute.replicas` on a job/cronjob. | Delete it. |
| `PUBLIC_NETWORK_WORKLOAD_UNSUPPORTED` | `network.public: true` on a job/cronjob. | Delete it. |
| `SCHEDULE_REQUIRED` | No `schedule.cron` on a cronjob. | `schedule: {cron: "0 3 * * *"}`. |
| `ROLLOUT_WORKLOAD_UNSUPPORTED` | `rollout` on a job/cronjob. | Delete it. |
| `SERVICE_REFERENCE_NOT_PUBLIC` | `valueFrom.service` to a non-public service. | Make the target `network.public: true` or write the address literally. |
| `SERVICE_REFERENCE_STACK_NOT_FOUND` | There is no Stack with the name in `valueFrom.service.stack`. | Publish that Stack first / fix the name. |
| `SERVICE_REFERENCE_NOT_FOUND` | That Stack does not run that service. | Fix the service name. |
| `DOMAIN_REQUIRES_PUBLIC_SERVICE` | A domain on a non-public service. | `network.public: true`. |
| `REPLICAS_MODE_INVALID` / `REPLICAS_RANGE_INVALID` | `mode` or `1 <= min <= max` is wrong. | `fixed`+`count` or `autoscale`+`min`+`max`. |
| `BUILD_TIME_SECRET_NOT_ALLOWED` | A secret value as `buildTime`. | Leave it runtime only. |
| `BUILD_TIME_PREFIX_NOT_STAGED` (warning) | A name like `NEXT_PUBLIC_*` is runtime-only. | If it is not secret, `buildTime: true`. |
| `ACCESS_ALLOW_IP_NOT_PUBLIC` | `allowIps` is a private/local range. | A public IPv4/IPv6 or a CIDR with no host bits. |
| `CAPABILITY_NOT_AVAILABLE` | The field parses but is closed on the target (plan stage). | Remove the field or wait for platform support. |
| `OWNERSHIP_CONFLICT` | Another Stack manages the addon. | Only connect with `uses.addons` or create your own addon. |
| `ProjectNotFound` (plan) | `target.project` is not in the console. | Create the project in the console, write its name. |

"Clean validation" alone is not a green light: duplicate names, unresolved references, dependency cycles, resource limits and capability availability are decided at the plan stage.

## 10. What cannot be expressed right now

| Request | Status |
|---|---|
| Creating a project | A stack cannot; open the project in the console. |
| A component with a prebuilt image | Not available; build from source with a Dockerfile. |
| One disk for two services | Not available; the disk is per service. |
| Your own database/identity in another Stack's addon | Not available; only `uses.addons` the existing identity, or an extra database the addon owner opened. |
| Changing an existing addon from the manifest | Requires delete and recreate (the data goes). |
| Addon backup, observability (SLO/alarm/dashboard), `cooldownSeconds`, job `concurrencyPolicy` | Parses, `CAPABILITY_NOT_AVAILABLE` in the plan. |

Source: the target's live capability list can change this table; the capability list and the plan always win.

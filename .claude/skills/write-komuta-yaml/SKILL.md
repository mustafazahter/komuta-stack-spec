---
name: write-komuta-yaml
description: Write or fix a komuta.yaml (Komuta Stack v1 manifest) so it passes local and server validation. Use for "write komuta.yaml", "manifest error", "fix komuta.yaml".
---

# write-komuta-yaml

One job: write or fix a `komuta.yaml` that follows the rules and has no secrets.

1. Rules: `docs/KOMUTA-YAML.md`. Starting point `examples/*.yaml` (copy the closest one).
2. Core rules: the root is a flat `version: 1`; `secrets`/`addons`/`services`/`domains`/`env`/`ports`/`storage` are **lists**; `compute.plan` is a package name; `health.*.type` is `httpGet|tcpSocket|exec` (`path` and `port` on httpGet); an inline `value` is forbidden on a sensitive-named env; an addon `password`/`connectionString` is `sensitive: true`; `apply.createMissingProject: false`; no prebuilt images; `storage`, `health`, `ports`, `compute.replicas`, `rollout`, `network.public` are forbidden on job/cronjob, and cronjob needs `schedule.cron`.
3. Local check (`--allow-placeholders` if placeholders remain):
   ```sh
   python tools/validate_stack.py komuta.yaml --allow-placeholders
   ```
4. If Komuta MCP is connected, also have the manifest validated on the server; never write secrets into the manifest or chat.
5. The fix for an error code: `docs/KOMUTA-YAML.md` section 9.

Rule: do not make up values (the project name and Git connection name are specific to the user); if you do not know them, leave a placeholder.

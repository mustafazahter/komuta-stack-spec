English · [Türkçe](tr/FAQ.md)

# Frequently asked questions

**How does one-click install work?**
Copy `komuta.yaml`, paste it, approve the plan. Open `console.komuta.io/stacks/new` and paste the contents of the repo's `komuta.yaml` into the **komuta.yaml** box; a public repo can also offer an install link, `https://console.komuta.io/stacks/new?template=<GitHub file link>`, which opens the console with its `komuta.yaml` already loaded. Then **Create plan**, answer the "Choose where this Stack goes" dialog (project, connections, repo), review the plan, **Publish**. Nothing runs until you approve the plan. You do not have to fill in the placeholders first. You can also hand it to an MCP agent.

**Where does the project come from?**
Create it in the console; the "Choose where this Stack goes" dialog then lets you pick it (or write its name into `target.project`). Keep `apply.createMissingProject: false`.

**What is `target.connections.git`?**
The **name** of the Git connection in Komuta (not the repo URL), shown under Connections in the console. Everyone has their own name.

**How do I enter secrets?**
`prompt` secrets are entered in the one-time secure form Komuta gives you after you approve the plan. `generate` is produced by Komuta, `existing` is an existing secret; neither is asked in the form. Never write a secret into chat, the repo or `komuta.yaml`.

**Can I use a prebuilt image?**
Yes, as the base of your own Dockerfile: write `FROM <image>` and add what you need on top. Komuta builds every stack from source with a Dockerfile.

**How do two services share data?**
Keep shared data in an addon (a database). Storage is per service, so each service gets its own disk.

**How much does it cost?**
Packages (monthly, approximate): `dz-nano` free, `dz-dev` 9 USD, `dz-standard` 18 USD, `dz-premium` 36 USD; disk `Free` (1 GB) free, `Small` (10 GB) about 2 USD; PostgreSQL `postgres-512m` ≈6.51 USD. The exact amount is shown by the **Review the plan** screen.

**Can I attach my own domain?**
Yes: `domains` in the manifest (`hostname` + `service`, the service must be public) or from the console after publishing.

**How do I connect two stacks?**
Publish the provider as public; in the consumer take the address with `valueFrom.service.stack` and make the token a prompt secret. See [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md) and `examples/iki-stack-kopru.yaml`.

**How do I update a stack?**
Push the code/plugin; if `autoDeploy` is on it redeploys. For manifest changes, **Review the plan** → **Publish** again. The plan tells you which changes need more than an in-place update (e.g. changing an existing addon).

**How do I remove a stack?**
From the Komuta console. Deleting an addon or a disk deletes the data; back up before deleting.

**My `komuta.yaml` is rejected in validation.**
Look at the error table in [KOMUTA-YAML.md](KOMUTA-YAML.md) and run `python tools/validate_stack.py .`.

**Is the komuta-stack-kit optional?**
Yes. A stack is deployable on Komuta with only `komuta.yaml` + `Dockerfile`; the validator does not check the kit's structure (it also expects both READMEs, `LICENSE` and `.env.example`). The kit is for projects that want tools/plugins, bridges, MCP, the confirm flow or the optional channel modules, and you take only the modules you need. See [The kit is optional](WHAT-IS-A-STACK.md#is-the-kit-required-no)

**Is the panel (admin interface) optional?**
Yes. The panel is the optional komuta-stack-ui package, added on top of the core `stack_kit`. When it is needed and how to add it: [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md).

**I wrote `access.signIn: true` and n8n/MCP cannot connect.**
`signIn: true` puts the whole site behind Komuta sign-in, which machine clients cannot pass. Remove it and let machine paths use their own token/HMAC, with the panel on its own password (or a per-path rule): [SECURITY.md](SECURITY.md#4-access-and-security-model).

**How does `validate_stack.py` relate to Komuta's validation?**
It is a local pre-check; the server-side validation and the plan step have the final word.

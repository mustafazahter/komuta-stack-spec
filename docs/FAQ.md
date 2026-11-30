English · [Türkçe](tr/FAQ.md)

# Frequently asked questions

**Is "one click" really one click?**
Not quite; the honest version: a repo can offer an install link, `https://console.komuta.io/stacks/new?template=<GitHub file link>`, which opens the console with its `komuta.yaml` loaded into the editor (public GitHub files only). Or you paste the contents of the repo's `komuta.yaml` into the **komuta.yaml** box on the `console.komuta.io/stacks/new` page. Either way: **Create plan**, answer the "Choose where this Stack goes" dialog (project, connections, repo), review the plan, **Publish**. Nothing runs until you approve the plan. You do not have to fill in the placeholders first. Or you hand it to an MCP agent.

**What if the project does not exist?**
A stack cannot create a project. Create the project in the console and write its name into `target.project`. Keep `apply.createMissingProject: false`.

**What is `target.connections.git`?**
The **name** of the Git connection in Komuta (not the repo URL), shown under Connections in the console. Everyone has their own name.

**How do I enter secrets?**
`prompt` secrets are entered in the one-time secure form Komuta gives you after you approve the plan. `generate` is produced by Komuta, `existing` is an existing secret; neither is asked in the form. Never write a secret into chat, the repo or `komuta.yaml`.

**Why can I not use a prebuilt image?**
Komuta currently only builds from source with a Dockerfile; there is no prebuilt-image strategy. If you need a prebuilt image, use it with `FROM` in your own Dockerfile.

**Can two services share a disk?**
No. Storage is per service. Keep shared data in an addon (a database).

**How much does it cost?**
Packages (monthly, approximate): `dz-nano` free, `dz-dev` 9 USD, `dz-standard` 18 USD, `dz-premium` 36 USD; disk `Free` (1 GB) free, `Small` (10 GB) about 2 USD; PostgreSQL `postgres-512m` ≈6.51 USD. The exact amount is shown by the **Review the plan** screen.

**Can I attach my own domain?**
Yes: `domains` in the manifest (`hostname` + `service`, the service must be public) or from the console after publishing.

**How do I connect two stacks?**
Publish the provider as public; in the consumer take the address with `valueFrom.service.stack` and make the token a prompt secret. See [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md) and `examples/iki-stack-kopru.yaml`.

**How do I update a stack?**
Push the code/plugin; if `autoDeploy` is on it redeploys. For manifest changes, **Review the plan** → **Publish** again. Some changes cannot be applied in place (e.g. changing an existing addon); the plan says so.

**How do I remove a stack?**
From the Komuta console. Deleting an addon or a disk deletes the data; back up before deleting.

**My `komuta.yaml` is rejected in validation.**
Look at the error table in [KOMUTA-YAML.md](KOMUTA-YAML.md) and run `python tools/validate_stack.py .`.

**Is the komuta-stack-kit required?**
No. A stack is deployable on Komuta with only `komuta.yaml` + `Dockerfile`; the validator does not check the kit's structure (it also expects both READMEs, `LICENSE` and `.env.example`). The kit is for projects that want tools/plugins, bridges, MCP, the confirm flow or the optional channel modules, and you take only the modules you need. See [Is the kit required? No.](WHAT-IS-A-STACK.md#is-the-kit-required-no)

**Is the panel (admin interface) required?**
No. The core `stack_kit` has no panel; the panel is the optional komuta-stack-ui package. When it is needed and how to add it: [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md).

**I wrote `access.signIn: true` and n8n/MCP cannot connect.**
`signIn: true` locks the whole site behind Komuta sign-in, so machines are left at the door. See [SECURITY.md](SECURITY.md#4-access-and-security-model).

**How do we pass the gaps in this repo on to the Komuta team?**
The gaps and suggestions seen while trying community stacks in Komuta are in a separate document: [KOMUTA-EKIBINE-NOTLAR.md](../../docs/KOMUTA-EKIBINE-NOTLAR.md) (in the komuta-stack monorepo `docs/`). It was not copied here; that is the single source.

**Does `validate_stack.py` replace Komuta's validation?**
No. It is a local pre-check; the server-side validation and the plan step have the final word.

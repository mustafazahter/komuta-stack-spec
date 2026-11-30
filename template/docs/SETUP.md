English · [Türkçe](tr/SETUP.md)

# Setup

## Install on Komuta

1. `console.komuta.io/stacks/new` > Source > paste the YAML (or upload the file) > **Create plan**.
2. In the "Choose where this Stack goes" dialog pick the project, the Git and registry connections and the repo (or type the repo URL). You do not have to fill in the `<...>` values in `komuta.yaml` first; the answers are written into the YAML.
3. Review the plan > Publish. Nothing runs before you approve the plan.
4. The project must already exist in the console; a Stack does not create a project (the dialog only lets you choose one).
5. If the repo is public, the link `https://console.komuta.io/stacks/new?template=<GitHub link to komuta.yaml>` opens the same flow with the file already loaded in the editor (public GitHub files only).

## Locally

```sh
sh scripts/setup.sh          # generates .env (secrets are generated locally)
docker compose up --build    # http://localhost:8080/health
# Without Docker: pip install -r requirements.txt && PYTHONPATH=.:src python -m app.main
```

## Tests

```sh
python -m pytest -q tests
```

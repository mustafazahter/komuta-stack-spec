English · [Türkçe](tr/SETUP.md)

# Setup

## Install on Komuta

1. Fill in the `<...>` values in `komuta.yaml`.
2. `console.komuta.io/stacks/new` > Source > paste the YAML (or upload the file) > Review the plan > Publish.
3. The project must already exist in the console; a Stack does not create a project.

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

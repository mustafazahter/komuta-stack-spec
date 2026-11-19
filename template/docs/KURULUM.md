# Kurulum

> EN: Install steps for <STACK-NAME>. Paste komuta.yaml into the console, review the plan, publish.
> Local run: copy .env.example to .env, `docker compose up --build`.
> Fill the <...> markers before use.

## Komuta'ya kurulum

1. `komuta.yaml` içindeki `<...>` değerlerini doldur.
2. `console.komuta.io/stacks/new` > Kaynak > YAML yapıştır (ya da dosyayı yükle) > Planı incele > Yayınla.
3. Proje panelde önceden var olmalı; Stack proje yaratmaz.

## Yerelde

```sh
sh scripts/setup.sh          # .env üretir (sırlar yerelde üretilir)
docker compose up --build    # http://localhost:8080/health
# Docker'sız: pip install -r requirements.txt && PYTHONPATH=.:src python -m app.main
```

## Testler

```sh
python -m pytest -q tests
```

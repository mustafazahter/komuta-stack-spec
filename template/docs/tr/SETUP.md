[English](../SETUP.md) · Türkçe

# Kurulum

## Komuta'ya kurulum

1. `console.komuta.io/stacks/new` > Kaynak > YAML yapıştır (ya da dosyayı yükle) > **Plan oluştur**.
2. "Stack'in nereye kurulacağını seç" penceresinde projeyi, Git ve registry bağlantılarını ve repoyu seç (ya da repo adresini yaz). `komuta.yaml` içindeki `<...>` değerlerini önce doldurman gerekmez; cevapların YAML'a yazılır.
3. Planı incele > Yayınla. Planı onaylamadan hiçbir şey çalışmaz.
4. Proje panelde önceden var olmalı; Stack proje yaratmaz (pencere yalnız var olan projeyi seçtirir).
5. Repo herkese açıksa `https://console.komuta.io/stacks/new?template=<komuta.yaml GitHub bağlantısı>` bağlantısı aynı akışı, dosya düzenleyiciye yüklenmiş olarak açar (yalnız herkese açık GitHub dosyaları).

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

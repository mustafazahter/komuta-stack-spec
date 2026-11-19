---
name: convert-project-to-stack
description: Convert an existing project into a Komuta stack (Dockerfile, health endpoint, env/secret split, komuta.yaml, plugins/, READMEs). Use for "projeyi stack'e çevir", "convert this project to a stack".
---

# convert-project-to-stack

Tek iş: var olan bir projeyi `docs/PROJENI-UYARLA.md` adımlarıyla stack yapısına getir.

1. Önce oku: `docs/PROJENI-UYARLA.md`, `docs/KOMUTA-YAML.md`, `docs/GUVENLIK.md`.
2. Şekli seç (`examples/` altındaki en yakın manifest: `tek-servis.yaml`, `servis-postgres.yaml`, `web-worker.yaml`, `cron-job.yaml`).
3. Projeye ekle: `Dockerfile` (yalnız linux/amd64, kaynaktan build), `GET /health`, `.env.example` (sırlar boş), `komuta.yaml`, `plugins/` (+ `ornek.py`, `README.md`), `README.md` + `README.en.md`, `LICENSE`. Şablon dosyaları `template/` altındadır.
4. Her env değişkenini sınıflandır: düz ayar (`value`), üretilebilen sır (`secrets: generate`), dışarıdan sır (`secrets: prompt`), addon değeri (`valueFrom.addon`). Hassas adlara (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) inline değer yazma.
5. Hazır imaj gerekiyorsa uydurma sarmalayıcı yazma; kısıtı README "Bilinen sınırlar"a yaz.
6. Doğrula:
   ```sh
   python tools/validate_stack.py <proje-dizini> --allow-placeholders
   ```
   Hata kodları için `docs/KOMUTA-YAML.md` bölüm 9.
7. Yayın öncesi `release-checklist` becerisini çalıştır.

Kural: kullanıcının gerçek değerlerini (token, chat id, e-posta, hesap) repoya kopyalama.

---
name: new-stack-from-template
description: Start a new Komuta stack by copying template/ and filling its placeholders. Use when asked to "create a new stack", "stack başlat" or "şablondan stack yap".
---

# new-stack-from-template

Tek iş: `template/` klasöründen yeni bir stack dizini üret ve ilk doğrulamayı geçir.

1. Hedef dizini seç (bu repodan dışarıda, boş olmalı) ve şablonu kopyala:
   ```sh
   cp -R template/ ../<stack-dizini>
   ```
2. `../<stack-dizini>` içinde yer tutucuları doldur. Bul:
   ```sh
   grep -rn "<[A-Za-z]" ../<stack-dizini>/komuta.yaml ../<stack-dizini>/.env.example
   grep -rnE "<[A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ0-9 _-]+>" ../<stack-dizini>/README.md ../<stack-dizini>/README.en.md ../<stack-dizini>/LICENSE
   ```
   `komuta.yaml` içindeki `<proje-adi>` ve `<git-baglanti-adi>` kullanıcının kendi değeridir; bilmiyorsan yer tutucu bırak ve kullanıcıya bildir, uydurma.
3. Yerel kurulum ve test (`stack_kit/` şablonda vendor edilmiştir; güncellemek için kit reposunda `scripts/sync-kit.sh <stack-dizini> --skills`):
   ```sh
   cd ../<stack-dizini> && sh scripts/setup.sh && uv venv --python 3.12 && uv pip install -r requirements.txt pytest && .venv/bin/python -m pytest -q tests
   ```
4. Doğrula (yer tutucu kaldıysa `--allow-placeholders`):
   ```sh
   python tools/validate_stack.py ../<stack-dizini> --allow-placeholders
   ```
5. Ek ayrıntı: `docs/PROJENI-UYARLA.md`, `docs/README-STANDARDI.md`.

Kural: sır, token, chat id, kişisel değer yazma; `confirm=True` korumasını kaldırma.

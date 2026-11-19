---
name: release-checklist
description: Run the pre-publication checklist for a stack repo (validator, tests, secret scan, README claims). Use before making a stack public or when asked "yayına hazır mı".
---

# release-checklist

Tek iş: bir stack'i public yapmadan önce `docs/YAYIN-KONTROL-LISTESI.md` maddelerini çalıştırıp raporla.

1. Stack dizininde doğrulayıcıyı (yer tutucu olmadan, strict) çalıştır:
   ```sh
   python tools/validate_stack.py <stack-dizini> --strict
   ```
   Çıkış kodu `0` olmalı. Hatalar ve uyarılar `docs/KOMUTA-YAML.md` / `docs/GUVENLIK.md` ile giderilir.
2. Stack'in testlerini çalıştır:
   ```sh
   cd <stack-dizini> && python3 -m pytest -q
   ```
3. Git geçmişinde sır olup olmadığını `git log -p` çıktısını token/secret/password için tarayarak kontrol et (çalışma ağacı taraması yetmez).
4. README'deki her komutun gerçekten çalıştırıldığını doğrula; doğrulanmayanı "Bilinen sınırlar"a yaz.
5. Liste maddelerini işaretle ve neyin doğrulanmadığını (Docker build, gerçek apply, canlı entegrasyon) açıkça raporla.

Kural: doğrulamadığını doğrulandı diye yazma; repoyu kullanıcı onayı olmadan public yapma.

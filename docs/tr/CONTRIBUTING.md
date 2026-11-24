[English](../CONTRIBUTING.md) · Türkçe

# Katkı rehberi

## Ne katkı olur?

- Yeni `examples/` manifest'i (çalıştırılıp doğrulanmış)
- Doğrulayıcıya yeni kural + test
- Belge düzeltmesi (doğrulanmış bilgiyle)
- Şablon iyileştirmesi

## Kurallar

1. **Doğrulanmamış kural yok.** Yeni bir manifest kuralı eklerken Komuta'nın sunucu doğrulamasında denendiğini veya yayımlanmış başvuruda geçtiğini belirt.
2. **Test şart.** Doğrulayıcı kuralı = en az bir geçen, bir kalan test.
3. **Sır yok.** Sahte değerleri test içinde çalışma zamanında üret (repoda token benzeri dizgi tutma); gerekirse satıra `stack-spec: ignore-secret` yaz.
4. **Komuta iç işleyişini anlatma.** Yalnız kullanıcıya dönük `komuta.yaml` alanları.
5. **Dil kuralı.** `README.md` ve `docs/` içindeki her dosya İngilizcedir; Türkçe çeviriler `README.tr.md` ve `docs/tr/` içindedir (her belgenin ilk satırı ikisi arasında geçiş yapar). Ajan dosyaları (`CLAUDE.md`, `AGENTS.md`, beceriler) yalnız İngilizcedir. Bkz. [README-STANDARD.md](README-STANDARD.md).

## Yerel kurulum

```sh
uv venv --python 3.12
uv pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python tools/validate_stack.py template --allow-placeholders
for f in examples/*.yaml; do .venv/bin/python tools/validate_stack.py "$f" --allow-placeholders; done
```

## Değişiklik gönderme

Küçük, tek amaçlı değişiklikler. Açıklamada: neyi, neden, nasıl doğruladın. Commit mesajlarında yalnız kendi kimliğini kullan.

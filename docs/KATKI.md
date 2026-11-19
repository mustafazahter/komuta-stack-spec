# Katkı rehberi

> EN: How to contribute to stack-spec: keep every rule verified against Komuta and add a test per rule.
> Run the validator on template/ and examples/ before sending a change.
> No secrets; docs are Turkish first, each with a three-line English summary.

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
5. Belgeler TR ana; her `docs/*.md` dosyasının başında 3 satırlık EN özet.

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

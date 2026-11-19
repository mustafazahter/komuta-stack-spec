# CLAUDE.md — komuta-stack-spec

Komuta stack'leri için standart, şablon, örnekler ve yerel doğrulayıcı.

## Harita

- `docs/`       rehberler (TR; her dosyanın başında 3 satırlık EN özet)
- `template/`   kopyalanıp doldurulan boş stack iskeleti
- `examples/`   çalışan `komuta.yaml` örnekleri (+ `n8n-ile-kopru.md`)
- `tools/validate_stack.py`  yerel ön doğrulayıcı (yalnız PyYAML)
- `tests/`      doğrulayıcı testleri
- `.claude/skills/`  `convert-project-to-stack`, `write-komuta-yaml`, `release-checklist`, `new-stack-from-template`

## Komutlar (hepsi doğrulandı)

```sh
uv venv --python 3.12 && uv pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q tests
.venv/bin/python tools/validate_stack.py template --allow-placeholders
.venv/bin/python tools/validate_stack.py examples/tek-servis.yaml --allow-placeholders
.venv/bin/python tools/validate_stack.py <stack-dizini> --strict
```

## Kurallar

- Manifest kuralları yalnız doğrulanmış bilgiden: `docs/KOMUTA-YAML.md`. Uydurma alan yok.
- Komuta iç işleyişini anlatma; yalnız kullanıcıya dönük `komuta.yaml` alanları.
- Konsolda URL ile ön-doldurma yok; "tek tık" yerine "tek dosyayı yapıştır, planı onayla" yaz.
- Yeni doğrulayıcı kuralı = geçen + kalan test.

## Asla yapma

- Sır, token, chat id, e-posta, kişisel değer commit'leme (testte sahte değeri çalışma zamanında üret).
- `apply.createMissingProject: true` örneği ekleme.
- Doğrulamadığın komutu belgeye yazma.
- Repoyu kullanıcı onayı olmadan public yapma; `git commit/push` yapma (istenmedikçe).

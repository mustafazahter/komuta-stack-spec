# CLAUDE.md — <STACK-ADI>

<!-- Stack repoları bu şablonu doldurur. Kısa tut; doğrulanmamış komut yazma. -->

## Harita

- `komuta.yaml`  Komuta manifest'i (tek dosya; sır yok)
- `src/app/`     çekirdek (`stack_kit.run()`)
- `stack_kit/`   komuta-stack-kit'ten VENDOR edilmiş köprü (elle düzenleme)
- `plugins/`     geliştirici araçları (açılışta yüklenir)
- `tests/`       pytest
- `.claude/skills/`  bu repoya özel beceriler

## Komutlar (hepsi doğrulandı)

- Test: `python -m pytest -q tests`
- Köprü/plugin durumu: `python -m stack_kit doctor`
- Kit güncelle (kit reposunda): `scripts/sync-kit.sh <bu-repo> --skills`
- Manifest/repo denetimi: `python <stack-spec>/tools/validate_stack.py .`

## Asla yapma

- Sır, token, chat id, e-posta commit'leme.
- `confirm=True` korumasını kaldırma veya gevşetme.
- <STACK-OZEL-YASAKLAR>

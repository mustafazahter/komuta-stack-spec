# Stack anatomisi

> EN: Required and recommended files of a stack repo, what each is for, and what the validator checks.
> Required: README.md, README.en.md, komuta.yaml, Dockerfile, LICENSE, .env.example.
> Recommended: docker-compose.yml, plugins/, tests/, docs/, .gitignore, .claude/skills/.

## Yerleşim

```
<stack>/
  README.md  README.en.md         TR ana, EN ikinci
  LICENSE                         MIT
  komuta.yaml                     varsayılan kurulum (tek dosya)
  Dockerfile                      kaynaktan build
  .env.example                    ortam değişkeni örneği (gerçek değer yok)
  docker-compose.yml              yerel çalıştırma
  examples/                       opsiyonlu manifestler (postgres, domain, n8n köprüsü ...)
  plugins/                        geliştirici araçları (örnek + README)
  src/<paket>/                    çekirdek
  tests/                          pytest
  docs/                           KURULUM, KOMUTLAR, GELISTIRICI, KOPRULER, SSS (TR) + EN özet
  scripts/                        setup.sh (sync-kit.sh kit reposundadır)
  stack_kit/                      komuta-stack-kit'ten vendor edilmiş köprü (elle düzenleme)
  stack_ui/                       İSTEĞE BAĞLI yönetim paneli (komuta-stack-ui; bkz. PANEL-ISTEGE-BAGLI.md)
  .claude/skills/                 geliştirici becerileri
  CLAUDE.md  AGENTS.md            ajan kuralları
```

## Zorunlu dosyalar

| Dosya | Neden | Doğrulayıcı kodu |
|---|---|---|
| `README.md` | TR ana belge; kurulum, seçenekler, güvenlik, geliştirici alanı | `FILE_MISSING` |
| `README.en.md` | EN ikinci belge | `FILE_MISSING` |
| `komuta.yaml` | tek dosyayla kurulum | `FILE_MISSING`, `YAML_PARSE`, ... |
| `Dockerfile` (yolu `build.dockerfile`'da) | Komuta imajı kaynaktan derler | `DOCKERFILE_MISSING` |
| `LICENSE` | kullanım hakkı (MIT önerilir) | `FILE_MISSING` |
| `.env.example` | yerel çalıştırma örneği; **gerçek değer içermez** | `FILE_MISSING`, `ENV_EXAMPLE_SECRET` |

## Önerilen

| Dosya | Neden |
|---|---|
| `docker-compose.yml` | Komuta'ya gitmeden yerelde denemek |
| `plugins/` | Geliştirici alanı (örnek dosya + README) |
| `tests/` | Araç ve parser testleri |
| `docs/` | Ayrıntılı rehberler |
| `.gitignore` | `.env` repoya girmesin |
| `.claude/skills/`, `CLAUDE.md`, `AGENTS.md` | Claude Code ile geliştirmeyi kolaylaştırır |

## `komuta.yaml` ve diğer dosyalar nasıl bağlanır?

```mermaid
flowchart TD
  M[komuta.yaml] -->|build.dockerfile| D[Dockerfile]
  M -->|env value| E[.env.example'daki ayarlar]
  M -->|secrets + valueFrom.secret| S[(Güvenli form / üretilen sır)]
  D --> C[src/ + plugins/]
```

- `komuta.yaml` içindeki **gizli olmayan** her env değeri `.env.example`'da da bulunur (yerelde aynı ayar).
- **Gizli** değerler `.env.example`'da boş durur; Komuta'da `secrets` ile gelir.
- Dockerfile, `plugins/` klasörünü imaja kopyalar; yeni araç = yeni dosya = yeni deploy.

## Doğrulama

```sh
python tools/validate_stack.py <stack-dizini>
```

Şablon ve örnekler yer tutucu içerdiği için `--allow-placeholders` ister. Ayrıntı: [YAYIN-KONTROL-LISTESI.md](YAYIN-KONTROL-LISTESI.md).

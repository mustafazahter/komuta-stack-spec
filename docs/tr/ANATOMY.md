[English](../ANATOMY.md) · Türkçe

# Stack anatomisi

## Yerleşim

İsteğe bağlı komuta-stack-kit **ile** yerleşim (`template/` bunu verir):

```
<stack>/
  README.md  README.tr.md         EN ana, TR çeviri
  LICENSE                         MIT
  komuta.yaml                     varsayılan kurulum (tek dosya)
  Dockerfile                      kaynaktan build
  .env.example                    ortam değişkeni örneği (gerçek değer yok)
  docker-compose.yml              yerel çalıştırma
  examples/                       opsiyonlu manifestler (postgres, domain, n8n köprüsü ...)
  plugins/                        geliştirici araçları (örnek + README)            [kit]
  src/<paket>/                    çekirdek
  tests/                          pytest
  docs/                           SETUP, COMMANDS, DEVELOPER, BRIDGES, FAQ (EN)
  docs/tr/                        belgelerin Türkçe çevirileri
  scripts/                        setup.sh (sync-kit.sh kit reposundadır)
  stack_kit/                      komuta-stack-kit'ten vendor edilmiş köprü (elle düzenleme)   [kit]
  stack_ui/                       İSTEĞE BAĞLI yönetim paneli (komuta-stack-ui; bkz. OPTIONAL-PANEL.md)
  .claude/skills/                 geliştirici becerileri
  CLAUDE.md  AGENTS.md            ajan kuralları (yalnız EN)
```

## Kit şart mı? Hayır.

**Kit isteğe bağlıdır.** Bir stack yalnız `komuta.yaml` + `Dockerfile` ile Komuta'da yayınlanabilir. Doğrulayıcı kitin yapısını denetlemez (sır taraması yine her dosyayı kapsar); ondan geçmek için stack iki README'yi, `LICENSE` ve `.env.example` dosyasını da taşır.

Kit'siz minimal yerleşim:

```
<stack>/
  README.md  README.tr.md         EN ana, TR çeviri
  LICENSE
  komuta.yaml
  Dockerfile
  .env.example
  src/ ...                        kendi kodun, Dockerfile neyi build ediyorsa
```

Gerisi (`docker-compose.yml`, `tests/`, `docs/`, `.gitignore`) önerilir, zorunlu değildir. Yukarıda `[kit]` ile işaretli parçalar (`stack_kit/`, `plugins/` ve `Dockerfile`/`requirements.txt` içindeki `stack_kit` satırları) araç/plugin, köprü, MCP, onay akışı ve isteğe bağlı kanal modülleri (Telegram/webhook) isteyen projeler içindir; yalnız ihtiyacın olan modülleri al. `template/` kit'li yerleşim olarak kalır ve README'sinde bunu söyler. Ortak sözleşme, [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md), bu repoda durur ve kit ona uyar. Devamı: [WHAT-IS-A-STACK.md](WHAT-IS-A-STACK.md#kit-şart-mı-hayır).

## Zorunlu dosyalar

| Dosya | Neden | Doğrulayıcı kodu |
|---|---|---|
| `README.md` | EN ana belge; kurulum, seçenekler, güvenlik, geliştirici alanı | `FILE_MISSING` |
| `README.tr.md` | `README.md`'nin Türkçe çevirisi (ikisinin başında dil geçiş bağlantıları) | `FILE_MISSING` (eski `README.en.md` düzeni uyarı verir: `README_LEGACY_LAYOUT`) |
| `komuta.yaml` | tek dosyayla kurulum | `FILE_MISSING`, `YAML_PARSE`, ... |
| `Dockerfile` (yolu `build.dockerfile`'da) | Komuta imajı kaynaktan derler | `DOCKERFILE_MISSING` |
| `LICENSE` | kullanım hakkı (MIT önerilir) | `FILE_MISSING` |
| `.env.example` | yerel çalıştırma örneği; **gerçek değer içermez** | `FILE_MISSING`, `ENV_EXAMPLE_SECRET` |

## Önerilen

| Dosya | Neden |
|---|---|
| `docker-compose.yml` | Komuta'ya gitmeden yerelde denemek |
| `tests/` | Araç ve parser testleri |
| `docs/` (EN) + `docs/tr/` (TR) | Ayrıntılı rehberler |
| `.gitignore` | `.env` repoya girmesin |
| `plugins/` (yalnız kit) | Geliştirici alanı (örnek dosya + README) |
| `.claude/skills/`, `CLAUDE.md`, `AGENTS.md` | Claude Code ile geliştirmeyi kolaylaştırır (yalnız EN) |

## `komuta.yaml` ve diğer dosyalar nasıl bağlanır?

```mermaid
flowchart TD
  M[komuta.yaml] -->|build.dockerfile| D[Dockerfile]
  M -->|env value| E[.env.example'daki ayarlar]
  M -->|secrets + valueFrom.secret| S[(Güvenli form / üretilen sır)]
  D --> C[src/ + kit kullanıyorsan plugins/]
```

- `komuta.yaml` içindeki **gizli olmayan** her env değeri `.env.example`'da da bulunur (yerelde aynı ayar).
- **Gizli** değerler `.env.example`'da boş durur; Komuta'da `secrets` ile gelir.
- Kit ile Dockerfile, `plugins/` klasörünü imaja kopyalar; yeni araç = yeni dosya = yeni deploy.

## Doğrulama

```sh
python tools/validate_stack.py <stack-dizini>
```

Şablon ve örnekler yer tutucu içerdiği için `--allow-placeholders` ister. Ayrıntı: [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md).

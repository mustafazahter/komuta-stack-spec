<div align="center">

<img src="assets/komuta-stack-banner.svg" alt="Komuta Stack" width="100%">

# komuta-stack-spec

**Tek dosyayı yapıştır, planı onayla, yayında.**
Kendi projeni **[Komuta](https://komuta.io/tr) stack**'ine çevirmek için **standart**, **şablon**, **örnekler** ve **yerel doğrulayıcı**.

[![Komuta Stack](https://img.shields.io/badge/Komuta-Stack-0A7EA4)](https://komuta.io/tr/docs/stacks/stacks)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Validator](https://img.shields.io/badge/validator-validate__stack.py-0A7EA4)](tools/validate_stack.py)
[![Tests](https://img.shields.io/badge/tests-pytest-success)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · Türkçe · [Stack nedir](docs/tr/WHAT-IS-A-STACK.md) · [komuta.yaml](docs/tr/KOMUTA-YAML.md) · [Projeni uyarla](docs/tr/ADAPT-YOUR-PROJECT.md) · [MCP ile kurulum](docs/tr/SETUP-WITH-MCP.md) · [Güvenlik](docs/tr/SECURITY.md) · [SSS](docs/tr/FAQ.md)

</div>

---

## İçindekiler

[Stack nedir](#stack-nedir) · [Kit isteğe bağlıdır](#kit-isteğe-bağlıdır) · [5 dakikada kendi stack'in](#5-dakikada-kendi-stackin) · [Hızlı yol](#hızlı-yol) · [Hangi dosya ne işe yarar](#hangi-dosya-ne-işe-yarar) · [Doğrulayıcı](#doğrulayıcı) · [Köprü sözleşmesi](#köprü-sözleşmesi) · [Güvenlik](#güvenlik) · [Bilmekte fayda var](#bilmekte-fayda-var) · [Belgeler](#belgeler)

> Dil: `README.md` ve `docs/` İngilizcedir; Türkçe çeviriler `README.tr.md` ve `docs/tr/` içindedir. Ajan dosyaları (`CLAUDE.md`, `AGENTS.md`, beceriler) yalnız İngilizcedir.

## Stack nedir

**Stack**, tek bir ürünü Komuta'da çalıştırmak için gereken her şeyi taşıyan herkese açık bir Git reposudur: `komuta.yaml` (servisler, diskler, veritabanları, sırlar), `Dockerfile`, README'ler ve stack'leri birbirine bağlayan küçük bir **köprü** sözleşmesi. İsteğe bağlı komuta-stack-kit'i kullanırsan geliştirici alanı `plugins/` de gelir.
Fork'larsın, değiştirirsin (kit ile `plugins/` içine araç eklersin), kendi sürümünü Komuta'da yayınlarsın.

```mermaid
flowchart LR
  subgraph Stack[Stack reposu]
    Y[komuta.yaml] ~~~ D[Dockerfile] ~~~ P[plugins/ - isteğe bağlı kit]
  end
  Stack -->|fork| F[Senin kopyan]
  F -->|yapıştır + planı onayla| K[Komuta]
  K <-->|köprü| O[Diğer stack'ler / n8n / MCP]
```

Bu repo, bir stack **yazmak** için gereken her şeydir: kurallar, boş iskelet, çalışan örnekler ve bir denetleyici.

## Kit isteğe bağlıdır

komuta-stack-kit isteğe bağlıdır. Bir stack **yalnız `komuta.yaml` + `Dockerfile` ile Komuta'da yayınlanabilir** (doğrulayıcı kitin yapısını denetlemez, sır taraması yine her dosyayı kapsar; doğrulayıcıdan geçmek için stack iki README'yi, `LICENSE` ve `.env.example` dosyasını da taşır). Kit (`stack_kit/`, komuta-stack-kit'ten vendor edilir) araç/plugin, köprü, MCP, onay akışı ve isteğe bağlı kanal modülleri (Telegram/webhook) isteyen projeler içindir; yalnız ihtiyacın olan modülleri alırsın. `template/` kit'li yerleşim olarak kalır ve bunu söyler. Ortak sözleşme, [docs/tr/BRIDGE-CONTRACT.md](docs/tr/BRIDGE-CONTRACT.md), bu repoda durur ve kit ona uyar. Ayrıntı ve iki yerleşim yan yana: [docs/tr/WHAT-IS-A-STACK.md](docs/tr/WHAT-IS-A-STACK.md#kit-şart-mı-hayır).

## 5 dakikada kendi stack'in

```mermaid
flowchart LR
  A[template/ kopyala] --> B[Kodunu src/ ve plugins/ altına koy] --> C[komuta.yaml doldur]
  C --> D[validate_stack.py] --> E[Özel repoda dene] --> F[Public yap]
```

```sh
git clone <bu-repo> && cd komuta-stack-spec
uv venv --python 3.12 && uv pip install -r requirements.txt     # tek bağımlılık: PyYAML
cp -R template/ ../benim-stack
.venv/bin/python tools/validate_stack.py ../benim-stack --allow-placeholders
```

Sonra `komuta.yaml` içindeki `<...>` yer tutucularını doldur ve `--allow-placeholders` olmadan tekrar çalıştır.
Araç veya köprü gerekmiyor mu? Kopyadan `stack_kit/`, `plugins/` ve `src/` klasörlerini (ve `Dockerfile` ile `requirements.txt` içindeki kit satırlarını) sil; `komuta.yaml` + `Dockerfile` yeter.
Mevcut bir projeyi çeviriyorsan: [docs/tr/ADAPT-YOUR-PROJECT.md](docs/tr/ADAPT-YOUR-PROJECT.md).

## Hızlı yol

Tek dosyayı yapıştır, açık bıraktığı değerleri seç, planı onayla. Onaylamadan hiçbir şey çalışmaz.

1. Stack'i fork'la (ya da asıl repoyu kullan). `komuta.yaml` dosyasını düzenlemen gerekmez: `<...>` değerleri kalabilir.
2. [console.komuta.io/stacks/new](https://console.komuta.io/stacks/new) aç.
3. **Kaynak** adımında `komuta.yaml` içeriğini yapıştır (ya da dosyayı yükle) ve **Plan oluştur**'a bas. Konsol önce dosyanın açık bıraktığı değerleri sorar: proje, Git ve registry bağlantıları (kendi listelerinden seçilir), repo (Git bağlantısının repolarından seçilir) ve diğer `<...>` değerleri. Cevapların YAML'a yazılır. Ayrıntı: [docs/tr/KOMUTA-YAML.md](docs/tr/KOMUTA-YAML.md); Komuta'nın kendi [komuta.yaml referansı](https://komuta.io/tr/docs/stacks/stack-manifest-reference).
4. **Planı incele**: ne kurulacak, aylık maliyet, riskler. Plan 30 dakika geçerlidir.
5. Prompt sırlarını tek kullanımlık güvenli forma gir, **Yayınla**.

Kurulum bağlantısı: stack reposu **herkese açıksa** `https://console.komuta.io/stacks/new?template=<komuta.yaml dosyasının GitHub bağlantısı>` aynı akışı dosya yüklenmiş olarak açar (yalnız GitHub `.yaml`/`.yml` bağlantıları, en çok 1 MiB). Özel (private) bir repo için `komuta.yaml` içeriğini 3. adımdaki gibi yapıştır.

Alternatif: bir MCP ajanına bırak, bkz. [docs/tr/SETUP-WITH-MCP.md](docs/tr/SETUP-WITH-MCP.md). Detay seviyesi (Hızlı ve kolay kurulum / Kontrollü kurulum / Tüm ayarları ben yöneteyim) yalnız planın ne kadar ayrıntı göstereceğini değiştirir, güvenliği değiştirmez.

## Hangi dosya ne işe yarar

```
komuta-stack-spec/
  docs/         rehberler (Stack nedir, anatomi, komuta.yaml, güvenlik, köprü, uyarlama, SSS ...), İngilizce
  docs/tr/      rehberlerin Türkçe çevirileri
  template/     kopyalanıp doldurulan boş stack iskeleti (isteğe bağlı kit'li yerleşim)
  examples/     çalışan komuta.yaml örnekleri
  tools/        validate_stack.py (yerel ön doğrulayıcı)
  tests/        doğrulayıcı testleri (pytest)
  .claude/skills/  Claude Code becerileri (dönüştür, yaz, yayın kontrolü, şablondan başla)
```

| Yol | Ne için |
|---|---|
| [`docs/tr/WHAT-IS-A-STACK.md`](docs/tr/WHAT-IS-A-STACK.md) | tanım ve fikir; kit isteğe bağlı |
| [`docs/tr/ANATOMY.md`](docs/tr/ANATOMY.md) | zorunlu/önerilen dosyalar; kit'siz ve kit'li yerleşim |
| [`docs/tr/KOMUTA-YAML.md`](docs/tr/KOMUTA-YAML.md) | alan alan rehber + hata tablosu |
| [`docs/tr/SECURITY.md`](docs/tr/SECURITY.md) | sır kuralları, onay, erişim modeli, köprü kapısı |
| [`docs/tr/OPTIONAL-PANEL.md`](docs/tr/OPTIONAL-PANEL.md) | isteğe bağlı yönetim paneli (komuta-stack-ui) |
| [`docs/tr/BRIDGE-CONTRACT.md`](docs/tr/BRIDGE-CONTRACT.md) | stack'leri bağlayan HTTP/MCP sözleşmesi |
| [`docs/tr/ADAPT-YOUR-PROJECT.md`](docs/tr/ADAPT-YOUR-PROJECT.md) | mevcut projeyi adım adım stack'e çevirme |
| [`docs/tr/RELEASE-CHECKLIST.md`](docs/tr/RELEASE-CHECKLIST.md) | public yapmadan önce |
| [`docs/tr/COMMUNITY-VIDEO.md`](docs/tr/COMMUNITY-VIDEO.md) | stack nasıl anlatılır |
| [`examples/`](examples) | tek-servis, servis-postgres, web-worker, cron-job, iki-stack-köprü, n8n |

## Doğrulayıcı

`tools/validate_stack.py` bir stack dizinini (veya tek bir `komuta.yaml`) **yerelde** denetler: zorunlu dosyalar (`README.md` İngilizce, `README.tr.md` Türkçe, `komuta.yaml`, `LICENSE`, `.env.example`), manifest şekli (kök, liste/harita, hassas ad + inline değer, `createMissingProject`, probe tipleri, job/cronjob yasakları, hazır imaj), kalan yer tutucular ve sır sızıntısı (token benzeri dizgiler, Telegram bot token deseni, `sk-`/`ghp_`/`AKIA` önekleri, e-posta, chat id değerleri). Bulunan sırların **değerini asla yazdırmaz**. Kit'e (`stack_kit/`, `plugins/`) hiç bakmaz. Eski düzen (`README.md` Türkçe + `README.en.md` İngilizce) hata değildir: nasıl taşınacağını söyleyen bir `README_LEGACY_LAYOUT` uyarısı verir.

```sh
.venv/bin/python tools/validate_stack.py <dizin|komuta.yaml> [--allow-placeholders] [--strict] [--format json]
```

Çıkış kodu: `0` hata yok, `1` hata var (`--strict` ile uyarı da), `2` kullanım hatası. Yerel bir ön denetimdir; Komuta'nın sunucu doğrulaması ve plan aşaması son sözü söyler.

## Köprü sözleşmesi

Stack'ler araçlarını ortak bir HTTP sözleşmesiyle açar: `GET /health`, `GET /bridge/manifest`, `POST /bridge/call/{ad}`, `POST /hook/{ad}`, `GET /bridge/events`, `POST /mcp`. Kimlik `BRIDGE_TOKEN`; para hareketi araçları iki adımlı onay ister. Stack'ten stack'e adres bağlamak `valueFrom.service.stack` ile yapılır. Ayrıntı: [docs/tr/BRIDGE-CONTRACT.md](docs/tr/BRIDGE-CONTRACT.md), n8n: [examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md).

## Güvenlik

- Public repoda sır, token, chat id, kişisel değer **yok**; `.env.example` boş sırlarla gelir.
- Hassas adlı değişkenler (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) inline değer taşımaz.
- Para/yan etki araçları iki adımlı onay ister; varsayılanlar güvenlidir (demo modu, private addon).

Tam kurallar: [docs/tr/SECURITY.md](docs/tr/SECURITY.md).

## Bilmekte fayda var

- Kurulum bağlantısı (`?template=`) herkese açık bir GitHub dosyasını yükler; özel bir stack'i `komuta.yaml` içeriğini yapıştırarak kur.
- Komuta her imajı senin Dockerfile'ınla kaynaktan, `linux/amd64` için build eder. Hazır bir imajı kullanmak için Dockerfile'ını `FROM` ile ondan başlat.
- Depolama servise özeldir: her servise kendi diskini ver, ortak veriyi bir addon'da (veritabanı) tut.
- Projeyi önce panelde oluştur; stack seçtiğin projeye kurulur.
- `template/Dockerfile`, `docker build --platform linux/amd64 -t benim-stack .` ile build edilir. Şablonun testleri (vendor edilmiş `stack_kit` ile) çalıştırıldı ve köprü curl örnekleri ayağa kaldırılmış gerçek bir stack'e karşı çalıştırıldı.
- Doğrulayıcı yerel bir ön denetimdir; Komuta'nın sunucu doğrulaması ve plan son sözü söyler. Doğrulayıcı bilmediği alanları uyarı olarak bildirir.
- Köprü sözleşmesi bu repoda tanımlıdır ([docs/tr/BRIDGE-CONTRACT.md](docs/tr/BRIDGE-CONTRACT.md)); isteğe bağlı `stack-kit` onu uygular ve şablona vendor edilmiştir. `Bridges` ve giden webhook imzası gerçek bir stack'e karşı denendi; n8n tarafını kendi n8n'inde dene ([examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md)).

## Belgeler

[Stack nedir](docs/tr/WHAT-IS-A-STACK.md) · [Anatomi](docs/tr/ANATOMY.md) · [komuta.yaml](docs/tr/KOMUTA-YAML.md) · [Güvenlik](docs/tr/SECURITY.md) · [README standardı](docs/tr/README-STANDARD.md) · [Köprü](docs/tr/BRIDGE-CONTRACT.md) · [Projeni uyarla](docs/tr/ADAPT-YOUR-PROJECT.md) · [İsteğe bağlı panel](docs/tr/OPTIONAL-PANEL.md) · [MCP ile kurulum](docs/tr/SETUP-WITH-MCP.md) · [Yayın kontrol listesi](docs/tr/RELEASE-CHECKLIST.md) · [Topluluk/video](docs/tr/COMMUNITY-VIDEO.md) · [Katkı](docs/tr/CONTRIBUTING.md) · [SSS](docs/tr/FAQ.md)

Komuta: [Komuta nedir?](https://komuta.io/tr/docs/getting-started/concepts) · [Hızlı başlangıç](https://komuta.io/tr/docs/getting-started/quick-start) · [Stack'ler](https://komuta.io/tr/docs/stacks/stacks) · [Tüm dokümanlar](https://komuta.io/tr/docs)

Lisans: [MIT](LICENSE).

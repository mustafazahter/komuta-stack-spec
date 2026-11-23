<p align="center">
  <img src="assets/komuta-stack-banner.svg" alt="Komuta Stack" width="100%">
</p>

<h1 align="center">komuta-stack-spec</h1>

<p align="center">
  Kendi projeni <b>Komuta stack</b>'ine çevirmek için <b>standart</b>, <b>şablon</b>, <b>örnekler</b> ve <b>yerel doğrulayıcı</b>.<br>
  Tek dosyayı yapıştır, planı onayla, yayında.
</p>

<p align="center">
  <img alt="Komuta Stack v1" src="https://img.shields.io/badge/Komuta%20Stack-v1-096FF5?style=flat-square">
  <img alt="Python 3.12" src="https://img.shields.io/badge/python-3.12-16162E?style=flat-square">
  <img alt="Lisans MIT" src="https://img.shields.io/badge/lisans-MIT-16162E?style=flat-square">
  <a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/README-English-555?style=flat-square"></a>
</p>

---

## İçindekiler

[Stack nedir](#stack-nedir) · [5 dakikada kendi stack'in](#5-dakikada-kendi-stackin) · [Hızlı yol](#hızlı-yol) · [Hangi dosya ne işe yarar](#hangi-dosya-ne-işe-yarar) · [Doğrulayıcı](#doğrulayıcı) · [Köprü sözleşmesi](#köprü-sözleşmesi) · [Güvenlik](#güvenlik) · [Bilinen sınırlar](#bilinen-sınırlar) · [Belgeler](#belgeler)

## Stack nedir

**Stack**, tek bir ürünü Komuta'da çalıştırmak için gereken her şeyi taşıyan herkese açık bir Git reposudur: `komuta.yaml` (servisler, diskler, veritabanları, sırlar), `Dockerfile`, README'ler, geliştirici alanı `plugins/` ve stack'leri birbirine bağlayan küçük bir **köprü** sözleşmesi.
Fork'larsın, `plugins/` içine araç eklersin, kendi sürümünü Komuta'da yayınlarsın.

```mermaid
flowchart LR
  subgraph Stack[Stack reposu]
    Y[komuta.yaml] ~~~ D[Dockerfile] ~~~ P[plugins/]
  end
  Stack -->|fork| F[Senin kopyan]
  F -->|yapıştır + planı onayla| K[Komuta]
  K <-->|köprü| O[Diğer stack'ler / n8n / MCP]
```

Bu repo, bir stack **yazmak** için gereken her şeydir: kurallar, boş iskelet, çalışan örnekler ve bir denetleyici.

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

Sonra `komuta.yaml` içindeki `<...>` yer tutucularını doldur ve `--allow-placeholders` olmadan tekrar çalıştır. Mevcut bir projeyi çeviriyorsan: [docs/PROJENI-UYARLA.md](docs/PROJENI-UYARLA.md).

## Hızlı yol

Komuta konsolunda URL ile ön-doldurma (`?repo=` gibi) **yoktur**. "Tek tık" şudur: tek dosyayı yapıştır, planı onayla.

1. Stack'i fork'la, `komuta.yaml` içindeki `<...>` değerlerini doldur (proje adı, Git bağlantı adı, repo adresi).
2. [console.komuta.io/stacks/new](https://console.komuta.io/stacks/new) aç.
3. **Kaynak** adımında `komuta.yaml` içeriğini kutuya yapıştır.
4. **Planı incele**: ne kurulacak, aylık maliyet, riskler. Plan 30 dakika geçerlidir.
5. Prompt sırlarını tek kullanımlık güvenli forma gir, **Yayınla**.

Alternatif: bir MCP ajanına bırak, bkz. [docs/MCP-ILE-KURULUM.md](docs/MCP-ILE-KURULUM.md). Detay seviyesi (Hızlı ve kolay kurulum / Kontrollü kurulum / Tüm ayarları ben yöneteyim) yalnız planın ne kadar ayrıntı göstereceğini değiştirir, güvenliği değiştirmez.

## Hangi dosya ne işe yarar

```
komuta-stack-spec/
  docs/         rehberler (Stack nedir, anatomi, komuta.yaml, güvenlik, köprü, uyarlama, SSS ...)
  template/     kopyalanıp doldurulan boş stack iskeleti
  examples/     çalışan komuta.yaml örnekleri
  tools/        validate_stack.py (yerel ön doğrulayıcı)
  tests/        doğrulayıcı testleri (pytest)
  .claude/skills/  Claude Code becerileri (dönüştür, yaz, yayın kontrolü, şablondan başla)
```

| Yol | Ne için |
|---|---|
| [`docs/STACK-NEDIR.md`](docs/STACK-NEDIR.md) | tanım ve fikir |
| [`docs/ANATOMI.md`](docs/ANATOMI.md) | zorunlu/önerilen dosyalar |
| [`docs/KOMUTA-YAML.md`](docs/KOMUTA-YAML.md) | alan alan rehber + hata tablosu |
| [`docs/GUVENLIK.md`](docs/GUVENLIK.md) | sır kuralları, onay, erişim modeli, köprü kapısı |
| [`docs/PANEL-ISTEGE-BAGLI.md`](docs/PANEL-ISTEGE-BAGLI.md) | isteğe bağlı yönetim paneli (komuta-stack-ui) |
| [`docs/KOPRU-SOZLESMESI.md`](docs/KOPRU-SOZLESMESI.md) | stack'leri bağlayan HTTP/MCP sözleşmesi |
| [`docs/PROJENI-UYARLA.md`](docs/PROJENI-UYARLA.md) | mevcut projeyi adım adım stack'e çevirme |
| [`docs/YAYIN-KONTROL-LISTESI.md`](docs/YAYIN-KONTROL-LISTESI.md) | public yapmadan önce |
| [`docs/TOPLULUK-VIDEO.md`](docs/TOPLULUK-VIDEO.md) | stack nasıl anlatılır |
| [`examples/`](examples) | tek-servis, servis-postgres, web-worker, cron-job, iki-stack-köprü, n8n |

## Doğrulayıcı

`tools/validate_stack.py` bir stack dizinini (veya tek bir `komuta.yaml`) **yerelde** denetler: zorunlu dosyalar, manifest şekli (kök, liste/harita, hassas ad + inline değer, `createMissingProject`, probe tipleri, job/cronjob yasakları, hazır imaj), kalan yer tutucular ve sır sızıntısı (token benzeri dizgiler, Telegram bot token deseni, `sk-`/`ghp_`/`AKIA` önekleri, e-posta, chat id değerleri). Bulunan sırların **değerini asla yazdırmaz**.

```sh
.venv/bin/python tools/validate_stack.py <dizin|komuta.yaml> [--allow-placeholders] [--strict] [--format json]
```

Çıkış kodu: `0` hata yok, `1` hata var (`--strict` ile uyarı da), `2` kullanım hatası. Yerel bir ön denetimdir; Komuta'nın sunucu doğrulaması ve plan aşaması son sözü söyler.

## Köprü sözleşmesi

Stack'ler araçlarını ortak bir HTTP sözleşmesiyle açar: `GET /health`, `GET /bridge/manifest`, `POST /bridge/call/{ad}`, `POST /hook/{ad}`, `GET /bridge/events`, `POST /mcp`. Kimlik `BRIDGE_TOKEN`; para hareketi araçları iki adımlı onay ister. Stack'ten stack'e adres bağlamak `valueFrom.service.stack` ile yapılır. Ayrıntı: [docs/KOPRU-SOZLESMESI.md](docs/KOPRU-SOZLESMESI.md), n8n: [examples/n8n-ile-kopru.md](examples/n8n-ile-kopru.md).

## Güvenlik

- Public repoda sır, token, chat id, kişisel değer **yok**; `.env.example` boş sırlarla gelir.
- Hassas adlı değişkenler (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) inline değer taşımaz.
- Para/yan etki araçları iki adımlı onay ister; varsayılanlar güvenlidir (demo modu, private addon).

Tam kurallar: [docs/GUVENLIK.md](docs/GUVENLIK.md).

## Bilinen sınırlar

- Komuta konsolunda URL ile ön-doldurma yok; kurulum "yapıştır ve planı onayla"dır.
- Hazır imaj stratejisi yok; her şey Dockerfile ile kaynaktan build edilir. İmaj yalnız `linux/amd64`.
- Depolama servise özeldir; iki servis aynı diski paylaşamaz.
- Stack proje yaratamaz; proje panelde önceden bulunmalıdır.
- `template/Dockerfile` Docker ile bu depoda **build edilmedi** (geliştirme makinesinde Docker çalışmıyordu); şablonun testleri (vendor edilmiş `stack_kit` ile) ve ayağa kaldırılmış gerçek bir stack'e karşı köprü curl örnekleri çalıştırıldı.
- Doğrulayıcı sunucu doğrulamasının yerine geçmez; bilmediği alanlar için yalnız uyarı verir.
- Köprü sözleşmesi bu repoda uygulanmaz (uygulama `stack-kit`'tedir; şablona vendor edilmiştir). `Bridges`/giden webhook imzası gerçek stack'e karşı denendi; n8n tarafı canlı denenmedi.

## Belgeler

[Stack nedir](docs/STACK-NEDIR.md) · [Anatomi](docs/ANATOMI.md) · [komuta.yaml](docs/KOMUTA-YAML.md) · [Güvenlik](docs/GUVENLIK.md) · [README standardı](docs/README-STANDARDI.md) · [Köprü](docs/KOPRU-SOZLESMESI.md) · [Projeni uyarla](docs/PROJENI-UYARLA.md) · [İsteğe bağlı panel](docs/PANEL-ISTEGE-BAGLI.md) · [MCP ile kurulum](docs/MCP-ILE-KURULUM.md) · [Yayın kontrol listesi](docs/YAYIN-KONTROL-LISTESI.md) · [Topluluk/video](docs/TOPLULUK-VIDEO.md) · [Katkı](docs/KATKI.md) · [SSS](docs/SSS.md)

Lisans: [MIT](LICENSE).

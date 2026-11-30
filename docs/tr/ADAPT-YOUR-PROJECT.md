[English](../ADAPT-YOUR-PROJECT.md) · Türkçe

# Mevcut projeni stack'e çevir

Kendi projeni (bir bot, API, web uygulaması) başkalarının tek dosyayla kurup değiştirebileceği bir stack'e çevirme adımları.

```mermaid
flowchart TD
  A[1 Şekli seç] --> B[2 Dockerfile] --> C[3 Sağlık ucu] --> D[4 Env ve sır ayrımı]
  D --> E[5 komuta.yaml] --> F[6 plugins/ ekle] --> G[7 README + docs] --> H[8 Doğrula] --> I[9 Özel repoda dene] --> J[10 Yayınla]
```

## 1. Şekli seç

| Proje | Şekil |
|---|---|
| Tek HTTP servisi | `examples/tek-servis.yaml` |
| Veritabanı kullanıyor | `examples/servis-postgres.yaml` |
| Web + arka plan işleyici | `examples/web-worker.yaml` |
| Zamanlı iş | `examples/cron-job.yaml` |
| Başka stack ile konuşuyor | `examples/iki-stack-kopru.yaml` |

Kolay yol: `template/` klasörünü yeni repoya kopyala, kendi kodunu `src/` altına koy.

```sh
cp -R template/ ../benim-stack && cd ../benim-stack
```

Şablon isteğe bağlı `stack_kit/`'i içerir (bkz. [Kit isteğe bağlıdır](WHAT-IS-A-STACK.md#kit-şart-mı-hayır)). Yalnız `komuta.yaml` + `Dockerfile` gerekiyorsa `stack_kit/`, `plugins/` klasörlerini ve `Dockerfile` ile `requirements.txt` içindeki kit satırlarını sil; doğrulayıcı kit'e bakmaz.

## 2. Dockerfile

- Komuta imajı **kaynaktan**, `linux/amd64` için build eder. Bir bileşen hazır imaj olarak geliyorsa kendi Dockerfile'ını `FROM` ile ondan başlat ve üstüne ince bir katman ekle. İmaj bileşeni gerçekten çalıştırmalı; kapsamını README'de "Bilmekte fayda var" altında anlat.
- Root olmayan kullanıcı ile çalıştır.
- Dinleme adresi `0.0.0.0`, port bir `EXPOSE` ve `HTTP_PORT` ile belirlenir.
- Kalıcı veri `storage.mountPath` altına yazılır (örn. `/data`).
- Yerelde dene: `docker build --platform linux/amd64 -t benim-stack .`

## 3. Sağlık ucu

Uygulamaya `GET /health` ekle (200 + küçük JSON). `komuta.yaml`'daki probe'lar bunu çağırır. Ağır başlatmada `readiness.initialDelaySeconds` ve `liveness.initialDelaySeconds` büyüt. HTTP açmayan bir işleyici için `exec` probe (örn. bir dosyanın var olması) kullan.

## 4. Env ve sır ayrımı

Projedeki her ortam değişkenini dört kovadan birine koy:

| Kova | Örnek | `komuta.yaml`'da |
|---|---|---|
| Gizli olmayan ayar | `LOG_LEVEL`, `TZ`, `HTTP_PORT` | `env[].value` (literal) |
| Kendin üretilebilen sır | `BRIDGE_TOKEN`, `HOOK_SECRET`, imzalama anahtarı | `secrets: source: generate` + `valueFrom.secret` |
| Dışarıdan gelen sır | Bot token, 3. parti API anahtarı | `secrets: source: prompt` + `valueFrom.secret` |
| Addon'un ürettiği değer | veritabanı host/şifre | `valueFrom.addon` |

Kurallar: değerler literal (her değişkene tek değer); hassas ad (`...TOKEN` vb.) `valueFrom.secret` ile bağlanır; addon şifresi `sensitive: true`. Birleşik bir değer gerekiyorsa parçaları ayrı değişken olarak ver ve uygulamanda birleştir; köprü değişkenleri için `stack_kit` parçalıları doğrudan okur (`BRIDGE_<AD>_URL` + `BRIDGE_<AD>_TOKEN`, `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`).

`.env.example`: gizli olmayanlar için gerçekçi varsayılan, sırlar **boş**.

## 5. komuta.yaml

`template/komuta.yaml` ya da uygun örneği kopyala:

1. `name`, `target.project`, `target.connections.git`, `services[].source.repository` yer tutucularını doldurmak zorunda değilsin: bırak, plan oluşturulurken konsol bir pencerede sorar ([KOMUTA-YAML.md](KOMUTA-YAML.md#21-yer-tutucular-ve-konsolun-soruları)). Yine de yayın öncesi doğrula; repoda yalnız okuyucunun vereceği değerler için yer tutucu kalır.
2. `compute.plan`: `dz-nano` ücretsizdir ve çok hafif servisler içindir; çoğu servis için `dz-dev` yeterli. Ağır işler (Wine/MT5 gibi) `dz-premium`.
3. `network.public` yalnız gerekiyorsa.
4. `apply.createMissingProject: false`.

Alan alan rehber: [KOMUTA-YAML.md](KOMUTA-YAML.md).

## 6. plugins/ ekle (yalnız kit kullanıyorsan)

İsteğe bağlı kit'i kullanıyorsan `plugins/` klasörü geliştirici alanıdır: her `*.py` açılışta yüklenir. Bir örnek araç (`ornek.py`) ve README koy. Araç adı `<stack>.<eylem>`; yan etkisi/para hareketi olanlar `confirm=True`. Köprü için bkz. [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md).

Dockerfile `plugins/` klasörünü imaja kopyalamalı (şablonda var).

## 7. README ve docs

[README-STANDARD.md](README-STANDARD.md)'na göre `README.md` (EN) + `README.tr.md` (TR). Belgeler `docs/` içinde (EN), Türkçe çevirileri `docs/tr/` içinde: SETUP, DEVELOPER, FAQ. "Bilmekte fayda var" altına kapsam bilgilerini ve deneyemediğin şeyi okuyucunun nasıl doğrulayacağını yaz (örn. "Docker build'i `docker build .` ile doğrula").

## 8. Doğrula

```sh
python tools/validate_stack.py ../benim-stack --allow-placeholders   # yer tutucu kalmışsa
python tools/validate_stack.py ../benim-stack                          # yayın öncesi: kalan her yer tutucuyu listeler
```

Hataları [KOMUTA-YAML.md](KOMUTA-YAML.md) hata tablosuyla çöz. Komuta MCP'li bir ajan kullanıyorsan manifest'i ayrıca sunucu tarafında doğrulat ([SETUP-WITH-MCP.md](SETUP-WITH-MCP.md)).

## 9. Özel repoda dene

Komuta kaynaktan build ettiği için repoyu önce **private** aç, kendi hesabında yayınla (Planı incele → Yayınla), servis sağlıklı olana kadar izle. Sonra [RELEASE-CHECKLIST.md](RELEASE-CHECKLIST.md).

## 10. Yayınla

Kontrol listesi bittiğinde repoyu public yap ve [COMMUNITY-VIDEO.md](COMMUNITY-VIDEO.md) ile anlat.

## Sık yapılan hatalar

| Hata | Çözüm |
|---|---|
| Sırrı `.env.example`'a veya `komuta.yaml`'a gerçek değerle yazmak | Boş bırak / `secrets` kullan |
| Liste yerine harita yazmak | `- name: ...` listesi |
| `createMissingProject` bırakmak | `false` yaz, projeyi panelde aç |
| İki servise aynı disk | Servis başına disk veya addon |
| `http` probe tipi | `httpGet` |
| Hazır imaj | Dockerfile + kaynaktan build |

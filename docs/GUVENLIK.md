# Güvenlik kuralları

> EN: Security rules every stack must follow: no secrets in git, sensitive env names never inline, two-step confirmation for side effects,
> safe defaults. Access model: a public service URL is reachable by anyone with the link, so the app needs its own auth;
> Komuta sign-in is an optional extra layer and signIn:true locks out machines. Bridge gate closes /bridge, /mcp, /hook individually.

Bu kurallar yayınlanacak her stack için bağlayıcıdır. `tools/validate_stack.py` çoğunu otomatik denetler.

## 1. Repoda sır yok

Public repoda şunlar **asla** bulunmaz: token, API anahtarı, şifre, özel anahtar, chat id, hesap numarası, kişisel e-posta.

- Komuta'da sır `secrets` ile tanımlanır, değeri manifest'te durmaz: `generate` (Komuta üretir), `prompt` (tek kullanımlık güvenli forma sen girersin), `existing`.
- `.env.example` yalnız örnektir: sırlar **boş** (veya `changeme`); gerçek değer yalnız yerel `.env`'e girer, `.env` `.gitignore`'dadır.
- README, test ve örneklerde sahte değer gerekiyorsa açıkça sahte yaz (`example.com`, `0000...`, `changeme`).

Bir sır sızarsa: önce **iptal et/döndür**, sonra git geçmişinden temizle. Silmek yetmez.

### Hassas ad kuralı

Adı kimlik bilgisi gibi okunan değişken (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) hassas sayılır: inline `value` yasak, `secrets` + `valueFrom.secret` ile bağlanır, `sensitive: true` eklenir.

```yaml
# YANLIŞ
- name: BOT_TOKEN
  value: "<gerçek token>"
# DOĞRU
- name: BOT_TOKEN
  sensitive: true
  valueFrom:
    secret: bot-token
```

Addon'un ürettiği şifre/bağlantı dizesi `valueFrom.addon` ile bağlanır ve `sensitive: true` taşır; `prompt` sırrı yapılmaz.

### Kişisel değerler

`ADMIN_CHAT_ID`, `ALLOWED_CHAT_IDS`, hesap numaraları, kullanıcı adları kişisel veridir: manifest'te boş bırak veya prompt sırrı yap, `.env.example`'da boş bırak.

## 2. Varsayılan güvenli

| Alan | Güvenli varsayılan |
|---|---|
| Para/işlem yapan ürünler | Demo/kuru mod varsayılan; canlı yalnız açık, yazılı bir onayla (örn. `LIVE_ACK=I-ACCEPT-THE-RISK`) |
| Addon ağı | `network.access: private-only` |
| Servis erişimi | Yalnız gerekiyorsa `network.public: true`; gerekçesini README'de yaz |
| Köprü | `BRIDGE_TOKEN` zorunlu; yoksa kimliksiz çağrı kabul edilmez |
| Telegram | `ALLOWED_CHAT_IDS` boşken yalnız `/id` ve `/start` yanıt verir |
| Erişim | Herkese açık servis + uygulamanın kendi parolası/token'ı; kullanılmayan köprü yüzeyi kapalı (bölüm 4-5) |

## 3. Onay kuralı (iki adım)

Para hareketi veya geri dönüşsüz yan etki yaratan her araç `confirm=True` tanımlanır:

1. İlk çağrı **önizleme** + tek kullanımlık `confirm_id` döner, hiçbir şey yapmaz.
2. İkinci çağrı `confirm_id` ile gerçekten çalışır.

MCP üzerinden her zaman iki adımdır. HTTP köprüde yetkili çağıran `confirmed:true` ile tek adımda çalıştırabilir; `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP=true` bunu kapatır. Bu korumayı **gevşetme**. Ayrıntı: [KOPRU-SOZLESMESI.md](KOPRU-SOZLESMESI.md).

## 4. Erişim ve güvenlik modeli

**Servisin adresi herkese açıktır.** `network.public: true` olan bir servisin adresini bilen herkes ona istek atabilir; adresin "gizli" kalmasına güvenme. İki koruma katmanı vardır:

| Katman | Nerede yazılır | Kime uygulanır |
|---|---|---|
| 1. Uygulamanın kendi kimliği | Uygulama kodu: panel parolası, `BRIDGE_TOKEN`, `HOOK_SECRET` HMAC'i | Her istek; **her stack'te şart** |
| 2. Komuta girişi (isteğe bağlı) | `komuta.yaml` `access` + konsol/MCP | Seçilen yollar veya tüm site |

### Manifestte ne yazılır, ne yazılmaz

`komuta.yaml` içine `access.signIn`, `access.organization`, `access.allowIps`, `access.forwardIdentity` ve yol bazlı `access.paths` (yalnız `signIn: true`) yazılır (ayrıntı: [KOMUTA-YAML.md](KOMUTA-YAML.md#76-access)). Şunlar manifestte **yoktur**, yalnız Komuta konsolundan/MCP'den ayarlanır: girişsiz açık yollar ve webhook imzaları, yalnız seçili kişilere açık sayfalar, kişi paylaşımları, servis token'ları, özel ağ izinleri.

### `signIn: true` tüm siteyi kilitler

`access.signIn: true` servisin **bütün** yollarını Komuta girişinin arkasına alır. Giriş yapamayan her istemci kapıda kalır: n8n, MCP istemcisi (Claude Desktop), webhook gönderen siteler, başka stack'ler. Panel + makine yolu olan bir servise bunu yazmak onu işlevsiz bırakır.

### Hangi model hangi durumda

| Durum | Doğru model |
|---|---|
| Yalnız insanların kullandığı bir panel/site | `access.signIn: true` (tüm site) |
| Panel **ve** makine yolları (`/bridge`, `/mcp`, `/hook`) olan servis | Yol bazlı kural: Komuta girişi **yalnız panel yoluna** (örn. `/ui`); makine yolları kendi token/HMAC'iyle açık. Konsol/MCP ile ayarlanır; **canlıda uçtan uca denenmedi**. Veya Komuta girişi hiç kullanılmaz, panel kendi parolasını taşır |
| Telegram gibi dışarı doğru çalışan bot | Komuta korumasından etkilenmez (gelen istek yoktur, bot dışarıdaki API'yi çağırır) |
| Her durumda | Uygulamanın kendi kimliği açık kalır |

**Önerilen varsayılan:** herkese açık servis + uygulamanın kendi parolası (panel varsa, bkz. [PANEL-ISTEGE-BAGLI.md](PANEL-ISTEGE-BAGLI.md)) + **kullanılmayan makine yolları kapalı** (`BRIDGE_ENABLED=false`, `MCP_ENABLED=false`, `HOOKS_ENABLED=false` ile istediğini kapat). Komuta girişini ek katman olarak, ihtiyaç varsa yol bazlı ekle. Köprü yolları hiçbir zaman parolasız bırakılmaz: `BRIDGE_TOKEN`/`HOOK_SECRET` zorunludur.

### Komuta girişi açıkken makineleri bağlama

Komuta girişi (yol bazlı da olsa) bir yolu kapattığında, o yoldan konuşacak makineler için üç yol vardır. Bunlar Komuta'nın erişim ayarlarının (konsol/MCP) sunduğu özelliklerdir; durumları:

| Yol | Ne yapar | Durum |
|---|---|---|
| Girişsiz açık yol | Belirli yolları (örn. `/health`, `/bridge/`, `/mcp`, `/hook/`) Komuta girişinden muaf tutar; bu yollar kendi token/HMAC korumasını sürdürür | Uygulama tarafı (token/HMAC, 401/404 davranışı) kit testleriyle ve yerel çalıştırmayla **doğrulandı**; Komuta'daki kural **canlıda denenmedi** |
| Komuta servis token'ı | Makineler (n8n, betik) Komuta'nın verdiği servis token'ıyla kapıdan geçer | Komuta özelliği olarak vardır; bizim stack'lerle **denenmedi**; istemcinin gereken başlığı gönderebildiği kendi sürümünde denenmeli |
| Özel ağ izni | Aynı Komuta içindeki belirli servislerin birbirine özel ağ üzerinden ulaşmasına izin verir | Komuta özelliği olarak vardır; **denenmedi** |

Bu nedenle bugün güvenle belgelenebilen model: **panel kendi parolasını taşır, makine yolları kendi token/HMAC'iyle çalışır, Komuta girişi ya hiç yok ya da yalnız insanlara açık siteler için.** Yol bazlı kuralı manifestte yazamamak Komuta ekibine iletilen bir eksiktir (bkz. [KOMUTA-EKIBINE-NOTLAR.md](../../docs/KOMUTA-EKIBINE-NOTLAR.md), komuta-stack monorepo'sunda).

## 5. Köprü kapısı (`BridgeGate`)

Çekirdek `stack_kit`, köprü yüzeylerini ayrı ayrı kapatabilen bir **köprü kapısı** taşır: `/bridge/*`, `/mcp` ve `/hook/*`. **Kapalı yüzey 404 döner** (bilinmeyen yolla aynı yanıt, kimlik denetiminden önce).

| Env | Anlamı |
|---|---|
| `BRIDGE_ENABLED` | `/bridge/*` aç/kapat |
| `MCP_ENABLED` | `/mcp` aç/kapat |
| `HOOKS_ENABLED` | `/hook/*` aç/kapat |
| `DATA_DIR` | Kalıcı kapı durumu (`bridge-gate.json`, izin 600) |

Başlangıç değeri sırası: env → kalıcı durum → varsayılan (hepsi açık, geriye uyumlu). Kapıyı komut satırından yönet:

```sh
python -m stack_kit gate status
python -m stack_kit gate disable mcp            # bridge | mcp | hook | all
python -m stack_kit gate enable all
python -m stack_kit gate rotate                 # yeni köprü token'ı: YALNIZ BİR KEZ yazdırılır
python -m stack_kit gate rotate hook-secret
python -m stack_kit gate revoke token           # token | hook-secret
```

Bu komutlar `template/` kopyasında çalıştırılıp doğrulandı (`disable mcp` sonrası `/mcp` 404, `/bridge/manifest` 200). Kurallar:

- Token **bir kez** gösterilir; dosyada yalnız `sha256(tuz:token)` saklanır. Eski kapı token'ı `rotate` ile geçersiz olur; env `BRIDGE_TOKEN` ayrıca geçerli kalır.
- Hook sırrı HMAC için anahtarın kendisini gerektirdiğinden 600 izinli dosyada durur, hiçbir çıktıda geri verilmez.
- Hiçbir yüzey açık değilse ve env token yoksa rastgele token **üretilmez**.
- Başka süreçte (CLI) yapılan değişiklik yeniden başlatmadan uygulanır.
- Panelden yönetim isteğe bağlı komuta-stack-ui ile ([PANEL-ISTEGE-BAGLI.md](PANEL-ISTEGE-BAGLI.md)).

Sözleşme ayrıntısı: [KOPRU-SOZLESMESI.md](KOPRU-SOZLESMESI.md#10-köprü-kapısı).

## 6. Dışarıdan veri çeken araçlar

URL okuyan araçlar özel/loopback/link-local IP'lere ve yönlendirme sonrası bu adreslere erişemez (SSRF koruması), boyut ve süre sınırı taşır.

## 7. Günlük

Günlüğe token, `Authorization` başlığı veya chat içeriği yazma. Hata mesajlarında sır yansıtma.

## 8. Yayın öncesi

1. `python tools/validate_stack.py .` temiz.
2. Git geçmişinde sır yok (yalnız çalışma ağacı değil, `git log -p` de).
3. Public yapmadan önce repo private iken Komuta'da denendi.

Tam liste: [YAYIN-KONTROL-LISTESI.md](YAYIN-KONTROL-LISTESI.md).

## Konteyner kullanıcısı ve kalıcı disk (canlı denemeyle öğrenildi)

Komuta'da kalıcı disk kullanan bir stack'in imajı **uid/gid 1000 ile root olmadan** çalışmalı ve disk dizini imajda 1000'e ait olmalı (`useradd --uid 1000`, `chown 1000:1000 /data`, `USER 1000`). Root başlayıp çalışırken diski başka bir uid'e `chown` etme: ilk yayın sağlıklı çalışır ama sonraki güncelleme başlamaz ve rollout iptal olur (log: `can't create ... .komuta-seed.lock: Permission denied`). Çalışan örnek: `komuta-mt5-trader` imajı ve bu reponun `template/Dockerfile` dosyası.

*EN: Run the container as uid/gid 1000 without root and make the data directory owned by 1000 in the image. Do not start as root and chown the volume to another uid, or the next rollout will fail.*

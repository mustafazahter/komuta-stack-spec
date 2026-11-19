# Güvenlik kuralları

> EN: Security rules every stack must follow: no secrets in git, sensitive env names are never inline,
> side-effect tools need two-step confirmation, defaults must be safe (demo/dry modes, private addons,
> no public exposure unless asked). The validator scans for token-like strings, chat ids and emails.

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
| Komuta erişimi | Webhook almayan servislerde `access.signIn: true` düşünülebilir |

## 3. Onay kuralı (iki adım)

Para hareketi veya geri dönüşsüz yan etki yaratan her araç `confirm=True` tanımlanır:

1. İlk çağrı **önizleme** + tek kullanımlık `confirm_id` döner, hiçbir şey yapmaz.
2. İkinci çağrı `confirm_id` ile gerçekten çalışır.

MCP üzerinden her zaman iki adımdır. HTTP köprüde yetkili çağıran `confirmed:true` ile tek adımda çalıştırabilir; `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP=true` bunu kapatır. Bu korumayı **gevşetme**. Ayrıntı: [KOPRU-SOZLESMESI.md](KOPRU-SOZLESMESI.md).

## 4. Dışarıdan veri çeken araçlar

URL okuyan araçlar özel/loopback/link-local IP'lere ve yönlendirme sonrası bu adreslere erişemez (SSRF koruması), boyut ve süre sınırı taşır.

## 5. Günlük

Günlüğe token, `Authorization` başlığı veya chat içeriği yazma. Hata mesajlarında sır yansıtma.

## 6. Yayın öncesi

1. `python tools/validate_stack.py .` temiz.
2. Git geçmişinde sır yok (yalnız çalışma ağacı değil, `git log -p` de).
3. Public yapmadan önce repo private iken Komuta'da denendi.

Tam liste: [YAYIN-KONTROL-LISTESI.md](YAYIN-KONTROL-LISTESI.md).

## Konteyner kullanıcısı ve kalıcı disk (canlı denemeyle öğrenildi)

Komuta'da kalıcı disk kullanan bir stack'in imajı **uid/gid 1000 ile root olmadan** çalışmalı ve disk dizini imajda 1000'e ait olmalı (`useradd --uid 1000`, `chown 1000:1000 /data`, `USER 1000`). Root başlayıp çalışırken diski başka bir uid'e `chown` etme: ilk yayın sağlıklı çalışır ama sonraki güncelleme başlamaz ve rollout iptal olur (log: `can't create ... .komuta-seed.lock: Permission denied`). Çalışan örnek: `komuta-mt5-trader` imajı ve bu reponun `template/Dockerfile` dosyası.

*EN: Run the container as uid/gid 1000 without root and make the data directory owned by 1000 in the image. Do not start as root and chown the volume to another uid, or the next rollout will fail.*

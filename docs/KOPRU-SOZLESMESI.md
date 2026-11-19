# Köprü sözleşmesi (protokol v1)

> EN: The bridge contract every stack speaks: env vars (incl. split BRIDGE_<NAME>_URL/_TOKEN and WEBHOOKS_OUT_URL/_SECRET),
> auth, tool definitions, HTTP endpoints (/health, /bridge/manifest, /bridge/call, /hook, /bridge/events, /mcp), signed webhooks.
> Implemented by stack_kit (vendored into every stack). The curl examples were run against a real stack built from template/.

Köprü, bir stack'in **araçlarını** başka stack'lere, n8n'e, scriptlere ve MCP istemcilerine (Claude Desktop gibi) açan küçük bir HTTP sözleşmesidir. Aynı sözleşmeyi konuşan her stack birbirine bağlanır. Sözleşmeyi `stack_kit` uygular (stack'e vendor edilir, `stack_kit/VENDORED.txt` sürümü söyler); stack yazarı yalnız araç tanımlar. Kitin kendi başvurusu: komuta-stack-kit `docs/PROTOCOL.md` ve `docs/API.md`.

> Bu belgedeki `curl` ve imza komutları, `template/` içinden ayağa kaldırılan gerçek bir stack'e (`python -m app.main`) karşı çalıştırılıp çıktıları doğrulanmıştır.

```mermaid
flowchart LR
  A[n8n / script / başka stack] -->|POST /bridge/call/ornek.selam| S[Stack]
  C[Claude Desktop / MCP istemcisi] -->|POST /mcp| S
  X[Dış sistem] -->|POST /hook/ornek + imza| S
  S -->|emit: imzalı POST| W[WEBHOOKS_OUT adresleri]
```

Aşağıdaki örnekler şu ortamla çalışır (örnek değerler; gerçek token'ı komut geçmişine yazma):

```sh
BRIDGE_TOKEN=dev-token-change-me-0123456789 HOOK_SECRET=hook-secret-change-me \
HTTP_HOST=127.0.0.1 HTTP_PORT=18766 STACK_NAME=ornek PYTHONPATH=.:src python -m app.main   # template/ dizininde

export STACK=http://127.0.0.1:18766
export BRIDGE_TOKEN=dev-token-change-me-0123456789
export HOOK_SECRET=hook-secret-change-me
```

## 1. Ortam değişkenleri

| Değişken | Zorunlu | Anlamı |
|---|---|---|
| `BRIDGE_TOKEN` | evet | Köprü kimlik anahtarı. Yoksa rastgele üretilir ve günlüğe **bir kez** yazılır. Komuta'da `secrets` ile `generate` edin. |
| `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP` | hayır (false) | `true` ise HTTP köprüde de onay her zaman iki adımlıdır. |
| `HOOK_SECRET` | hayır | Gelen webhook imzası için. |
| `WEBHOOKS_OUT` | hayır | Giden olay adresleri: `url\|secret,url2\|secret2`. |
| `WEBHOOKS_OUT_URL[_N]` + `WEBHOOKS_OUT_SECRET[_N]` | hayır | Parçalı biçim (N = 2..9); `WEBHOOKS_OUT` listesinin sonuna eklenir. URL ve secret birlikte verilmeli. |
| `BRIDGES` | hayır | Bağlanılacak köprüler: `ad=url\|token,ad2=local`. |
| `BRIDGE_<AD>_URL` + `BRIDGE_<AD>_TOKEN` | hayır | Parçalı biçim; `BRIDGES` ile birleşir, aynı adda **parçalı kazanır**. `BRIDGE_<AD>_URL=local` yerel kayıt (token gerekmez). Köprü adı `<AD>`'ın küçük harfidir. |
| `PLUGINS_DIR` | hayır (`plugins`) | Eklenti klasörü. |
| `HTTP_HOST`, `HTTP_PORT` | hayır (`0.0.0.0`, `8080`) | Dinleme adresi/portu. |

### Neden parçalı değişkenler?

Komuta env değerlerini **birleştirmez** (interpolasyon yok); `valueFrom.service` yalnız URL/host, `valueFrom.secret` yalnız bir sır verir. `ad=url|token` ve `url|secret` gibi birleşik değerler manifestten üretilemez. `stack_kit` iki parçayı **doğrudan okur**; entrypoint betiği gerekmez:

| Parça değişkenler | Kit'in kurduğu |
|---|---|
| `BRIDGE_<AD>_URL` + `BRIDGE_<AD>_TOKEN` | `ad=url\|token` köprüsü (`BRIDGE_<AD>_URL=local`: yerel kayıt) |
| `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET` (çoklu için `_2` .. `_9`) | `url\|secret` hedefi |

URL parçası gizli değildir (`valueFrom.service` ile başka Stack'ten bile gelebilir), token/secret parçası `secrets` ile bağlanır. Yarım tanım (URL var, token/secret yok) sessizce atlanmaz; uygulama açılışta hata verir. Gizli içerikli birleşik değeri (`WEBHOOKS_OUT`, `BRIDGES`) `komuta.yaml`'a **inline yazma**.

## 2. Kimlik

`Authorization: Bearer <BRIDGE_TOKEN>` **veya** `X-Bridge-Token: <BRIDGE_TOKEN>`. Karşılaştırma sabit zamanlıdır. Token sorgu dizesinde (`?token=`) **kabul edilmez**.
Yalnız `GET /health` açıktır; `/bridge/manifest` dahil diğer her uç korumalıdır. Yüzeyler ayrıca köprü kapısıyla kapatılabilir (bölüm 10). IP başına kısa sürede çok sayıda kimlik hatasından sonra `429 rate_limited` (+ `Retry-After`) döner.

```sh
curl -s -o /dev/null -w "%{http_code}\n" "$STACK/bridge/manifest"          # 401
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/manifest"   # 200
```

## 3. Araç tanımı

```python
from stack_kit import tool

@tool(name, description=None, *, confirm=False, scope="read")   # scope: "read" | "trade" | "admin"
```

- Ad `<stack>.<eylem>`, küçük harf, nokta: `ornek.selam`, `mt5.buy`. MCP'de nokta alt çizgi olur (`ornek_selam`).
- Parametre şeması tip ipuçlarından (pydantic) üretilir. Senkron araçlar iş parçacığında çalışır.
- `confirm=True`: para hareketi / geri dönüşsüz yan etki. İki adımlı onay ister (bölüm 5).
- Kullanıcıya hata: `raise ToolError("mesaj", code="kod")`.

Şablondaki `plugins/ornek.py`: `ornek.selam` (okuma) ve `ornek.gonder` (`confirm=True`).

## 4. Uçlar

### `GET /health`

```sh
curl -s "$STACK/health"
# {"ok":true,"stack":"ornek","version":"0.1.0"}
```

### `GET /bridge/manifest`

```sh
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/manifest"
```

Gerçek yanıt (kısaltılmadan alan adları):

```json
{"protocol":1,"stack":"ornek","version":"0.1.0",
 "tools":[{"name":"ornek.selam","description":"Selam verir / Says hello",
           "input_schema":{"additionalProperties":false,"properties":{"isim":{"default":"dünya","type":"string"}},"type":"object"},
           "confirm":false,"scope":"read"},
          {"name":"ornek.gonder","description":"...","input_schema":{"...":"..."},"confirm":true,"scope":"admin"}],
 "events":[],"commands":[],"hooks":["ornek"],"plugin_errors":[]}
```

`events`, `commands`, `hooks`, `plugin_errors` bilgi amaçlıdır; bilmeyen istemci yok sayabilir. Bozuk bir plugin diğerlerini düşürmez; hatası `plugin_errors`'ta görünür.

### `POST /bridge/call/{name}`

Gövde: `{"args": {...}, "confirmed": false, "confirm_id": null}` (hepsi isteğe bağlı). Sınır: 1 MiB.

```sh
curl -s -X POST "$STACK/bridge/call/ornek.selam" \
  -H "Authorization: Bearer $BRIDGE_TOKEN" -H "Content-Type: application/json" \
  -d '{"args": {"isim": "Ada"}}'
# {"ok":true,"result":{"mesaj":"merhaba Ada"}}
```

| Durum | Yanıt | HTTP |
|---|---|---|
| Başarı | `{"ok": true, "result": ...}` | 200 |
| Onay gerekli | `{"ok": false, "needs_confirmation": true, "confirm_id": "cf_...", "preview": ..., "expires_in": 120}` | 200 |
| Hata | `{"ok": false, "error": {"code": "...", "message": "..."}}` | 400/401/404/409/422/429/500/504 |

### `POST /hook/{name}`: gelen webhook

Kimlik (biri yeterli): `X-Signature: sha256=<hmac(HOOK_SECRET, ham gövde)>`; veya Bearer/`X-Bridge-Token`; veya başka bir stack'in giden webhook başlıkları (`X-Stack-Timestamp` + `X-Stack-Signature`, anahtar `HOOK_SECRET`). Başlık ayarlayamayan kaynaklar (TradingView) için hook tanımında `body_secret_field` seçilebilir. Plugin'de `@hook("ornek")` ile bağlanır. Kimlik yanlışsa hook var olsa da olmasa da 401.

```sh
body='{"sinyal":"al"}'
sig=$(printf '%s' "$body" | openssl dgst -sha256 -hmac "$HOOK_SECRET" | sed 's/^.* //')
curl -s -X POST "$STACK/hook/ornek" -H "X-Signature: sha256=$sig" -H "Content-Type: application/json" -d "$body"
# {"ok":true,"result":{"alindi":{"sinyal":"al"}}}
```

### `GET /bridge/events?since=<id>&limit=<n>`

Bellekte halka tampon (varsayılan 500 olay). `since` verilen kimlikten **sonrakileri** döner; `last_id` ile yoklamaya devam edin. Süreç yeniden başlarsa kimlikler 1'den başlar.

```sh
curl -s -H "Authorization: Bearer $BRIDGE_TOKEN" "$STACK/bridge/events?since=0&limit=20"
# {"ok":true,"events":[{"id":1,"event":"ornek.selamlandi","ts":1795108697.494,"stack":"ornek","data":{"isim":"Ada"}}],"last_id":1}
```

### `POST /mcp`: MCP (Streamable HTTP, JSON-RPC 2.0)

Tek uç, yalnız POST; yanıtlar `application/json` (oturum/SSE yok; `GET /mcp` 405). Bearer token şart. Yöntemler: `initialize`, `notifications/initialized` (202), `ping`, `tools/list`, `tools/call`. Araç adı `.` → `_` (`ornek.gonder` ↔ `ornek_gonder`, `^[a-zA-Z0-9_-]{1,64}$`).

```sh
H=(-H "Authorization: Bearer $BRIDGE_TOKEN" -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream')

curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'
# {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2025-06-18","capabilities":{"tools":{"listChanged":false}},"serverInfo":{"name":"ornek","version":"0.1.0"},"instructions":"..."}}

curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
# {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"ornek_selam","title":"ornek.selam", ... "inputSchema":{...},"annotations":{...}}, ...]}}
```

## 5. Onay akışı (confirm)

`confirm=True` araçlar iki adımlıdır:

```sh
# 1. adım: önizleme. Araç ÇALIŞMAZ.
curl -s -X POST "$STACK/bridge/call/ornek.gonder" -H "Authorization: Bearer $BRIDGE_TOKEN" \
  -H "Content-Type: application/json" -d '{"args": {"hedef": "ali", "miktar": 5}}'
# {"ok":false,"needs_confirmation":true,"confirm_id":"cf_...","preview":{"tool":"ornek.gonder",...,"args":{"hedef":"ali","miktar":5}},"expires_in":120}

# 2. adım: aynı argümanlar + confirm_id ile onayla.
curl -s -X POST "$STACK/bridge/call/ornek.gonder" -H "Authorization: Bearer $BRIDGE_TOKEN" \
  -H "Content-Type: application/json" -d '{"args": {"hedef": "ali", "miktar": 5}, "confirm_id": "cf_..."}'
# {"ok":true,"result":{"hedef":"ali","miktar":5,"durum":"tamam"}}

# Aynı confirm_id'yi tekrar kullanma:
# {"ok":false,"error":{"code":"confirm_unknown","message":"confirm_id is unknown or was already used"}}
```

- `confirm_id` **araç adı + argüman özetine bağlıdır**, **tek kullanımlıktır** (başarısız deneme de yakar), 120 sn geçerlidir. Hata kodları: `confirm_unknown`, `confirm_expired`, `confirm_mismatch`.
- HTTP köprüde yetkili çağıran `"confirmed": true` ile tek adımda çalıştırabilir (`{"args": {"hedef": "veli"}, "confirmed": true}` → `{"ok":true,...}`). `BRIDGE_REQUIRE_CONFIRM_ROUNDTRIP=true` bunu kapatır.
- MCP'de **her zaman iki adım**: ilk `tools/call` "CONFIRMATION REQUIRED - the tool was NOT executed" metni ve `_confirm_id` döner; ikinci çağrı aynı argümanlar + `"_confirm_id": "cf_..."` ile yapılır. MCP'de `confirmed` kısayolu yoktur.

```sh
curl -s -X POST "$STACK/mcp" "${H[@]}" -d '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"ornek_gonder","arguments":{"hedef":"ali"}}}'
# ... "CONFIRMATION REQUIRED - the tool was NOT executed. ... again with exactly the same arguments plus \"_confirm_id\": \"cf_...\" ..."
```

- Telegram'da `needs_confirmation` satır içi düğmeli onaya dönüşür.

## 6. Olaylar ve giden webhook

`emit("ornek.selamlandi", data)` olayı bellek günlüğüne yazar ve her `WEBHOOKS_OUT` hedefine POST eder.

Başlıklar: `X-Stack-Event`, `X-Stack-Timestamp`, `X-Stack-Signature: sha256=<hmac(secret, timestamp + "." + gövde)>`.
Ağ hatası, 408, 429, 5xx üstel geri çekilmeyle yeniden denenir (en çok 5 deneme); diğer 4xx kesin hatadır. Kuyruk sınırlıdır, doluysa yeni olay webhook için düşürülür.

Alıcıda imza doğrulama (Python; kit'in giden webhook'una karşı çalıştırılıp doğrulandı):

```python
import hmac, hashlib

def verify(secret: str, timestamp: str, body: bytes, header: str) -> bool:
    expected = "sha256=" + hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header)
```

Node / n8n Code node (aynı algoritma; Node ile hesaplanıp Python sonucuyla eşleştirildi):

```js
const crypto = require('crypto');
const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(timestamp + '.' + body).digest('hex');
const ok = crypto.timingSafeEqual(Buffer.from(expected), Buffer.from(header));
```

Eski `timestamp` değerlerini (örn. 5 dakikadan eski) reddederek tekrar saldırısını (replay) engelle. İmza **ham gövde** üzerindendir. Kit'in `stack_kit.verify_signature(secret, body, timestamp, signature)` yardımcısı da vardır.

## 7. İstemci (stack'ten başka stack'i çağırma)

```python
from stack_kit import Bridges

bridges = Bridges.from_env()                 # BRIDGES ve/veya BRIDGE_<AD>_URL + _TOKEN
tools = await bridges.tools()                # tüm uzak/yerel araçlar (her girdide "bridge" alanı)
res = await bridges.call("ornek.selam", {"isim": "Ada"})   # onay için confirm_id= / confirmed=
```

`ad=local` / `BRIDGE_<AD>_URL=local` aynı süreçteki kaydı kullanır (birleşik servis). Uzak manifest 60 sn önbelleklenir. Ağ sorunları istisna değil sonuçtur (`timeout`, `unreachable`, `remote_error`); iki köprü aynı araç adını sunarsa `name_conflict`. Gerçek bir stack'e karşı doğrulandı: `BRIDGE_ORNEK_URL=http://127.0.0.1:18766` + `BRIDGE_ORNEK_TOKEN=...` ile `ornek.selam` çağrısı `{'ok': True, 'result': {'mesaj': 'merhaba Ada'}}` döndü.

## 8. İki stack'i Komuta'da bağlama

Sağlayıcı servisinde `network.public: true` olmalı; tüketici adresini `valueFrom.service.stack` ile alır, token'ı prompt sırrı olarak girer. Kit parçalı değişkenleri doğrudan okur:

```yaml
- name: BRIDGE_MT5_URL
  valueFrom:
    service:
      stack: mt5-trader
      name: mt5-trader
      property: url
- name: BRIDGE_MT5_TOKEN
  sensitive: true
  valueFrom:
    secret: mt5-bridge-token       # sağlayıcının BRIDGE_TOKEN değeri, prompt sırrı
```

Tam örnek: `examples/iki-stack-kopru.yaml`.

## 9. Telegram altyapısı ve CLI

- Telegram: uzun polling; `ALLOWED_CHAT_IDS` izin listesi (boşsa yalnız `/id` ve `/start` yanıt verir); `needs_confirmation` için satır içi düğmeler. Değişken: `TELEGRAM_BOT_TOKEN`.
- Kit CLI: `python -m stack_kit tools | call | doctor | new-plugin` (`tools` ve `call` çalıştırıldı; `doctor` sır değerini yazdırmaz).

n8n bağlama adımları: `examples/n8n-ile-kopru.md`.

## 10. Köprü kapısı

Çekirdekteki `BridgeGate`, üç yüzeyi **ayrı ayrı** kapatır: köprü (`/bridge/*`), MCP (`/mcp`) ve gelen webhook (`/hook/*`). Kapalı yüzey **404** döner (bilinmeyen yolla aynı gövde, kimlik denetiminden önce); `/health` her zaman açıktır.

| Env | Yüzey |
|---|---|
| `BRIDGE_ENABLED` | `/bridge/*` |
| `MCP_ENABLED` | `/mcp` |
| `HOOKS_ENABLED` | `/hook/*` |

```sh
python -m stack_kit gate status
python -m stack_kit gate disable mcp            # bridge | mcp | hook | all
python -m stack_kit gate enable all
python -m stack_kit gate rotate                 # yeni köprü token'ı, YALNIZ BİR KEZ yazdırılır
python -m stack_kit gate rotate hook-secret
python -m stack_kit gate revoke token           # token | hook-secret
```

Başlangıç değeri: env, sonra kalıcı durum (`DATA_DIR/bridge-gate.json`, izin 600), sonra varsayılan (hepsi açık). Kapı token'ı yalnız özet olarak saklanır ve bir kez gösterilir; env `BRIDGE_TOKEN` ayrıca geçerlidir. `disable mcp` sonrası `/mcp` 404, `/bridge/manifest` 200 döndüğü bir stack'te denendi. Kullanmadığın yüzeyi kapat; model için bkz. [GUVENLIK.md](GUVENLIK.md#5-köprü-kapısı-bridgegate). Panelden yönetim isteğe bağlıdır: [PANEL-ISTEGE-BAGLI.md](PANEL-ISTEGE-BAGLI.md).

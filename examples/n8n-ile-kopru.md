# n8n ile köprü

> EN: Connect a stack to n8n in both directions: n8n calls stack tools over the bridge (HTTP Request node),
> and the stack pushes signed events to an n8n Webhook node (WEBHOOKS_OUT). Secrets are passed as
> separate parts (WEBHOOKS_OUT_URL + WEBHOOKS_OUT_SECRET) that stack_kit reads directly.

İki yön de aynı köprü sözleşmesini kullanır ([docs/KOPRU-SOZLESMESI.md](../docs/KOPRU-SOZLESMESI.md)).

```mermaid
flowchart LR
  N[n8n] -->|HTTP Request: /bridge/call/ad| S[Stack]
  S -->|WEBHOOKS_OUT: imzalı POST| W[n8n Webhook node]
```

## Yön 1: n8n stack'in aracını çağırır

1. n8n'de **HTTP Request** node'u ekle.
2. Method `POST`, URL `https://<stack-adresi>/bridge/call/<arac-adi>` (ör. `.../bridge/call/mt5.price`).
3. Authentication: **Header Auth**; ad `Authorization`, değer `Bearer <BRIDGE_TOKEN>`. Token'ı n8n credential'ına koy, workflow JSON'una düz yazma.
4. Body (JSON): `{"args": {"symbol": "XAUUSD"}}`.
5. `confirm=True` araçlarda yanıt `needs_confirmation: true` döner: onay için bir kişiye/Telegram'a sor, onaylanırsa **aynı argümanlar + `confirm_id`** ile ikinci bir HTTP Request gönder. Onayı otomatik atlama; para hareketi araçlarını n8n'den onaysız çalıştırma.

Yetkili çağıran tek adımda `"confirmed": true` gönderebilir; bunu yalnız bilinçli ve güvenli akışlarda kullan.

## Yön 2: stack olayı n8n'e gönderir

1. n8n'de **Webhook** node'u ekle (HTTP Method `POST`, bir yol seç, **Production URL**'yi al).
2. Stack'in `komuta.yaml` dosyasında iki parçayı ver:

```yaml
secrets:
  - name: n8n-webhook-secret
    source: prompt            # n8n tarafında kullanacağın imza sırrı
    required: true
services:
  - name: <servis-adi>
    # ...
    env:
      - name: WEBHOOKS_OUT_URL
        value: https://<n8n-adresin>/webhook/<yol>
      - name: WEBHOOKS_OUT_SECRET
        sensitive: true
        valueFrom:
          secret: n8n-webhook-secret
```

stack_kit bu iki parçayı doğrudan okur (`WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`; birden çok hedef için `_2` .. `_9`). Komuta env değerlerini birleştirmediği için `WEBHOOKS_OUT="url|secret"` biçimini manifestte yazma.

3. n8n'de Webhook'tan sonra bir **Code** node'u ile imzayı doğrula:

```js
const crypto = require('crypto');
const secret = $env.WEBHOOK_SECRET;   // n8n'e ortam değişkeni olarak ver; workflow'a yazma
const h = $input.first().json.headers;
const ts = h['x-stack-timestamp'];
const body = JSON.stringify($input.first().json.body);   // ham gövdeyle aynı olmalı
const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(ts + '.' + body).digest('hex');
if (expected !== h['x-stack-signature']) throw new Error('imza geçersiz');
return $input.all();
```

> Dikkat: imza **ham gövde** üzerinden hesaplanır. n8n gövdeyi ayrıştırıp yeniden serileştirirse bayt düzeni değişebilir; böyle olursa Webhook node'unda "Raw Body" seçeneğini aç ve ham metni kullan. Bu adım kendi n8n sürümünde denenmelidir (bu depoda canlı n8n ile denenmedi).

Header adları: `X-Stack-Event`, `X-Stack-Timestamp`, `X-Stack-Signature`.

## n8n'i de Komuta'da çalıştırıyorsan

n8n'in kendi Stack'i varsa (public servis) servisin adresi yayından sonra panelde görünür. `WEBHOOKS_OUT_URL` **tam** webhook adresi olmalıdır (yol dahil); Komuta env değerlerini birleştirmediği için `valueFrom.service` adresi (`url`) ile `/webhook/<yol>` eklenemez. Bu yüzden n8n'in yayınlanmış adresini ve webhook yolunu elle birleştirip `value:` olarak yaz. (`valueFrom.service.stack` yine `BRIDGE_<AD>_URL` gibi **yalnız adres** isteyen değişkenler içindir.)

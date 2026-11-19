---
name: write-komuta-yaml
description: Write or fix a komuta.yaml (Komuta Stack v1 manifest) so it passes local and server validation. Use for "komuta.yaml yaz", "manifest hatası", "fix komuta.yaml".
---

# write-komuta-yaml

Tek iş: kurallara uyan, sırsız bir `komuta.yaml` yaz veya düzelt.

1. Kurallar: `docs/KOMUTA-YAML.md`. Başlangıç noktası `examples/*.yaml` (en yakın olanı kopyala).
2. Temel kurallar: kök düz `version: 1`; `secrets`/`addons`/`services`/`domains`/`env`/`ports`/`storage` **liste**; `compute.plan` paket adı; `health.*.type` `httpGet|tcpSocket|exec` (httpGet'te `path` ve `port`); hassas adlı env'de inline `value` yasak; addon `password`/`connectionString` `sensitive: true`; `apply.createMissingProject: false`; hazır imaj yok; job/cronjob'da `storage`, `health`, `ports`, `compute.replicas`, `rollout`, `network.public` yasak, cronjob `schedule.cron` ister.
3. Yerel denetim (yer tutucu varsa `--allow-placeholders`):
   ```sh
   python tools/validate_stack.py komuta.yaml --allow-placeholders
   ```
4. Komuta MCP bağlıysa manifest'i sunucuda da doğrulat; sırları asla manifest'e veya sohbete yazma.
5. Hata kodunun çözümü: `docs/KOMUTA-YAML.md` bölüm 9.

Kural: değer uydurma (proje adı, Git bağlantı adı kullanıcıya özgüdür); bilmiyorsan yer tutucu bırak.

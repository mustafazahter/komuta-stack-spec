# MCP ajanıyla kurulum

> EN: Install a stack by handing it to an MCP-capable agent (Claude Code, etc.) connected to Komuta.
> The agent reads komuta.yaml, validates it, shows the plan, asks for your approval, and sends secrets
> through a one-time secure form (never through chat). You approve every paid or public resource.

Komuta MCP'ye bağlı bir ajan (örn. Claude Code) stack'i senin yerine hazırlayıp yayınlayabilir. Sen kararları verirsin; sırlar sohbete yazılmaz.

## Akış

```mermaid
sequenceDiagram
  participant S as Sen
  participant A as MCP ajanı
  participant K as Komuta
  S->>A: "Bu stack'i kur: github.com/<kullanici>/<repo>"
  A->>S: proje, paket, public/özel, otomatik deploy soruları
  A->>A: komuta.yaml yazar/okur
  A->>K: doğrula ve planla
  K-->>A: plan (eylemler, maliyet, riskler)
  A->>S: planı gösterir, onay ister
  A->>S: sırlar için tek kullanımlık güvenli form bağlantısı
  S->>K: sır değerlerini forma girer
  S->>A: "kaydettim"
  A->>K: uygula ve izle
```

## Adımlar

1. Ajana repoyu ver: *"Bu repodaki stack'i Komuta'ya kur."* Ajan `komuta.yaml`'ı repo kökünde bulur ve değişmeden korur.
2. Sorulara yanıt ver (her biri ayrı soru): hangi **proje**, hangi **hesaplama paketi** (fiyatıyla), servis **public mi özel mi**, **otomatik deploy** açık mı.
3. Ajan manifest'i doğrulatır. Hatalar varsa düzeltir ya da sana sorar.
4. **Planı incele**: ne yaratılacak, aylık maliyet, public/kalıcı kaynaklar, riskler. Plan 30 dakika geçerlidir; süre dolarsa yeniden planlanır.
5. Prompt sırları için ajan sana **tek kullanımlık güvenli form** bağlantısı verir. Değerleri yalnız oraya gir; ajana, sohbete veya repoya yazma. `generate` ve `existing` sırlar formda sorulmaz.
6. "Kaydettim" de. Ajan onay kapısında özeti gösterir; **açık onayını** vermeden uygulamaz.
7. Ajan uygulamayı ve servisin build/deploy durumunu izler; sonunda adresi, sağlık durumunu ve paket bilgisini verir.

## Ön koşullar

- Projeyi panelde **önceden** oluştur (Stack proje yaratmaz) veya ajanın senin onayınla oluşturmasına izin ver.
- Komuta'da Git bağlantın ve container image deposu (registry) hazır olmalı; repo bağlantıya açık olmalı.
- Dockerfile'ın repo dalında (branch) bulunmalı; ajan git komutu çalıştırıp push yapmaz, bunu sen yaparsın.

## Güvenlik

- Ajan sırrı sohbetten istemez, manifest'e yazmaz.
- Public servis, ücretli kaynak, kalıcı disk, var olan kaynağı devralma (Devral/Adopt) ve güvenlik gevşetmeleri senin açık yanıtını bekler.
- Hata olursa ajan başarılı/başarısız/engellenen kaynakları ayrı gösterir ve yeniden denemeden önce sana sorar.

## Kendi stack'ini ajanla hazırlamak

`komuta.yaml`'ı sıfırdan ajanla yazdıracaksan şablonu ver (`template/`) ve şunu iste: *"komuta.yaml'ı KOMUTA-YAML.md kurallarına göre yaz, sonra `python tools/validate_stack.py .` çalıştır, ardından Komuta doğrulamasından geçir."* Bu depodaki `.claude/skills/` becerileri aynı adımları tarif eder.

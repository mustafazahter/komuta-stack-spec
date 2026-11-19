# README standardı

> EN: Every stack ships a Turkish README.md (primary) and README.en.md (second) with the same structure:
> hero, badges, contents, what it is, install in 5 steps, options table, security, developer area,
> bridges, known limits. No unverified claims or commands. The validator checks presence and key topics.

Her stack **README.md** (TR ana) ve **README.en.md** (EN ikinci) ile gelir. Aynı yapı, aynı iddialar.

## Zorunlu bölümler (sırayla)

1. **Başlık bloğu** (ortalanmış): ad, tek cümlelik vaat, rozetler (Komuta Stack v1, MIT, dil bağlantısı). Gerekirse logo/afiş.
2. **İçindekiler**: bölümlere bağlantılar.
3. **Nedir**: iki üç cümle + bir mermaid şeması.
4. **Kurulum**: "5 dakikada" akışı. Dürüst anlatım: konsolda URL ile ön-doldurma yoktur; `komuta.yaml` içeriği yapıştırılır, plan onaylanır.
   - Fork → `<...>` doldur → `console.komuta.io/stacks/new` → Kaynak → komuta.yaml → Planı incele → Yayınla.
   - MCP ile kurulum bağlantısı.
5. **Seçenekler**: tablo (alan, varsayılan, açıklama, aylık maliyet). Opsiyonlu manifestler `examples/` altında.
6. **Güvenlik**: sır yönetimi, onay kuralı, güvenli varsayılanlar.
7. **Geliştirici alanı**: `plugins/`, örnek araç, beceriler (`.claude/skills/`).
8. **Köprüler**: başka stack/n8n/MCP bağlama özeti.
9. **Bilinen sınırlar**: yapılmayan/doğrulanmayan şeyler **açıkça** (örn. "Docker build bu depoda denenmedi").

## Kurallar

- **Çalışmayan komut yok.** README'deki her komut çalıştırıp doğrulanmış olmalı. Doğrulanmayanı "doğrulanmadı" diye işaretle.
- **Doğrulanmamış iddia yok.** "Test edildi" demek için testi çalıştır.
- Fiyatlar paket adıyla ve "yaklaşık/aylık" olarak yazılır; kesin rakamı Komuta planı gösterir.
- Terimler konsoldaki gibi: Kaynak, komuta.yaml, Planı incele, Yayınla; Secret çevrilmez.
- Kod tanımlayıcıları İngilizce, açıklamalar TR (+EN README'de EN).
- Kişisel değer, gerçek token, gerçek chat id yok.
- Başlık sırası ve bölüm adları TR/EN'de eşleşir.

## Komuta'ya geri bildirim

README'de Komuta'dan kaynaklanan bir sınırı (örn. URL ile ön-doldurma yok, yol bazlı erişim kuralı manifestte yazılamıyor) "Bilinen sınırlar"da dürüstçe belirt. Komuta ekibine iletilen eksikler ve öneriler: [KOMUTA-EKIBINE-NOTLAR.md](../../docs/KOMUTA-EKIBINE-NOTLAR.md) (komuta-stack monorepo'sunda); belgeyi kopyalama, bağlantı ver.

## Doğrulayıcı

`validate_stack.py` şunları denetler: iki README var mı, anahtar konular (TR: kurulum, komuta.yaml, güvenlik, geliştirici; EN: install, security) geçiyor mu, doldurulmamış `<YER-TUTUCU>` kalmış mı. Şablon: `template/README.md`.

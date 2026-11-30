[English](../README-STANDARD.md) · Türkçe

# README standardı

Her stack **README.md** (İngilizce, ana) ve **README.tr.md** (Türkçe çeviri) ile gelir. Aynı yapı, aynı iddialar. Her ikisinin başında diğerine giden dil geçiş bağlantısı/rozeti bulunur (README.md'de "Türkçe", README.tr.md'de "English").

## Dil kuralı (bu repo tüm stack'ler için tanımlar)

| Ne | Dil | Nerede |
|---|---|---|
| `README.md` | İngilizce | repo kökü |
| `README.tr.md` | Türkçe çeviri, aynı yapı | repo kökü |
| Belgeler | `docs/` içinde İngilizce; her birinin Türkçe çevirisi `docs/tr/` içinde (aynı dosya adı) | `docs/`, `docs/tr/` |
| Ajan dosyaları: `CLAUDE.md`, `AGENTS.md`, her `SKILL.md` | Yalnız İngilizce, Türkçe kopya yok | repo kökü, `.claude/skills/` |

- İngilizce belgenin ilk satırı `English · [Türkçe](tr/AD.md)`; Türkçe belgenin ilk satırı `[English](../AD.md) · Türkçe`.
- Kod tanımlayıcıları, komutlar, yollar, YAML anahtarları, ortam değişkeni adları ve hata kodları çevrilmez. Türkçe olan ürün çıktısı dizgileri olduğu gibi tırnak içinde kalır.
- Bağlantılardaki bağlantı çapaları (anchor), bağlantıyı veren dosyanın dilindeki başlığı izler.

## Zorunlu bölümler (sırayla)

1. **Başlık bloğu** (ortalanmış): ad, tek cümlelik vaat, rozetler (Komuta Stack, MIT, dil bağlantısı). Gerekirse logo/afiş.
2. **İçindekiler**: bölümlere bağlantılar.
3. **Nedir**: iki üç cümle + bir mermaid şeması.
4. **Kurulum**: "5 dakikada" akışı. Dürüst anlatım: `komuta.yaml` içeriği yapıştırılır (ya da şablon bağlantısıyla yüklenir), **Plan oluştur** YAML'ın açık bıraktığı değerleri sorar, plan onaylanır; ondan önce hiçbir şey çalışmaz.
   - `console.komuta.io/stacks/new` → Kaynak → `komuta.yaml` yapıştır ya da yükle → **Plan oluştur** → "Stack'in nereye kurulacağını seç" penceresi (proje, bağlantılar, repo) → planı incele → Yayınla. Okuyucunun yer tutucuları önceden doldurması gerekmez; bkz. [KOMUTA-YAML.md](KOMUTA-YAML.md#21-yer-tutucular-ve-konsolun-soruları).
   - Repo **herkese açıksa** bir "Komuta'ya kur" bağlantısı ekle: `https://console.komuta.io/stacks/new?template=<GitHub dosya bağlantısı>`, örn. `https://console.komuta.io/stacks/new?template=https://github.com/<kullanici>/<repo>/blob/main/komuta.yaml`. "Şablondan kur" kartını açar. Yalnız herkese açık GitHub `.yaml`/`.yml` bağlantıları kabul edilir (`github.com/.../blob|raw/...` ya da `raw.githubusercontent.com/...`), en çok 1 MiB, kimlik bilgisi olmadan çekilir. Yalnızca düzenleyiciyi doldurur: okuyucu YAML'ı inceler ve plan onaylanmadan hiçbir şey çalışmaz. Özel (private) repoda çalışmaz.
   - MCP ile kurulum bağlantısı.
5. **Seçenekler**: tablo (alan, varsayılan, açıklama, aylık maliyet). Opsiyonlu manifestler `examples/` altında.
6. **Güvenlik**: sır yönetimi, onay kuralı, güvenli varsayılanlar.
7. **Geliştirici alanı**: stack isteğe bağlı komuta-stack-kit'i kullanıyorsa: `plugins/`, örnek araç, beceriler (`.claude/skills/`). Kit'siz stack bunun yerine nasıl build edilip genişletileceğini söyler. Kit'in zorunlu olduğunu ima etme.
8. **Köprüler**: başka stack/n8n/MCP bağlama özeti.
9. **Bilinen sınırlar**: yapılmayan/doğrulanmayan şeyler **açıkça** (örn. "Docker build bu depoda denenmedi").

## Kurallar

- **Çalışmayan komut yok.** README'deki her komut çalıştırıp doğrulanmış olmalı. Doğrulanmayanı "doğrulanmadı" diye işaretle.
- **Doğrulanmamış iddia yok.** "Test edildi" demek için testi çalıştır.
- Fiyatlar paket adıyla ve "yaklaşık/aylık" olarak yazılır; kesin rakamı Komuta planı gösterir.
- Terimler konsoldaki gibi: Kaynak, komuta.yaml, Plan oluştur, Yayınla; Secret çevrilmez.
- Kod tanımlayıcıları İngilizce, açıklamalar dosyanın diliyle.
- Kişisel değer, gerçek token, gerçek chat id yok.
- Başlık sırası ve bölüm adları README.md ile README.tr.md arasında eşleşir.

## Komuta'ya geri bildirim

README'de Komuta'dan kaynaklanan bir sınırı (örn. kurulum bağlantısı özel repoda çalışmıyor, yol bazlı erişim kuralı manifestte yazılamıyor) "Bilinen sınırlar"da dürüstçe belirt. Komuta ekibine iletilen eksikler ve öneriler: [KOMUTA-EKIBINE-NOTLAR.md](../../../docs/KOMUTA-EKIBINE-NOTLAR.md) (komuta-stack monorepo'sunda); belgeyi kopyalama, bağlantı ver.

## Doğrulayıcı

`validate_stack.py` şunları denetler: iki README var mı (`README.md` ve `README.tr.md`), anahtar konular (README.md: install, security; README.tr.md: kurulum, komuta.yaml, güvenlik, geliştirici) geçiyor mu, her README başında diğerine bağlantı veriyor mu, doldurulmamış `<YER-TUTUCU>` kalmış mı. Eski düzen (`README.md` Türkçe + `README.en.md` İngilizce) hata değildir: doğrulayıcı nasıl taşınacağını söyleyen bir `README_LEGACY_LAYOUT` uyarısı verir (`git mv README.md README.tr.md`, `git mv README.en.md README.md`, sonra dil geçiş bağlantılarını değiştir). Şablon: `template/README.md`.

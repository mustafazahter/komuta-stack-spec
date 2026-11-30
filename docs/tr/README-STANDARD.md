[English](../README-STANDARD.md) · Türkçe

# README standardı

Her stack **README.md** (İngilizce, ana) ve **README.tr.md** (Türkçe çeviri) ile gelir. Aynı yapı, aynı iddialar. Her ikisinin başında, gezinme satırının ilk öğesi olarak diğerine giden dil geçiş bağlantısı bulunur (README.md'de "Türkçe", README.tr.md'de "English").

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

1. **Başlık bloğu** (`<div align="center">`, her stack'te aynı düzen):
   - Afiş (`assets/komuta-stack-banner.svg`), `#` başlık (ad), kalın tek cümlelik vaat, bir iki cümle açıklama.
   - Repo **herkese açıksa** rozetlerin üstünde büyük bir **Komuta'ya kur** düğmesi (`style=for-the-badge`, `?template=` bağlantısı; aşağıya bkz.). README.md'de etiketi "Install on Komuta".
   - Rozetler yalnız bilgi verir, bu sırayla ve bu renklerle: `Komuta Stack` (0A7EA4, komuta.io Stacks belgesine), `python 3.12` (3776AB, Python logolu), stack'e özel rozetler (örn. `MCP Streamable HTTP` 6E56CF), `tests pytest` (success, `tests/`'e), `license MIT` (green, `LICENSE`'a). Rozet etiketleri iki README'de de İngilizcedir; bağlantılar dosyanın diline göre (`docs/` ya da `docs/tr/`).
   - Dil seçimi rozet değil, yazı bağlantısıdır ve gezinme satırının başındadır: README.md'de `English · [Türkçe](README.tr.md) · [Belge](docs/...) · ...`, README.tr.md'de `[English](README.md) · Türkçe · [Belge](docs/tr/...) · ...`. Ardından en önemli 3-8 belge.
2. **İçindekiler**: bölümlere bağlantılar.
3. **Nedir**: iki üç cümle + bir mermaid şeması.
4. **Kurulum**: "5 dakikada" akışı. Dürüst anlatım: `komuta.yaml` içeriği yapıştırılır (ya da şablon bağlantısıyla yüklenir), **Plan oluştur** YAML'ın açık bıraktığı değerleri sorar, plan onaylanır; ondan önce hiçbir şey çalışmaz.
   - `console.komuta.io/stacks/new` → Kaynak → `komuta.yaml` yapıştır ya da yükle → **Plan oluştur** → "Stack'in nereye kurulacağını seç" penceresi (proje, bağlantılar, repo) → planı incele → Yayınla. Okuyucunun yer tutucuları önceden doldurması gerekmez; bkz. [KOMUTA-YAML.md](KOMUTA-YAML.md#21-yer-tutucular-ve-konsolun-soruları).
   - Repo **herkese açıksa** bir "Komuta'ya kur" bağlantısı ekle: `https://console.komuta.io/stacks/new?template=<GitHub dosya bağlantısı>`, örn. `https://console.komuta.io/stacks/new?template=https://github.com/<kullanici>/<repo>/blob/main/komuta.yaml`. "Şablondan kur" kartını açar. Herkese açık GitHub `.yaml`/`.yml` bağlantılarını kabul eder (`github.com/.../blob|raw/...` ya da `raw.githubusercontent.com/...`), en çok 1 MiB, kimlik bilgisi olmadan çekilir. Yalnızca düzenleyiciyi doldurur: okuyucu YAML'ı inceler ve plan onaylanmadan hiçbir şey çalışmaz. Özel (private) bir repo için okuyucu `komuta.yaml` içeriğini yapıştırır.
   - MCP ile kurulum bağlantısı.
5. **Seçenekler**: tablo (alan, varsayılan, açıklama, aylık maliyet). Opsiyonlu manifestler `examples/` altında.
6. **Güvenlik**: sır yönetimi, onay kuralı, güvenli varsayılanlar.
7. **Geliştirici alanı**: stack isteğe bağlı komuta-stack-kit'i kullanıyorsa: `plugins/`, örnek araç, beceriler (`.claude/skills/`). Kit'siz stack bunun yerine nasıl build edilip genişletileceğini söyler. Kit'in zorunlu olduğunu ima etme.
8. **Köprüler**: başka stack/n8n/MCP bağlama özeti.
9. **Bilmekte fayda var**: okurun bilmesi gereken kapsam ve doğrulama bilgisi, yapıcı dille: neyin nasıl yapıldığı, neyin nerede denendiği (örn. "Kurulum bağlantısı herkese açık repolarda; özel repoda `komuta.yaml` yapıştırılır", "Docker build'ini kendi makinende `docker build .` ile doğrula").

## Kurallar

- **Çalışmayan komut yok.** README'deki her komut çalıştırıp doğrulanmış olmalı. Doğrulanmayanı okuyucu için bir adım olarak yaz (örn. "Docker build'i `docker build .` ile doğrula").
- **Doğrulanmamış iddia yok.** "Test edildi" demek için testi çalıştır.
- **Olumlu ve yapıcı dil.** Okura olmayanı değil, nasıl yapıldığını anlat: "X yoktur, Y yap" yerine "Y ile yapılır". İhtiyaç yoksa olmayan bir özellikten hiç bahsetme. Güvenlik kuralları, risk uyarıları ve okurun bir adımını değiştiren sınırlar kalır; onlar da "şunu yap" biçiminde yazılır.
- Fiyatlar paket adıyla ve "yaklaşık/aylık" olarak yazılır; kesin rakamı Komuta planı gösterir.
- Terimler konsoldaki gibi: Kaynak, komuta.yaml, Plan oluştur, Yayınla; Secret çevrilmez.
- Kod tanımlayıcıları İngilizce, açıklamalar dosyanın diliyle.
- Kişisel değer, gerçek token, gerçek chat id yok.
- Başlık sırası ve bölüm adları README.md ile README.tr.md arasında eşleşir.

## Platformdan gelen kapsam

Okurun adımını etkileyen bir platform kapsamını (örn. kurulum bağlantısı herkese açık repolar için) "Bilmekte fayda var"da, okurun ne yapacağını söyleyerek yaz. Komuta ekibine öneriler README'ye değil, ekip kanalına gider.

## Doğrulayıcı

`validate_stack.py` şunları denetler: iki README var mı (`README.md` ve `README.tr.md`), anahtar konular (README.md: install, security; README.tr.md: kurulum, komuta.yaml, güvenlik, geliştirici) geçiyor mu, her README başında diğerine bağlantı veriyor mu, doldurulmamış `<YER-TUTUCU>` kalmış mı. Eski düzen (`README.md` Türkçe + `README.en.md` İngilizce) hata değildir: doğrulayıcı nasıl taşınacağını söyleyen bir `README_LEGACY_LAYOUT` uyarısı verir (`git mv README.md README.tr.md`, `git mv README.en.md README.md`, sonra dil geçiş bağlantılarını değiştir). Şablon: `template/README.md`.

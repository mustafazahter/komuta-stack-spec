[English](../COMMUNITY-VIDEO.md) · Türkçe

# Bir stack nasıl anlatılır? (video ve topluluk rehberi)

Hedef: izleyici stack'i kurmaya ve **kendi stack'ini yapmaya** çekilsin.

## Video iskeleti (3-5 dk)

| Süre | Bölüm | İçerik |
|---|---|---|
| 0:00-0:15 | Kanca | Sonucu göster: çalışan şey (bot cevap veriyor, grafik akıyor). "Bunu 5 dakikada kuruyorsun." |
| 0:15-0:45 | Ne bu | Stack nedir (tek repo, tek dosya), bu stack ne yapar. Şema. |
| 0:45-2:15 | Kurulum | console.komuta.io/stacks/new → Kaynak → `komuta.yaml` yapıştır → **Plan oluştur** → "Stack'in nereye kurulacağını seç" penceresi (proje, bağlantılar, repo) → planı incele → sırlar (güvenli form) → Yayınla. Yer tutucuları önceden doldurmak gerekmez. Gerçek zamanlı kes, bekleme anlarını hızlandır. |
| 2:15-3:15 | Kullanım | 2-3 gerçek komut/araç. Onay akışını göster (iki adım). |
| 3:15-4:15 | Kendine göre yap | `plugins/` içine 10 satırlık araç ekle, push et, yeniden deploy, yeni araç çalışıyor. |
| 4:15-4:45 | Bağlama | Köprü: n8n veya ikinci stack ile bağla (kısa). |
| 4:45-5:00 | Çağrı | "Kendi stack'ini yap" çağrısı + bağlantılar. |

## Çekim listesi

- [ ] Başlık planı: stack adı + tek cümle vaat
- [ ] Şema (README'deki mermaid) ekran görüntüsü
- [ ] Repodaki `komuta.yaml` (yer tutucular olduğu gibi duruyor)
- [ ] Konsol: `stacks/new` sayfası, yapıştırma, **Plan oluştur**, "Stack'in nereye kurulacağını seç" penceresi, plan inceleme ekranı (harcama limiti ve kaynak başı maliyet görünür)
- [ ] Güvenli sır formu (**değerleri bulanıklaştır / sahte değer**, gerçek token'ı asla gösterme)
- [ ] Yayınla → koşu durumu (Kuyrukta → Hazırlanıyor → Başarılı)
- [ ] Ürünün çalıştığı an (Telegram/arayüz)
- [ ] `plugins/` ekleme, push, yeniden deploy
- [ ] Köprü örneği (n8n/ikinci stack)
- [ ] Kapanış kartı: repo adresi, "kendi stack'ini yap" bağlantısı

## Ekran güvenliği

- Gerçek token, API anahtarı, chat id, e-posta, hesap numarası **ekranda olmasın**. Demo hesap, test botu, sahte değer kullan.
- Terminal geçmişini ve `.env`'i çekimden önce temizle/gizle.
- Konsolda hesap bilgisi görünen alanları kırp veya bulanıklaştır.
- Demo modda çek (para hareketi yapan ürünlerde gerçek hesap kullanma).

## Açıklama şablonu

```
<STACK-ADI>: <tek cümlelik vaat>

Kurulum (5 dk): <repo-adresi>
1. console.komuta.io/stacks/new > Kaynak > komuta.yaml yapıştır (ya da dosyayı yükle) > Plan oluştur
2. "Stack'in nereye kurulacağını seç" penceresini cevapla (proje, bağlantılar, repo); YAML'ı önceden düzenlemek gerekmez
3. Planı incele > sırları güvenli forma gir > Yayınla

00:00 Kanca
00:15 Stack nedir
00:45 Kurulum
02:15 Kullanım
03:15 Kendine göre yap (plugins/)
04:15 Bağlama (n8n / ikinci stack)
04:45 Kendi stack'ini yap

Kendi stack'ini yap: <stack-spec repo adresi>
Güvenlik notu: sırlar repoda durmaz, güvenli formdan girilir.
```

## "Kendi stack'ini yap" çağrısı

Videonun sonunda ve açıklamada şunu söyle:

> "Kendi projen için de böyle bir stack yapabilirsin: `komuta-stack-spec` şablonunu kopyala, `komuta.yaml`'ı doldur, `validate_stack.py` ile denetle, repoyu paylaş. Yaptığın stack'i bize göster."

Topluluk önerileri: repo konularına `komuta-stack` ekle; README'ye "Komuta Stack" rozeti koy; video bağlantısını README'nin başına ekle.

## Dürüstlük kuralları

- Yalnız gerçekten çalışmış adımları göster; hâlâ üzerinde çalışılan bir şey varsa bunu kamerada açıkça söyle.
- Fiyatları "yaklaşık/aylık" söyle; plan ekranını göster.
- Para/işlem yapan ürünlerde demo modu ve onay akışını öne çıkar.

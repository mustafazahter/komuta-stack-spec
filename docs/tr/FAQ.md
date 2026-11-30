[English](../FAQ.md) · Türkçe

# Sık sorulan sorular

**"Tek tık" gerçekten tek tık mı?**
Tam değil, dürüst hali: bir repo kurulum bağlantısı sunabilir, `https://console.komuta.io/stacks/new?template=<GitHub dosya bağlantısı>`; bu, konsolu `komuta.yaml` düzenleyiciye yüklenmiş halde açar (yalnız herkese açık GitHub dosyaları). Ya da repodaki `komuta.yaml` içeriğini `console.komuta.io/stacks/new` sayfasındaki **komuta.yaml** kutusuna yapıştırırsın. İki yolda da: **Plan oluştur**, "Stack'in nereye kurulacağını seç" penceresini cevapla (proje, bağlantılar, repo), planı incele, **Yayınla**. Planı onaylayana kadar hiçbir şey çalışmaz. Yer tutucuları önceden doldurmak zorunda değilsin. Ya da MCP ajanına bırakırsın.

**Proje yoksa?**
Stack proje yaratamaz. Projeyi panelde oluştur, adını `target.project`'e yaz. `apply.createMissingProject: false` kalsın.

**`target.connections.git` nedir?**
Komuta'daki Git bağlantının **adı** (repo adresi değil), panelde Bağlantılar altında görünür. Herkesin kendi adı vardır.

**Sırları nasıl girerim?**
`prompt` sırları, planı onayladıktan sonra Komuta'nın verdiği tek kullanımlık güvenli forma girilir. `generate` Komuta üretir, `existing` mevcut sırdır; ikisi formda sorulmaz. Sırrı asla sohbete, repoya veya `komuta.yaml`'a yazma.

**Neden hazır imaj kullanamıyorum?**
Komuta şu an yalnız kaynaktan, Dockerfile ile build eder; hazır imaj stratejisi yok. Hazır imaj gerekiyorsa kendi Dockerfile'ında `FROM` ile kullan.

**İki servis aynı diski paylaşabilir mi?**
Hayır. Depolama servise özeldir. Ortak veriyi bir addon'da (veritabanı) tut.

**Ne kadar tutar?**
Paketler (aylık, yaklaşık): `dz-nano` ücretsiz, `dz-dev` 9 USD, `dz-standard` 18 USD, `dz-premium` 36 USD; disk `Free` (1 GB) ücretsiz, `Small` (10 GB) yaklaşık 2 USD; PostgreSQL `postgres-512m` ≈6.51 USD. Kesin tutarı **Planı incele** ekranı gösterir.

**Kendi alan adımı bağlayabilir miyim?**
Evet: manifest'te `domains` (`hostname` + `service`, servis public olmalı) veya yayından sonra panelden.

**İki stack'i nasıl bağlarım?**
Sağlayıcıyı public yayınla; tüketicide `valueFrom.service.stack` ile adresi al, token'ı prompt sırrı yap. Bkz. [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md) ve `examples/iki-stack-kopru.yaml`.

**Bir stack'i nasıl güncellerim?**
Kodu/plugin'i push et; `autoDeploy` açıksa yeniden deploy olur. Manifest değişikliklerinde yeniden **Planı incele** → **Yayınla** yap. Bazı değişiklikler yerinde uygulanamaz (örn. var olan addon'u değiştirmek); plan bunu söyler.

**Stack'i nasıl kaldırırım?**
Komuta panelinden. Addon ve disk silmek veriyi siler; silmeden önce yedekle.

**`komuta.yaml`'ım doğrulamada reddediliyor.**
[KOMUTA-YAML.md](KOMUTA-YAML.md) hata tablosuna bak ve `python tools/validate_stack.py .` çalıştır.

**komuta-stack-kit şart mı?**
Hayır. Bir stack yalnız `komuta.yaml` + `Dockerfile` ile Komuta'da yayınlanabilir; doğrulayıcı kitin yapısını denetlemez (iki README'yi, `LICENSE` ve `.env.example` dosyasını da bekler). Kit; araç/plugin, köprü, MCP, onay akışı veya isteğe bağlı kanal modülleri isteyen projeler içindir ve yalnız ihtiyacın olan modülleri alırsın. Bkz. [Kit şart mı? Hayır.](WHAT-IS-A-STACK.md#kit-şart-mı-hayır)

**Panel (yönetim arayüzü) şart mı?**
Hayır. Çekirdek `stack_kit` panelsizdir; panel isteğe bağlı komuta-stack-ui paketidir. Ne zaman gerektiği ve nasıl eklendiği: [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md).

**`access.signIn: true` yazdım, n8n/MCP bağlanamıyor.**
`signIn: true` tüm siteyi Komuta girişine kilitler, makineler kapıda kalır. Bkz. [SECURITY.md](SECURITY.md#4-erişim-ve-güvenlik-modeli).

**Bu depodaki eksikleri Komuta ekibine nasıl iletiriz?**
Topluluk stack'lerini Komuta'da denerken görülen eksikler ve öneriler ayrı bir belgededir: [KOMUTA-EKIBINE-NOTLAR.md](../../../docs/KOMUTA-EKIBINE-NOTLAR.md) (komuta-stack monorepo'sunda `docs/`). Buraya kopyalanmadı; tek kaynak odur.

**`validate_stack.py` Komuta doğrulamasının yerine geçer mi?**
Hayır. Yerel bir ön denetimdir; sunucu doğrulaması ve plan aşaması son sözü söyler.

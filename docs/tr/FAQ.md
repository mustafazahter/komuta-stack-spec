[English](../FAQ.md) · Türkçe

# Sık sorulan sorular

**Tek tıkla kurulum nasıl olur?**
`komuta.yaml`'ı kopyala, yapıştır, planı onayla. `console.komuta.io/stacks/new` sayfasını aç ve repodaki `komuta.yaml` içeriğini **komuta.yaml** kutusuna yapıştır; herkese açık bir repo kurulum bağlantısı da sunabilir, `https://console.komuta.io/stacks/new?template=<GitHub dosya bağlantısı>`, bu da konsolu `komuta.yaml` yüklenmiş halde açar. Sonra **Plan oluştur**, "Stack'in nereye kurulacağını seç" penceresini cevapla (proje, bağlantılar, repo), planı incele, **Yayınla**. Planı onaylayana kadar hiçbir şey çalışmaz. Yer tutucuları önceden doldurmak zorunda değilsin. İstersen bir MCP ajanına da bırakabilirsin.

**Proje nereden gelir?**
Projeyi panelde oluştur; "Stack'in nereye kurulacağını seç" penceresinde onu seçersin (ya da adını `target.project`'e yaz). `apply.createMissingProject: false` kalsın.

**`target.connections.git` nedir?**
Komuta'daki Git bağlantının **adı** (repo adresi değil), panelde Bağlantılar altında görünür. Herkesin kendi adı vardır.

**Sırları nasıl girerim?**
`prompt` sırları, planı onayladıktan sonra Komuta'nın verdiği tek kullanımlık güvenli forma girilir. `generate` Komuta üretir, `existing` mevcut sırdır; ikisi formda sorulmaz. Sırrı asla sohbete, repoya veya `komuta.yaml`'a yazma.

**Hazır imaj kullanabilir miyim?**
Evet, kendi Dockerfile'ının tabanı olarak: `FROM <imaj>` yaz, gerekenleri üstüne ekle. Komuta her stack'i Dockerfile ile kaynaktan build eder.

**İki servis veriyi nasıl paylaşır?**
Ortak veriyi bir addon'da (veritabanı) tut. Depolama servise özeldir; her servis kendi diskini alır.

**Ne kadar tutar?**
Paketler (aylık, yaklaşık): `dz-nano` ücretsiz, `dz-dev` 9 USD, `dz-standard` 18 USD, `dz-premium` 36 USD; disk `Free` (1 GB) ücretsiz, `Small` (10 GB) yaklaşık 2 USD; PostgreSQL `postgres-512m` ≈6.51 USD. Kesin tutarı **Planı incele** ekranı gösterir.

**Kendi alan adımı bağlayabilir miyim?**
Evet: manifest'te `domains` (`hostname` + `service`, servis public olmalı) veya yayından sonra panelden.

**İki stack'i nasıl bağlarım?**
Sağlayıcıyı public yayınla; tüketicide `valueFrom.service.stack` ile adresi al, token'ı prompt sırrı yap. Bkz. [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md) ve `examples/iki-stack-kopru.yaml`.

**Bir stack'i nasıl güncellerim?**
Kodu/plugin'i push et; `autoDeploy` açıksa yeniden deploy olur. Manifest değişikliklerinde yeniden **Planı incele** → **Yayınla** yap. Plan, hangi değişikliklerin yerinde güncellemeden fazlasını gerektirdiğini söyler (örn. var olan addon'u değiştirmek).

**Stack'i nasıl kaldırırım?**
Komuta panelinden. Addon ve disk silmek veriyi siler; silmeden önce yedekle.

**`komuta.yaml`'ım doğrulamada reddediliyor.**
[KOMUTA-YAML.md](KOMUTA-YAML.md) hata tablosuna bak ve `python tools/validate_stack.py .` çalıştır.

**komuta-stack-kit isteğe bağlı mı?**
Evet. Bir stack yalnız `komuta.yaml` + `Dockerfile` ile Komuta'da yayınlanabilir; doğrulayıcı kitin yapısını denetlemez (iki README'yi, `LICENSE` ve `.env.example` dosyasını da bekler). Kit; araç/plugin, köprü, MCP, onay akışı veya isteğe bağlı kanal modülleri isteyen projeler içindir ve yalnız ihtiyacın olan modülleri alırsın. Bkz. [Kit isteğe bağlıdır](WHAT-IS-A-STACK.md#kit-şart-mı-hayır)

**Panel (yönetim arayüzü) isteğe bağlı mı?**
Evet. Panel, çekirdek `stack_kit`'in üstüne eklenen isteğe bağlı komuta-stack-ui paketidir. Ne zaman gerektiği ve nasıl eklendiği: [OPTIONAL-PANEL.md](OPTIONAL-PANEL.md).

**`access.signIn: true` yazdım, n8n/MCP bağlanamıyor.**
`signIn: true` tüm siteyi Komuta girişinin arkasına alır; makine istemcileri bu girişten geçemez. Onu kaldır; makine yolları kendi token/HMAC'iyle, panel kendi parolasıyla (ya da yol bazlı kuralla) korunsun: [SECURITY.md](SECURITY.md#4-erişim-ve-güvenlik-modeli).

**`validate_stack.py` ile Komuta doğrulaması nasıl ilişkilidir?**
Yerel bir ön denetimdir; sunucu doğrulaması ve plan aşaması son sözü söyler.

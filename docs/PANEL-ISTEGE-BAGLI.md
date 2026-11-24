# İsteğe bağlı yönetim paneli (komuta-stack-ui)

> EN: The stack core (stack_kit) has no web panel. A separate, optional package, komuta-stack-ui (stack_ui), adds an admin UI at /ui:
> sign-in (password with first-run setup code, or Komuta identity), settings, write-only secrets, bridge gate page.
> Add it only if humans must configure the stack in a browser; add it with sync-ui.sh and mount_ui.

Stack çekirdeği (`stack_kit`) **panelsizdir**: araçlar, köprü, MCP, webhook ve Telegram vardır; HTML/CSS/JS, parola veya oturum yoktur. Tarayıcıdan ayar yapmak isteyen stack'ler ayrı ve isteğe bağlı paketi ekler: **komuta-stack-ui** (`stack_ui`, repo klasörü `stack-ui/`). `stack_ui`, `stack_kit`'e bağımlıdır; tersi yoktur. `template/` bu yüzden panelsiz gelir.

## Ne işe yarar

| Özellik | Açıklama |
|---|---|
| Giriş | Uygulamanın kendi parolası (ilk kurulum kodu + scrypt) veya Komuta kimliği (`x-komuta-identity`) |
| Ayarlar | Şemalı ayarlar (env'i ezer), her değişiklik denetim kaydına yazılır |
| Sırlar | Yalnız-yazılır sır deposu (panel değeri geri göstermez, yalnız `…son4`) |
| Köprü kapısı | `/bridge`, `/mcp`, `/hook` yüzeylerini aç/kapat, token'ı ve webhook sırrını bir kez göster (çekirdekteki `BridgeGate`) |
| Tasarım dili | Açık/koyu tema, mobil menü, sıkı CSP, CSRF |

## Ne zaman gerekir, ne zaman gerekmez

| Gerekir | Gerekmez |
|---|---|
| Bir insan ayarları (model, limit, mod) tarayıcıdan değiştirecek | Her şey env/`komuta.yaml` ile yapılıyor |
| Sırları (API anahtarı) kod/manifest dışında kullanıcının girmesi isteniyor | Sırlar Komuta'nın güvenli formundan (`prompt`) geliyor |
| Bir yönetici köprüyü/MCP'yi açıp kapatacak, token döndürecek | Köprü CLI ile yönetiliyor: `python -m stack_kit gate ...` |
| Durum/denetim kaydı bir ekranda görülecek | Yalnız makineler (n8n, MCP, webhook) kullanıyor |

Telegram gibi **dışarı doğru** çalışan botların paneli şart değildir; panel olmadan da çalışırlar.

## Nasıl eklenir

1. Kit ve paneli stack reposuna vendor et (kit reposunda ve ui reposunda çalıştırılır):

   ```sh
   ../stack-kit/scripts/sync-kit.sh <stack-repo>             # stack_kit/
   ../stack-ui/scripts/sync-ui.sh <stack-repo> --skills       # stack_ui/ + add-ui-page, configure-access skill'leri
   ```

   Var olan ve farklılaşmış bir skill ezilmez; yeni sürüm `SKILL.md.ui-new` olarak yanına bırakılır. Çıktıda `stack_ui 1.0.0 -> ...` görürsün.
2. `requirements.txt`'e `cryptography>=42` ekle (Komuta kimliği doğrulaması için).
3. Dockerfile'da `COPY stack_ui ./stack_ui` satırını ekle.
4. Uygulamaya bağla:

   ```python
   import os
   import uvicorn
   from stack_kit import configure, create_app
   from stack_ui import mount_ui

   configure(name=os.environ.get("STACK_NAME", "stack"), version="0.1.0")
   app = create_app()
   mount_ui(app, title="Benim stack'im", default_auth="password")

   if __name__ == "__main__":
       uvicorn.run(app, host=os.environ.get("HTTP_HOST", "0.0.0.0"), port=int(os.environ.get("HTTP_PORT", "8080")))
   ```

   Bu akış `template/` kopyasında çalıştırılıp denendi: `/health` 200, `/ui/` ilk kurulum sayfasına (`/ui/setup`) yönlendirdi, kimliksiz `/bridge/manifest` 401 verdi.

## Kimlik modları (`default_auth` / `UI_AUTH`)

| Mod | Ne zaman |
|---|---|
| `password` | Uygulamanın kendi parolası. `UI_PASSWORD` yoksa **ilk kurulum**. Önerilen başlangıç. |
| `komuta` | Komuta girişiyle korunan yayın (konsolda kimlik iletme gerekir, bkz. [GUVENLIK.md](GUVENLIK.md#4-erişim-ve-güvenlik-modeli)) |
| `auto` | Geçerli Komuta kimliği varsa o, yoksa parola |
| `off` | Yalnız yerel deneme; `UI_ALLOW_INSECURE=1` ister |

`UI_AUTH` ortam değişkeni her zaman `default_auth`'tan önceliklidir. Yanlış yapılandırma (bilinmeyen mod, `cryptography` yok, `off` ama `UI_ALLOW_INSECURE` yok) paneli **kapatır**, asla açık bırakmaz.

## Güvenli varsayılanlar

- Panel varsayılan kapalıdır: kimlik yoksa 403 (komuta) veya giriş/kurulum (parola).
- CSRF + aynı-host `Origin` denetimi, sıkı CSP, hız sınırları, sabit zamanlı karşılaştırmalar.
- Parola ≥ 10 karakter, scrypt ile `DATA_DIR/ui-auth.json` (izin 600); düz metin saklanmaz/log'lanmaz.
- `UI_ALLOWED_HOSTS`'u servisinin public host'u ile ver (Komuta kimliği için `aud` denetimi).

## İlk kurulum kodu

Parola modunda `UI_PASSWORD` yoksa servis açılışta günlüğe **bir kez** bir kurulum kodu yazar (`Kurulum kodu / setup code ...`). Komuta'da: konsol → servis → **Loglar**. Kod tek kullanımlıktır ve her yeniden başlatmada değişir; `/ui/setup`'ta bu kodla parolanı belirle. Linki ilk bulan biri paneli ele geçirmesin diye kodu yalnız servisin günlüğünü görebilen (Komuta hesabın) bilir. Kodu kullandıktan sonra hemen parolanı belirle. İstersen kendi kodunu `UI_SETUP_CODE` ile ver (günlüğe yazılmaz).

Parolayı unuttun: giriş sayfasındaki **Parolamı unuttum** (`/ui/reset`) servis günlüğüne tek kullanımlık bir sıfırlama kodu yazar; kodu ve yeni parolayı gir, eski oturumlar kapanır.

## Korumayı kapatma (önerilmez)

Panel → Erişim → mevcut parola + `KORUMAYI KAPAT` ifadesi. Kapalıyken linki bilen herkes paneli açar; her sayfada kırmızı bant görünür, her açılışta log uyarısı yazılır, değişiklik denetim kaydına girer. `UI_FORCE_PROTECTION=1` kapatmayı tümüyle yasaklar. Yalnız güvenilir, kapalı bir ağda düşün.

## Çekirdekten taşıma (MIGRATION özeti)

Yönetim paneli eskiden kit çekirdeğindeydi (`stack_kit.ui`); artık `stack_ui`'dedir. Eski `from stack_kit.ui import mount_ui, ...` içe aktarmalarını `from stack_ui import ...` yap; adlar aynıdır. `stack_kit/ui_assets/` dosya yolu `stack_ui/assets/` oldu; `/ui/_kit/...` URL'leri değişmedi. `UI_AUTH=password` ve `UI_PASSWORD` yoksa panel artık kapalı değil, ilk kurulumu açar. Ayrıntı: komuta-stack-ui `docs/MIGRATION.md`.

## Kaynaklar

komuta-stack-ui: `README.md`, `docs/UI.md`, `docs/SECURITY.md`, `docs/MIGRATION.md`. Erişim modelinin tamamı: [GUVENLIK.md](GUVENLIK.md#4-erişim-ve-güvenlik-modeli).

## Dockerfile'a `stack_ui` kopyalamayı unutma (canlıda yaşandı)

Paneli vendor ettiğinde `Dockerfile`'a `COPY stack_ui ./stack_ui` satırını da ekle (`stack_kit` gibi). Yerel testlerde repo kökü Python yoluna eklendiği için eksik satır görünmez, ama Komuta'daki imaj `ModuleNotFoundError: No module named 'stack_ui'` ile açılmaz ve yeni sürüm yayına alınamaz (eski sürüm çalışmaya devam eder). Her stack'e Dockerfile'ın vendor dizinlerini kopyaladığını denetleyen küçük bir test koy (`ai-bot/tests/test_dockerfile_vendor.py` örnek).

*EN: When you vendor the panel, also `COPY stack_ui` in the Dockerfile. Local tests hide a missing line; the image then fails with ModuleNotFoundError on Komuta. Add a test that checks the Dockerfile copies every vendored directory.*

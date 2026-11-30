[English](../RELEASE-CHECKLIST.md) · Türkçe

# Yayın kontrol listesi

Repoyu public yapmadan önce sırayla işaretle. Kutu işaretlemeden önce komutu **gerçekten çalıştır**.

## Dosyalar
- [ ] `README.md` (EN) ve `README.tr.md` (TR) var, aynı yapı, ikisinin başında dil geçiş bağlantıları ([README-STANDARD.md](README-STANDARD.md))
- [ ] Belgeler `docs/` içinde İngilizce, Türkçe çevirileri `docs/tr/` içinde (stack'in belgesi varsa); ajan dosyaları (`CLAUDE.md`, `AGENTS.md`, beceriler) yalnız İngilizce
- [ ] `LICENSE` (MIT) sahibi/yılı doğru
- [ ] `komuta.yaml`, `Dockerfile`, `.env.example` (zorunlu); `docker-compose.yml`, `plugins/` (örnek + README, isteğe bağlı kit kullanıyorsan), `tests/`, `docs/` (önerilen)
- [ ] `.gitignore` `.env`'i kapsıyor

## Doğrulama
- [ ] `python tools/validate_stack.py .` → `GECTI`, 0 hata (eski `README.en.md` düzeni hata değil, taşıma adımlarını söyleyen bir uyarı verir)
- [ ] `python tools/validate_stack.py . --strict` → uyarı da yok (veya her uyarının gerekçesi README'de)
- [ ] README ve `.env.example` içinde doldurulmamış yer tutucu (`<...>`) yok. `komuta.yaml` içinde yer tutucu yalnız okuyucunun vereceği değerler için kalabilir (hedef proje, bağlantılar, repo, kullanıcının dolduracağı diğer alanlar); plan oluşturulurken konsol bunları sorar
- [ ] Yer tutucular konsolun kuralına uyuyor ([KOMUTA-YAML.md](KOMUTA-YAML.md#21-yer-tutucular-ve-konsolun-soruları)): yalnız ASCII harf, Türkçe harf yok, `/` yok, rakamla başlamıyor; değer satırı sonu yorumlarında `<...>` yok
- [ ] Testler yeşil (`python -m pytest -q`)
- [ ] `komuta.yaml` ve `examples/*.yaml` Komuta MCP doğrulamasından geçti (yer tutucular gerçek değerle değiştirilerek)

## Güvenlik ([SECURITY.md](SECURITY.md))
- [ ] Çalışma ağacında sır yok; **git geçmişinde de yok** (`git log -p` çıktısı token, secret, password için tarandı)
- [ ] Chat id, e-posta, hesap numarası gibi kişisel değer yok
- [ ] Hassas adlı env'lerde inline değer yok
- [ ] Para/yan etki araçları `confirm=True`; MODE/koruma varsayılanları güvenli
- [ ] Addon'lar `private-only`; `network.public` yalnız gerekçeli servislerde

## Dürüstlük
- [ ] README'deki her komut çalıştırılıp doğrulandı
- [ ] Kapsam bilgileri ve denenmeyenin nasıl doğrulanacağı "Bilmekte fayda var" altında açıkça yazılı (örn. Docker build, gerçek apply, canlı entegrasyon)
- [ ] Fiyatlar "yaklaşık/aylık" ve paket adıyla yazılı

## Deneme yayını (private repo)
- [ ] Repo **private** iken Komuta'da kendi hesabında yayınlandı (Planı incele → Yayınla)
- [ ] Servis sağlıklı (probe'lar geçiyor), günlükte hata yok
- [ ] Fork'layan biri için `<...>` doldurma adımları README'de net
- [ ] Deneme servisi, **sen karar verene kadar** silinmedi; işin bitince kendin temizle (maliyet)

## Yayın
- [ ] Repo public yapıldı
- [ ] Açıklama + konular (topics): `komuta`, `komuta-stack`
- [ ] Video/anlatım hazırsa [COMMUNITY-VIDEO.md](COMMUNITY-VIDEO.md)

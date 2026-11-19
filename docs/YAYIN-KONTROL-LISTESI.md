# Yayın kontrol listesi

> EN: Checklist to run before making a stack repo public: validator clean, no secrets in history.
> README claims verified, private test deployment healthy.
> License present and known limits written down honestly.

Repoyu public yapmadan önce sırayla işaretle. Kutu işaretlemeden önce komutu **gerçekten çalıştır**.

## Dosyalar
- [ ] `README.md` (TR ana) ve `README.en.md` var, aynı yapı ([README-STANDARDI.md](README-STANDARDI.md))
- [ ] `LICENSE` (MIT) sahibi/yılı doğru
- [ ] `komuta.yaml`, `Dockerfile`, `.env.example`, `docker-compose.yml`, `plugins/` (örnek + README), `tests/`, `docs/`
- [ ] `.gitignore` `.env`'i kapsıyor

## Doğrulama
- [ ] `python tools/validate_stack.py .` → `GECTI`, 0 hata
- [ ] `python tools/validate_stack.py . --strict` → uyarı da yok (veya her uyarının gerekçesi README'de)
- [ ] Yer tutucu (`<...>`) kalmadı (README ve `.env.example` dahil), yalnız kullanıcının dolduracağı `komuta.yaml` alanları bilinçli yer tutucu
- [ ] Testler yeşil (`python -m pytest -q`)
- [ ] `komuta.yaml` ve `examples/*.yaml` Komuta MCP doğrulamasından geçti (yer tutucular gerçek değerle değiştirilerek)

## Güvenlik ([GUVENLIK.md](GUVENLIK.md))
- [ ] Çalışma ağacında sır yok; **git geçmişinde de yok** (`git log -p` çıktısı token, secret, password için tarandı)
- [ ] Chat id, e-posta, hesap numarası gibi kişisel değer yok
- [ ] Hassas adlı env'lerde inline değer yok
- [ ] Para/yan etki araçları `confirm=True`; MODE/koruma varsayılanları güvenli
- [ ] Addon'lar `private-only`; `network.public` yalnız gerekçeli servislerde

## Dürüstlük
- [ ] README'deki her komut çalıştırılıp doğrulandı
- [ ] Doğrulanmayanlar "Bilinen sınırlar"da açıkça yazılı (örn. Docker build, gerçek apply, canlı entegrasyon)
- [ ] Fiyatlar "yaklaşık/aylık" ve paket adıyla yazılı

## Deneme yayını (private repo)
- [ ] Repo **private** iken Komuta'da kendi hesabında yayınlandı (Planı incele → Yayınla)
- [ ] Servis sağlıklı (probe'lar geçiyor), günlükte hata yok
- [ ] Fork'layan biri için `<...>` doldurma adımları README'de net
- [ ] Deneme servisi, **sen karar verene kadar** silinmedi; işin bitince kendin temizle (maliyet)

## Yayın
- [ ] Repo public yapıldı
- [ ] Açıklama + konular (topics): `komuta`, `komuta-stack`
- [ ] Video/anlatım hazırsa [TOPLULUK-VIDEO.md](TOPLULUK-VIDEO.md)

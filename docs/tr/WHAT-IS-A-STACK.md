[English](../WHAT-IS-A-STACK.md) · Türkçe

# Stack nedir?

## Tanım

**Stack**, tek bir ürünü Komuta'da çalıştırmak için gereken her şeyi taşıyan, herkese açık bir Git reposudur:

- `komuta.yaml`: servisleri, diskleri, veritabanlarını, sırları ve alan adlarını **tek dosyada** tanımlar.
- `Dockerfile`: Komuta imajı bu dosyadan, kaynaktan derler.
- `README`'ler: ne olduğunu, nasıl kurulduğunu, neyin doğrulanmadığını dürüstçe söyler (`README.md` İngilizce, `README.tr.md` Türkçe).
- `plugins/`: geliştirici alanı, **isteğe bağlı komuta-stack-kit kullanıyorsan**. Fork'layan kişi buraya araç ekler.
- Köprü: stack'in araçlarını başka stack'lere, n8n'e ve MCP'ye açan küçük bir HTTP sözleşmesi. Kit bunu senin için uygular; kendin de uygulayabilirsin.

```mermaid
flowchart LR
  subgraph Repo[Stack reposu]
    Y[komuta.yaml]
    D[Dockerfile]
    P[plugins/ - isteğe bağlı kit]
    R[README + docs]
  end
  Repo -->|fork| F[Senin kopyan]
  F -->|komuta.yaml + kod| K[Komuta'da yayın]
  K <-->|köprü| O[Diğer stack'ler, n8n, MCP]
```

## Kit şart mı? Hayır.

**Hayır.** komuta-stack-kit isteğe bağlıdır.

- Bir stack **yalnız `komuta.yaml` + `Dockerfile` ile Komuta'da yayınlanabilir**. `tools/validate_stack.py` ayrıca iki README'yi, `LICENSE` ve `.env.example` dosyasını bekler, ama kitin yapısını denetlemez: `stack_kit/` ve `plugins/` isteğe bağlıdır. Sır taraması yine her dosyayı okur, kit dosyaları dahil.
- Kit (`stack_kit/`, komuta-stack-kit'ten vendor edilir) **araç/plugin, köprü, MCP, onay akışı ve isteğe bağlı kanal modülleri (Telegram/webhook)** isteyen projeler içindir. Yalnız ihtiyacın olan modülleri alırsın.
- Stack'lerin birbiriyle konuştuğu ortak sözleşme, [BRIDGE-CONTRACT.md](BRIDGE-CONTRACT.md), **bu repoda durur**; kit ona uyar. Kit kullanmayan bir stack aynı sözleşmeyi kendisi uygulayabilir ya da köprüyü hiç kullanmayabilir.
- `template/` kit'li yerleşim olarak kalır ve README'sinde bunu söyler; yeni stack araç, köprü ve MCP hazır başlasın, ihtiyacın olmayanı sil.

Minimal yerleşim ile kit'li yerleşim yan yana:

```
Kit'siz (minimal)                    Kit'li (template/'in verdiği)
<stack>/                             <stack>/
  komuta.yaml                          komuta.yaml
  Dockerfile                           Dockerfile
  .env.example                         .env.example
  LICENSE                              LICENSE
  README.md  README.tr.md              README.md  README.tr.md
  src/ ... (kendi kodun)               src/app/            çekirdek (stack_kit.run())
                                       stack_kit/          vendor edilmiş kit (elle düzenleme)
                                       plugins/            araçların
                                       tests/  docs/  scripts/  .claude/skills/
                                       CLAUDE.md  AGENTS.md
```

Zorunlu ve önerilen dosyaların tam listesi için [ANATOMY.md](ANATOMY.md).

## Neden stack?

| Sorun | Stack ile |
|---|---|
| "Bunu nasıl kurarım?" | Tek dosyayı yapıştır, planı gör, onayla. |
| "Kendime göre değiştirebilir miyim?" | Fork'la; kit ile `plugins/` içine araç ekle, kit'siz kendi kodunu değiştir. |
| "İki ürünü bağlayabilir miyim?" | Aynı köprü sözleşmesini konuşurlar. |
| "Sırlarım repoya sızar mı?" | Hayır: sır değeri manifest'te durmaz, güvenli formdan girilir. |

## Ne değildir

- Bir paket yöneticisi değildir; kurulum Komuta'nın planı/uygulaması ile yapılır.
- Hazır imaj dağıtmaz; her şey kaynaktan build edilir.
- Komuta'nın iç işleyişini belgelemez; yalnız kullanıcıya dönük `komuta.yaml` alanlarını anlatır.

## Kuruluma bakış

Komuta konsolunda (`console.komuta.io/stacks/new`) URL ile ön-doldurma yoktur. "Tek tık" şudur: repodaki `komuta.yaml` içeriğini **komuta.yaml** kutusuna yapıştır, **Planı incele**, onayla, **Yayınla**. Alternatif olarak bir MCP ajanına bırak (bkz. [SETUP-WITH-MCP.md](SETUP-WITH-MCP.md)).

Sonraki: [ANATOMY.md](ANATOMY.md).

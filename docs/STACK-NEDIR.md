# Stack nedir?

> EN: A Komuta Stack is a public Git repo that carries everything needed to run one product on Komuta:
> a komuta.yaml manifest, a Dockerfile, docs, and a developer area (plugins/). Anyone can fork it,
> add tools, and publish their own version. Stacks talk to each other over a small bridge contract.

## Tanım

**Stack**, tek bir ürünü Komuta'da çalıştırmak için gereken her şeyi taşıyan, herkese açık bir Git reposudur:

- `komuta.yaml`: servisleri, diskleri, veritabanlarını, sırları ve alan adlarını **tek dosyada** tanımlar.
- `Dockerfile`: Komuta imajı bu dosyadan, kaynaktan derler.
- `README`'ler: ne olduğunu, nasıl kurulduğunu, neyin doğrulanmadığını dürüstçe söyler.
- `plugins/`: geliştirici alanı. Fork'layan kişi buraya araç ekler.
- Köprü: stack'in araçlarını başka stack'lere, n8n'e ve MCP'ye açan küçük bir HTTP sözleşmesi.

```mermaid
flowchart LR
  subgraph Repo[Stack reposu]
    Y[komuta.yaml]
    D[Dockerfile]
    P[plugins/]
    R[README + docs]
  end
  Repo -->|fork| F[Senin kopyan]
  F -->|plugins/ + komuta.yaml| K[Komuta'da yayın]
  K <-->|köprü| O[Diğer stack'ler, n8n, MCP]
```

## Neden stack?

| Sorun | Stack ile |
|---|---|
| "Bunu nasıl kurarım?" | Tek dosyayı yapıştır, planı gör, onayla. |
| "Kendime göre değiştirebilir miyim?" | Fork'la, `plugins/` içine araç ekle. |
| "İki ürünü bağlayabilir miyim?" | Aynı köprü sözleşmesini konuşurlar. |
| "Sırlarım repoya sızar mı?" | Hayır: sır değeri manifest'te durmaz, güvenli formdan girilir. |

## Ne değildir

- Bir paket yöneticisi değildir; kurulum Komuta'nın planı/uygulaması ile yapılır.
- Hazır imaj dağıtmaz; her şey kaynaktan build edilir.
- Komuta'nın iç işleyişini belgelemez; yalnız kullanıcıya dönük `komuta.yaml` alanlarını anlatır.

## Kuruluma bakış

Komuta konsolunda (`console.komuta.io/stacks/new`) URL ile ön-doldurma yoktur. "Tek tık" şudur: repodaki `komuta.yaml` içeriğini **komuta.yaml** kutusuna yapıştır, **Planı incele**, onayla, **Yayınla**. Alternatif olarak bir MCP ajanına bırak (bkz. [MCP-ILE-KURULUM.md](MCP-ILE-KURULUM.md)).

Sonraki: [ANATOMI.md](ANATOMI.md).

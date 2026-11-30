<!-- README ŞABLONU: <...> ile işaretli her yeri doldur. Standart: stack-spec/docs/README-STANDARD.md. README.md İngilizcedir, README.tr.md Türkçe çeviridir. -->
<div align="center">

# <STACK-ADI>

**<TEK-CUMLELIK-VAAT>**

<!-- Yalnız herkese açık repoda; özel repoda bu düğmeyi sil. -->
[![Komuta'ya kur](https://img.shields.io/badge/Komuta%27ya%20kur-0A7EA4?style=for-the-badge)](https://console.komuta.io/stacks/new?template=https://github.com/<USER>/<REPO>/blob/main/komuta.yaml)

[![Komuta Stack](https://img.shields.io/badge/Komuta-Stack-0A7EA4)](https://komuta.io/tr/docs/stacks/stacks)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-pytest-success)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[English](README.md) · Türkçe

</div>

## İçindekiler

[Nedir](#nedir) · [Kurulum](#kurulum) · [Seçenekler](#seçenekler) · [Güvenlik](#güvenlik) · [Geliştirici alanı](#geliştirici-alanı) · [Köprüler](#köprüler) · [Bilmekte fayda var](#bilmekte-fayda-var)

## Nedir

<BU-STACK-NE-YAPAR-IKI-UC-CUMLE>

```mermaid
flowchart LR
  Y[komuta.yaml] --> P[Planı incele] --> U[Yayınla] --> S[<STACK-ADI>]
```

## Kurulum

Tek dosyayı yapıştır, açık bıraktığı değerleri cevapla, planı onayla. Sen onaylamadan hiçbir şey çalışmaz:

1. [console.komuta.io/stacks/new](https://console.komuta.io/stacks/new) aç.
2. **Kaynak** adımında `komuta.yaml` içeriğini kutuya yapıştır (ya da dosyayı yükle) ve **Plan oluştur**'a bas.
3. "Stack'in nereye kurulacağını seç" penceresi `komuta.yaml`'ın açık bıraktığı değerleri sorar (proje, Git ve registry bağlantıları, repo). Önce `<...>` değerlerini doldurman gerekmez; cevapların YAML'a yazılır.
4. Planı incele: ne kurulacağını ve aylık maliyeti gör (plan 30 dakika geçerlidir).
5. Gerekirse gizli değerleri tek kullanımlık güvenli formda gir, sonra **Yayınla**.

Kurulum bağlantısı (herkese açık repo): [Komuta'ya kur](https://console.komuta.io/stacks/new?template=https://github.com/<SAHIP>/<REPO>/blob/main/komuta.yaml) "Şablondan kur" kartını, `komuta.yaml` düzenleyiciye yüklenmiş halde açar; 3-5. adımlar aynıdır. Özel (private) bir repo için `komuta.yaml` içeriğini yapıştır (1-5. adımlar).

MCP ajanıyla kurulum için: stack-spec `docs/tr/SETUP-WITH-MCP.md`.

## Seçenekler

| Seçenek | Varsayılan | Açıklama |
|---|---|---|
| `compute.plan` | `dz-dev` | <PAKET-NOTU> |
| <SECENEK> | <DEGER> | <ACIKLAMA> |

Ortam değişkenleri için `.env.example`, manifest alanları için `komuta.yaml` içindeki yorumlara bak.

## Güvenlik

- Sır yok: `BRIDGE_TOKEN` ve `HOOK_SECRET` Komuta tarafından üretilir, repoda durmaz.
- Para hareketi/yan etkisi olan araçlar `confirm=True` ile iki adımlı onay ister.
- <STACK-OZEL-GUVENLIK-NOTLARI>

## Geliştirici alanı

Bu şablon **isteğe bağlı** komuta-stack-kit'i kullanır. Bir stack için yalnız `komuta.yaml` + `Dockerfile` yeterlidir; araç, köprü veya MCP istemiyorsan `stack_kit/`, `plugins/` ve `src/` klasörlerini ve `Dockerfile` ile `requirements.txt` içindeki kit satırlarını sil (stack-spec `docs/tr/WHAT-IS-A-STACK.md`, "Kit şart mı? Hayır.").

Kit ile: `plugins/` klasörüne `*.py` bırak; açılışta yüklenir. Araçlar `from stack_kit import tool` ile yazılır (örnek: `plugins/ornek.py`).
`stack_kit/` komuta-stack-kit'ten **vendor edilmiş** kopyadır; elle değiştirme, kit reposunda `scripts/sync-kit.sh <bu-repo> --skills` ile güncelle.
Geliştirme için Claude Code becerileri: `.claude/skills/`, kurallar: `CLAUDE.md`.

## Köprüler

Başka bir stack veya n8n ile bağlanmak için köprü sözleşmesi: stack-spec `docs/tr/BRIDGE-CONTRACT.md` (kit bu sözleşmeye uyar). stack_kit parçalı ortam değişkenlerini doğrudan okur (`BRIDGE_<AD>_URL` + `BRIDGE_<AD>_TOKEN`, `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`).

## Bilmekte fayda var

- <KAPSAM-VE-DOGRULAMA-BILGISI-YAPICI-DILLE>

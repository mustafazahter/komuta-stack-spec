[English](../KOMUTA-YAML.md) · Türkçe

# komuta.yaml yazım rehberi

Bu belge yalnız kullanıcıya dönük `komuta.yaml` alanlarını anlatır. Her kural: ne dediği, yanlış örnek, doğru örnek.
Çalışan tam örnekler `examples/` altındadır; ön denetim için `tools/validate_stack.py` kullan.

İçindekiler: [Kök](#1-kök) · [target](#2-target) · [apply](#3-apply) · [secrets](#4-secrets) · [addons](#5-addons) ·
[uses](#6-uses) · [services](#7-services) · [domains](#8-domains) · [Hata tablosu](#9-hata-kod--çözüm-tablosu) · [Sık istekler](#10-sık-istekler-ve-nasıl-yapılır)

YAML'ı sunucu doğrular ve planlar; bulunan sorunlar (`issues`) konsolun yan panelinde görünür.
Yalnız **Error** planı engeller; Warning ve Info engellemez. Dosya adı `.yaml`/`.yml`, en çok 1 MiB, boş olamaz.

## 1. Kök

Kök düz bir haritadır: `version: 1` ve `name:` en üstte durur. `stack:` sarmalayıcısı yoktur.

```yaml
version: 1
name: ornek-stack
target: {...}
apply: {...}
secrets: [...]
addons: [...]
uses: {addons: [...]}
services: [...]
domains: [...]
```

İzinli kök anahtarlar: `version name target apply secrets addons uses services domains`. Fazlası "bilinmeyen alan" hatasıdır.
Tek YAML belgesi olmalı: `---` ile ikinci belge, `&anchor`/`*alias`, `!!etiket` ve yinelenen anahtar reddedilir.

**Kritik kural: `secrets`, `addons`, `services`, `domains` LİSTEDİR, harita değil.**

```yaml
# YANLIŞ: ada göre harita
secrets:
  bridge-token:
    source: generate

# DOĞRU: her girdi kendi name alanını taşır
secrets:
  - name: bridge-token
    source: generate
```

Aynı şey `env`, `ports`, `storage` için de geçerlidir.

## 2. target

| Alan | Zorunlu | Açıklama |
|---|---|---|
| `project` | evet | Panelde **önceden** oluşturulmuş projenin adı. Projeyi önce panelde oluştur. |
| `region` | evet | Bölge adı, örn. `Germany-East`. |
| `deploymentTarget` | hayır | `paas` |
| `connections.git` | evet | Komuta'daki Git bağlantısının **adı** (repo adresi değil). Kullanıcıya özgüdür. |
| `connections.registry` | evet | Derlenen imajın saklanacağı container image deposu adı (çoğu hesapta `komuta`). |
| `envGroup` | hayır | Yalnız kendin bir env grubu seçtiysen. |

Her referans bir **addır** (proje, bölge, bağlantı, plan, addon, servis, sır). Platform GUID'i hiçbir yerde yazılamaz.

```yaml
# YANLIŞ
target:
  project: 3a24ba41-2958-e941-1aae-da3f50af1abd   # GUID yasak

# DOĞRU
target:
  project: benim-projem
  region: Germany-East
  connections:
    git: github-baglantim
    registry: komuta
```

Başkasının kullanacağı repoda `project` ve `connections.git` yer tutucudur (`<proje-adi>`) ya da hiç yazılmaz: herkesin kendi adı farklıdır, konsol bunları sorar (bkz. 2.1).

### 2.1 Yer tutucular ve konsolun soruları

Paylaşılan bir stack'in kişiye özgü değerlerini elle doldurmak zorunda değilsin. `komuta.yaml` konsolda yapıştırılsa, yüklense ya da düzenleyicide yazılsa da **Plan oluştur** önce YAML'ın açık bıraktığı değerleri sorar; pencerenin başlığı "Stack'in nereye kurulacağını seç" (İngilizce konsolda "Choose where this Stack goes"). Cevaplar plan oluşturulmadan önce YAML'a yazılır, düzenleyici planlanan metni gösterir. Planı onaylayana kadar hiçbir şey çalışmaz. Yani yayınlanan bir stack proje ya da bağlantı adı yazmak zorunda değildir: yer tutucu bırak ya da `target` değerlerini hiç yazma.

| YAML'da | Konsol ne sorar | Neye dönüşür |
|---|---|---|
| `target.project` altında `<ad>` | Proje seçici. Proje her zaman okuyucunun seçimidir. | Seçilen proje |
| `target.connections.git` altında `<ad>` | Git bağlantısı seçici | Seçilen Git bağlantısı |
| `target.connections.registry` altında `<ad>` | Container registry bağlantısı seçici | Seçilen registry bağlantısı |
| Başka her yerde `<ad>` | Serbest metin. Boş bırakılırsa yer tutucu olduğu gibi kalır. | Yazdığın metin |
| `services[].source.repository` içinde `<ad>` (örn. `https://github.com/<kullanici>/<repo>.git`) | Git bağlantısının repo listesinden tek bir repo seçilir. Aynı repoyu paylaşan servisler tek seçim paylaşır; listede tam bir eşleşme varsa otomatik seçilir; Komuta repoları listeleyemiyorsa URL'yi elle yaz. | Seçilen repo |
| `target.project` hiç yazılmamış | Her zaman sorulur | `target` altına eklenir |
| `target.connections.git` / `.registry` hiç yazılmamış | Yalnız bir servis kaynaktan derleniyorsa sorulur (`build.strategy`'si `image` olmayan servis) | `target` altına eklenir |

Hesabında tek bir Git ya da registry bağlantısı varsa otomatik doldurulur.

Konsolun yer tutucu saydığı biçim:

- `<`, sonra bir harf, sonra harf, rakam, boşluk, `_`, `.` ya da `-` (en çok 63 karakter), sonra `>`. Yalnız ASCII harf.
- Türkçe harf (ı, ş, ğ ...), `/` içeren ya da rakamla başlayan içerik yer tutucu **sayılmaz**: konsol sormaz.
- Tam yorum satırındaki (`#` ile başlayan) yer tutucular sorulmaz. Ama bir **değer satırının sonundaki** yorumda (`value: x  # /hook/<ad>`) geçen `<ad>` de sorulur: değer satırı yorumlarında `<...>` kullanma.
- `|` ya da `>` blok metninin içindeki satırlar anahtar değil metin sayılır; oradaki yer tutucular düz değer olarak (serbest metin) sorulur.

Konsolda ayrıca:

- Plan incelemede harcama limiti ve kaynak başı maliyet görünür.
- Başarılı uygulamadan sonra konsol "Kurulum notları"nı ve çıktıları gösterir (bkz. [7.6.1](#761-notes-ve-outputs)).
- Komuta'nın ürettiği bir sır (`source: generate`) Stack sayfasından bir kez gösterilebilir.
- Bir Stack, Stack sayfasından silinebilir.

README için kurulum bağlantısı: [README-STANDARD.md](README-STANDARD.md).

## 3. apply

```yaml
apply:
  prune: false
  createMissingProject: false
  maxParallel: 3
```

- **`createMissingProject: false` her zaman açıkça yaz** ve projeyi önce panelde oluştur. Varsayılan `true`, koşuyu durduran ve kalan adımları engelleyen bir "projeyi yarat" adımı ekler; `false` ile eksik proje, hiçbir şey çalışmadan plan aşamasında temiz bir hatayla bildirilir.
- `prune: false` yönetilen ama manifest'ten silinmiş kaynakların kendiliğinden silinmesini kapatır.
- `maxParallel`: aynı anda uygulanacak adım sayısı.

```yaml
# YANLIŞ: proje yoksa koşu yarıda durur
apply:
  createMissingProject: true

# DOĞRU
apply:
  createMissingProject: false
```

## 4. secrets

Sır **değeri** manifest'te asla durmaz. Yalnız nasıl sağlanacağı yazılır.

| `source` | Anlamı | Ek alan |
|---|---|---|
| `generate` | Komuta rastgele üretir ve saklar. Forma girmezsin. | `length` (örn. 48) |
| `prompt` | Uygulamadan önce tek kullanımlık güvenli forma **sen** girersin (`/stacks/secrets/...`). | `required: true` |
| `existing` | Daha önce Komuta'da saklanmış bir sır. Forma girilmez. | |

```yaml
secrets:
  - name: bridge-token
    source: generate
    length: 48
  - name: bot-token
    source: prompt
    required: true
```

Sırlar **Secret** adıyla görünür (çevrilmez). Başka Stack'in sır değerini kopyalamak için `existing` kullanma; her yeni Stack kendi prompt sırlarını taze girer.

Bir sırrı servise `env[].valueFrom.secret` ile bağlarsın (bkz. [env](#79-env)).

## 5. addons

Yönetilen veri servisleri: `postgres`, `valkey`, `rabbitmq`.

```yaml
addons:
  - name: ornek-db
    type: postgres
    plan: postgres-512m
    network:
      access: private-only
```

- `plan`: katalog adı. PostgreSQL: `postgres-512m` (≈6.51 USD/ay), `postgres-1g`, `postgres-2g` (≈22.49), `postgres-4g`...; Valkey: `valkey-1g` (≈11.71), `valkey-2g`... Güncel liste ve fiyat için panelin plan ekranına bak.
- `network.access`: `private-only` (güvenli varsayılan), `public`. Public veritabanı bilinçli bir karardır; sırf yerleşim hatasını aşmak için açma.
- Addon alanları oluştururken geçerlidir. Var olan bir addon'un planını addon'un kendi ekranından değiştir; addon'u manifest'te değiştirmek onu silip yeniden yaratır (veri gider).
- Addon'un ürettiği değerleri (host, şifre...) **`valueFrom.addon`** ile bağla; `prompt` sırrı yapma (bkz. [7.9](#79-env)).

## 6. uses

Başka bir Stack'in sahip olduğu (veya hesaptaki paylaşımlı) var olan bir addon'a yalnız **bağlanmak** için. Girdi yalnız `name` ve `type` taşır.

```yaml
uses:
  addons:
    - name: ortak-db
      type: postgres
```

Aynı ad hem `addons` hem `uses.addons` altında olamaz. Bağlanan servis addon'un **mevcut** bağlantı bilgilerini (aynı kullanıcı/şifre/veritabanı) alır; kullanım sürerken addon silinemez, kimlik bilgileri döndürülemez. Bu yeteneğin hedefte açık olduğundan emin ol; kapalıysa plan `CAPABILITY_NOT_AVAILABLE` verir.

## 7. services

Her servis bir liste girdisidir. Aşağıdaki alt başlıklar sırayla.

### 7.1 workload

`workload: service | job | cronjob`. Hep açıkça yaz. Arka plan işleyicisi (worker) de bir `service`'tir; yalnız `ports` ve `network.public` vermezsin.

### 7.2 source

```yaml
source:
  repository: https://github.com/<kullanici>/<repo>.git
  branch: main
  root: api            # opsiyonel: repo içinde alt klasör
```

### 7.3 build

```yaml
build:
  strategy: dockerfile
  dockerfile: Dockerfile
  context: .
```

`strategy: dockerfile` kullan: imaj **kaynaktan**, `linux/amd64` için build edilir. Yayınlanmış bir imajın üstüne kurmak için Dockerfile'ını `FROM` ile ondan başlat.

```yaml
# YANLIŞ: hazır imaj
build:
  strategy: image
  image: nginx:latest

# DOĞRU: ince bir Dockerfile ile kaynaktan
build:
  strategy: dockerfile
  dockerfile: Dockerfile
```

Hazır imaj olarak dağıtılan bir bileşen, onu gerçekten çalıştıran böyle ince bir Dockerfile ile Stack'e girer; kapsamını README'de "Bilmekte fayda var" altında anlat.

### 7.4 compute

```yaml
compute:
  plan: dz-dev          # paket ADI
  replicas:             # yalnız service
    mode: autoscale     # fixed (count) veya autoscale (min, max, cpuTargetPercent, memoryTargetPercent)
    min: 1
    max: 3
```

| Paket | CPU / RAM | Aylık |
|---|---|---|
| `dz-nano` | 0.1 / 256 Mi | ücretsiz |
| `dz-dev` | 0.5 / 1 Gi | 9 USD |
| `dz-standard` | 1 / 2 Gi | 18 USD |
| `dz-premium` | 2 / 4 Gi | 36 USD |

```yaml
# YANLIŞ
compute:
  package: dz-dev

# DOĞRU
compute:
  plan: dz-dev
```

`replicas` verilmezse tek replika çalışır. `1 <= min <= max` olmalı. Job/cronjob'da `replicas` yasak.

### 7.5 ports ve network

```yaml
ports:
  - name: http
    containerPort: 8080
    primary: true
network:
  public: true
```

- `ports` liste. Birden fazla portta tam biri `primary: true`.
- `network.public: true` servisi internete açar; her zaman bilinçli karar. Public yapılan servis en az bir port ister.
- Özel (public olmayan) servisin adresi başka servise **literal** yazılır; `valueFrom.service` yalnız public servislere bağlar.

### 7.6 access

```yaml
access:
  signIn: false                   # false: site açık; true: Komuta girişi TÜM site için gerekir
  forwardIdentity: true           # giriş yapanın kimliğini uygulamaya ilet
  paths:                          # yalnız bu yollar Komuta girişi ister
    - path: /ui
      signIn: true
  # organization: false           # true (varsayılan) = kuruluştaki herkes; false = yalnız sen
  # allowIps: ["203.0.113.0/24"]  # yalnız bu genel adresler
```

- Yalnız `network.public: true` servis için; job/cronjob'da yasak. `allowIps`: genel IPv4/IPv6 adresi veya host bitsiz CIDR; özel/loopback/dokümantasyon aralıkları reddedilir (`ACCESS_ALLOW_IP_NOT_PUBLIC`). `signIn` ve `allowIps` birlikte yazılırsa ikisi de gerekir.
- **Yol bazlı koruma (önerilen).** `signIn: false` bırakıp `paths` ile yalnız panel yolunu kilitleyin; `/health`, `/bridge/`, `/mcp`, `/hook/`, `/channels/` gibi makine yolları açık kalır ve kendi token/imza korumasını taşır. Tüm site `signIn: true` iken yol girdisi gereksizdir (`ACCESS_PATH_REDUNDANT`). `organization` ve `forwardIdentity` sitede ya da bir yolda giriş ister.
- `paths` veya `forwardIdentity` yazılmazsa onları konsol yönetir; ilk kez yazılan `paths`, konsoldaki farklı yol kurallarıyla `ACCESS_DRIFT` olarak reddedilir.
- Bloğu hiç yazmamak koruma kararını konsola ve kuruluşun varsayılanına bırakır; `signIn: false` ve `allowIps` yok: servis açıkça herkese açık.
- Yeni servis yaratırken koruma uygulanır. Var olan bir servisi devralırken (Devral/Adopt) önce devral, `access`'i sonraki sürümde yaz. Var olan serviste yalnız `access` değişikliği yerinde uygulanır.

**Konsoldan/MCP'den ayarlananlar** (manifest dışında): girişsiz açık yollar ve webhook imzaları, yalnız seçili kişilere açık sayfalar, kişi/kuruluş paylaşımları, makineler için servis token'ları, özel ağ izinleri.

### 7.6.1 notes ve outputs

```yaml
notes: |
  Panele servis adresinin sonuna /ui/ ekleyin.
outputs:
  - label: Panel
    value: "{{services.web.url}}ui/"
```

Yayın başarıyla bitince konsol bunları "Kurulum notları" altında gösterir. Düz metin; sır koymayın. `notes` en çok 4000 karakter; `outputs` en çok 20 girdi (`label` ≤ 80, `value` ≤ 500). `{{services.<ad>.url}}` ve `{{services.<ad>.host}}` yer tutucularını kullan; servis bu manifestte ve `network.public: true` olmalıdır.

> **Dikkat: `signIn: true` TÜM siteyi kilitler.** n8n, MCP istemcisi (Claude Desktop), webhook gönderen siteler ve başka stack'ler kapıda kalır. Panel + makine yolu (`/bridge`, `/mcp`, `/hook`) olan servise yazma. Doğru model: yol bazlı kural (Komuta girişi yalnız panel yoluna; makine yolları kendi token/HMAC'iyle açık; konsol/MCP ile ayarlanır; kendi servisinde doğrula) veya uygulamanın kendi parolası. Telegram gibi dışarı doğru çalışan botlar bu korumadan etkilenmez. Tam model, makineleri bağlama yolları ve hangilerinin doğrulandığı: [SECURITY.md](SECURITY.md#4-erişim-ve-güvenlik-modeli).

```yaml
# YANLIŞ: webhook alan, n8n/MCP ile konuşan servis
access:
  signIn: true

# DOĞRU: access yazma; uygulamanın kendi kimliği (BRIDGE_TOKEN, HOOK_SECRET, panel parolası) korur
```

### 7.7 storage

```yaml
storage:
  - name: ornek-data
    mountPath: /data
    plan: Free
```

- Planlar (katalogdaki görünen ad): `Free` (1 GB, ücretsiz), `Small` (10 GB), `Medium` (50 GB), `Large` (200 GB). tradegram gibi çalışan manifestler bu görünen adı kullanır.
- Depolama **servise özeldir**: her servise ayrı disk bildir (her biri kendi yolunda), ortak veriyi addon'da tut.
- Job/cronjob'da `storage` yasak.

```yaml
# YANLIŞ: aynı disk iki servis
services:
  - name: web
    storage: [{name: ortak, mountPath: /d, plan: Free}]
  - name: worker
    storage: [{name: ortak, mountPath: /d, plan: Free}]

# DOĞRU: servis başına ayrı disk (veya veriyi veritabanında tut)
```

### 7.8 health

```yaml
health:
  readiness:
    type: httpGet
    path: /health
    port: 8080
  liveness:
    type: exec
    command: ["curl", "-fsS", "http://127.0.0.1:8080/health"]
  startup:
    type: tcpSocket
    port: 8080
```

- Anahtarlar: `readiness`, `liveness`, `startup`. `type`: `httpGet`, `tcpSocket`, `exec` (**`http` değil**).
- `httpGet`: `path` **ve** `port` ikisi şart. `tcpSocket`: `port`. `exec`: `command` listesi.
- İsteğe bağlı: `initialDelaySeconds`, `periodSeconds`, `timeoutSeconds`, `successThreshold`, `failureThreshold`, `scheme`, `enabled`.
- Job/cronjob'da yasak.

```yaml
# YANLIŞ                      # DOĞRU
readiness:                    readiness:
  type: http                    type: httpGet
  port: 8080                    path: /health
                                port: 8080
```

### 7.9 env

```yaml
env:
  - name: LOG_LEVEL            # düz değer
    value: info
  - name: BRIDGE_TOKEN         # sır
    sensitive: true
    valueFrom:
      secret: bridge-token
  - name: DB_HOST              # addon değeri
    valueFrom:
      addon:
        name: ornek-db
        property: host
  - name: WEB_URL              # başka servisin adresi
    valueFrom:
      service:
        name: web
        property: url
```

Kurallar:

1. `env` bir **liste**dir. Girdi: `name` + (`value` **veya** `valueFrom`). İkisi birden hata.
2. Değerler **literaldir**: interpolasyon, birleştirme, şablon yok. Birleşik bir adres (`redis://user:pass@host:6379/0`) gerekiyorsa parçaları ayrı bağla, uygulamanın içinde birleştir. Köprü değişkenleri için `stack_kit` parçalıları doğrudan okur (`BRIDGE_<AD>_URL` + `BRIDGE_<AD>_TOKEN`, `WEBHOOKS_OUT_URL` + `WEBHOOKS_OUT_SECRET`).
3. **Hassas ad kuralı:** adı kimlik bilgisi gibi okunan (`...TOKEN`, `...API_KEY`, `...SECRET`, `...PASSWORD`) değişken **inline `value` taşıyamaz**; `secrets` + `valueFrom.secret` ile bağlanır. Frontend'e gömülen bir "yayınlanabilir anahtar" için bu kalıpların dışında bir ad seç; böylece inline değer taşıyabilir.
4. addon `password` veya `connectionString` bağlaması **`sensitive: true`** ister. `host/port/user/database` gerekmez.
5. `valueFrom.addon`: `{name, property, endpoint, database}`. `property`: `host port database user password connectionString caCert`. `endpoint`: `private` (varsayılan) veya `public`. `connectionString` biçimini Komuta belirler, biçime güvenme; parçaları bağlayıp uygulamada birleştir. Addon'un ürettiği değer **asla** `prompt` sırrı yapılmaz.
6. `valueFrom.service`: `{name, property: url|host}`. Hedef servis `network.public: true` olmalı. Başka Stack'in servisi: `{stack, name, property}`; o Stack'in var olması, servisi çalıştırması ve public olması plan'da denetlenir.
7. `buildTime: true` değeri imaj build'ine de verir (`NEXT_PUBLIC_*`, `VITE_*` gibi bundler'ın içine gömdükleri). Yalnız gizli olmayan değerler olabilir.

```yaml
# YANLIŞ: hassas ad + inline değer
- name: OPENAI_API_KEY
  value: abc123

# DOĞRU
secrets:
  - name: openai-api-key
    source: prompt
    required: true
...
- name: OPENAI_API_KEY
  sensitive: true
  valueFrom:
    secret: openai-api-key
```

```yaml
# YANLIŞ: addon şifresi sensitive'siz
- name: DB_PASSWORD
  valueFrom: {addon: {name: ornek-db, property: password}}

# DOĞRU
- name: DB_PASSWORD
  sensitive: true
  valueFrom: {addon: {name: ornek-db, property: password}}
```

### 7.10 autoDeploy

```yaml
autoDeploy:
  enabled: true
```

Dala (branch) push edilince yeniden build ve deploy. Job/cronjob için de verilebilir. Bekleme süresi ve commit-mesajı atlama alanlarını yazma (plan bunları reddeder).

### 7.11 Job ve CronJob

Job/cronjob trafik almaz ve replika ölçeklemez. Bu yüzden **yasak**: `storage`, `health`, `ports`, `compute.replicas`, `rollout`, `network.public: true`, route'lar, `access`.

```yaml
- name: gecelik-temizlik
  workload: cronjob
  source: {...}
  build: {...}
  compute: {plan: dz-nano}
  schedule:
    cron: "0 3 * * *"          # cronjob için ZORUNLU
    timeZone: Europe/Istanbul
  execution:
    restartPolicy: OnFailure   # veya Never
    backoffLimit: 2
    command: ["python"]
    args: ["-m", "app.temizlik"]
```

- `schedule` yalnız cronjob'da, `execution` yalnız job/cronjob'da. `schedule.concurrencyPolicy` yazma (plan bunu reddeder).

## 8. domains

```yaml
domains:
  - hostname: app.example.com
    service: web
```

Hedef servis `network.public: true` olmalı. Yayından sonra DNS kayıtlarını konsol söyler. Alan adını manifest'te yazmak yerine yayın sonrasında panelden de ekleyebilirsin.

## 9. Hata kod → çözüm tablosu

Konsol yan paneli `path` + `code` + `message` gösterir. Aşağıdaki ilk 14 kod Komuta MCP doğrulamasında gözlendi; kalanlar Komuta'nın yayımladığı manifest başvurusundan alındı. `tools/validate_stack.py` aynı kodların çoğunu yerelde üretir.

| Kod | Anlamı | Çözüm |
|---|---|---|
| `UNKNOWN_OR_INVALID_FIELD` | Bilinmeyen alan veya yanlış tür; mesajda satır/sütun var. Liste yerine harita yazmak da bunu verir. | Belirtilen satırdaki alanı bu rehberdeki ada çevir; liste mi harita mı kontrol et. |
| `HTTP_PROBE_TARGET_REQUIRED` | `httpGet` probe'da `path` veya `port` yok. | İkisini de yaz. |
| `PROBE_TYPE_INVALID` | `type` geçersiz (`http` yazılmış). | `httpGet`, `tcpSocket` veya `exec`. |
| `SECRET_VALUE_NOT_ALLOWED` | Hassas adlı değişkende inline `value`. | `secrets` + `valueFrom.secret`. |
| `ADDON_REFERENCE_NOT_FOUND` | `valueFrom.addon.name` tanımsız. | Adı `addons` veya `uses.addons` altında tanımla / düzelt. |
| `ADDON_PASSWORD_MUST_BE_SENSITIVE` | addon şifre/connectionString `sensitive: true`'suz. | `sensitive: true` ekle. |
| `SECRET_REFERENCE_NOT_FOUND` | `valueFrom.secret` tanımsız bir sırra işaret ediyor. | `secrets` listesine ekle veya adı düzelt. |
| `ENV_VALUE_CONFLICT` | `value` ve `valueFrom` birlikte. | Birini sil. |
| `STORAGE_WORKLOAD_UNSUPPORTED` | job/cronjob'da `storage`. | Sil; kalıcı veri gerekiyorsa servis veya addon kullan. |
| `HEALTH_WORKLOAD_UNSUPPORTED` | job/cronjob'da `health`. | Sil. |
| `PORTS_WORKLOAD_UNSUPPORTED` | job/cronjob'da `ports`. | Sil. |
| `REPLICAS_WORKLOAD_UNSUPPORTED` | job/cronjob'da `compute.replicas`. | Sil. |
| `PUBLIC_NETWORK_WORKLOAD_UNSUPPORTED` | job/cronjob'da `network.public: true`. | Sil. |
| `SCHEDULE_REQUIRED` | cronjob'da `schedule.cron` yok. | `schedule: {cron: "0 3 * * *"}`. |
| `ROLLOUT_WORKLOAD_UNSUPPORTED` | job/cronjob'da `rollout`. | Sil. |
| `SERVICE_REFERENCE_NOT_PUBLIC` | `valueFrom.service` public olmayan servise. | Hedefi `network.public: true` yap veya adresi literal yaz. |
| `SERVICE_REFERENCE_STACK_NOT_FOUND` | `valueFrom.service.stack` adlı Stack yok. | Önce o Stack'i yayınla / adı düzelt. |
| `SERVICE_REFERENCE_NOT_FOUND` | O Stack o servisi çalıştırmıyor. | Servis adını düzelt. |
| `DOMAIN_REQUIRES_PUBLIC_SERVICE` | Alan adı public olmayan servise. | `network.public: true`. |
| `REPLICAS_MODE_INVALID` / `REPLICAS_RANGE_INVALID` | `mode` veya `1 <= min <= max` hatalı. | `fixed`+`count` veya `autoscale`+`min`+`max`. |
| `BUILD_TIME_SECRET_NOT_ALLOWED` | Gizli değer `buildTime`. | Yalnız runtime bırak. |
| `BUILD_TIME_PREFIX_NOT_STAGED` (uyarı) | `NEXT_PUBLIC_*` gibi ad runtime-only. | Gizli değilse `buildTime: true`. |
| `ACCESS_ALLOW_IP_NOT_PUBLIC` | `allowIps` özel/yerel aralık. | Genel IPv4/IPv6 veya host bitsiz CIDR. |
| `CAPABILITY_NOT_AVAILABLE` | Alan parse oluyor ama hedefte kapalı (plan aşaması). | Alanı çıkar. |
| `OWNERSHIP_CONFLICT` | Addon'u başka Stack yönetiyor. | `uses.addons` ile yalnız bağlan veya kendi addon'unu yarat. |
| `ProjectNotFound` (plan) | `target.project` panelde yok. | Projeyi panelde oluştur, adı yaz. |

Temiz doğrulamadan sonra son denetimi plan aşaması yapar: yinelenen adlar, çözülmeyen referanslar, bağımlılık döngüleri, kaynak sınırı ve yetenek uygunluğu orada karara bağlanır.

## 10. Sık istekler ve nasıl yapılır

| İstek | Nasıl |
|---|---|
| Proje oluşturma | Projeyi panelde oluştur; stack ona kurulur. |
| Hazır imajla bileşen | Dockerfile'ı `FROM` ile o imajdan başlat ve kaynaktan build et. |
| İki servis tek disk | Her servise kendi diskini ver; ortak veriyi addon'da tut. |
| Başka Stack'in addon'unda kendi veritabanı/kimliği | `uses.addons` ile mevcut kimlikle bağlan ya da addon sahibinin açtığı ek veritabanını kullan. |
| Var olan addon'u manifest'ten değiştirme | Planını addon'un kendi ekranından değiştir; manifest değişikliği onu silip yeniden yaratır (veri gider). |
| Addon yedekleme, gözlemlenebilirlik (SLO/alarm/pano), `cooldownSeconds`, job `concurrencyPolicy` | Bunları manifeste yazma: parse olurlar, plan `CAPABILITY_NOT_AVAILABLE` bildirir. |

Kaynak: hedefin canlı yetenek listesi bu tabloyu değiştirebilir; yetenek listesi ve plan her zaman kazanır.

# Güvenlik incelemesi (T-064)

**Tarih:** 15.11.2026 · **Yapan:** Ataberk · **Kapsam:** `main` (ca22474) + açık PR'lar #86–#89, production imajları (`careerai/api:production`, `careerai/worker-data:production`, `careerai/backup`)

Taramalar artık her PR'da, `main`'e her push'ta ve her pazartesi otomatik çalışıyor (`.github/workflows/security.yml`); Dependabot her hafta güncelleme PR'ı açıyor (`.github/dependabot.yml`); Dependabot uyarıları ve güvenlik güncellemeleri repoda açık. Yerelde aynı komutlar: [`infra/guvenlik.md`](../infra/guvenlik.md).

## Özet

| # | Bulgu | Seviye | Durum | Sahibi |
|---|---|---|---|---|
| G-1 | Yedek imajında 5 kritik + 98 yüksek açık (restic 0.18.0, Alpine 3.21, OpenSSL/musl) | Kritik | **Düzeltildi** (restic 0.19.1 + `apk upgrade`; 0 kritik, 0 işletim sistemi açığı) | Ataberk |
| G-2 | Yedek imajında restic ikilisinin Go kütüphanelerinde 23 yüksek açık kaldı | Yüksek | **Düzeltildi** (21.11.2026: restic 0.20.0 ile Trivy yüksek/kritik 0; `infra/backup/.trivyignore` boşaltıldı. Önce 15.01.2027'ye kadar kabul edilmişti) | Ataberk |
| G-3 | Web: `react-router-dom` (→ `@remix-run/router`) 3 yüksek açık: açık yönlendirme / XSS | Yüksek | Açık: `npm audit fix` ile yamalı sürüm var | Anıl |
| G-4 | API ve veri işçisi imajında `zlib1g` 2 yüksek açık (Debian taban imajı) | Yüksek | Açık: imajlar yeniden derlenince kapanır (`--pull`); sonraki deploy | Ataberk |
| G-5 | API güvenlik başlıkları göndermiyor (HSTS, CSP, X-Content-Type-Options, X-Frame-Options) | Orta | **Düzeltildi** (Cloudflare kuralları; securityheaders.com **A+**) | Ataberk |
| G-6 | Swagger arayüzü (`/docs`) ve `openapi.json` production'da herkese açık | Düşük | **Düzeltildi** (ac89ff3: production'da kodda kapalı) | Anıl |
| G-7 | Web dev bağımlılıkları: `typescript-eslint` / `minimatch` 7 orta açık | Düşük | Açık: sadece geliştirme aracı, imaja girmiyor; Dependabot yükseltir | Anıl |
| G-8 | `mobile/package-lock.json` yok: bağımlılıklar denetlenemiyor, kurulum tekrarlanabilir değil | Düşük | Açık | Burak |

Temiz çıkanlar: **gitleaks** (213 commit, tüm yerel dallar): gerçek sır yok; 18 eşleşmenin hepsi OpenAPI örneği veya test parolası, değerleriyle istisna yazıldı (`.github/gitleaks.toml`). **pip-audit** (backend, scraper, ai `pyproject.toml`): bilinen açık yok. Production API imajındaki Python paketleri de güncel (pypdf 7.0.0, dnspython 2.9.2).

## Bulgular

### G-1 / G-2 · Yedek imajı (düzeltildi / kabul edildi)

`restic/restic:0.18.0` tabanı Mart 2025'ten kalmaydı: OpenSSL (`libcrypto3`, `libssl3`), `musl` ve `libpq`'da yamalı sürümü olan 5 kritik, 98 yüksek açık. `infra/backup/Dockerfile` → `restic/restic:0.19.1` (Temmuz 2026, son sürüm) ve `apk upgrade`. Yeni imaj production'da çalışıyor: B2 deposu açıldı, `restic check` hatasız.

Kalan 23 açık restic'in kendi derlenmiş ikilisinde (Go stdlib, `x/net`, `x/crypto`, `grpc`, `klauspost/compress`); daha yeni restic sürümü olmadığı için bizim düzeltebileceğimiz bir şey değil. Risk düşük: konteynerin dışarı açık portu yok, sadece Postgres'e ve B2'ye TLS ile bağlanır, yedek restic tarafında şifreli ve kimlik doğrulamalı (araya giren okuyamaz/değiştiremez); açıkların çoğu DoS ve kullanılmayan yollarda (ssh, gRPC xDS, html/template). İstisnaların süresi **15.01.2027**'de doluyor: go-live'dan (18.01) önce tarama tekrar kırmızı olur ve yeni restic sürümüne bakılır.

### G-3 · Web: react-router

`npm audit --omit=dev`: `react-router-dom` üzerinden `@remix-run/router` ve `react-router`'da 3 yüksek açık ("XSS via Open Redirects", `//` ile başlayan yolun dış adrese yönlendirmesi). Kullanıcıya gösterilen her sayfaya giriyor. **Anıl için:** `web/` içinde `npm audit fix` (aynı ana sürüm içinde yamalı sürüm var), `npm run lint && npx tsc -b`, uygulamayı bir tur deneyip PR. Güvenlik iş akışının `npm (web)` adımı bu yapılana kadar kırmızı kalır.

### G-4 · Debian zlib

`zlib1g 1:1.3.dfsg+really1.3.1-1+b1` → `…-1+deb13u1`. Bizim kodumuz değil; `python:3.12-slim` güncellenince kapanıyor. Deploy iş akışı imajı her seferinde sıfırdan derlediği için sonraki `main` birleşmesiyle production imajı da yamalı olur; güvenlik iş akışı `--pull` ile derleyip doğruluyor.

### G-5 · Güvenlik başlıkları

`api.cvnebakalim.com` yanıtlarında HSTS, CSP, `X-Content-Type-Options` yok (uygulama göndermiyor; eskiden Caddy veriyordu, karar #30 ile Caddy kalktı). HSTS Cloudflare'in **Edge Certificates** ayarıyla (deploy.md §3), diğerleri bir **Response Header Transform Rule** ile eklenir: kod değişikliği gerekmez, admin paneli ve ileride web için de geçerli olur. Adımlar ve doğrulama: [`infra/guvenlik.md`](../infra/guvenlik.md) §3. **15.11.2026'da kuruldu:** `api.cvnebakalim.com` yanıtlarında HSTS, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` ve (`/admin`, `/docs` hariç) CSP geliyor; securityheaders.com notu **A+**. Canlıda yabancı kaynaktan CORS ön isteği `400`, izin başlığı yok. API'de ayrıca middleware gerekmez.

### G-6 · `/docs` production'da açık

`docs_url="/docs"` ve `openapi_url` her ortamda açık (`backend/app/main.py`). Saldırgana tüm uç noktaları ve şemaları hazır veriyor (OWASP A05). Sır sızdırmıyor ama gereksiz. **Anıl için:** `environment == "production"` iken `docs_url=None, openapi_url=None`; sözleşme zaten `contracts/` ve `docs/api/openapi.json`'da. Ayrıca Swagger arayüzü dosyalarını CDN'den yüklediği için kapalı olması katı CSP'yi de kolaylaştırır.

### CORS (bulgu yok)

`CORSMiddleware` sadece `CORS_ORIGINS` listesindeki adreslere izin veriyor, joker yok. Denendi: izinli adres → `200` + `Access-Control-Allow-Origin`; yabancı adres ve `null` → `400`, başlık yok. Production'da liste şu an boş (`[]`), web yayında olmadığı için doğru. Web arayüzünün yeri kesinleşince (deploy.md "Henüz eksik") `.env.prod`'a sadece o adres yazılır, ör. `CORS_ORIGINS=["https://app.cvnebakalim.com"]`; Electron `app://careerai` kaynağından istek atacaksa o da eklenir.

## OWASP ZAP baseline (22.12.2026, yerel)

T-073'ün kabul kriterindeki ZAP taraması (`ai/eval/sizma-testi.md` "Kalan": Ataberk'e devredilmişti). **Yapan:** Anıl ·
**Araç:** OWASP ZAP 2.17.1 `zap-baseline.py`: sadece pasif (örümcek + pasif kurallar), saldırı isteği gönderilmez ·
**Hedef:** Anıl'ın bilgisayarında yerel Docker'da, production Dockerfile'larından derlenen web imajı (`infra/pc/web/Dockerfile`;
`main` a2b4ce7 ve bu değişiklikle) ve arka uç (`main` a2b4ce7, geliştirme ayarı). Production'a karşı koşturulmadı.
**Kapsam sınırlı:** örümcek 1 dakika çalışır ve JavaScript çalıştırmaz; web'de giriş sayfası, `tema.js`, `robots.txt`,
`sitemap.xml` ve iki derleme dosyası, API'de `/api/v1/health` ve `/docs` görüldü. Giriş gerektiren uçlar taranmadı
(bunlar backend testlerinde: IDOR, belirteç, yükleme sınırları).

```bash
docker run --rm --network careerai_default -v "$PWD:/zap/wrk:rw" -t ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t http://<hedef>:<port>/<yol> -r rapor.html -J rapor.json -I
```

| Hedef | Yüksek | Orta | Düşük | Bilgi |
|---|---|---|---|---|
| Web, `main` | 0 | 1 | 4 | 3 |
| Web, CSP + Permissions-Policy ile (Permissions-Policy bulgusu 5 adresten 1'e indi) | 0 | 1 | 4 | 3 |
| API `/api/v1/health` | 0 | 0 | 2 | 1 |
| API `/docs` (production'da kapalı) | 0 | 3 | 6 | 2 |

- **Web, CSP yok (orta):** başlık yapılandırmaya eklendi (go-live #12). Yeniden taramada bu kez **`style-src 'unsafe-inline'`
  (orta)** çıktı. İzin 20.12.2026'daki yerel denemede ihtiyaten bırakılmıştı; React `style={{}}` değerlerini JavaScript ile
  doğrudan uyguladığı için büyük olasılıkla gerekmiyor, ama giriş gerektiren ekranlarda denenmeden kod dondurmada
  kaldırılmadı. Betik kaynağı katı (`script-src 'self'`, satır içi betik yok): **kabul edilen risk**, v1.1'de kaldırılması denenir.
- **Web, `Permissions-Policy` yok (düşük):** eklendi (api'deki Cloudflare kuralıyla aynı değer). Yeniden taramada sadece
  `/assets/*.js` için kaldı; başlık belgeler içindir, betik dosyasında etkisi yok.
- **Web ve API, `Cross-Origin-Embedder/Opener/Resource-Policy` yok (düşük):** SharedArrayBuffer gibi çapraz kaynak
  yalıtımı gerektiren özellik yok; Spectre türü yan kanallara karşı ek önlem, getirisi düşük: **kabul edildi** (v1.1'de
  web'e COOP/CORP `same-origin` eklenebilir).
- **API, `X-Content-Type-Options` yok (düşük):** sadece yerelde. Production'da Cloudflare kuralı ekliyor (G-5): 22.12.2026'da
  production PC kapalıyken Cloudflare'in kendi hata yanıtında (530) bile `nosniff`, `X-Frame-Options`, `Permissions-Policy`
  ve CSP vardı, yani başlıklar Cloudflare'de ekleniyor. Cross-Origin-Resource-Policy'yi kural eklemiyor (bir üstteki madde).
- **API `/docs` (CSP, tıklama tuzağı başlığı, CDN'den betik, SRI yok):** Swagger sayfası production'da kapalı (G-6,
  `backend/app/main.py`); sadece yerel ve prova (staging) ortamında açık.
- **Önbellek (bilgi):** `/assets/` altındaki içerik hash'li dosyalar bilerek uzun önbellekli, sayfa `no-cache`.

## OWASP Top 10 (2021) kontrolü

Kodun okunarak ve yukarıdaki taramalarla yapılan kısa kontrol; sızma testi değildir.

| Başlık | Bakılan | Sonuç |
|---|---|---|
| A01 Erişim kontrolü | Admin paneli rolü her istekte veritabanından yeniden okuyor; `/admin` ayrıca Cloudflare Access arkasına alınacak (karar #33) | Uygun; kullanıcı verisinin sahiplik kontrolleri Anıl'ın testlerinde |
| A02 Kriptografi | Parolalar argon2, JWT HS256 + 15 dk ömür, TLS Cloudflare'de, yedek restic ile şifreli | Uygun; HSTS → G-5 |
| A03 Enjeksiyon | Tüm sorgular SQLAlchemy ORM; kullanıcı girdisiyle ham SQL yok | Uygun |
| A04 Güvensiz tasarım | Hız sınırı (genel + giriş), yükleme boyutu sınırı, CV hiçbir yerde saklanmıyor | Uygun |
| A05 Yanlış yapılandırma | Başlıklar, `/docs`, CORS | G-5, G-6 |
| A06 Güncel olmayan bileşenler | pip-audit, npm audit, Trivy, Dependabot | G-1…G-4, G-7, G-8 |
| A07 Kimlik doğrulama | Giriş hız sınırı (429), kısa erişim jetonu, admin oturumu 8 saat / `SameSite=Strict` | Uygun |
| A08 Yazılım bütünlüğü | İmajlar CI'da derlenip commit SHA'sıyla GHCR'a; Actions sadece resmi/doğrulanmış yayıncılardan, Dependabot güncelliyor | Uygun |
| A09 Log ve izleme | İstek kimliği her yanıtta, JSON log; maskeleme ve saklama T-067'de | T-067 |
| A10 SSRF | API kullanıcıdan gelen adrese istek atmıyor; toplayıcı sabit kaynak listesine gidiyor | Uygun |

## go-live listesine etkisi

- **#7** (repoda sır yok): gitleaks temiz. "Production sırları güçlü ve yeni üretilmiş" kısmı T-075'te kontrol edilir.
- **#8** (kritik/yüksek açık yok): G-3 ve G-4 kapanınca sağlanır; G-2 gerekçeli istisna.
- **#12** (CORS + başlıklar): sağlandı (securityheaders.com A+, 15.11.2026); web arayüzü yayına girince onun adresi için de tekrar bakılır. Web için CSP ve `Permissions-Policy` 22.12.2026'da yapılandırmaya eklendi (#348); deploy sonrası web adresi securityheaders.com ile kontrol edilir. ZAP baseline'da yüksek bulgu yok (yukarıda).

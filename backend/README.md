# backend/ — Sahibi: Anıl (db modelleri ve migration'lar: Ataberk)

FastAPI uygulaması: kimlik doğrulama, CV yükleme, analiz kuyruğu (Celery + Redis), endpoint'ler.

Sözleşmeler: `contracts/api.md`, `contracts/analysis_result.schema.json`

## Kurulum ve çalıştırma

Python 3.12 gerekir. `backend/` klasöründe:

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

- API dokümanı (OpenAPI): http://localhost:8000/docs
- Canlılık: http://localhost:8000/api/v1/health
- Hazırlık (DB, Redis, Ollama): http://localhost:8000/api/v1/health/ready → servisler çalışmıyorsa **503** döner; bu normaldir. Servisleri başlatmak için repo kökünde `docker compose up -d`.

Ayarlar repo kökündeki `.env` dosyasından okunur (değişkenler kök `README.md`'de). `.env` yoksa yerel geliştirme varsayılanları kullanılır.

> **Windows:** `.env`'deki servis adreslerinde `localhost` değil **`127.0.0.1`** yazın (`DATABASE_URL`, `REDIS_URL`, `OLLAMA_URL`). Windows'ta `localhost` önce IPv6'ya (`::1`) çözülür, docker-compose portları ise sadece `127.0.0.1`'e açıktır; her bağlantı ~2 sn bekler ve `/health/ready` Redis için zaman aşımı verir. (24.10.2026'da gerçek servislerle doğrulandı.)

> Windows'ta "Filename too long" veya benzeri yol hatası alırsanız sanal ortamı kısa bir yolda oluşturun (ör. `python -m venv C:\venv\careerai`).

## Test ve kod kalitesi

```bash
pytest
ruff check . && ruff format --check .
mypy app tests
```

Testler hiçbir servis (Postgres, Redis, Ollama) çalışmadan geçer. Veritabanı isteyen testler (`tests/db`, `tests/auth`) ve Redis testleri (`tests/test_redis_integration.py`) gerçek servis ister (T-069):

- **Docker açıksa** ayar gerekmez: `pytest` testcontainers ile geçici PostgreSQL (pgvector) ve Redis başlatır, sonunda kapatır.
- **Kendi servisinizi kullanmak için:** `TEST_DATABASE_URL` / `TEST_REDIS_URL` verin; boş test veritabanı için `app/db/README.md` → "Testler". `TEST_REDIS_URL`'deki veritabanı her testte boşaltılır: ayrı bir Redis/DB numarası verin. CI veritabanını kendi servisiyle verir; Redis CI'da testcontainers ile açılır.
- **Docker yoksa** bu testler atlanır. Testcontainers'ı kapatmak için: `CAREERAI_NO_TESTCONTAINERS=1`.
- **Kapsam:** her çalıştırmada ölçülür (`pytest-cov`); %70'in altına düşerse pytest başarısız olur. 10.11.2026'da servislerle %97,5, servissiz %73,6. Tek test veya alt klasör çalıştırırken kapsam eşiğin altında kalır: `pytest --no-cov tests/...`. İlk çalıştırmada imajlar (Ryuk dahil) indirilir.

Uçtan uca senaryo (kayıt → yükleme → işçi → sonuç → geri bildirim → silme → hesap silme): `tests/auth/test_analyses_queue.py::test_end_to_end_register_upload_analyze_result_feedback_delete` (kuyruk, CV deposu ve analiz motoru test çiftleri; işçi doğrudan çağrılır). Başkasının verisine erişim (IDOR) her analiz ucu için `tests/auth/test_analyses_results.py`'de denenir.

## Yapı

```
app/
  main.py              # create_app(): middleware, hata işleyicileri, router'lar
  core/
    config.py          # Ayarlar (pydantic-settings)
    logging.py         # JSON log, istek kimliği, e-posta/telefon maskeleme
    middleware.py      # X-Request-ID, istek logu, beklenmeyen hatalar → 500
    errors.py          # RFC 7807 hata formatı (application/problem+json)
  api/routers/         # HTTP katmanı: sadece istek/yanıt, iş mantığı yok
  services/            # İş mantığı
  repositories/        # Veri erişimi (SQL/ORM); modeller app/db/ altında (Ataberk)
  schemas/             # Pydantic istek/yanıt modelleri
tests/
```

Kurallar:
- Router → service → repository yönünde çağrı yapılır; router veritabanına doğrudan erişmez.
- Tüm endpoint'ler `/api/v1` altında; hatalar her zaman RFC 7807 biçiminde döner (`{type, title, status, detail?, instance, request_id, errors?}`).
- Her yanıtta `X-Request-ID` başlığı vardır; hata bildirirken bu kimliği isteyin, loglarda aynı kimlikle aranır.
- Loglara e-posta, telefon veya CV içeriği yazılmaz (karar #9). Maskeleme filtresi ikinci güvenlik katmanıdır, ilk katman değil.

## Endpoint'ler

Kullanım rehberi (kimlik doğrulama, örnek akış, hata biçimi, sınırlar): [`docs/api/README.md`](../docs/api/README.md). Tam tanım: [`docs/api/openapi.json`](../docs/api/openapi.json) veya çalışan sunucuda `/docs`.

| Grup | Uçlar |
|---|---|
| Sistem | `GET /health`, `GET /health/ready` |
| Kimlik doğrulama | `POST /auth/register`, `/login`, `/refresh`, `/logout`, `/verify-email`, `/forgot-password`, `/reset-password` |
| Kullanıcı | `GET` · `PATCH` · `DELETE /users/me`, `GET` · `POST /users/me/consents`, `DELETE /users/me/consents/acik_riza`, `GET /users/me/export` |
| Analiz | `POST` · `GET /analyses`, `GET` · `DELETE /analyses/{id}`, `POST /analyses/{id}/feedback` |
| Katalog (giriş gerekmez) | `GET /roles`, `GET /roles/{slug}/skills`, `GET /skills/{slug}/resources` |

Endpoint eklenince veya değişince `python scripts/export_openapi.py` çalıştırın, sonra `web/` içinde `npm run gen:api`. Dosyalar eskiyse `tests/test_openapi.py` kırılır. Yeni uçta `summary`, açıklama (docstring) ve JSON gövdesi için örnek (`model_config = ConfigDict(json_schema_extra={"examples": [...]})`) olmalı; test bunları da denetler. Hata yanıtları `responses={...: {"description": ..., **_PROBLEM}}` ile yazılır, şemaları `app/core/openapi.py` `Problem`'e bağlar.

### Analiz kuyruğu (T-039)

`POST /analyses` satırı PostgreSQL'e yazar, işi Celery ile `analysis` kuyruğuna verir ve `202` döner. İstemci `GET /analyses/{id}` ile `queued → processing → done / failed` durumunu yoklar. Görev en fazla 180 sn sürer, geçici hatada bir kez daha denenir.

```bash
celery -A app.worker.celery_app worker -Q analysis --concurrency 1 --loglevel INFO
```

- **CV baytları Celery mesajına ve kalıcı Redis'e girmez (karar #9).** Mesaj sadece analiz kimliğini taşır; baytlar kalıcılığı kapalı ayrı Redis'te (`CV_REDIS_URL`) durur, 1 saatte kendiliğinden, iş bitince hemen silinir. `ENVIRONMENT=local/test` dışında ayar yoksa analiz başlamaz (503). Lokalde `REDIS_URL`'in 1. veritabanı kullanılır (sadece sahte CV).
- CV Redis'i örneği: `redis-server --save "" --appendonly no --maxmemory 256mb --maxmemory-policy noeviction`. Bekleyen iş sınırı `ANALYSIS_QUEUE_LIMIT` (varsayılan 8) belleğe göre ayarlanır; dolunca 503 + `Retry-After`.
- Askıda kalan analiz (işçi öldü, sert süre sınırı) `ANALYSIS_STALE_AFTER_S` (65 dk) sonra ilk yoklamada `failed` olur. İşçiyi `-E` ile çalıştırmayın: olaylar hata izini broker Redis'ine yazar.
- **Gerçek analiz akışı henüz bağlı değil (T-057).** Local/test'te örnek değerler döner (`ExampleAnalyzer`); diğer ortamlarda sahte sonuç gösterilmez, analiz `failed` olur.

### CV diske yazılmaz

Starlette, 1 MB'ı aşan yüklemeleri varsayılan olarak geçici disk dosyasına yazar. `app/core/uploads.py` bu eşiği izin verilen en büyük istek boyutunun üstüne çeker ve 5 MB + 64 KB'tan büyük istekleri gövde okunmadan reddeder (`Content-Length` zorunlu). `tests/test_analyses_upload.py::test_upload_is_never_written_to_disk` bunu doğrular. Production'da önde Caddy yok (karar #30): istek Cloudflare'den (ücretsiz planda 100 MB sınırı) cloudflared üzerinden gelir, bu yüzden 5 MB sınırını sadece bu ara katman uygular.

## Kimlik doğrulama (T-037)

| Metot | Yol | Not |
|---|---|---|
| POST | `/api/v1/auth/register` | KVKK aydınlatma ve kullanım koşulları onayı zorunlu, açık rıza istenmez (karar #45); e-posta servisi varsa doğrulama e-postası gider |
| POST | `/api/v1/auth/login` | `{access_token, refresh_token, token_type, expires_in}` |
| POST | `/api/v1/auth/refresh` | Refresh token tek kullanımlık; kullanılmış token tekrar gelirse bütün oturumlar kapanır |
| POST | `/api/v1/auth/logout` | Refresh token iptali |
| POST | `/api/v1/auth/verify-email` · `/forgot-password` · `/reset-password` | Tek kullanımlık bağlantılar; şifre sıfırlanınca bütün oturumlar kapanır |
| GET | `/api/v1/users/me` | `Authorization: Bearer <access_token>` |
| DELETE | `/api/v1/users/me/consents/acik_riza` | Açık rızayı geri alır; kayıt silinmez, `withdrawn_at` dolar. Diğer türler 422. Açık rıza artık istenmiyor (karar #45); eski istemciler için duruyor, analizi etkilemez |

- Parolalar argon2id; access token 15 dk (JWT, HS256), refresh token 7 gün (veritabanında sadece SHA-256 hash'i).
- Korumalı uç yazarken: `user: CurrentUser` (oturum açmış kullanıcı) veya `user: AdminUser` (yönetici) — `app/api/deps.py`. Rol her istekte veritabanından okunur.
- **Lokal geliştirmede `.env`'e `ENVIRONMENT=local` yazın.** Ortam açıkça `local`/`test` yazılmazsa ve `JWT_SECRET` verilmezse giriş/kayıt çalışmaz (repodaki geliştirme anahtarıyla token üretilmez); `/health` açık kalır. `ENVIRONMENT=production` iken `JWT_SECRET` verilmezse uygulama hiç açılmaz.
- Production'da `.env`: `JWT_SECRET` ve `IP_HASH_SECRET` (ikisi de en az 32 karakter, farklı, rastgele).
- Bilinen sınırlar: aynı refresh token'la eşzamanlı iki yenileme oturumları kapatır (istemci yenilemeyi tek seferde yapmalı); ayrıntı `app/services/auth.py` başında.
- **E-posta (go-live #26):** `SMTP_HOST` verilirse doğrulama ve sıfırlama e-postaları SMTP ile gider (`SmtpEmailSender`). Sağlayıcıdan bağımsızdır; işlemsel e-posta servisinin SMTP bilgileri verilir:

  | Değişken | Varsayılan | Not |
  |---|---|---|
  | `SMTP_HOST` | boş | Boşsa e-posta gönderilmez (aşağıya bakın) |
  | `SMTP_PORT` | `587` | `SMTP_SECURITY=ssl` ise genelde `465` |
  | `SMTP_SECURITY` | `starttls` | `starttls` veya `ssl`; şifrelenmemiş bağlantı yok |
  | `SMTP_USERNAME`, `SMTP_PASSWORD` | boş | Sağlayıcının SMTP kullanıcısı ve anahtarı; ikisi de boşsa giriş yapılmaz |
  | `SMTP_FROM` | boş | `SMTP_HOST` varsa zorunlu, ör. `Cv'ne Bakalım! <adres>`; sağlayıcıda doğrulanmış gönderen olmalı |
  | `SMTP_TIMEOUT_S` | `10` | Saniye |

  Gönderim istekten ayrı, iki iş parçacıklı küçük bir havuzda yapılır: yavaş sağlayıcı API'yi kilitlemez, "Şifremi unuttum" yanıt süresi hesabın varlığını belli etmez. Gönderim hatası isteği bozmaz; hata alıcı adresi olmadan loglanır, kullanıcı "Şifremi unuttum" ile yeni bağlantı isteyebilir (sıfırlama e-postayı da doğrulanmış sayar). Aynı adrese dakikada 1, saatte 5 iletiden fazlası gitmez. `SMTP_HOST` verilince `SMTP_FROM` geçerli bir adres olmalı, `SMTP_USERNAME` ile `SMTP_PASSWORD` birlikte verilmeli ve local/test dışında `FRONTEND_URL` `https://` ile başlamalı; yoksa uygulama açılmaz.
  `SMTP_HOST` boşsa iletiler bellekte tutulur (`OutboxEmailSender`, en fazla son 100 ileti; e-posta gitmez). local/test dışında açılışta uyarı loglanır. `ENVIRONMENT=local` iken bağlantılar API loguna yazılır.

### Kalıcı test kullanıcısı

Uçtan uca testlerde her seferinde kayıt olmamak için, `.env`'e `E2E_TEST_EMAIL` (`@example.com` ile bitmeli) ve `E2E_TEST_PASSWORD` ekleyip:

```bash
python scripts/seed_test_user.py
```

Kullanıcı doğrulanmış ve KVKK onayları verilmiş olarak oluşturulur; tekrar çalıştırmak şifreyi günceller. Sadece local/test ortamında çalışır. Yüklenecek CV her zaman `contracts/examples/` altındaki sahte CV'dir.

## İstek sınırları (T-050)

| Sınır | Varsayılan | Anahtar | Ayar |
|---|---|---|---|
| Genel (sadece `/health` hariç; `/health/ready` dahil) | 100 / dk | IP | `RATE_LIMIT_GENERAL_PER_MINUTE` |
| Giriş, kayıt, e-posta doğrulama, şifremi unuttum, şifre sıfırlama (ortak sayaç) | 10 / dk | IP | `RATE_LIMIT_AUTH_PER_MINUTE` |
| Analiz oluşturma | 5 / saat | kullanıcı | `RATE_LIMIT_ANALYSES_PER_HOUR` |

- Aşılınca `429` + `Retry-After` (saniye), gövde RFC 7807. Sayaçlar Redis'te (`REDIS_URL`); IP açık yazılmaz, tuzlu özeti anahtar olur.
- Redis'e ulaşılamazsa sınır uygulanmaz, `rate_limit_store_unavailable` uyarısı loglanır ve 10 sn Redis denenmez. Tamamen kapatmak için `RATE_LIMIT_ENABLED=false`.
- **Production (T-075, karar #30):** API cloudflared arkasında. uvicorn'a `FORWARDED_ALLOW_IPS=<compose ağının alt ağı>` verilir (`infra/pc/compose.yml`, `COMPOSE_SUBNET`). Verilmezse bütün kullanıcılar cloudflared'in IP'siyle tek sayacı paylaşır. `*` verilirse istemcinin uydurduğu `X-Forwarded-For` kullanılır ve sınırlar aşılabilir: Cloudflare gelen başlığı silmez, gerçek IP'yi sona ekler, uvicorn da `*` iken ilk adresi alır. Redis ≥ 7 gerekli.
- Analiz sınırı sadece başlayan analizleri sayar: reddedilen yükleme (bozuk, şifreli, büyük PDF; bilinmeyen pozisyon; geri alınmış rıza; kuyruk hatası) sayaçtan geri düşülür (`release_analysis`). Sadece bu istekte gerçekten artırılan sayaç geri düşülür (Redis'e ulaşılamadığı için sayılmayan istek iade almaz). Eksik veya geçersiz form alanıyla gelen istek (422, sınırdan sonra doğrulanır) ve beklenmeyen hata (500) sayılmaya devam eder; web istemcisi bu alanları her zaman gönderir. Reddedilen istekler yine IP başına genel sınıra takılır. Gövde sınırını aşan istek (411/413) middleware'de döner, bu sayaca hiç ulaşmaz.

## Sıradaki işler

T-057 gerçek analiz akışı (Burak): işçi `analysis_skills` / `analysis_recommendations` tablolarını doldurana kadar sonuçlarda yetkinlik listeleri boştur.

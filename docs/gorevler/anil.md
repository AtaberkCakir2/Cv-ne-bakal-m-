# Anıl — Görevler

**Alan:** Backend API, Web/Masaüstü ve Proje Yönetimi · **37 görev · 299 saat**

Bu dosya Anıl'ın görev listesidir ve görev durumlarının tek doğru kaynağıdır. Sadece Anıl (veya onun Claude'u) günceller.

**Durum nasıl güncellenir:** İlgili görevin `- **Durum:**` satırını şu değerlerden biriyle değiştirin: `Yapılacak`, `Devam Ediyor`, `Engellendi`, `Tamamlandı`. Durum değişikliği, işin kendisiyle aynı PR'da gönderilir. `Engellendi` olursa sebebini **Not** satırına yazın ve gruba haber verin.

**Devam notu:** Yarım kalan görevin altına gün sonunda "bitiriyorum" rutiniyle `- **Devam notu (tarih):** Yapılan · Sıradaki adım · Açık sorular · Branch` satırı eklenir; görev bitince silinir. Not, görevin branch'inde durur ve "başlıyorum" rutini oradan okur.

Kaynak: `docs/plan/CareerAI_Proje_ve_GoLive_Plani.xlsx` (başlangıç planı, referans). Tarih veya kapsam değişirse Excel değil bu dosya güncellenir.

---

## Ön Hazırlık

### T-000 · Fizibilite raporu (revize 2)

- **Durum:** Tamamlandı
- **Tarih:** 14.09.2026 – 18.10.2026 · **Öncelik:** P0 · **Efor:** 20 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** —
- **Destek:** Ataberk, Burak
- **Çıktı:** Fizibilite raporu PDF
- **Kabul kriteri:** Problem, pazar, mimari, maliyet, risk ve takvim bölümleri yazıldı; danışmana teslim edildi.
- **Not:** Rapor danışmana teslim edildi.

---

## Sprint 0

### T-001 · Kick-off toplantısı ve rol dağılımı

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 19.10.2026 · **Öncelik:** P0 · **Efor:** 3 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** —
- **Destek:** Ataberk, Burak
- **Çıktı:** Toplantı notu + RACI
- **Kabul kriteri:** RACI onaylandı; iletişim kanalı (Discord/WhatsApp) açıldı; haftalık toplantı günü ve danışman görüşme periyodu (2 haftada bir) belirlendi.

### T-002 · Kanban panosu kurulumu (GitHub Projects)

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 25.10.2026 · **Öncelik:** P1 · **Efor:** 3 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** T-001
- **Destek:** —
- **Çıktı:** GitHub Projects panosu
- **Kabul kriteri:** Bu Excel'deki görevler issue olarak açıldı; etiketler (alan, öncelik, sprint), milestone'lar ve sprint görünümü hazır.

### T-003 · MVP kapsamının dondurulması (MoSCoW)

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 25.10.2026 · **Öncelik:** P0 · **Efor:** 4 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** T-001
- **Destek:** Ataberk, Burak
- **Çıktı:** Kapsam dokümanı
- **Kabul kriteri:** Must/Should/Could/Won't listesi yazıldı. Karar: v1.0 = Web + Windows/macOS (Electron) + Android. iOS = v1.1. Kapsam değişikliği sadece ekip kararıyla.

### T-004 · Arayüz sözleşmelerinin yazılması (JSON şemaları)

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 25.10.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** T-003
- **Destek:** Ataberk, Burak
- **Çıktı:** /contracts klasörü + OpenAPI v0
- **Kabul kriteri:** Üç sözleşme: (1) ilan/yetkinlik veri formatı (Ataberk→Burak), (2) analiz sonucu JSON şeması (Burak→Anıl), (3) OpenAPI taslağı. Hepsi repoda /contracts altında; değişiklik PR ile.
- **Not:** Sözleşmeler `contracts/` altında; üç kişi onayladı ve modüller bunlarla geliştiriliyor (karar #5). Değişiklik yine 3 kişinin onayıyla.

### T-021 · Wireframe ve kullanıcı akışları (Figma)

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 25.10.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** UI / UX
- **Bağımlılık:** T-003
- **Destek:** —
- **Çıktı:** Figma linki
- **Kabul kriteri:** Ekranlar: giriş/kayıt, KVKK onayı, hedef pozisyon seçimi, CV yükleme, analiz bekleme, sonuç panosu, kaynak detayı (pop-up), geçmiş analizler, profil/ayarlar, hesap silme.
- **Not:** Figma yerine tıklanabilir HTML wireframe: `web/prototip/index.html` (10 ekran, API notları ve hata durumlarıyla). Figma'ya aktarmak isteğe bağlı.

### T-025 · Bilişim Kongresi posteri

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 04.11.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** Kongre / TÜBİTAK
- **Bağımlılık:** T-021, T-024 (Burak), T-018 (Burak)
- **Destek:** Ataberk, Burak
- **Çıktı:** Poster PDF (baskı formatında)
- **Kabul kriteri:** Problem, mimari diyagram, akış, arayüz prototipi ve ilk benchmark sonuçları. Danışman onayı alındı, baskıya hazır PDF teslim edildi. SON TARİH: 04.11.2026.
- **Not:** Poster hazırlandı ve gönderildi.

### T-022 · Tasarım sistemi

- **Durum:** Tamamlandı
- **Tarih:** 26.10.2026 – 01.11.2026 · **Öncelik:** P1 · **Efor:** 6 saat · **Alan:** UI / UX
- **Bağımlılık:** T-021
- **Destek:** —
- **Çıktı:** Figma bileşen kütüphanesi
- **Kabul kriteri:** Renk paleti, tipografi, buton/kart/grafik bileşenleri, açık/koyu tema, erişilebilirlik (kontrast AA).
- **Not:** Figma yerine doğrudan kodda yapıldı (tek kaynak kod; Figma kütüphanesi istenirse buradan çıkarılabilir): `web/src/ui/` — renk/tipografi/boşluk değerleri (`tokens.css`), açık/koyu tema (sistem tercihi + elle seçim), buton, kart, form alanı, onay kutusu, uyarı, etiket, ilerleme çubuğu, skor halkası ve talep çubuk grafiği. AA kontrastı `npm run check:contrast` ile iki temada ölçülüyor. Canlı örnekler: `/tasarim` sayfası.

### T-023 · FastAPI proje iskeleti

- **Durum:** Tamamlandı
- **Tarih:** 26.10.2026 – 01.11.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Backend API
- **Bağımlılık:** T-007 (Ataberk)
- **Destek:** Ataberk
- **Çıktı:** backend/ iskeleti
- **Kabul kriteri:** Katmanlı yapı (routers / services / repositories / schemas), pydantic-settings, yapılandırılmış JSON log, /health ve /health/ready, otomatik OpenAPI, global hata formatı.
- **Not:** 24.10.2026: Ataberk'in compose ortamıyla (PR #10) gerçek Postgres/Redis/Ollama üzerinde doğrulandı: konteynerde ve Windows'ta /health/ready 200; Redis durdurulunca 503, geri gelince 200. Windows'ta servis adresleri `localhost` değil `127.0.0.1` olmalı (IPv6 sorunu, PR #12).

---

## Sprint 1

### T-037 · Kimlik doğrulama ve yetkilendirme

- **Durum:** Tamamlandı
- **Tarih:** 02.11.2026 – 15.11.2026 · **Öncelik:** P0 · **Efor:** 16 saat · **Alan:** Backend API
- **Bağımlılık:** T-023, T-012 (Ataberk)
- **Destek:** —
- **Çıktı:** /auth endpoint'leri + testler
- **Kabul kriteri:** Kayıt/giriş, argon2 parola hash, JWT access (15 dk) + refresh (7 gün, rotasyonlu, DB'de hash), e-posta doğrulama, şifre sıfırlama, user/admin rolleri.
- **Not:** 28.10.2026: 17 kimlik doğrulama testi (gerçek Postgres) + 5 güvenlik testi, toplam 50 geçti. code-reviewer incelemesindeki 7 bulgunun 5'i düzeltildi, 2'si (eşzamanlı yenileme, şifremi unuttum yanıt süresi) belgelendi. Ekip: `.env`'e `ENVIRONMENT=local` gerekli.

### T-038 · CV yükleme endpoint'i

- **Durum:** Tamamlandı
- **Tarih:** 02.11.2026 – 08.11.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Backend API
- **Bağımlılık:** T-023
- **Destek:** Burak
- **Çıktı:** POST /analyses
- **Kabul kriteri:** Multipart, en fazla 5 MB ve 5 sayfa, MIME + magic byte kontrolü (sadece PDF). Dosya diske yazılmaz; bellekten kuyruğa aktarılır; SHA-256 hash kaydedilir.
- **Not:** 24.10.2026: doğrulamalar, SHA-256 ve diske yazmama (testle kanıtlı) tamam. Kuyruk şimdilik örnek sonuç döndüren geçici sınıf; gerçek kuyruk T-039. Kimlik doğrulama T-037.

### T-026 · Poster baskı kontrolü ve teslim alma

- **Durum:** Tamamlandı
- **Tarih:** 05.11.2026 – 05.11.2026 · **Öncelik:** P0 · **Efor:** 2 saat · **Alan:** Kongre / TÜBİTAK
- **Bağımlılık:** T-025
- **Destek:** —
- **Çıktı:** Basılı poster
- **Kabul kriteri:** Baskı provası renk/çözünürlük kontrolü; üniversiteden teslim alındı.

### T-027 · Kongre sunumu ve canlı demo

- **Durum:** Tamamlandı
- **Tarih:** 09.11.2026 – 15.11.2026 · **Öncelik:** P0 · **Efor:** 6 saat · **Alan:** Kongre / TÜBİTAK
- **Bağımlılık:** T-026
- **Destek:** Ataberk, Burak
- **Çıktı:** Demo videosu + sunum
- **Kabul kriteri:** Posterin yerleştirilmesi; 3 dakikalık anlatım provası (herkes sunabilmeli); yedek olarak 2 dk demo videosu.

### T-039 · Asenkron analiz işi (Celery + Redis)

- **Durum:** Tamamlandı
- **Tarih:** 09.11.2026 – 15.11.2026 · **Öncelik:** P0 · **Efor:** 14 saat · **Alan:** Backend API
- **Bağımlılık:** T-038
- **Destek:** Burak
- **Çıktı:** Kuyruk altyapısı
- **Kabul kriteri:** POST /analyses → 202 + analysis_id; durum: queued/processing/done/failed; ilerleme SSE veya polling ile; görev zaman aşımı 180 sn; otomatik 1 tekrar deneme.
- **Not:** 05.11.2026: Celery `analysis` kuyruğu (`app/worker/`), CV baytları kalıcılığı kapalı ayrı Redis'te (`CV_REDIS_URL`, 1 saat), mesajda sadece kimlik. Soft 180 sn, geçici hatada 1 tekrar. `POST /analyses` artık giriş ve saatlik sınır istiyor, kayıt PostgreSQL'de; ilerleme `GET /analyses/{id}` ile yoklama (SSE yok). Askıda kalan analiz 65 dk sonra ilk yoklamada `failed` olur. Gerçek akış `app/services/analyzer.py`'deki `AiAnalyzer` ile `ai/pipeline.analyze_cv`'ye bağlı (28.11.2026, T-057 backend kısmı): `pipeline` paketi kuruluysa (analiz işçisi imajı, #163) o kullanılır, veritabanına salt okunur bağlanır, `AnalysisError.code` aynı kodla `failed` olur; paket yoksa local/test'te sözleşme örneği, başka ortamda `failed`. Yetkinlik listeleri T-048'de. Docker'da gerçek API, Linux işçisi, PostgreSQL ve iki Redis ile denendi. Ataberk: compose ve staging'e CV Redis'i (`--save "" --appendonly no`, `maxmemory`, `noeviction`), `.env.example`'a `CV_REDIS_URL`, analiz işçisi servisi.

### T-040 · Web arayüzü altyapısı (Electron ile ortak)

- **Durum:** Tamamlandı
- **Tarih:** 09.11.2026 – 15.11.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-023, T-022
- **Destek:** —
- **Çıktı:** web/ iskeleti
- **Kabul kriteri:** React + Vite + TypeScript, TanStack Query, React Router; OpenAPI'den otomatik TS istemci (openapi-typescript); ortam değişkenleri.
- **Not:** Vite 6 + React 18 + TS (strict), React Router 6, TanStack Query 5, openapi-fetch + openapi-typescript (`npm run gen:api`), `VITE_API_URL`. Sayfalar yer tutucu; `/durum` backend sağlığını tipli istemciyle gösterir. CORS için #12 gerekli (127.0.0.1:5173).

---

## Sprint 2

### T-048 · Analiz sonuç ve katalog endpoint'leri

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 22.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Backend API
- **Bağımlılık:** T-039
- **Destek:** —
- **Çıktı:** Endpoint'ler + testler
- **Kabul kriteri:** GET /analyses, /analyses/{id}, DELETE /analyses/{id}; GET /roles, /roles/{slug}/skills, /skills/{slug}/resources. Kullanıcı sadece kendi analizini görebilir (IDOR testi).
- **Not:** 06.11.2026: `GET /analyses` (`limit`/`offset`, `{items, total}`, askıdakiler `failed` olur), `GET /analyses/{id}` artık yetkinlikleri ve önerilen kaynakları da döner (ölü linkler gösterilmez, `priority` sıra numarası), `DELETE /analyses/{id}` (soft delete, 30 günde kalıcı silinir). Katalog uçları giriş istemez, 5 dk önbelleklenebilir. Başkasının analizi GET/DELETE'te 404 (testli). Sözleşmedeki `/skills?q=` kabul kriterinde yok, yapılmadı. İşçi henüz `analysis_skills`/`analysis_recommendations` yazmıyor: gerçek akışta listeler T-057'ye (Burak) kadar boş.

### T-051 · Giriş, kayıt, şifre sıfırlama ve KVKK onay ekranları

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 22.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-040, T-037
- **Destek:** —
- **Çıktı:** Auth ekranları
- **Kabul kriteri:** Form doğrulama, hata mesajları, token yenileme (otomatik), KVKK/açık rıza onay kutuları zorunlu.
- **Not:** Ekranlar: giriş, kayıt (2 zorunlu onay, karar #45), şifremi unuttum, şifre sıfırlama, e-posta doğrulama; korumalı sayfalar girişe yönlendirir (`?sonra=`). Token otomatik yenilenir (`web/src/auth/session.ts`: süresi bitmeden ve 401 gelince, tek seferde). Gerçek backend (#24) ile uçtan uca denendi. Onay metni sürümü şimdilik `2026-10-taslak`; metinler T-065 ile kesinleşince değişecek.

### T-052 · CV yükleme ve analiz bekleme ekranı

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 22.11.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-040, T-039
- **Destek:** —
- **Çıktı:** Yükleme ekranı
- **Kabul kriteri:** Sürükle-bırak, dosya kontrolü, hedef pozisyon seçimi, ilerleme durumu (kuyrukta / analiz ediliyor), zaman aşımında anlamlı mesaj.
- **Not:** 06.11.2026: `/yukle` (pozisyon seçimi, profildeki hedef varsayılan; az ilan uyarısı; sürükle-bırak veya dosya seç; istemcide boyut + `%PDF-` kontrolü; 413/415/422/429/503 için Türkçe mesaj, `Retry-After` ile kalan süre; 60 sn yükleme zaman aşımı) ve `/analiz/:id` (3 sn'de bir yoklama; Sırada → Analiz ediliyor → Tamamlandı; 7 dk'yı geçince "uzun sürüyor" uyarısı; hata koduna göre ipucu ve "Tekrar dene"; bitince skor özeti, sonuç panosu T-053). Gerçek API + Celery işçisi + ayrı CV Redis ile uçtan uca denendi. SSE (`/analyses/{id}/events`) yok, yoklama kullanılıyor.

### T-049 · Profil ve KVKK endpoint'leri

- **Durum:** Tamamlandı
- **Tarih:** 23.11.2026 – 29.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Backend API
- **Bağımlılık:** T-037
- **Destek:** —
- **Çıktı:** /users/me endpoint'leri
- **Kabul kriteri:** Profil güncelleme, hedef pozisyon; rıza kaydı (sürümlü); verilerimi indir (JSON); hesabımı sil (anında anonimleştirme, 30 gün içinde kalıcı silme).
- **Not:** 29.10.2026: `GET/PATCH /users/me` (hedef pozisyon dahil), `GET/POST /users/me/consents` (sürümlü, eski sürüm silinmez), `GET /users/me/export` (profil, onaylar, oturumlar, analizler, işlem kayıtları), `DELETE /users/me` (şifre tekrar istenir; e-posta/ad/şifre hemen anonimleşir, oturumlar kapanır) ve `scripts/purge_deleted_users.py` (30 günü geçen hesap ve analizleri kalıcı siler; Celery beat T-039'a bağlanana kadar cron). 04.11.2026: `DELETE /users/me/consents/acik_riza` eklendi (#33'teki `withdrawn_at` ile; kayıt silinmez, denetim kaydına yazılır, aynı sürüm yeniden onaylanabilir). **T-048'e bağlı:** geçerli açık rıza yoksa yeni analiz başlatılmamalı (açık rıza metni taslağı, branch `anil/kvkk-metinleri`; danışman kararına göre). 06.12.2026: karar #45 ile açık rıza istenmiyor, bu kontrol kaldırıldı.

### T-053 · Sonuç panosu

- **Durum:** Tamamlandı
- **Tarih:** 23.11.2026 – 29.11.2026 · **Öncelik:** P0 · **Efor:** 16 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-052, T-048
- **Destek:** —
- **Çıktı:** Sonuç ekranı
- **Kabul kriteri:** Uyum skoru göstergesi; mevcut / eksik yetkinlik grafiği; "150 ilanın %75'i" ifadeleri; kaynak kartları; pop-up detay; geri bildirim (1-5 yıldız); geçmiş analizler.
- **Not:** 06.11.2026: `/analiz/:id` bitince pano: skor halkası, mevcut yetkinlik etiketleri (taksonomide olmayanlar "tahmini"), eksiklerin talep çubukları, "150 ilanın %75'i" (Türkçe ek sayıya göre), öncelik sırasıyla kaynak kartları ve `<dialog>` detay, 1-5 yıldız + yorum (`POST /analyses/{id}/feedback`, tekrar gönderilirse güncellenir; `GET` yanıtında `feedback` API eki), ilan kaynağı + ESCO atfı (`scraper/kaynak-uygunluk.md` kural 7). `/gecmis`: 20'şer liste, aç / tekrar dene / onaylı silme. DB'den gelen kaynak linkleri sadece http(s). Gerçek akışta yetkinlik listeleri T-057'ye (Burak) kadar boş.

---

## Sprint 3

### T-050 · Rate limit ve hata yönetimi

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P1 · **Efor:** 6 saat · **Alan:** Backend API
- **Bağımlılık:** T-037
- **Destek:** —
- **Çıktı:** Middleware
- **Kabul kriteri:** Redis tabanlı sınır: analiz 5/saat/kullanıcı, giriş 10/dk/IP, genel 100/dk. RFC 7807 hata formatı; 429 için Retry-After başlığı.
- **Not:** 29.10.2026: `app/core/rate_limit.py` (Redis sabit pencere, fail-open, IP özetli anahtar) ve `app/api/rate_limits.py`. Genel 100/dk/IP ve giriş-kayıt-sıfırlama 10/dk/IP uçlara bağlı; analiz 5/saat/kullanıcı (`AnalysesRateLimit`) hazır, analiz oluşturma ucu kimlik doğrulamaya bağlanınca (#9, T-048) eklenecek. Production'da `FORWARDED_ALLOW_IPS` (Caddy) şart (T-075, Ataberk).

### T-059 · Electron masaüstü uygulaması

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 13.12.2026 · **Öncelik:** P0 · **Efor:** 14 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-053
- **Destek:** —
- **Çıktı:** Kurulum dosyaları
- **Kabul kriteri:** Web arayüzünü sarmalar; contextIsolation açık, nodeIntegration kapalı; electron-builder ile Windows (NSIS) ve macOS (dmg); electron-updater + GitHub Releases ile otomatik güncelleme.
- **Not:** 10.12.2026: `web/desktop/` (Electron 44, `app://careerai`, contextIsolation açık, nodeIntegration kapalı, sandbox, CSP, Fuses); `desktop.yml` ile Windows NSIS exe ve macOS x64/arm64 dmg+zip derlenip `--smoke` ile denendi; sürümler karar #36 ile `cvnebakalim-surumler`'de (v0.9.0 06.12, v0.9.1 09.12). **Windows otomatik güncelleme doğrulandı** (09.12, 0.9.0 → 0.9.1: fark indirmesi, kapanışta kurulum, yeniden açılışta güncel). `disableWebInstaller = true` #254'te. **Bilinen sınırlama:** macOS'ta otomatik güncelleme denenemedi (Mac erişimi yok). Uygulama imzasız olduğu için macOS (Squirrel.Mac) güncellemeyi büyük olasılıkla kurmaz; macOS kullanıcıları yeni sürümü `.dmg` ile elle kurar (`docs/kurulum/masaustu-kurulum.md`, oturum ve ayarlar korunur). Kod imzalama bütçede yok; v1.1'de Mac erişimi olursa yeniden denenir. Go-live #29 (v1.0.0 → v1.0.1) T-089 ile.

### T-065 · KVKK aydınlatma metni, açık rıza, gizlilik politikası, kullanım koşulları

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Güvenlik & KVKK
- **Bağımlılık:** T-030 (Burak)
- **Destek:** Burak
- **Çıktı:** Yasal metinler (web sayfası)
- **Kabul kriteri:** Danışman/hukuk birimi kontrolü; uygulama içi onay; consents tablosuna sürüm kaydı; gizlilik politikası URL'si (mağazalar için zorunlu); VERBİS yükümlülüğü değerlendirildi.
- **Not:** 06.12.2026: metinler karar #45 ile danışman/hukuk kontrolü olmadan kesinleşti (kabul kriterindeki kontrol Anıl'ın kararıyla yapılmadı; kabul edilen riskler kararda). Sürüm `2026-12`, TASLAK satırları kalktı; sayfalar `https://cvnebakalim.com/aydinlatma/`, `/gizlilik/`, `/kullanim-kosullari/`, `/hesap-silme/` (`web/yasal-site/build.mjs`). Kayıtta açık rıza istenmiyor (sözleşmenin ifası); analizdeki açık rıza kontrolü kaldırıldı, Profil'deki açık rıza ver/geri al düğmeleri kalktı, onay listesi duruyor. Kayıt ekranında metin bağlantıları (`VITE_LEGAL_URL`). VERBİS: muaf sayıldı. Yayından önce: `kvkk@cvnebakalim.com` yönlendirmesi (Ataberk), mobil kayıt ekranından açık rızanın kalkması (Burak), `tests/e2e/kritik-akis.spec.ts` açık rıza adımı (Ataberk).

### T-069 · API entegrasyon testleri

- **Durum:** Tamamlandı
- **Tarih:** 07.12.2026 – 13.12.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Test & QA
- **Bağımlılık:** T-048, T-049
- **Destek:** —
- **Çıktı:** tests/api
- **Kabul kriteri:** pytest + httpx + testcontainers (gerçek Postgres/Redis); auth, yükleme, analiz, silme, yetki (IDOR) akışları. Kapsama ≥ %70.
- **Not:** 10.11.2026: testler `backend/tests/` altında (ayrı `tests/api` açılmadı). `TEST_DATABASE_URL` / `TEST_REDIS_URL` yoksa testcontainers geçici PostgreSQL ve Redis başlatır; uçtan uca senaryo ve gerçek Redis testleri eklendi; kapsam eşiği %70 `pyproject.toml`'da (ölçülen %97,5). IDOR: her analiz ucu için başkasının analizi 404.

---

## Sprint 4

### T-076 · Google Play kapalı test (14 gün, 12+ testçi)

- **Durum:** İptal (karar #46: mobil uygulama mağazaya çıkmıyor, bilgisayarda çalıştırılarak gösteriliyor)
- **Tarih:** 21.12.2026 – 04.01.2027 · **Öncelik:** P0 · **Efor:** 6 saat · **Alan:** Mobil
- **Bağımlılık:** T-062 (Burak), T-065
- **Destek:** Burak
- **Çıktı:** Kapalı test kanalı
- **Kabul kriteri:** Play Console hesabı; veri güvenliği formu, gizlilik politikası URL'si, içerik derecelendirmesi; AAB yükleme. Yeni kişisel geliştirici hesaplarında üretime çıkmak için en az 12 testçiyle 14 gün kesintisiz kapalı test ZORUNLU → en geç 21.12.2026'da başlamalı.

### T-078 · Beta / UAT planı ve beta kullanıcı toplama

- **Durum:** İptal (karar #53: beta yapılmıyor)
- **Tarih:** 21.12.2026 – 27.12.2026 · **Öncelik:** P0 · **Efor:** 6 saat · **Alan:** Test & QA
- **Bağımlılık:** T-053
- **Destek:** Ataberk, Burak
- **Çıktı:** UAT planı
- **Kabul kriteri:** 20-30 öğrenci beta kullanıcısı; test senaryoları; geri bildirim formu + SUS anketi; hata bildirme kanalı.
- **Not (19.12.2026, iptalden önceki durum):** Yapılan: UAT planı `docs/uat/beta-uat-plani.md` (karar #46'ya uygun: ortam web + Windows + macOS, mobil sadece gözlemci bilgisayarında emülatörde ve ölçüme katılmaz); web'de her sayfada "Hata bildir" bağlantısı (`web/src/support.ts`); form ve duyuru metinleri `docs/uat/formlar.md`. Form aracı Google Forms (karar #50): kayıt formu (A, onam B sayfasıyla) 19.12'de yayına alındı ve yanıt alıyor; gözlemci kaydı (C) taslak, kapalı. Duyuru bölüm gruplarından yapılıyor (danışman e-postası yok). · Sıradaki adım: 21.12'de kayıt sayısına bakmak (15'in altındaysa duyuruyu tekrarlamak, çevrim içi oturum eklemek); 28.12'den önce gözlemci formunu açmak, kayıt olanlara oturum daveti. · Açık sorular / engeller: duyuru planlanan 15.12'den geç yapıldı; `iletisim@` gelen kutusunu kimin okuyacağı (ekip). · Branch: anil/beta-google-forms
- **Not (21.12.2026):** Beta yapılmadığı için iptal (karar #53). Kalan tek iş (Anıl, 22.12'ye kadar): Google Forms kayıt formunu yanıt almaya kapatmak, toplanan yanıtları (e-posta adresleri) silmek ve duyurunun yapıldığı gruplara kısa bir iptal notu geçmek. `docs/uat/` arşiv olarak kalır.

### T-080 · API dokümantasyonu ve README'ler

- **Durum:** Tamamlandı
- **Tarih:** 21.12.2026 – 27.12.2026 · **Öncelik:** P1 · **Efor:** 4 saat · **Alan:** Dokümantasyon
- **Bağımlılık:** T-048
- **Destek:** —
- **Çıktı:** docs/api + README
- **Kabul kriteri:** OpenAPI açıklamaları ve örnekler; her modül için README (kurulum, çalıştırma, test).
- **Not:** 11.11.2026: `docs/api/README.md` (kimlik doğrulama, örnek akış, CV kuralları, hata biçimi, sınırlar) ve `docs/api/openapi.json` (`backend/scripts/export_openapi.py` üretir, web kopyasıyla birlikte; eskiyse `tests/test_openapi.py` kırılır). Her uçta özet + açıklama, her JSON gövdesinde örnek, tüm 4xx/5xx yanıtlarında RFC 7807 `Problem` şeması, health dışı her uçta 429 belgelendi. README'ler: backend (endpoint tablosu güncellendi) ve web; `scraper/`, `ai/`, `infra/`, `mobile/` README'leri sahiplerinde.

---

## Sprint 5

### T-082 · Beta / UAT yürütme

- **Durum:** İptal (karar #53: beta yapılmıyor)
- **Tarih:** 28.12.2026 – 10.01.2027 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Test & QA
- **Bağımlılık:** T-078, T-075 (Ataberk)
- **Destek:** Ataberk, Burak
- **Çıktı:** Beta raporu
- **Kabul kriteri:** 2 hafta; günlük hata triyajı. Çıkış kriteri: kritik (P0) hata = 0, SUS ≥ 70, analiz başarı oranı ≥ %95.
- **Not (08.12.2026, iptalden önceki durum):** Yapılan: ölçüm betiği `backend/scripts/beta_olcum.py` (SUS ortalaması + %95 GA ve Bangor 2008 aralığı, eksik maddeli anketleri dışarıda bırakır; gözlemci kaydından G1–G6 sonuç dağılımı ve medyan süre; `--analiz BAS BIT` ile production'da done/(done+failed)); testleri `backend/tests/test_beta_olcum.py`, `backend/tests/auth/test_beta_olcum_db.py`. 08.12'de formların (docs/uat/formlar.md, plan §8) başlıklarıyla sahte CSV'lerle denendi, SUS elle hesapla aynı; Türkçe Excel'in noktalı virgüllü CSV'si artık tanınıyor. 20.12.2026: SUS dışındaki anket soruları da özetleniyor (1–5 sorularda ortalama, az seçeneklilerde dağılım; E1–E3, Ek 2 Bölüm C), `--grup "hangi özgeçmiş"` ile kendi CV'si / örnek CV ayrı raporlanıyor; rapor şablonu `docs/uat/beta-raporu.md`. · Sıradaki adım: beta başlayınca (28.12) günlük triyaj (plan §6), bitince (10.01) betikle ölçüm ve şablonu doldurmak. · Açık sorular / engeller: T-075 (Ataberk) bitmeli. · Branch: anil/beta-ek-sorular
- **Not (21.12.2026):** Beta yapılmadığı için iptal (karar #53). `backend/scripts/beta_olcum.py` ve testleri kullanılmaz, arşiv olarak kalır; SUS ölçümü final raporunda yer almaz.

### T-084 · Beta hata düzeltmeleri — Backend ve istemciler

- **Durum:** İptal (karar #53: beta yapılmıyor)
- **Tarih:** 28.12.2026 – 10.01.2027 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** Backend API
- **Bağımlılık:** T-082
- **Destek:** —
- **Çıktı:** Kapanmış issue'lar
- **Kabul kriteri:** API, web, Electron ve mobil hataları; regresyon testi.
- **Not (21.12.2026, iptalden önceki durum):** Yapılan: beta öncesi regresyon tabanı #305–#319 (#308 ve #315 hariç) sonrası yenilendi (21.12.2026, main 6f5aaaa; kod olarak #314'teki d90d5f0 ile aynı): backend 285 test geçti, atlanan yok, kapsam %97,98 (ruff, ruff format, mypy temiz); web `eslint`, `tsc -b`, `vite build`, kontrast denetimi (60 çift AA) ve yasal sayfa derlemesi temiz; Electron duman testi (`npm run smoke`) ve `sha-tablosu` testleri (4) OK. Erişilebilirlik (axe-core 4.14, WCAG 2.2 AA, açık ve koyu tema): 20.12.2026'da main 0175b6a'da web'in bütün ekranları ve yasal site, 21.12.2026'da main 6f5aaaa'da #314'ün yeni ana sayfası, oturumsuz menü, giriş ve 404 tarandı: ihlal yok. #309 sonrası tema seçimi uygulanıyor ve yeniden yüklemede korunuyor. Beta öncesi #314 (T-084) ile ana sayfa yer tutucusu kalktı. Önceki tabanlar: 06.12.2026'da 257, 13.12.2026'da 259, 17.12 ve 20.12.2026'da 278 test. Beta sırasındaki her düzeltmeden sonra aynı tur tekrarlanır. · Sıradaki adım: beta başlayınca (28.12) P0/P1 issue'ları düzelt, her düzeltmeye test ekle. · Açık sorular / engeller: beta issue'ları T-082 ile başlar. · Branch: anil/changelog-2112
- **Not (21.12.2026):** Beta yapılmadığı için iptal (karar #53). 28.12'ye kadar çıkan backend ve istemci hataları 22.12 kod dondurmasına kadar düzeltilir, sonrasında sadece kritik olanlar (T-092). Son regresyon tabanı 21.12 kod dondurması: backend 301 test, kapsam %97,95 (#344).

### T-089 · Masaüstü dağıtım

- **Durum:** Tamamlandı
- **Tarih:** 22.12.2026 – 25.12.2026 · **Öncelik:** P1 · **Efor:** 4 saat · **Alan:** Web / Masaüstü
- **Bağımlılık:** T-059
- **Destek:** —
- **Çıktı:** Release v1.0.0-rc
- **Kabul kriteri:** Windows kurulum dosyası ve macOS dmg; imzasız kurulum uyarıları (SmartScreen/Gatekeeper) için kullanıcı rehberi; indirme sayfası.
- **Not (18.11.2026):** Yapılan: imzasız kurulum rehberi `docs/kurulum/masaustu-kurulum.md` (SmartScreen, Gatekeeper, macOS elle güncelleme, SHA-256 doğrulama, kaldırma, sorun giderme); yayın yeri karar #36: Ataberk `AtaberkCakir2/cvnebakalim-surumler` reposunu açtı, `build.publish.repo` ve rehberdeki indirme adresi bu repoya çevrildi (29.11.2026). 20.12.2026: indirme tablosu (dosya adı, bağlantı, SHA-256) `web/desktop/sha-tablosu.cjs` ile desktop.yml'nin iki SHA256SUMS dosyasından üretiliyor (`npm test` ile denendi); kullanım `docs/surum/v1.0.0.md` İndirme bölümündeki yorumda. · Sıradaki adım: v1.0.0-rc yayınında (04–10.01) sürümü `package.json`'da yükseltmek, iki platformu derleyip tabloyu üretmek ve sürüm notuna / Release açıklamasına koymak. · Açık sorular / engeller: karar #36 onayı; macOS dmg için Mac erişimi (T-059). · Branch: anil/masaustu-kurulum-rehberi
- **Not (21.12.2026):** Karar #52: v1.0.0-rc kurulum dosyaları 22.12'de kod dondurmayla (T-092), son sürüm 25.12'de v1.0.0 ile (T-094) yayınlanır; 18.11 notundaki 04–10.01 tarihleri geçersiz.
- **Not (21.12.2026, kapanış):** Masaüstü 1.0.0 21.12.2026'da `AtaberkCakir2/cvnebakalim-surumler`'de yayımlandı (main a2b4ce7, `desktop.yml` run 50822342000; Windows kurulum dosyası, macOS x64/arm64 dmg ve zip, blockmap'ler, `latest*.yml`, birleşik SHA256SUMS: 13 dosya; SHA-256 tablosu `docs/surum/v1.0.0.md`). Sürüm numarası kod dondurmadan önce #344 ile 1.0.0 yapıldığı için ayrı rc sürümü çıkmadı. Windows'ta kurulu 0.9.1 → 1.0.0 otomatik güncelleme doğrulandı (fark indirmesi, kapanışta sessiz kurulum; go-live 29). Eksik kalan: temiz Windows ve macOS'ta kurulum denemesi (go-live 28; ekipte Mac yok).

### T-090 · Mağaza kayıtları

- **Durum:** İptal (karar #46: mobil uygulama mağazaya çıkmıyor, bilgisayarda çalıştırılarak gösteriliyor)
- **Tarih:** 04.01.2027 – 10.01.2027 · **Öncelik:** P1 · **Efor:** 5 saat · **Alan:** Mobil
- **Bağımlılık:** T-076
- **Destek:** Burak
- **Çıktı:** Play Store kaydı
- **Kabul kriteri:** Uygulama ikonu, ekran görüntüleri, kısa/uzun açıklama (TR+EN), kategori, iletişim e-postası, içerik derecelendirmesi.

---

## Sprint 6

### T-092 · Kod dondurma ve v1.0.0 sürüm adayı

- **Durum:** Tamamlandı
- **Tarih:** 22.12.2026 – 22.12.2026 · **Öncelik:** P0 · **Efor:** 2 saat · **Alan:** Go-Live
- **Bağımlılık:** — (T-082 iptal, karar #53)
- **Destek:** Ataberk, Burak
- **Çıktı:** v1.0.0 etiketi
- **Kabul kriteri:** Sadece kritik hata düzeltmesi; CHANGELOG; sürüm etiketi v1.0.0; release notları.
- **Not (06.12.2026):** Yapılan: `CHANGELOG.md` taslağı (24.10–06.12 arası 169 PR, türe göre) ve `docs/surum/v1.0.0.md` sürüm notu taslağı; go-live listesine 06.12 güncellemesi (#52, #45, #28, #29, #41–#43). · Sıradaki adım: 13.01.2027'de son PR'ları CHANGELOG'a ekle, başlığı `[1.0.0] - 2027-01-18` yap, indirme tablosunu SHA-256 ile doldur, `v1.0.0` etiketi. · Branch: anil/surum-notlari
- **Not (21.12.2026):** Karar #52: kod 22.12'de dondurulur ve v1.0.0 adayı çıkar; aday 23.12'de production'a alınır, `v1.0.0` etiketi Go/No-Go'dan (24.12) sonra 25.12'de atılır (T-094). CHANGELOG başlığı `[1.0.0] - 2026-12-25` olur; 06.12 notundaki 13.01 ve 2027-01-18 geçersiz.
- **Not (22.12.2026):** Yapılan: kod 22.12'de donduruldu; sürüm numaraları 1.0.0 (#344: masaüstü, backend ve OpenAPI); CHANGELOG'a 22.12'ye kadar `main`'e birleşen PR'lar eklendi (son eklenenler #339, #345, #347, #348, #349, #338, #350; başlık `## [1.0.0] - 2026-12-25`, TASLAK notu kalktı); web bağımlılık güvenlik yamaları (#347), web CSP (#348), yedek imajı Trivy istisnası (#349). · Sıradaki adım: etikete kadar birleşen PR'lar CHANGELOG'a eklenir; `v1.0.0` etiketi 24.12 Go/No-Go'dan sonra 25.12'de (Ataberk, T-094); etiket atılınca durum Tamamlandı olur. · Açık sorular / engeller: yok (#338 ve #350 22.12'de birleşti). · Branch: anil/gorev-durumlari
- **Not (23.12.2026, kapanış):** `v1.0.0` etiketi `9abe8f3`'e atıldı (Ataberk, 14:14) ve 14:15'te production'a alındı (#361 yorumu: `/health/ready` 200, `alembic_version` 0004). CHANGELOG başlığı `[1.0.0] - 2026-12-23`, sürüm notunda yayın tarihi ve dil modeli kimliği (`46e0c10c039e`, go-live #33). 21.12 ve 22.12 notlarındaki 25.12 ve `2026-12-25` geçersiz.

### T-093 · Go-Live kontrol listesinin tamamlanması

- **Durum:** Tamamlandı
- **Tarih:** 23.12.2026 – 24.12.2026 · **Öncelik:** P0 · **Efor:** 4 saat · **Alan:** Go-Live
- **Bağımlılık:** T-092
- **Destek:** Ataberk, Burak
- **Çıktı:** İmzalı checklist + Go/No-Go kararı
- **Kabul kriteri:** "Go-Live Kontrol Listesi" sayfasındaki tüm maddeler Tamamlandı; eksik madde varsa Go/No-Go toplantısında karar.
- **Not:** 20.12.2026: ön doğrulama `docs/go-live.md` "Güncelleme (20.12.2026, Anıl)" bölümünde: #47 Uygun; #12'de web CSP'si eksik (tema betiği `web/public/tema.js`'e taşındı, nginx satırı Ataberk'te); #9, #10, #11, #38 production denemesi `canli_dogrulama.py` için iki test hesabı bekliyor.
- **Not (21.12.2026):** Karar #52: Go/No-Go 24.12.2026. v1.0.0 öncesinde ayrı prova ve kuru çalıştırma tekrarı yapılmaz (T-094 notu).
- **Not (21.12.2026):** Kod dondurma ön doğrulaması `docs/go-live.md` "Güncelleme (21.12.2026, Anıl — kod dondurma, T-093)" bölümünde (#344): #9, #10, #11, #38 yerel testlerle Uygun (sadece yerel; üretimde test hesabı açılmadı), #26 kabul edilen risk (karar #51), axe taraması 42 tarama (açık/koyu tema) 0 ihlal; "Güncelleme (21.12.2026 akşam)" (#345): #29 Windows'ta Uygun. Kalan: #8 ve #12 satırları (#349 ve #348 22.12'de birleşti), #45 (#338 22.12'de birleşti) ve Go/No-Go (24.12).
- **Not (22.12.2026):** Yapılan: takvim öne çekildi (Anıl); Go/No-Go toplantı yerine PR ile (karar #55): `docs/go-live.md` "Go/No-Go (22.12.2026, PR ile)" bölümü (★ ve diğer maddelerin durumu, kabul edilen riskler, dağıtım sonrası koşullar), madde 50 işaretlendi. · Sıradaki adım: Burak ve Ataberk'in PR onayı (= Go); dağıtım ve duman testinden sonra koşulların sonucu aynı bölüme "Güncelleme" olarak yazılır, görev Tamamlandı olur. · Açık sorular / engeller: Burak'ın #8 (`plist`) ve #30 (öneri puanı) kararları.
- **Not (23.12.2026):** Go verildi: #357'yi Ataberk ve Burak onayladı, 23.12.2026 12:38'de birleşti (karar #55 geçerli; #8 `plist` ve #30 öneri puanı kabul edilen risk). Production durumu `docs/go-live.md` "Güncelleme (23.12.2026)" bölümünde. Kalan: `v1.0.0` dağıtımı (T-094) ve duman testinden (T-096) sonra dağıtım sonrası koşulların sonucu; ardından görev Tamamlandı.
- **Not (23.12.2026, dağıtım):** `v1.0.0` 14:15'te production'da; canlı API duman testi 10/10 (#364). Dağıtım sonrası koşullar `docs/go-live.md` "Güncelleme (23.12.2026, Anıl — v1.0.0 dağıtımı ve duman testi)" bölümünde. Kalan: #37 disk/yedek CV araması ve `total_s` (Ataberk), #25'in web ve Windows'ta elle denemesi (Burak, T-096); gelince görev Tamamlandı.
- **Not (23.12.2026, kapanış):** Dağıtım sonrası koşullar sonuçlandı (#32 `total_s` 93,1 sn ve #37 temiz: Ataberk, #366; #25 API ve web: Burak, #364, #367; Windows, macOS ve Android denenmedi, kabul edilen risk 6). `docs/go-live.md` "Kapanış (23.12.2026, Anıl — T-093)": "Uygun" maddelerin kutuları işaretlendi, işaretlenmeyenlerin nedeni yazıldı.

### T-095 · Play Store üretim yayını

- **Durum:** İptal (karar #46: mobil uygulama mağazaya çıkmıyor, bilgisayarda çalıştırılarak gösteriliyor)
- **Tarih:** 18.01.2027 – 18.01.2027 · **Öncelik:** P0 · **Efor:** 2 saat · **Alan:** Go-Live
- **Bağımlılık:** T-076, T-094 (Ataberk)
- **Destek:** Burak
- **Çıktı:** Play Store'da yayında
- **Kabul kriteri:** Kapalı testten üretime yükseltme (aşamalı yayın %20 → %100); inceleme süresi için tampon bırakıldı.

### T-099 · Final sunumu ve canlı demo

- **Durum:** İptal (teslim: final raporu ve kaynak kodu, #336; sunum yapılmıyor)
- **Tarih:** 21.12.2026 – 28.12.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Dokümantasyon
- **Bağımlılık:** T-098 (Burak)
- **Destek:** Ataberk, Burak
- **Çıktı:** Sunum dosyası
- **Kabul kriteri:** Jüri sunumu; canlı demo + yedek video; herkesin kendi modülünü anlattığı bölümler.
- **Not:** Tarih bölüm takvimine göre güncellenmeli.
- **Not (20.12.2026, iptalden önceki durum):** Yapılan: demo akışı, A/B/C planları ve prova listesi `docs/sunum/final-demo.md` (14.12); slayt slayt akış (12 slayt, anlatan ve süre) ve her slaytın konuşma metni `docs/sunum/final-sunum.md` (20.12). Her sayının yanında repodaki kaynağı var; ölçülmemiş olanlar `[eksik: …]` (production analiz süresi, öneri alakalılığı, beta sonuçları, T-100 yol haritası). · Sıradaki adım: T-098 netleşince `[eksik]` yerleri doldur, tarihli sayıları sunum haftasında tazele, slayt dosyası; Burak ve Ataberk kendi slaytlarının (6, 7) metnini düzeltsin. · Açık sorular / engeller: sunum tarihi ve süre (bölüm takvimi), R-01 (Burak). · Branch: anil/final-sunum
- **Not (21.12.2026):** Karar #52: sunum dosyası ve demo 28.12'ye kadar hazır olur (sunumun günü bölüm takvimine bağlı). `docs/sunum/final-sunum.md`'deki beta sonuçları satırı çıkar (karar #53); sunumda TÜBİTAK desteği veya proje dönemi geçmez (karar #54).
- **Not (21.12.2026, iptal):** Teslimde yalnızca final raporu (T-098) ve kaynak kodunun teslim kopyası isteniyor (#336); sunum ve canlı demo yapılmıyor, bu yüzden üstteki karar #52 notundaki sunum hazırlığı da yapılmaz. `docs/sunum/` arşiv olarak kalır.

### T-100 · Proje retrospektifi ve v1.1 yol haritası

- **Durum:** Tamamlandı
- **Tarih:** 27.12.2026 – 28.12.2026 · **Öncelik:** P2 · **Efor:** 2 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** T-097 (Ataberk)
- **Destek:** Ataberk, Burak
- **Çıktı:** Yol haritası
- **Kabul kriteri:** Ne iyi gitti / ne kötü gitti; v1.1 planı (iOS, LinkedIn PDF içe aktarma, mülakat soruları, öğrenme ilerleme takibi).
- **Not (20.12.2026):** Yapılan: v1.1 aday listesi taslağı `docs/surum/v1.1-adaylari.md` (daha önce v1.1'e bırakılanlar, bilinen sınırlamalar, sözleşmede olup kodda olmayan uçlar; kaynaklarıyla). · Sıradaki adım: beta raporundan (10.01) P2/P3 ve önerileri, hypercare'den (T-097) bulguları eklemek; retrospektif toplantısında kapsamı ekipçe seçmek. · Açık sorular / engeller: T-097 (Ataberk). · Branch: anil/v11-adaylari
- **Not (21.12.2026):** Karar #52–#53: beta raporu ve iki haftalık hypercare yok. `docs/surum/v1.1-adaylari.md`'deki "Beta ve hypercare'den gelecekler" bölümü çıkar, yerine 25–28.12 izlemesinin (T-097) bulguları girer. Retrospektif 28.12'ye kadar yapılır.
- **Devam notu (22.12.2026):** Yapılan: retrospektif taslağı `docs/sprint/retrospektif.md` (proje boyunca ne iyi gitti / ne kötü gitti, kaynaklarıyla), sprint özetleri ve `docs/surum/v1.1-adaylari.md` §4 güncellendi (#345). · Sıradaki adım: 27–28.12'de ekip toplantısıyla retrospektifin toplantı kısmı ve T-097 izleme bulguları. · Branch: — (#345 22.12.2026'da birleşti)
- **Kapanış notu (24.12.2026):** Yapılan: `docs/sprint/retrospektif.md` kapatıldı. Ne iyi ve ne kötü gittiği §1–3'te kayıtlardan (plan ve gerçekleşen, ölçülenler, yaşanan sorunlar); ekip toplantısı yapılmadı, görüşler #375'te soruldu ve kayıtta olmayan bir görüş yazılmadı (§4). v1.1 planı §5'te: kabul kriterindeki dört kalem (iOS, LinkedIn PDF içe aktarma, mülakat soruları, öğrenme ilerleme takibi), öncelik sırası verilmeden; adayların tamamı `docs/surum/v1.1-adaylari.md`. T-097 iptal edildiği için (karar #56) izleme bulgusu yok. · Branch: anil/kapanis

---

## Sürekli

### T-005 · Sprint törenleri (tüm dönem)

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 28.12.2026 · **Öncelik:** P1 · **Efor:** 14 saat · **Alan:** Proje Yönetimi
- **Bağımlılık:** T-001
- **Destek:** Ataberk, Burak
- **Çıktı:** Sprint notları
- **Kabul kriteri:** Her sprint başında planlama (1 sa), sonunda demo + retro (1 sa); haftalık 15 dk durum toplantısı. Notlar wiki'de.
- **Devam notu (20.12.2026):** Yapılan: repoda wiki kapalı ve sprint notu yoktu; `docs/sprint/sprint-ozetleri.md` açıldı. Sprint 0–4 için kayıtlardan çıkarılanlar yazıldı (plan hedefi ve kilometre taşı, görev durumları, sprint başına merge edilen PR, kararlar); planlama/demo/retro notları boş (`…`), toplantıya katılanlar doldurur. · Sıradaki adım: Sprint 4 sonunda (27.12) ve sonraki sprintlerde aynı yöntemle güncellemek (dosyanın sonundaki "Güncelleme" bölümü). · Açık sorular / engeller: geçmiş toplantıların notları ekipte varsa (mesajlaşma grubu vb.) dosyaya aktarılmalı. · Branch: anil/sprint-ozetleri
- **Not (21.12.2026):** Karar #52: proje 28.12.2026'da bittiği için son sprint özeti 28.12'de yazılır.
- **Not (24.12.2026):** Teslime (28.12) kadar görev durumları değişirse Tablo 4 ve rapor 4.7 yeniden sayılır; teslim kopyası `uret.py --rapor final --teslim <repo dışı klasör>` ile yeniden üretilip USB'ye yazılır.
- **Kapanış notu (24.12.2026):** Son sprint özeti (Sprint 4) #374 ile yazıldı, bu PR'la T-097 iptali ve T-100 kapanışı eklendi; Sprint 5 ve 6 iptal (karar #52). Sprint notları kayıtlardan (görev durumları, PR'lar, kararlar) çıkarıldı; planlama, demo ve retro toplantılarının notu tutulmadığı için o satırlar boş kaldı. Proje retrospektifi `docs/sprint/retrospektif.md` (T-100). · Branch: anil/kapanis

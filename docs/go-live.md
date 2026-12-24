# Canlıya Çıkış ve Operasyon

> Kaynak: `docs/plan/CareerAI_Proje_ve_GoLive_Plani.xlsx` (24.10.2026). Bu dosya ile Excel çelişirse bu dosya geçerlidir; değişiklikler PR ile buraya işlenir.

- **Go / No-Go:** 23.12.2026, toplantı yerine PR ile (karar #55; PR 22.12.2026'da açıldı, Go tarihi son PR onayının tarihidir: Burak 23.12.2026 12:38, #357; aşağıda "Go/No-Go (22.12.2026, PR ile)"; karar #52'deki 24.12.2026 öne çekildi, eskiden 15.01.2027)
- **Canlıya çıkış (v1.0.0):** 23.12.2026 14:15 (etiket `v1.0.0`, `9abe8f3`; karar #52, #55; eskiden 18.01.2027)
- **Hypercare (yakın izleme):** ~~canlıya çıkıştan 28.12.2026'ya kadar, günlük kontrolü Ataberk yapar (nöbet çizelgesi yok, karar #41)~~ **İptal (karar #56, 24.12.2026).** Proje 28.12.2026'da biter; sonrasında izleme ve SLO taahhüdü yok (karar #52)
- **Beta / kullanıcı testi:** yapılmaz (karar #53)
- **Barındırma:** production Ataberk'in PC'sinde Docker Compose ile çalışır, alan adına Cloudflare Tunnel ile bağlanır (karar #30). Sistem PC açıkken erişilebilir; hocalara sunum bu PC üzerinden alan adıyla yapılır.

**Kural:** Kritik (★) maddelerin tamamı tamamlanmadan canlıya çıkılmaz. Tamamlanan maddeyi `[x]` olarak işaretleyin (PR ile). **İstisna (karar #55):** Go/No-Go'da (22.12.2026) şu ★ maddeler tamamlanmadan koşullu Go verildi: kabul edilen risk #8, #26, #31; kısmen #30; Uygun (sadece yerel) #9, #10, #38; dağıtım öncesi #1, #51; dağıtım sonrası #25, #37 (ayrıntı aşağıda "Go/No-Go (22.12.2026, PR ile)"; Windows güncellemesi ve risk 8 için "Güncelleme (23.12.2026)"). Go/No-Go tablosunda "Uygun" olan ★ maddeler tamamlanmış sayılır; kutuları dağıtımdan sonra işaretlenir.

## Kontrol listesi

### Altyapı

- [ ] **1.** ★ Production PC'si hazırlandı (Windows güncel, disk şifreli (BitLocker; karar #31 ile canlıya çıkıştan hemen önce açılır, kurtarma anahtarı PC dışında), güçlü yerel hesap şifresi, uyku/hazırda bekletme kapalı, Windows Güvenlik Duvarı açık; Docker Desktop elle açılır, karar #31) — _Doğrulama:_ `infra/pc/README.md` kontrol listesi — _Sorumlu:_ Ataberk
- [x] **2.** ★ Postgres, Redis ve Ollama portları ağdan erişilemez; PC'de gelen port açılmadı (modemde port yönlendirme yok) — _Doğrulama:_ production compose'da `ports:` yok (`docker compose config`); aynı ağdaki başka cihazdan nmap: hepsi kapalı — _Sorumlu:_ Ataberk
- [x] **3.** ★ HTTPS aktif (Cloudflare: Always Use HTTPS, HSTS, en düşük TLS 1.2) — _Doğrulama:_ SSL Labs testi A veya üstü — _Sorumlu:_ Ataberk
- [x] **4.** DNS Cloudflare'de; app. ve api. alt alan adları tünele bağlı — _Doğrulama:_ dig api.cvnebakalim.com; `cloudflared tunnel info` — _Sorumlu:_ Ataberk
- [x] **5.** Container bellek limitleri ve yeniden başlatma politikası (unless-stopped) tanımlı — _Doğrulama:_ docker compose config — _Sorumlu:_ Ataberk
- [ ] **6.** C: diskinde en az 40 GB boş (06.11.2026: ~71 GB), Docker log rotasyonu (json-file max-size) aktif — _Doğrulama:_ `docker system df`; `Get-PSDrive C` — _Sorumlu:_ Ataberk
- [ ] **51.** ★ Sunum düzeni hazır: PC prize takılı, mümkünse kablolu internet, sunum haftası Windows güncellemeleri ertelendi; B planı (aynı sürüm 127.0.0.1'de yerel demo + telefondan internet paylaşımı) denendi — _Doğrulama:_ Prova kaydı — _Sorumlu:_ Ataberk
- [x] **52.** Tanıtım ve yasal sayfalar Cloudflare Pages'te; PC kapalıyken de açılıyor — _Doğrulama:_ PC kapalıyken URL'ler — _Sorumlu:_ Anıl

### Güvenlik

- [x] **7.** ★ Repoda sır yok (gitleaks temiz), production sırları güçlü ve yeni üretilmiş — _Doğrulama:_ gitleaks raporu — _Sorumlu:_ Ataberk
- [ ] **8.** ★ Kritik/yüksek seviye bağımlılık açığı yok — _Doğrulama:_ pip-audit, npm audit, Trivy raporları — _Sorumlu:_ Ataberk
- [ ] **9.** ★ IDOR testi: kullanıcı başkasının analizine erişemiyor (404/403) — _Doğrulama:_ Otomatik test + manuel deneme — _Sorumlu:_ Anıl
- [ ] **10.** ★ Dosya yükleme sınırları: sadece PDF, ≤ 5 MB, ≤ 5 sayfa, magic byte kontrolü — _Doğrulama:_ Kötü dosya test seti — _Sorumlu:_ Anıl
- [ ] **11.** Rate limit aktif (giriş, kayıt, analiz) — _Doğrulama:_ Script ile 429 alındığı doğrulandı — _Sorumlu:_ Anıl
- [x] **12.** CORS sadece kendi alan adlarına açık; güvenlik başlıkları mevcut — _Doğrulama:_ securityheaders.com — _Sorumlu:_ Anıl
- [ ] **13.** Prompt injection test CV'leri sistemi yönlendiremiyor — _Doğrulama:_ 5 saldırı CV'si ile test — _Sorumlu:_ Burak
- [x] **14.** Admin paneli sadece admin rolüne açık, varsayılan şifre yok — _Doğrulama:_ Normal kullanıcı ile 403 testi — _Sorumlu:_ Ataberk

### Veri tabanı

- [x] **15.** ★ Tüm migration'lar production'a uygulandı, downgrade test edildi — _Doğrulama:_ alembic current = head — _Sorumlu:_ Ataberk
- [x] **16.** ★ Seed verisi: ≥ 300 yetkinlik, ≥ 10 pozisyon, ≥ 900 eğitim kaynağı, ≥ 2.000 ilan — _Doğrulama:_ Sayım sorguları — _Sorumlu:_ Ataberk
- [x] **17.** En az yetkili DB kullanıcısı (uygulama kullanıcısı tablo silemez) — _Doğrulama:_ \du ve yetki kontrolü — _Sorumlu:_ Ataberk
- [x] **18.** Yavaş sorgu yok (p95 < 50 ms), indeksler mevcut — _Doğrulama:_ pg_stat_statements, prova ortamında production dökümüyle tek oturumluk yük (`make staging-slow-queries`, karar #40) — _Sorumlu:_ Ataberk

### Yedekleme

- [x] **19.** ★ Günlük otomatik yedek çalışıyor ve PC dışında şifreli duruyor — _Doğrulama:_ restic snapshots listesi — _Sorumlu:_ Ataberk
- [ ] ~~**20.** ★ Yedekten başka bir bilgisayara geri yükleme test edildi (RTO < 4 saat) — _Doğrulama:_ DR tatbikat raporu — _Sorumlu:_ Ataberk~~ — **İptal (karar #37):** başka bilgisayarda tatbikat yapılmayacak; prosedür (`docs/runbook/felaket-kurtarma.md`) ve production PC'sindeki geri yükleme testi yeterli sayıldı

### İzleme

- [x] **21.** ★ Production PC'sinde Grafana panosu açık, 12 uyarı kuralı yüklü; dış prob (`api.cvnebakalim.com`) çalışıyor. PC dışı izleyici ve bildirim yok (karar #32) — _Doğrulama:_ Tünel durdurulunca 5 dk içinde panoda `DisErisimYok` görüldü — _Sorumlu:_ Ataberk
- ~~**22.** Sentry backend, web ve mobilde aktif~~ — Karar #32 ile kaldırıldı; hatalar API logları (T-067) ve Grafana'daki analiz hata oranıyla izlenir.
- [ ] **23.** Grafana panosu: CPU, RAM, disk, kuyruk derinliği, analiz süresi — _Doğrulama:_ Pano linki — _Sorumlu:_ Ataberk
- [x] **24.** Loglarda kişisel veri (e-posta, telefon, CV metni) yok — _Doğrulama:_ Log örneklemesi — _Sorumlu:_ Ataberk

### Uygulama

- [x] **25.** ★ Uçtan uca akış production'da çalışıyor (kayıt → CV → sonuç → kaynak → hesap silme) — _Doğrulama:_ Smoke test kaydı — _Sorumlu:_ Burak
- [ ] **26.** ★ E-posta doğrulama ve şifre sıfırlama e-postaları ulaşıyor (spam değil) — _Doğrulama:_ Gmail/Outlook testi — _Sorumlu:_ Anıl
- [ ] **27.** Hata ekranları anlaşılır (zaman aşımı, bozuk PDF, kuyruk dolu) — _Doğrulama:_ Manuel test — _Sorumlu:_ Anıl
- [ ] **28.** Electron kurulum dosyaları Windows 10/11 ve macOS'ta test edildi — _Doğrulama:_ Temiz makinede kurulum — _Sorumlu:_ Anıl
- [ ] **29.** Otomatik güncelleme (electron-updater) çalışıyor — _Doğrulama:_ v1.0.0 → v1.0.1 test — _Sorumlu:_ Anıl

### AI

- [ ] **30.** ★ Değerlendirme hedefleri tutuyor: F1 ≥ 0,80, öneri puanı ≥ 4,0 — _Doğrulama:_ eval/report.md — _Sorumlu:_ Burak
- [ ] **31.** ★ Önerilen tüm linkler DB'den geliyor (uydurma link yok) — _Doğrulama:_ Golden testler + 100 analiz örneklemi — _Sorumlu:_ Burak
- [ ] **32.** Analiz süresi p95 < 120 sn; LLM düşerse sözlük tabanlı sonuç dönüyor — _Doğrulama:_ Yük testi + Ollama durdurma testi — _Sorumlu:_ Burak
- [x] **33.** Model ve prompt sürümü sabitlendi (v1.0.0 ile etiketli) — _Doğrulama:_ Config kontrolü — _Sorumlu:_ Burak

### Veri

- [x] **34.** Gece toplama işi PC'nin açık olduğu son 7 takvim gününde hatasız çalıştı; PC'nin kapalı kaldığı gecelerin toplaması açılışta telafi edildi (karar #39) — _Doğrulama:_ scrape_runs tablosu — _Sorumlu:_ Ataberk
- [x] **35.** Ölü kaynak linki oranı < %2 — _Doğrulama:_ Link kontrol raporu — _Sorumlu:_ Ataberk

### KVKK / Hukuki

- [x] **36.** ★ Aydınlatma metni, açık rıza, gizlilik politikası ve kullanım koşulları yayında — _Doğrulama:_ Web URL'leri açılıyor — _Sorumlu:_ Burak
- [x] **37.** ★ CV dosyası ve ham metni hiçbir yerde saklanmıyor (DB, disk, log, yedek) — _Doğrulama:_ Kod incelemesi + disk taraması — _Sorumlu:_ Burak
- [ ] **38.** ★ Hesap silme ve veri dışa aktarma çalışıyor — _Doğrulama:_ Test hesabı ile — _Sorumlu:_ Anıl
- [x] **39.** Veri ihlali müdahale prosedürü (72 saat içinde KVK Kurulu'na bildirim) runbook'ta — _Doğrulama:_ Runbook kontrolü — _Sorumlu:_ Burak
- [x] **40.** Toplanan ilan kaynaklarının kullanım koşulları kontrol edildi — _Doğrulama:_ Kaynak uygunluk tablosu — _Sorumlu:_ Ataberk

### Mağaza

- [ ] ~~**41.** ★ Play Store kapalı testi 12+ testçi ile 14 gün tamamlandı ve üretim erişimi alındı — _Doğrulama:_ Play Console — _Sorumlu:_ Anıl~~ — **İptal (karar #46):** mobil uygulama mağazaya çıkmıyor
- [ ] ~~**42.** Veri güvenliği formu, içerik derecelendirmesi, gizlilik URL'si dolduruldu — _Doğrulama:_ Play Console — _Sorumlu:_ Anıl~~ — **İptal (karar #46)**
- [ ] ~~**43.** Ekran görüntüleri, ikon, açıklamalar (TR/EN) hazır — _Doğrulama:_ Mağaza önizlemesi — _Sorumlu:_ Anıl~~ — **İptal (karar #46)**

### Dokümantasyon

- [x] **44.** Runbook (deploy, rollback, olaylar) güncel ve herkes okudu — _Doğrulama:_ Ekip onayı — _Sorumlu:_ Ataberk
- [x] **45.** README, API dokümanı, mimari doküman ve model kartı güncel — _Doğrulama:_ Repo — _Sorumlu:_ Anıl
- [x] **46.** Kullanıcı rehberi / SSS (imzasız kurulum uyarıları dahil) — _Doğrulama:_ Landing sayfası — _Sorumlu:_ Anıl

### Destek

- [x] **47.** Destek e-postası ve hata bildirme formu aktif — _Doğrulama:_ Test mesajı — _Sorumlu:_ Anıl
- [ ] ~~**48.** Hypercare nöbet çizelgesi (18-31 Ocak) hazır — _Doğrulama:_ Takvim — _Sorumlu:_ Ataberk~~ — **İptal (karar #41):** dönüşümlü nöbet yok; günlük kontrolü Ataberk yapar, bakamayacağı gün Burak'a veya Anıl'a önceden haber verir

### Rollback

- [x] **49.** ★ Rollback planı test edildi: önceki imaj etiketi + DB yedeği ile 15 dk içinde dönüş — _Doğrulama:_ PC'de prova projesiyle (`careerai-staging`) — _Sorumlu:_ Ataberk
- [x] **50.** Go/No-Go kararı verildi, karar ve katılımcılar kayıtlı (karar #55: toplantı yerine PR ile) — _Doğrulama:_ "Go/No-Go (22.12.2026, PR ile)" bölümü ve PR onayları — _Sorumlu:_ Anıl

### Ön kontrol (18.11.2026, Ataberk)

Canlıya çıkıştan iki ay önce, sorumlusu Ataberk olan ve production'da bugün ölçülebilen maddeler. Kutular **işaretlenmedi**: işaretleme Go/No-Go öncesi son kontrolde yapılır. Amaç eksikleri erken görmek.

| Madde | Bugünkü durum | Kanıt / eksik |
|---|---|---|
| 2 ★ Port açık değil | Uygun | `docker compose config`: hiçbir serviste `ports:` yok; tek istisna Grafana `127.0.0.1:3000`. Ağdan nmap henüz yapılmadı |
| 5 Bellek limiti, restart | Uygun | 15 servisin hepsinde `mem_limit` ve `restart: unless-stopped` |
| 6 Disk ≥ 40 GB boş | **Uygun** | 20.11.2026: C: **67,5 GB** boş (önce 49,6 GB). Kullanılmayan imajlar (eski Ollama 0.40.10 dahil), build önbelleği, trivy önbelleği ve sahipsiz birimler silindi; Docker'ın sanal diski `fstrim` + `Optimize-VHD` ile 43,6 GB'tan 22,8 GB'a küçültüldü (yönetici PowerShell, Docker kapalıyken; production ~10 dk kapalı kaldı). Docker içinde silinen yer C:'ye kendiliğinden dönmez, sanal disk ayrıca küçültülmelidir |
| 15 ★ Migration'lar | Uygun | `alembic_version` = 0004 (head). Downgrade gerçek veriyle denendi (18.11.2026, `make backup-migration-test`): production yedeğinin kopyasında 0004 → 0003 → 0004 satır sayıları aynı; base'e kadar tek tek geri alma ve head'e dönüş 26 sn. Not: uygulama rolü `alembic_version`'ı okuyamaz (en az yetki), kontrol sahip rolle yapılır |
| 16 ★ Seed verisi | **Uygun** | 20.11.2026: yetkinlik 374 (≥ 300 ✓), pozisyon 12 (≥ 10 ✓), canlı kaynak **1.565** (≥ 900 ✓; 469 Türkçe, 1.096 İngilizce; T-046'nın 1.039 YouTube videosu `resources-import` ile yüklendi, `.env.prod`'a `YOUTUBE_API_KEY` eklendi), aktif ilan **2.213** (≥ 2.000 ✓). 3'ten az kaynağı kalan 4 yetkinlik: gradle, ibm-cloud, turkish, wandb (günlük YouTube araması 06:00'da sürüyor). Vektörler: 374 yetkinlik ve 2.213 aktif ilanın hepsinde `embedding` dolu (20.11.2026, `infra/pc/deploy.md` "7. Vektörler"; AI işçisi gelene kadar yeni ilanlar için elle tekrarlanır) |
| 17 En az yetkili DB kullanıcısı | Uygun | `careerai_app`: süper kullanıcı değil, hiçbir tablonun sahibi değil, `TRUNCATE` yok; `careerai_monitor` salt okunur (T-075) |
| 18 Yavaş sorgu yok | Ölçüm hazır | HNSW indeksleri var. `pg_stat_statements` açıldı (18.11.2026: `compose.yml` + `deploy.sh setup_stats`); bir sonraki deploy'dan sonra birkaç gün kullanımın ardından `make prod-slow-queries` ile ölçülecek (≈p95 = ortalama + 1,645σ; kesin p95 Loki'deki istek süresinden) |
| 19 ★ Günlük yedek, PC dışında şifreli | Uygun | restic → B2, son yedek 18.11.2026 00:33; haftalık depo kontrolü 15.11.2026 |
| 20 ★ Başka bilgisayara geri yükleme | **İptal (karar #37)** | Prosedür: `docs/runbook/felaket-kurtarma.md`. Production PC'sinde geri yükleme testi geçti (12 sn, 11 tablo eşleşti); başka bilgisayarda tatbikat yapılmadı (T-087) |
| 21 ★ Grafana, 12 kural, dış prob | Uygun | 12 uyarı kuralı yüklü, dış prob `api.cvnebakalim.com` `up`. Tünel durdurma testi yapılmadı |
| 24 Loglarda kişisel veri yok | Uygun (örneklem) | Son 1 saatin api ve worker-data loglarında e-posta adresi biçiminde metin yok |
| 34 Gece toplaması 7 gün hatasız | **Değil** | 12 çalışmanın 12'si başarılı, ama sadece 15.11 ve 18.11 günleri: PC kapalı kaldığı için 7 günlük kesintisiz seri yok |
| 35 Ölü link < %2 | **Uygun** | 20.11.2026, deploy sonrası işçi açılışında telafi edilen ilk kontrol: 526 link, **4 ölü = %0,8**, geri gelen 0 (`python -m collector resources-report`, worker-data içinde). YouTube videoları yüklendikten sonra 4/1.565 = %0,3 (yeni videolar yüklenirken API'den doğrulanır). Haftalık kontrol pazar 07:00; PC kapalıysa açılışta telafi edilir |
| 49 ★ Rollback 15 dk içinde | **Uygun** | 21.11.2026, prova ortamında production dökümüyle: yeni sürüm deploy + veri bozulması → önceki imaj + deploy öncesi dökümden yükleme + yetkiler = **146 sn**; satır sayıları ve API uçları doğru (`docs/runbook/operasyon.md` 2. bölüm "Prova"). Provada geri yükleme prosedüründeki yetki hatası bulunup düzeltildi |

### Ön kontrol (18.11.2026, Anıl)

Sorumlusu Anıl olan maddeler, Ataberk'in tablosuyla aynı amaçla. Kutular işaretlenmedi.

| Madde | Bugünkü durum | Kanıt / eksik |
|---|---|---|
| 9 ★ IDOR | Uygun (otomatik test) | `test_result_of_another_user_is_404`: başkasının analizine GET ve DELETE 404, listede görünmüyor, kayıt silinmiyor. `test_status_is_visible_only_to_the_owner`: durum yoklaması sadece sahibine açık. Production'da iki hesapla elle deneme yapılmadı |
| 10 ★ Dosya yükleme sınırları | Uygun (otomatik test) | `backend/app/core/uploads.py`: 5 MB, 5 sayfa. Testlerde: 5 MB'tan büyük dosya ve sınırı aşan istek gövdesi okunmadan reddediliyor; 6 sayfa reddediliyor; PDF diye gönderilen PNG/ZIP (magic byte) ve şifreli PDF 415 alıyor (`backend/tests/test_analyses_upload.py`). Kötü dosya setiyle production'da deneme yapılmadı |
| 26 ★ Doğrulama ve sıfırlama e-postaları | Ölçülmedi | Production'dan Gmail ve Outlook'a deneme gönderimi yapılmadı |
| 27 Hata ekranları | Uygun (yerel, elle) | 18.11'de e2e yığınında (`tests/e2e/ortam.sh`) web'den denendi. Her durumda Türkçe ve ne yapılacağını söyleyen mesaj çıktı: 6 MB dosya, 6 sayfa, şifreli PDF, bozuk PDF, PDF diye gönderilen PNG, kuyruk Redis'i kapalıyken 503 ("Sistem şu an yoğun… 60 saniye sonra tekrar dene", yanıt ~9 sn), saatlik sınır 429 ("… 60 dakika sonra tekrar dene"). Bulgular: reddedilen yüklemeler saatlik 5 hakkı harcıyordu (düzeltme #127); 6 sayfalık dosyada mesaj, sınırlardan hangisinin aşıldığını söylemiyor (P2). Analiz zaman aşımı: 19.11'de işçi durdurulup `ANALYSIS_STALE_AFTER_S=40` ile denendi; süre dolunca analiz `failed` (INTERNAL) oldu ve web'de "Analiz tamamlanamadı. Lütfen tekrar deneyin." ile "Tekrar dene" düğmesi çıktı. Production'da bu süre 65 dk; bekleme ekranı 7. dakikadan sonra "beklenenden uzun sürüyor" uyarısı gösteriyor |
| 28 Electron kurulumu | Kısmen | Windows: kurulum dosyası (0.1.0, 121 MB) 19.11'de geliştirme bilgisayarında sessiz kurulumla (kullanıcı kapsamı) kurulup kaldırıldı: kurulum 12 sn, kısayollar ve kayıt girdisi oluştu, kurulu uygulama `--smoke` ile açıldı, kaldırma 11 sn ve iz bırakmadı. Kaldırınca oturum klasörünün kalması bulgusu #125'te düzeltildi. Eksik: temiz Windows 10/11 makinesi ve sihirbazın elle tıklanarak denenmesi; macOS (Mac erişimi yok, CI ile derleme önerisi #141) |
| 29 Otomatik güncelleme | **Engelli** | Repo özel olduğu için Releases dosyaları token'sız indirilemiyor; yayın yeri önerisi karar #36. Karar çıkmadan v1.0.0 → v1.0.1 testi yapılamaz |
| 41 ★ Play kapalı testi | Başlamadı | 21.12.2026'da en az 12 testçiyle başlamalı (T-076); testçiler beta listesinden (`docs/uat/beta-uat-plani.md`) |
| 47 Destek e-postası, hata bildirme | Kısmen | 15.12: e-posta kurulmaz (karar #48); destek e-postası kısmı iptal. Hata bildirme GitHub Issues'a (https://github.com/AtaberkCakir2/Cv-ne-bakal-m-/issues) yönlenir. Kalan (Anıl): web ve masaüstündeki "Hata bildir" bağlantısı hâlâ `iletisim@cvnebakalim.com` adresine e-posta açıyor (#124; MX kaydı yok, posta ulaşmaz), yasal metinlerdeki `kvkk@` başvuru adresi. Tanıtım sayfası güncellendi (Ataberk) |

### Kuru çalıştırma (24.11.2026, Ataberk, T-091)

Listenin tamamı production'a karşı bir kez yürütüldü. Sorumlusu Ataberk olan maddeler ölçüldü; diğerlerinde repodaki ve production'daki kanıt kontrol edildi, sahibinin ön kontrolü varsa ona atıf yapıldı. Kutular **işaretlenmedi**. ★ = kritik.

**Özet:** 46 madde (#20, #22, #48 ve karar #46 ile #41–#43 iptal, sayılmaz). **Uygun 23 · Kısmen 17 · Değil 3 · Ölçülemedi / henüz zamanı değil 3** (27.11: #3 ve #21 Kısmen → Uygun; 28.11: #18 Ölçülemedi → Uygun, #44 Kısmen → Uygun, #48 iptal; 03.12: #36 Değil → Kısmen, #46 Değil → Uygun; 05.12: #2 Kısmen → Uygun; 06.12: #41, #42, #43 iptal (karar #46, mobil uygulama mağazaya çıkmıyor), #52 Değil → Uygun (Anıl'ın 06.12 güncellemesi); 12.12: tablo satırları #25, #29, #41–#43, #52 güncel duruma getirildi, sayılar değişmedi). Kritik maddelerden 2'si **Değil**: #25 ve #30. İkisi de analiz işçisinin production'da olmamasından kaynaklanıyor (T-057; işçi imajı `ai/Dockerfile` #176 ile main'de, production'a alınması bekleniyor).

| Madde | Sorumlu | Durum | Kanıt / eksik (24.11.2026) |
|---|---|---|---|
| 1 ★ PC hazırlığı | Ataberk | Kısmen | Uyku ve hazırda bekletme (prizde) kapalı, Güvenlik Duvarı üç profilde açık, son Windows güncellemesi 21.11, NVIDIA sürücüsü 621.24. BitLocker karar #31 gereği canlıdan hemen önce açılacak (durumu yönetici yetkisiyle okunur, bugün okunmadı) |
| 2 ★ Port açık değil | Ataberk | Uygun | `docker compose config`: 15 serviste `ports:` yok, tek istisna Grafana `127.0.0.1:3000`. 05.12: PC'de 5432/6379/11434/8000 dinlenmiyor, güvenlik duvarı açık (ağ profili Public); aynı Wi-Fi'deki telefondan Fing port taraması (`192.168.0.30`): açık port yok |
| 3 ★ HTTPS | Ataberk | Uygun | SSL Labs (27.11.2026, `api.cvnebakalim.com`, sonuç gizli): Cloudflare'in 4 adresinin (2 IPv4, 2 IPv6) hepsi **A+**. Protokoller: TLS 1.3 ve 1.2 açık; TLS 1.1, 1.0, SSL 3, SSL 2 kapalı. HSTS uzun süreli (`max-age=15552000; includeSubDomains`), HTTP → HTTPS 301 |
| 4 DNS, app./api. | Ataberk | Kısmen | `api.cvnebakalim.com` çözülüyor. `app.`, `www.` ve kök alan adının kaydı yok: web adresi kararı (Anıl) ve #71 bekleniyor |
| 5 Bellek limiti, restart | Ataberk | Uygun | 15 serviste `mem_limit`, `restart: unless-stopped` ve json-file log rotasyonu var |
| 6 Disk ≥ 40 GB | Ataberk | Uygun | C: 56,2 GB boş (20.11: 67,5 GB; aradaki fark deploy imajları ve vektör imajı) |
| 51 ★ Sunum düzeni, B planı | Ataberk | Kısmen | B planı 21.11'de denendi (yerel demo ~1 dk). 05.12: telefondan internet paylaşımıyla tünel denendi: kablo çıkarılıp hotspot'a geçilince kesinti olmadı (QUIC bağlantıları yeni ağa taşındı, API 1 dk boyunca 200), kabloya dönüşte 4 bağlantıdan 3'ü ~22 sn'de yeniden kuruldu, istekler aralıksız 200 (`infra/pc/deploy.md` §6). 08.12: B planı düzeninde (127.0.0.1:8100) worker-ai ile uçtan uca analiz prova ortamında denendi: `done`, 159 sn, CORS doğru. Kalan tek iş: sunum haftası Windows güncellemesi ertelemesi (o hafta) |
| 52 Tanıtım/yasal sayfalar Pages'te | Anıl | Uygun | 06.12: Cloudflare Pages'te yayında; 12.12'de `https://cvnebakalim.com/` 200, `www` kök adrese 301 |
| 7 ★ Repoda sır yok | Ataberk | Uygun | gitleaks tüm geçmiş temiz (23.11 haftalık tarama ve 24.11 `main` push'u); GitHub secret scanning açık uyarı 0 |
| 8 ★ Kritik/yüksek açık yok | Ataberk | Uygun | 23.11 haftalık taramada pip-audit (backend, ai, scraper), npm audit (web, mobile) ve Trivy (api, worker-data, backup) yeşil. Dependabot'ta 2 orta seviye uyarı (`minimatch`: `mobile/`, `web/desktop/`), kritik/yüksek yok |
| 9 ★ IDOR | Anıl | Kısmen | Otomatik testler var (Anıl'ın ön kontrolü); production'da iki hesapla elle deneme yok |
| 10 ★ Dosya yükleme sınırları | Anıl | Kısmen | Otomatik testler var; production'da kötü dosya setiyle deneme yok |
| 11 Rate limit | Anıl | Kısmen | Kodda var, reddedilen yükleme hakkı yemiyor (#127); production'da betikle 429 doğrulaması yapılmadı |
| 12 CORS, güvenlik başlıkları | Anıl | Kısmen | API yanıtında CSP `default-src 'none'`, `X-Frame-Options: DENY`, HSTS var. Production `CORS_ORIGINS` sadece `app://careerai` (masaüstü); web adresi belli olunca eklenecek. securityheaders.com testi yapılmadı |
| 13 Prompt injection | Burak | Kısmen | Koruma ve çıktı doğrulama birleşti (#158); production'da analiz olmadığı için 5 saldırı CV'siyle deneme yapılamadı |
| 14 Admin paneli | Ataberk | Uygun | `/admin` → Cloudflare Access girişine 302 (uygulama ayrıca Access JWT'sini doğruluyor), `/docs` 404 |
| 15 ★ Migration'lar | Ataberk | Uygun | `alembic_version` = 0004 = head |
| 16 ★ Seed verisi | Ataberk | Uygun | Yetkinlik 374, pozisyon 12, canlı kaynak 1.695, aktif ilan 3.105; boş vektör 0 (24.11 `make prod-embed`) |
| 17 En az yetkili kullanıcı | Ataberk | Uygun | `careerai_app` ve `careerai_monitor`: süper kullanıcı değil, rol/DB oluşturamaz; `audit_logs`'ta silme/`TRUNCATE` yetkisi yok |
| 18 Yavaş sorgu yok | Ataberk | Uygun | 28.11.2026, prova ortamında tek oturum (karar #40, `make staging-slow-queries`): 26.11 production dökümü (eb04a84; 4.101 ilan, 1.733 kaynak, 12 pozisyon) + aynı api imajı. 5 turda katalog uçları (12 pozisyon, 50 yetkinlik) ve analiz akışının eşleştirme/öneri sorguları. 9 uygulama sorgusunun hiçbiri 50 ms'yi geçmedi; en yavaşı eşleştirmenin talep sorgusu (ort. 6,7 ms, ≈p95 11,8 ms, en yüksek 15 ms), gerisi ≈p95 ≤ 3,4 ms. HNSW indeksleri mevcut. Giriş gerektiren uçlar yükte yok. 24.11'de production'da ölçülememişti (sayaçlar sıfırlanmıştı) |
| 19 ★ Günlük şifreli yedek | Ataberk | Uygun | restic → B2, 7 snapshot, son 24.11 15:10. PC 02:00'de kapalıysa yedek açılışta alınıyor |
| 21 ★ Grafana, 12 kural, dış prob | Ataberk | Uygun | 12 kural yüklü; iç ve dış prob `probe_success=1`. Tünel testi (27.11.2026): `cloudflared` 22:49:38'de durduruldu → alan adı 530, dış prob ~1 dk içinde 0, `DisErisimYok` 22:50:19'da beklemede, 5 dk sonra tetiklendi; iç prob 1 kaldı (yanlışlıkla `ApiHazirDegil` çıkmadı). Tünel 22:59:57'de açıldı → 7 sn'de 200, alarm 55 sn'de kapandı. Kesinti toplam ~10 dk (bilerek) |
| 23 Grafana panosu | Ataberk | Kısmen | `careerai.json` panosu yüklü (CPU, RAM, disk, kuyruk). Analiz süresi paneli analiz işçisi gelene kadar boş |
| 24 Loglarda kişisel veri yok | Ataberk | Uygun (örneklem) | Son 72 saatin api ve worker-data loglarında e-posta biçiminde metin 0 satır |
| 25 ★ Uçtan uca akış production'da | Burak | **Değil** | Production'da analiz işçisi yok. 12.12: işçi imajı `ai/Dockerfile` (#176) ve backend bağlantısı (`AiAnalyzer`, `backend/app/services/analyzer.py`) main'de; 08.12'de prova ortamında `worker-ai` ile uçtan uca analiz `done` (#51). Kalan: `infra/pc/compose.yml`'e `worker-ai` eklenip production'a alınması (T-057, Ataberk) |
| 26 ★ Doğrulama/sıfırlama e-postaları | Anıl | Kabul edilen risk (karar #51, öneri) | v1.0'da e-posta gönderilmiyor: web (ve 0.9.2'den itibaren masaüstü) kayıt ekranı bunu söylüyor, şifre sıfırlama 503 "kullanılamıyor" diyor; mobil metni Burak'ta. SMTP desteği hazır (#315); açmak için sağlayıcı hesabı ve `infra/pc/compose.yml` satırları gerekir |
| 27 Hata ekranları | Anıl | Uygun (yerel) | Anıl'ın ön kontrolü; production'da analiz hatası ekranları T-057 sonrası |
| 28 Electron kurulumu | Anıl | Kısmen | Anıl'ın ön kontrolü: temiz Windows ve macOS eksik |
| 29 Otomatik güncelleme | Anıl | Kısmen | Yayın deposu açıldı (`cvnebakalim-surumler`, public). 09.12: Windows'ta 0.9.0 → 0.9.1 doğrulandı (fark indirmesi, kapanışta kurulum, yeniden açılışta güncel; T-059). macOS'ta denenemedi (Mac erişimi yok; imzasız uygulamada güncelleme elle `.dmg` ile, `docs/kurulum/masaustu-kurulum.md`). v1.0.0 → v1.0.1 testi yapılmadı |
| 30 ★ F1 ≥ 0,80, öneri puanı ≥ 4,0 | Burak | **Değil** | `ai/eval/report.md` yok; ölçüm raporu bekleniyor |
| 31 ★ Uydurma link yok | Burak | Kısmen | Golden testler birleşti (#160); production'da 100 analiz örneklemi analiz olmadığı için yapılamaz |
| 32 Analiz p95 < 120 sn | Burak | **Değil** | 08.12.2026 (T-072, prova ortamı, production kopyası): işleme süresi her analizde ~160 sn = zincirin 165 sn bütçesi. Tek analizde yük yokken: çıkarım LLM'i 90 sn sınırında zaman aşımı (v1 sözlük sonucu), öneri LLM'i 58 sn, toplam 149 sn. Ollama GTX 1650'de %64 CPU. Yükte kuyrukta bekleme ayrıca 8–25 dk (`tests/yuk/README.md`). LLM bütçesi/model düzeltmesi Burak'ta. **16.12.2026:** düzeltme `burak/kismi-llm-yaniti`: LLM yanıtı akışla okunur, süre dolunca tamamlanmış öğeler kullanılır; zincir bütçesi 165 → 110 sn, çıkarımın payı 90 → 55 sn (`ai/eval/performans.md`). Deploy sonrası production'da `total_s` ile yeniden ölçülecek (Ataberk) |
| 33 Model ve prompt sürümü sabit | Burak | Değil | Model karar #26 ile seçildi (`llama3.1:8b`, `ai/extraction/llm.py` `DEFAULT_MODEL`); sürüm sabitlenmedi: production'daki etiket digest'le bağlı değil (şu an `46e0c10c039e`), v1.0.0 ile birlikte sabitlenecek |
| 34 Gece toplaması hatasız (karar #39) | Ataberk | Uygun | 18–24.11 arası PC'nin açık olduğu 6 günde 42 çalışma, **0 hata**; 19.11'de PC kapalıydı. 22.11 ve 23.11'de kaçan geceler açılışta telafi edildi, ikinci kez toplanmadı (#162) |
| 35 Ölü link < %2 | Ataberk | Uygun | 4 / 1.699 = **%0,24**, son kontrol 24.11 15:09 |
| 36 ★ Yasal metinler yayında | Burak | Kısmen | 03.12: `https://cvnebakalim.com/` altında yayında (Cloudflare Pages, T-070): /aydinlatma/, /gizlilik/, /kullanim-kosullari/, /hesap-silme/ 200. Metinler hâlâ TASLAK (sayfada uyarı + `noindex`); son hâlleri yayınlanınca Uygun |
| 37 ★ CV saklanmıyor | Burak | Kısmen | Mobil önbellek kopyası silme #161'de eklendi; disk/yedek taraması production'da analiz başlayınca yapılmalı |
| 38 ★ Hesap silme, dışa aktarma | Anıl | Kısmen | E2E testinde hesap silme var (#166 ile React Router 7 sonrası düzeltildi); production'da test hesabıyla deneme yok |
| 39 Veri ihlali prosedürü | Burak | Uygun | `docs/runbook/operasyon.md` §6: ilk adımlar ≤ 1 saat, KVK Kurulu'na ≤ 72 saat |
| 40 İlan kaynaklarının koşulları | Ataberk | Uygun | Production'daki 6 kaynak (Hacker News, Himalayas, Remote OK, Remotive, Jobicy, Arbeitnow) `scraper/kaynak-uygunluk.md`'de ✅. Arbeitnow ve Jobicy kaynak atfı istiyor: web'de `SourceAttribution.tsx` var; mobilde de olmalı (Burak) |
| 41 ★ Play kapalı testi | Anıl | **İptal (karar #46)** | Mobil uygulama mağazaya çıkmıyor; T-076 iptal |
| 42 Play formları | Anıl | **İptal (karar #46)** | — |
| 43 Mağaza görselleri | Anıl | **İptal (karar #46)** | — |
| 44 Runbook güncel, herkes okudu | Ataberk | Uygun | `docs/runbook/operasyon.md` ve `felaket-kurtarma.md` güncel; Burak ve Anıl okuduklarını 28.11.2026'da ekip kanalında onayladı |
| 45 README, API, mimari, model kartı | Anıl | Kısmen | README, `docs/mimari.md` ve ADR'ler (T-079) var; model kartı yok (Burak) |
| 46 Kullanıcı rehberi / SSS | Anıl | Uygun | 03.12: tanıtım sayfası `https://cvnebakalim.com/` yayında; SSS'de imzasız kurulum uyarısı maddesi ve `/kurulum/` rehberine bağlantı var |
| 47 Destek e-postası | Anıl | Kısmen | Anıl'ın ön kontrolü: adresin posta alıp almadığı belirsiz |
| 49 ★ Rollback 15 dk | Ataberk | Uygun | 21.11 provası 146 sn. 08.12: worker-ai'lı sürüme deploy 116 sn, önceki sürüme dönüş 59 sn; servis listesi değişen sürüme dönüşte önce `git checkout <eski>` gerekiyor (`docs/runbook/operasyon.md` 2. bölüm). v1.0.0 adayıyla Ocak'ta tekrarlanacak |
| 50 Go/No-Go toplantısı | Anıl | Henüz zamanı değil | 24.12.2026 (karar #52) |

**Ataberk'in kendi açıkları (canlıdan önce):** #2 nmap (başka cihazdan), #51 telefon paylaşımı denemesi, #1 BitLocker (canlıdan hemen önce), #25 için `worker-ai` servisi (T-057'den sonra).

### Güncelleme (06.12.2026, Anıl)

Sorumlusu Anıl olan maddelerde kuru çalıştırmadan sonra değişenler. Kutular işaretlenmedi.

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 52 Tanıtım/yasal sayfalar Pages'te | Uygun | 06.12'de `api.cvnebakalim.com/api/v1/health` 530 dönerken (PC/tünel kapalı) `cvnebakalim.com/kurulum/`, `/gizlilik/` ve `/hesap-silme/` 200 döndü. 14.12'de API yine 530 iken kök, `/aydinlatma/`, `/gizlilik/`, `/kullanim-kosullari/`, `/hesap-silme/` ve `/kurulum/` 200 döndü; "Taslak" bandı kalktı (#209) |
| 45 README, API, mimari, model kartı | Kısmen → Uygun'a yakın | Model kartı birleşti (`docs/model-card.md`, #218). README ve API listesinin son hali T-092'de (kod dondurma) bir kez daha karşılaştırılacak |
| 28 Electron kurulumu | Kısmen | macOS kurulum dosyası artık CI'da derleniyor (`.github/workflows/desktop.yml`, #212: Windows NSIS + macOS dmg/zip, `--smoke` testi, SHA256SUMS). Temiz Windows ve macOS'ta kurulum denemesi yok |
| 29 Otomatik güncelleme | Kısmen | Karar #36 ile sürüm deposu (`cvnebakalim-surumler`) public; ilk yayın v1.0.0-rc ile, v1.0.0 → v1.0.1 testi ondan sonra |
| 41, 42, 43 Play Store | İptal | Karar #46: mobil uygulama mağazaya çıkmıyor, bilgisayarda çalıştırılarak gösteriliyor |
| 9, 10, 11, 12, 38 Production denemeleri | Kısmen (araç hazır, 15.12) | `backend/scripts/canli_dogrulama.py` production API'sinde iki test hesabıyla (`CANLI_A_*`, `CANLI_B_*` ortam değişkenleri) IDOR'u, kötü dosya setini (PDF olmayan, imzasız, bozuk, şifreli, 6 sayfa, 5 MB üstü), giriş sınırını (429 + Retry-After), güvenlik başlıklarını, CORS'u (`app://careerai`, `https://app.cvnebakalim.com`, izinsiz origin) ve veri dışa aktarımını dener; hesap silmez. Production API açılınca (T-057) çalıştırılıp bu satırlar güncellenecek. securityheaders.com ve hesap silmenin elle denemesi ayrıca |

### Güncelleme (20.12.2026, Anıl)

Hesap gerektirmeyen production denemeleri ve yerel test sonuçları. Kutular işaretlenmedi.

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 47 Hata bildirme | Uygun | Web ve masaüstündeki "Hata bildir" bağlantısı GitHub Issues'a gidiyor (#286, `web/src/support.ts`); repo public olduğu için kullanıcılar sayfayı açabiliyor. Canlı yasal sayfalarda (`/aydinlatma/`, `/gizlilik/`, `/kullanim-kosullari/`, `/hesap-silme/`) `iletisim@` ve `kvkk@` geçmiyor (curl ile bakıldı) |
| 12 CORS, güvenlik başlıkları | Kısmen | **API:** HSTS, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy: no-referrer`, `Permissions-Policy`, CSP `default-src 'none'` var. CORS ön isteği: `https://app.cvnebakalim.com` ve `app://careerai` → 200 + izin başlığı, yabancı origin → 400. **Web (`app.cvnebakalim.com`):** HSTS, `X-Frame-Options`, `nosniff`, `Referrer-Policy` var, **CSP yok**. Engel olan satır içi tema betiği `web/public/tema.js` dosyasına taşındı; derlenmiş web aşağıdaki başlıkla yerelde denendi (giriş sayfası, tema, tasarım sayfası, API isteği): konsolda CSP ihlali yok; masaüstü duman testi OK. Kalan (Ataberk, `infra/pc/web/Dockerfile` nginx ayarı, iki `location` bloğuna da): `add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.cvnebakalim.com; form-action 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'" always;` |
| 9, 10, 11, 38 | Kısmen | Yerel: backend testlerinin tamamı Docker'la çalıştı, 278 geçti, kapsama %98 (IDOR: `test_result_of_another_user_is_404`, `test_export_shows_only_my_data`; yükleme: `test_more_than_five_pages_is_rejected`, `test_request_over_limit_is_rejected_before_reading_body`; rate limit: `tests/test_rate_limit.py`, `test_rate_limit_counter_window_and_retry_after`; silme/dışa aktarma: `tests/auth/test_users.py`). Production denemesi hâlâ `canli_dogrulama.py` için iki test hesabı bekliyor |

### Güncelleme (21.12.2026, Anıl — kod dondurma, T-093)

Kod dondurma adayı: `main` 9c5c552 ve #344 (sadece sürüm numaraları ve belgeler). Üretimde test hesabı açılmadı (Anıl, 21.12.2026); bu yüzden aşağıdaki maddeler **yalnızca yerel** otomatik testlerle kanıtlandı. `backend/scripts/canli_dogrulama.py` hazır ama çalıştırılmadı. Kutular Go/No-Go'da (24.12, karar #52) işaretlenir.

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 9 ★ IDOR, 10 ★ Dosya yükleme sınırları, 11 Rate limit, 38 ★ Hesap silme ve dışa aktarma | Uygun (sadece yerel) | Backend testlerinin tamamı 21.12.2026'da main 9c5c552'de Docker'la (testcontainers) çalıştı: 301 geçti, atlanan yok, kapsam %97,95. Test adları 20.12 satırındakiyle aynı. Production'da iki hesapla deneme yapılmadı: Go/No-Go'da kabul edilen risk olarak karara bağlanır |
| 26 ★ Doğrulama ve sıfırlama e-postaları | Kabul edilen risk (karar #51) | E-posta servisi olmadan (`ENVIRONMENT=staging`, `SMTP_HOST` boş) yerelde denendi: kayıttan sonra "Hesabın oluşturuldu. Şimdi giriş yapabilirsin." çıkıyor, doğrulama bağlantısından söz edilmiyor; "Şifremi unuttum" 503 ile "Şifre sıfırlama şu an kullanılamıyor: e-posta gönderemiyoruz." gösteriyor |
| 29 Otomatik güncelleme | Kısmen | #344 ile masaüstü sürümü 1.0.0. 0.9.2 → 1.0.0 güncellemesi v1.0.0 yayımlanınca Windows'ta denenir (09.12'deki 0.9.0 → 0.9.1 yolu). macOS'ta otomatik güncelleme yok (imzasız uygulama, kurulum rehberinde yazıyor) |
| 12 CORS, güvenlik başlıkları | Kısmen | Değişiklik yok: web CSP satırı Ataberk'te (20.12 satırı) |
| 47 Hata bildirme | Uygun | 20.12'deki gibi |

**Erişilebilirlik (T-084, kod dondurma taraması):** 21.12.2026'da main 9c5c552 derlemesi axe-core 4.14.1 ile (WCAG 2.0/2.1/2.2 A ve AA, best-practice) açık ve koyu temada tarandı: web'de ana sayfa (oturumsuz ve oturumlu), giriş, kayıt (boş, hatalı gönderim, kayıt sonrası), şifremi unuttum (503 durumu dahil), şifre sıfırlama, e-posta doğrulama, 404, CV yükleme, geçmiş, profil; yasal sitede ana sayfa, aydınlatma, gizlilik, kullanım koşulları, hesap silme, kurulum. 42 taramada ihlal yok. Ekran okuyucuyla elle deneme yapılmadı.

**Go/No-Go için not (Ataberk'in maddesi, #8):** 21.12.2026'daki zamanlanmış Güvenlik taramasında yedek imajı (`infra/backup`, restic 0.20.0) Trivy'den geçmedi: Go standart kütüphanesi ve `golang.org/x/net`'te 5 CVE için 6 yüksek bulgu (CVE-2026-97044, -97048, -97049, -97050, -97053), restic'in yeni sürümü yok. `infra/backup/.trivyignore`'a süreli istisna ya da gerekçeli kabul gerekiyor.

### Güncelleme (21.12.2026 akşam, Anıl — masaüstü 1.0.0, T-089)

Masaüstü 1.0.0 21.12.2026'da `cvnebakalim-surumler`'de yayımlandı (main a2b4ce7, `desktop.yml` run 50822342000; 13 dosya, SHA-256 değerleri `docs/surum/v1.0.0.md`'de).

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 29 Otomatik güncelleme | Uygun (Windows) | 21.12.2026'da geliştirme bilgisayarında kurulu 0.9.1 açıldı: 1.0.0'ı buldu, fark indirmesiyle (%78, ~90 MB) indirdi, pencere kapanınca sessiz kurdu; kayıt defteri ve exe sürümü 1.0.0, yeniden açılışta "güncel" (`%APPDATA%\CareerAI\logs\updater.log`). Ölçütteki v1.0.0 → v1.0.1 sürümü çıkmadığı için aynı yol gerçek sürümlerle denendi (09.12'de 0.9.0 → 0.9.1). macOS'ta otomatik güncelleme yok (imzasız uygulama, kurulum rehberinde yazıyor) |
| 45 README, API, mimari, model kartı | Uygun (#338 birleşince) | 21.12.2026 kod dondurma karşılaştırması: `docs/api/openapi.json` uygulamanın ürettiği tanımla birebir aynı (sürüm 1.0.0, 19 yol, 24 işlem), API rehberindeki uçlar mevcut; kök README'de `make up`'ın API ve işçileri de başlattığı yazıldı, sürüm ve belge bağlantıları eklendi (bu PR). `docs/mimari.md` servis tablosu #338'de (Ataberk) compose'la eşlendi. Model kartı `docs/model-card.md` (#218) |

### Go/No-Go (22.12.2026, PR ile)

Takvim öne çekildi (karar #55; Anıl, 22.12.2026: "ne kadar erken bitirirsek o kadar iyi"). Karar toplantı yerine bu bölümü ekleyen PR'da verilir: Anıl hazırladı; **Burak ve Ataberk'in PR onayı Go kararıdır** ve kendi maddelerindeki köşeli parantezli kararları da kabul ettikleri anlamına gelir. Değişiklik istenirse PR'da düzeltilir; iki onay gelmeden PR birleştirilmez. Kutulardan yalnızca #50 işaretlendi; "Uygun" maddelerin kutuları dağıtımdan sonra production'da bir kez daha bakılınca "Güncelleme" ile işaretlenir.

- **Katılımcılar:** Anıl Akyıl, Burak Doğan, Ataberk Çakır (PR onaylarıyla)
- **Aday:** `main` ef6b27c (CI'ın bütün işleri geçti). Kod 21.12.2026'da donduruldu (#344, a2b4ce7, sürüm 1.0.0); sonrasında güvenlik ve görünüm düzeltmeleri (#347, #348, #349, #353), CI masaüstü testi (#338), değerlendirme betiği ve testi (#350) ve belgeler birleşti. `v1.0.0` etiketi dağıtım anındaki `main`'e atılır (bu PR ve sonra birleşen belge PR'ları dahil); ef6b27c'den sonra yalnızca belge değişikliği beklenir; kod değişirse bu da, etiketin commit'i de dağıtımdan sonra "Güncelleme"ye yazılır.
- **Karar:** **Go (koşullu).** Bu PR birleşince `v1.0.0` etiketi ve production dağıtımı (Ataberk, T-094), ardından canlı duman testi (Burak, T-096). Hangi durumda önceki sürüme dönüleceği aşağıda "Dağıtım sonrası koşullar"da.

#### Kritik (★) maddeler

| Madde | Sorumlu | Durum | Not |
|---|---|---|---|
| 1 PC hazırlığı | Ataberk | Dağıtım öncesi | BitLocker canlıdan hemen önce açılır (karar #31); Windows güncellenir, ardından sunum haftası için ertelenir (#51) |
| 2 Port açık değil, 3 HTTPS | Ataberk | Uygun | 05.12 port taraması, compose'da `ports:` yok; SSL Labs A+ (27.11) |
| 7 Repoda sır yok | Ataberk | Uygun | gitleaks (tüm geçmiş) her PR'da ve haftalık taramada geçiyor |
| 8 Kritik/yüksek açık yok | Ataberk, Burak | Kabul edilen risk | Yedek imajı restic 0.20.0: süreli Trivy istisnası, bitiş 2027-01-31 (#349). Dependabot uyarısı 49 (`vite`, kritik, sadece geliştirme) #347 ile kapandı. Uyarı 51 (`plist`, yüksek; `mobile/`, dolaylı Expo aracı; uygulamaya girmez, mağaza yayını yok, karar #46) [Burak: kabul]. Uyarı 47 (`semver`, orta; `web/desktop/`, electron-updater sabitlemesi yüzünden) bilerek bırakıldı |
| 9 IDOR, 10 Dosya yükleme, 38 Hesap silme ve dışa aktarma | Anıl | Uygun (sadece yerel) | 301 test, %97,95 kapsam (21.12, 9c5c552); ef6b27c'nin CI koşusunda backend testleri geçti. Production'da test hesabıyla deneme yok → kabul edilen risk; #38'in production kanıtı duman testindeki hesap silme adımı |
| 15 Migration'lar | Ataberk | Uygun | Dağıtımdan sonra `alembic current` = head |
| 16 Seed, 21 İzleme, 49 Rollback | Ataberk | Uygun | 374 yetkinlik, 12 pozisyon (24.11; dağıtımdan sonra yeniden sayılır); 13 uyarı kuralı (`WebErisimYok` 28.11'de eklendi), tünel testi (27.11); dönüş DB yedeğiyle 146 sn (21.11), yalnızca imajla 59 sn (08.12) |
| 19 Günlük şifreli yedek | Ataberk | Uygun | Dağıtımdan hemen önce bir snapshot daha alınır |
| 25 Uçtan uca akış production'da | Burak, Ataberk | Dağıtım sonrası | Duman testi (T-096): kayıt → CV → sonuç → kaynak → hesap silme |
| 26 Doğrulama/sıfırlama e-postaları | Anıl | Kabul edilen risk (karar #51) | Ekranlar durumu söylüyor (21.12 yerel deneme) |
| 30 F1 ≥ 0,80, öneri puanı ≥ 4,0 | Burak | Kısmen | F1 0,93 (dil modeli tam yanıt verdiğinde; yarım yanıtta ve dil modeli yokken 0,92; T-055, #350). `ai/eval/report.md`'nin uyarısı: set sentetik, gold etiketlerini Claude üretti, 50 CV'nin 8'i insan kontrolünden geçti, değer iyimser. Öneri alakalılığı puanı ölçülmedi (`ai/eval/report.md`) → kabul edilen risk, raporda sınırlılık [Burak: kabul] |
| 31 Uydurma link yok | Burak | Kabul edilen risk | Golden testler (#160); production'da kullanım olmadığı için 100 analiz örneklemi yapılamıyor |
| 36 Yasal metinler yayında | Burak | Uygun | "Taslak" bandı #209 ile kalktı (09.12'de birleşti; canlıda 14.12'de görüldü) |
| 37 CV saklanmıyor | Burak, Ataberk | Dağıtım sonrası | Kodda: CV kalıcılığı kapalı `cv-redis`'te bekler (`--save ""`, `--appendonly no`, `infra/pc/compose.yml`), OCR geçici dosya yazmaz (karar #44), mobil önbellek kopyası silinir (#161). Duman testinden sonra production disk ve yedekte CV dosyası aranır |
| 51 Sunum düzeni, B planı | Ataberk | Dağıtım öncesi | B planı denendi (21.11, 05.12, 08.12); kalan Windows güncelleme ertelemesi |

#### Diğer maddeler

| Madde | Sorumlu | Durum | Not |
|---|---|---|---|
| 4 DNS, `app.` ve `api.` | Ataberk | Uygun | Tünele bağlı; PC kapalıyken `api.` 530, kök alan adı 200 (06.12, 14.12); `www` kök adrese 301 (12.12); `app.` başlıkları 20.12'de denendi |
| 5, 6, 14, 17, 18, 24, 34, 35, 39, 40, 44, 46 | Ataberk, Burak, Anıl | Uygun | 24.11 kuru çalıştırma (yukarıda) ve sonraki güncellemeler. #6 disk (24.11'de 56,2 GB boş) ve #34 gece toplaması dağıtımdan önce yeniden bakılır; #40 kaynak atfı web'de (`SourceAttribution.tsx`) ve mobilde (`mobile/src/analysis/ResultView.tsx`) var |
| 11 Rate limit, 27 Hata ekranları | Anıl | Uygun (sadece yerel) | `backend/tests/test_rate_limit.py`; 18–19.11 denemesi |
| 12 CORS, güvenlik başlıkları | Anıl, Ataberk | Uygun (sadece yerel) | API tam. Web CSP ve Permissions-Policy #348 ile `main`'de; OWASP ZAP baseline (22.12, yerel, `docs/guvenlik-raporu.md`): yüksek 0, orta 1 (style-src `unsafe-inline`, kabul). Dağıtımdan sonra production'da başlık kontrolü (Ataberk) |
| 13 Prompt injection | Burak | Uygun (sadece yerel) | T-074 korumaları ve çıktı doğrulama (#158, `ai/tests/extraction/test_llm.py`): metinde geçmeyen yetkinlik sonuca giremez; gerçek modelle 3 gömülü talimat testi var (`CAREERAI_OLLAMA_TEST=1` ile). 5 CV'lik saldırı seti yok; gizli yazıyla gömülü talimat `ai/eval/sizma-testi.md` S-8'de kabul edilen risk |
| 23 Grafana panosu | Ataberk | Kısmen | Analiz süresi paneli production'da analiz yapılınca dolar |
| 28 Electron kurulumu | Anıl | Kabul edilen risk | Windows geliştirme bilgisayarında kurulum ve güncelleme denendi; temiz Windows/macOS makinesi yok |
| 29 Otomatik güncelleme | Anıl | Uygun (Windows) | 0.9.1 → 1.0.0 (21.12); macOS'ta yok (imzasız) |
| 32 Analiz p95 < 120 sn | Burak, Ataberk | Dağıtım sonrası | Bütçe 110 sn (#293); duman testindeki tek analizde `total_s` < 120 sn beklenir (worker-ai logundan `ai/eval/scripts/log_ozeti.py` ile; tek ölçümden p95 çıkmaz; p95 raporda sınırlılık) |
| 33 Model/prompt sürümü sabit | Burak | Dağıtımda | `llama3.1:8b` digest'i dağıtımda `docs/surum/v1.0.0.md`'ye yazılır |
| 45 README, API, mimari, model kartı | Anıl | Uygun | 21.12 karşılaştırması; mimari servis tablosu #338 ile (22.12) |
| 47 Hata bildirme, 52 Tanıtım/yasal sayfalar | Anıl | Uygun | GitHub Issues (#286); Pages'te, PC kapalıyken de 200 |

#### Kabul edilen riskler

1. #9, #10, #11, #27 ve #38'in dışa aktarma kısmı: production'da test hesabıyla deneme yok; kanıt yerel otomatik testler. #38'in hesap silme kısmı duman testinde production'da denenir.
2. #26: v1.0'da e-posta gönderilmiyor (karar #51).
3. #28: temiz makinede ve macOS'ta kurulum denenmedi.
4. #8: yedek imajı Trivy istisnası (2027-01-31'e kadar) ve mobil `plist` bulgusu (Dependabot uyarısı 51).
5. #31: production'da analiz örneklemi yok. #30: öneri alakalılığı puanı ölçülmedi, raporda sınırlılık olarak yazılır.
6. T-096 duman testi production'da geçici bir `duman+…@example.com` hesabı açıp sonunda siler (kabul kriteri gerçek hesapla akışın sonunda hesap silmeyi istiyor). Anıl'ın production denemeleri için test hesabı açılmadı (21.12); duman testinin hesabı test sonunda kalmaz. T-096 API betiği ve web ile yapıldı (web'de Burak'ın kendi hesabı kullanıldı, silinmedi; hesap silme yalnızca API'de); Windows 23.12.2026'da Burak'ın kararıyla, macOS ve Android Go/No-Go kararıyla denenmedi.
7. #13: saldırı CV setiyle deneme yapılmadı; gizli yazıyla gömülü talimat `ai/eval/sizma-testi.md` S-8'de kabul edilen risk (etkisi kullanıcının kendi sonucuyla sınırlı).
8. Aday Go'dan önce production'da çalıştırılmadı (karar #55): production kanıtlarının tamamı aşağıdaki dağıtım koşullarına kaldı.
9. #12: web CSP'de `style-src 'unsafe-inline'` kaldı (ZAP orta 1, `docs/guvenlik-raporu.md`).

#### Dağıtım öncesi ve sırasında

Dağıtımdan önce #1 BitLocker açılır (karar #31), Windows güncellenir ve #51 sunum haftası için güncellemeler ertelenir; #19 dağıtımdan hemen önce bir snapshot alınır; #6 disk ve #34 gece toplaması yeniden bakılır; #33 `llama3.1:8b` digest'i `docs/surum/v1.0.0.md`'ye yazılır; T-094 notundaki #308 adımları: `seed-taxonomy`, `normalize`, `make prod-embed` (taksonomide 395 yetkinlik, production'da 374).

#### Dağıtım sonrası koşullar

Duman testi geçer (#25, #38 hesap silme) ve `alembic current` = head (#15); bunlardan biri sağlanmazsa önceki sürüme dönülür (#49; DB yedeğiyle 146 sn). Diğerleri dönüş gerektirmez, yerinde düzeltilir: production'da güvenlik başlıkları görünmezse nginx ayarı düzeltilir (#12); duman testindeki tek analizde `total_s` 120 sn'yi geçerse raporda sınırlılık olarak yazılır (#32); disk ya da yedekte CV dosyası bulunursa nedeni düzeltilir ve dosya silinir (#37); seed sayımı (#16) tekrarlanır. Sonuçlar bu bölümün altına "Güncelleme" olarak yazılır. Proje 28.12.2026'da biter; sonrasında izleme ve SLO taahhüdü yok (karar #52).

#### Güncelleme (23.12.2026, Anıl — Go ve Ataberk'in #357 notları)

**Go verildi:** #357'yi Ataberk (23.12.2026 00:25) ve Burak (23.12.2026 12:38) onayladı, PR 23.12.2026 12:38'de birleşti (`006ad81`). Burak'ın onayıyla #8 (Dependabot uyarısı 51, `plist`) ve #30 (öneri puanı ölçülmedi) kabul edilen risk olarak kesinleşti (karar #55).

Go/No-Go bölümü yazılırken bilinmeyen production durumu, Ataberk'in #357 onay notundan ve 22.12 yorumundan; #12 ayrıca `curl -sI https://app.cvnebakalim.com/` ile denendi (23.12.2026 02:02).

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| Kabul edilen risk 8 (karar #55) | Daraldı | Adaydan (`ef6b27c`) yalnızca sekme logosu (#353), `ai/eval` (#350) ve belgelerle ayrılan `e268c2d` 22.12.2026 17:07'den beri production'da. #25 duman testi ve #37 yine dağıtımdan sonra |
| 16 Seed, #308 adımları | Uygun | `seed-taxonomy`, `normalize` ve `make prod-embed` 22.12'de çalıştırıldı: production'da 395 yetkinlik ve 12 pozisyon; vektörü boş yetkinlik ya da aktif ilan yok; kaynak ve ilan sayımı dağıtımdan sonra |
| 12 CORS, güvenlik başlıkları | Uygun | Web CSP ve Permissions-Policy production'da (`app.cvnebakalim.com`, 22.12 ve 23.12). `style-src 'unsafe-inline'` kabul edilen risk 9 |
| 15 Migration'lar | Uygun | Production'da `alembic_version` = 0004, repodaki son migration |
| 34 Gece toplaması | Uygun (22.12) | 22.12 toplaması başarıyla bitti; 7 günlük seri dağıtımdan önce bakılır |
| 6 Disk ≥ 40 GB | Değil | 16 GB boş (24.11: 56,2 GB); dağıtımdan önce yeniden bakılır, 40 GB'a çıkmazsa karar Ataberk'te |
| 1 PC hazırlığı (51 Sunum düzeni) | Kabul edilen risk: Windows güncel değil (#51: dağıtım öncesi) | Aralık toplu güncellemesi production PC'sinde kurulamıyor (yeniden başlatmada geri alınıyor). Windows güncellemesi dağıtımdan önce yapılmaz, 28.12 sonrasına kalır; #51 için o tarihe kadar güncellemeler duraklatılacak, Defender güncellemeleri kuruluyor. Siteyi ve `v1.0.0` dağıtımını etkilemiyor. BitLocker adımı değişmedi |

#### Güncelleme (23.12.2026, Anıl — v1.0.0 dağıtımı ve duman testi)

`v1.0.0` (etiket 23.12.2026 14:14, commit `9abe8f3`) 23.12.2026 14:15'te production'a alındı (Ataberk, #361 yorumu). Dağıtım sonrası koşulların sonucu:

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 15 Migration'lar | Uygun | `alembic_version` 0004 = head; `/health/ready` 200; api, web, worker-ai ve worker-data yeni sürümde (Ataberk, #361) |
| 25 Uçtan uca akış, 38 Hesap silme | Uygun (API ve web) | Canlı duman testi (T-096, `ai/eval/scripts/duman_testi.py`, 23.12.2026 19:30, v1.0.0): 10 adımın 10'u geçti (hazır, pozisyonlar, kayıt, giriş, CV yükleme, sonuç, kaynaklar, önbellek, analiz silme, hesap silme); geçici hesap silindi (#364). Akış web'de elle de denendi (#367; hesap silme web'de değil, API testinde). Windows, macOS ve Android'de denenmedi (Burak'ın kararı, T-096; kabul edilen risk 6) |
| 32 Analiz süresi | Uygun (tek analiz) | İstemcinin ölçtüğü süre 108,3 sn; bu `total_s` değil, kuyruk ve 3 sn'lik sorgu aralığı da dahil, bu yüzden `total_s` ≤ 108,3 < 120. İşçi logundaki `total_s` Ataberk'ten bekleniyor. Prova ortamında 10 analizde p95 105,0 sn (#362) |
| 12 Güvenlik başlıkları | Uygun | Web CSP ve Permissions-Policy production'da (22 ve 23.12; "Güncelleme (23.12.2026, Anıl — Go ve Ataberk'in #357 notları)"); v1.0.0'dan sonra `curl -sI https://app.cvnebakalim.com/` ile yeniden görüldü (23.12.2026 19:41: CSP, Permissions-Policy, X-Frame-Options, HSTS) |
| 16 Seed verisi | Uygun | 395 yetkinlik, 1.838 canlı eğitim kaynağı, 9.163 aktif ilan (23.12.2026, Ataberk, #361); 12 pozisyon (22.12 sayımı) |
| 33 Model sürümü | Uygun | `llama3.1:8b`, Ollama kimliği `46e0c10c039e` (`docs/surum/v1.0.0.md`) |
| 37 CV saklanmıyor | Bekleniyor | Duman testinden sonra production disk ve yedekte CV dosyası araması (Ataberk) |

Dönüş gerektiren koşullar (#15; #25 ve #38 hesap silme, API duman testiyle) sağlandı; önceki sürüme dönülmedi. #37, `total_s` ve T-096'nın elle denemesi gelince bu tabloya eklenir; "Uygun" maddelerin kutuları o zaman işaretlenir.

#### Güncelleme (23.12.2026, Ataberk — `total_s`, CV araması ve kapanan maddeler)

Önceki tabloda Ataberk'ten beklenen sonuçlar (#364 yorumu) ve dağıtımdan sonra yeniden bakılan maddeler:

| Madde | Durum | Kanıt / eksik |
|---|---|---|
| 32 Analiz süresi | Uygun (tek analiz) | Duman testindeki analiz (19:30): işçi logunda `total_s` **93,1 sn** < 120 (çıkarım 55,0, öneri 36,7 sn; `log_ozeti.py`). İki adımda da dil modelinin yanıtı süre dolduğu için yarım kaldı |
| 37 CV saklanmıyor | Uygun | Duman testinden sonra `syn-004`'teki ad, e-posta, telefon ve şirket adı gibi ifadeler ile PDF izi arandı, bulunmadı: canlı veri tabanı (`pg_dump` çıktısı ve ham veri dosyaları), B2'deki son 3 yedek, PC'deki 2 deploy dökümü, konteyner logları, Loki, diğer production volume'ları. `cv-redis` boş ve diske yazmıyor; uygulama konteynerlerinin geçici klasörlerinde CV dosyası yok. Sınırı: B2 yedekleri testten önce alınmıştı, test sonrası durum canlı veri tabanının dökümüyle kontrol edildi; Windows'un kendi dosyaları ve Ollama model klasörü taranmadı |
| 4 DNS ve tünel, 3 HTTPS | Uygun | `api.`, `app.` ve kök alan adı 200; `www` ve HTTP 301; sertifika 04.02.2027'ye kadar geçerli |
| 34 Gece toplaması | Uygun (PC açık günler) | 20–23.12 arasındaki dört günde 24 çalışma, 0 hata. 16.12 02:30'da başlayan bir çalışma tamamlanmadı ve `failed` olarak kapandı; 17–19.12'de çalışma yok |
| 6 Disk ≥ 40 GB | Kabul edilen risk | 26 GB boş; 40 GB hedefinin altında, Ataberk kabul etti (23.12.2026). İzleme günlerinde (T-097) boş alana bakılır |

15:03–19:12 arasında site kapalıydı (PC ve Docker kapalı; uygulama hatası değil, ayrıntı `docs/gorevler/ataberk.md` T-097). T-094 kapandı; T-096'nın web ve Windows'ta elle denemesi Burak'ta sürüyor.

#### Kapanış (23.12.2026, Anıl — T-093)

Dağıtım sonrası koşulların hepsi sonuçlandı: #32 `total_s` 93,1 sn ve #37 CV izi yok (Ataberk, yukarıda); #25 API'de tam, web'de hesap silme dışında geçti (Burak, #364 ve #367); Windows, macOS ve Android denenmedi (kabul edilen risk 6). Önceki sürüme dönülmedi.

Kutular: Go/No-Go ve güncellemelerde son durumu "Uygun" olan maddeler işaretlendi: 2, 3, 4, 5, 7, 12, 14, 15, 16, 17, 18, 19, 21, 24, 25, 33, 34, 35, 36, 37, 39, 40, 44, 45, 46, 47, 49, 52 (50 zaten işaretliydi; #12 ve #25'in kalan kısımları kabul edilen risk 9 ve 6'da; #47'nin e-posta kısmı karar #48 ile kalktı). İşaretlenmeyenler: kabul edilen risk olanlar (#1 Windows güncel değil ve BitLocker'ın açıldığı kayıtlı değil, #6 disk 26 GB, #8, #26, #28, #31); kısmen olanlar (#23 analiz süresi paneli dağıtımdan sonra kontrol edilmedi, #30); yalnızca yerelde kanıtlananlar (#9, #10, #11, #13, #27, #38'in dışa aktarma kısmı); #29 (ölçütteki v1.0.0 → v1.0.1 yapılmadı, Windows'ta 0.9.1 → 1.0.0 denendi; macOS'ta otomatik güncelleme yok); #32 (production'da p95 yok; tek analiz 93,1 sn, prova p95 105 sn); #51 (güncelleme duraklatması kayıtlı değil). T-093 tamamlandı.

## Hizmet seviyesi hedefleri (SLO)

| Metrik | Hedef | Ölçüm | Hedef tutmazsa | Sorumlu |
|---|---|---|---|---|
| Erişilebilirlik | Duyurulan açık saatlerde (sunum/demo günleri ve hypercare boyunca 09:00–23:00) ≥ %95; PC'de barındırıldığı için 7/24 hedefi yok (karar #30) | Grafana, dış prob (`probe="dis"`, PC açıkken) | Kök neden analizi + runbook güncellemesi | Ataberk |
| API yanıt süresi (analiz hariç) | p95 < 300 ms | API logları (`duration_ms`, T-067) | Yavaş sorgu analizi, indeks | Anıl |
| Analiz tamamlanma süresi | p95 < 120 sn (PC, CPU; GTX 1650 kısmi GPU ölçülecek) | analyses.duration_ms | Model/prompt optimizasyonu, GPU değerlendirmesi | Burak |
| Analiz başarı oranı | ≥ %95 | analyses.status | Hata kodlarına göre düzeltme | Burak |
| Hata oranı (5xx) | < %1 | API logları (T-067) | Hotfix | Anıl |
| Veri tazeliği | İlanlar ≤ 7 gün eski | scrape_runs | Kaynak adaptörünü onar / yedek veri | Ataberk |
| RPO (kabul edilebilir veri kaybı) | ≤ 24 saat | Yedek zamanlaması | Yedek sıklığını artır | Ataberk |
| RTO (sistemi geri getirme süresi) | ≤ 4 saat (gerekirse başka bir ekip bilgisayarında) | DR tatbikatı | Otomasyonu artır | Ataberk |

## Rutin operasyonlar

| İşlem | Ayrıntı | Sıklık | Kontrol / çıktı | Sorumlu |
|---|---|---|---|---|
| İlan toplama + istatistik yenileme | Celery beat, 03:00; PC o saatte kapalıysa açılışta telafi | Günlük | scrape_runs başarılı; role_skill_stats güncel | Ataberk |
| Veri tabanı yedeği | pg_dump + restic, 02:00; PC kapalıysa açılışta | Günlük | restic snapshots; haftalık bütünlük kontrolü | Ataberk |
| Yedekten geri yükleme testi | Prova projesine (`careerai-staging`) son yedeği yükle | Aylık | Test raporu | Ataberk |
| Eğitim kaynağı link kontrolü | HTTP HEAD ile tüm linkler | Haftalık | Ölü link oranı < %2 | Ataberk |
| Bağımlılık ve imaj güvenlik taraması | Dependabot, Trivy | Haftalık | Kritik açık = 0 | Ataberk |
| Silinmiş hesapların kalıcı silinmesi ve saklama temizliği | Hesap ve analiz silme anında yapılır (#214); günlük iş eski kurala göre bekleyen (deleted_at dolu) kayıtları, süresi dolmuş oturum/bağlantı token'larını ve 180 günden eski audit_logs kayıtlarını siler (`backend/scripts/purge_deleted_users.py`) | Günlük | audit_logs kaydı; betiğin çıktısındaki sayılar | Anıl |
| Model kalite izleme | Düşük puanlı analizlerin incelenmesi, golden test | Haftalık | Ortalama puan ≥ 4,0 | Burak |
| İşletim sistemi güvenlik güncellemeleri | Windows Update (etkin saatler dışında) + Docker Desktop güncellemesi, aylık planlı yeniden başlatma; sunum haftası ertelenir | Aylık | Kesinti penceresi duyurusu | Ataberk |
| SSL sertifika ve tünel | Cloudflare edge sertifikası otomatik; tünel bağlantısı dış izleyiciyle | Otomatik | Cloudflare uyarı e-postası | Ataberk |

## Olay prosedürleri (runbook özeti)

Adım adım komutlar: `docs/runbook/operasyon.md` (deploy, geri dönüş, Ollama, disk, kuyruk, veri ihlali) ve `docs/runbook/felaket-kurtarma.md`.

| Olay | Belirti | Önem | Müdahale adımları | Sorumlu |
|---|---|---|---|---|
| Hatalı deploy | Smoke test başarısız / 5xx artışı | Kritik | 1) Önceki imaj etiketine dön (docker compose up -d ile TAG=<önceki>) 2) Migration geri alınacaksa alembic downgrade (önce yedek) 3) Ekibe bildir 4) Kök neden analizi | Ataberk |
| Ollama yanıt vermiyor | /health/ready → ollama: false; analizler zaman aşımında | Yüksek | 1) docker compose restart ollama 2) RAM kontrolü (docker stats; Görev Yöneticisi) 3) Model yüklü mü (ollama list) 4) Bu sürede sözlük tabanlı yedek akış devrede | Burak |
| Kuyruk birikmesi | Kuyruk derinliği > 50 iş veya bekleme > 10 dk | Yüksek | 1) Worker loglarını incele 2) Takılı görevleri iptal et 3) Kullanıcıya "yoğunluk" mesajı 4) Gerekirse analiz rate limit'ini geçici düşür | Anıl |
| Disk dolmak üzere | Disk > %80 uyarısı | Orta | 1) docker system prune (dikkatli) 2) Eski logları temizle 3) Eski imajları sil 4) Kullanılmayan Ollama modellerini ve büyük dosyaları sil | Ataberk |
| Veri tabanı bozulması / kaybı | Bağlantı hataları, tutarsız veri | Kritik | 1) Uygulamayı bakım moduna al 2) Son yedekten geri yükle (DR prosedürü) 3) Veri kaybı aralığını belirle 4) Kullanıcıları bilgilendir | Ataberk |
| Kişisel veri ihlali şüphesi | Yetkisiz erişim, logda PII, sızıntı bildirimi | Kritik | 1) Erişimi kes / sırları yenile 2) Etki analizi (hangi veri, kaç kişi) 3) Danışman ve üniversiteyi bilgilendir 4) 72 saat içinde KVK Kurulu'na bildirim 5) Etkilenen kullanıcılara bildirim | Burak |
| Scraping kaynağı engelledi | scrape_runs art arda failed / 403 | Düşük | 1) Kaynağı pasif yap (is_active=false) 2) Gecikmeyi artır 3) Diğer kaynaklar ve açık veri ile devam; engeli aşmaya çalışma | Ataberk |
| Sertifika / DNS / tünel sorunu | Tarayıcıda SSL hatası veya Cloudflare 1033/530 sayfası | Yüksek | 1) docker compose logs cloudflared 2) Cloudflare panelinde tünel ve DNS durumu 3) cloudflared'i yeniden başlat | Ataberk |
| PC kapandı / elektrik veya internet kesildi | Dış izleyici uyarısı; Cloudflare hata sayfası | Yüksek | 1) PC'yi aç, oturum aç (Docker Desktop konteynerleri başlatır) 2) docker compose ps: hepsi healthy mi 3) tünel bağlandı mı 4) kaçan yedek ve gece toplaması çalıştı mı (scrape_runs) 5) uzun sürecekse tanıtım sayfasına duyuru | Ataberk |
| Sunum sırasında dış erişim yok | Alan adı açılmıyor | Kritik | 1) Aynı PC'de 127.0.0.1 üzerinden sunuma devam (yerel demo, aynı veri) 2) Telefondan internet paylaşımı ile tüneli tekrar bağla 3) Sunumdan sonra kök neden | Ataberk |

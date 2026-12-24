# Proje retrospektifi ve v1.1 yol haritası (T-100)

> 21.12.2026'da repodaki kayıtlardan derlendi (`docs/kararlar.md`, görev dosyaları, `docs/go-live.md`, PR'lar), 24.12.2026'da kapatıldı (T-100). "Kayıtlardan" bölümleri olgudur. Ekip toplantısı yapılmadı; kayıtta olmayan bir görüş yazılmadı (`docs/sprint/sprint-ozetleri.md` ile aynı yöntem). Proje 28.12.2026'da biter (karar #52).

## 1. Plan ve gerçekleşen (kayıtlardan)

| Konu | Plan | Gerçekleşen | Kaynak |
|---|---|---|---|
| Canlıya çıkış (v1.0.0) | 18.01.2027 | 23.12.2026 14:15'te production'da (etiket `v1.0.0`, `9abe8f3`); Go/No-Go toplantı yerine PR ile verildi | karar #16, #52, #55; `docs/go-live.md` |
| Yakın izleme (hypercare) | 18–31.01.2027; karar #52 ile 25–28.12.2026 | Yapılmadı, görev iptal; sistem PC açık olduğu sürece çalışır | karar #41, #52, #56; T-097 |
| Beta / kullanıcı kabul testi | 28.12.2026 – 10.01.2027 | Yapılmadı; gerçek kullanıcıyla deneme yok (sınırlılık) | karar #53 |
| Mobil uygulama | Play Store kapalı test, sonra üretim | Mağazaya çıkmadı; emülatör ve cihaz denemesi de yapılmadı (kod main'de; tip denetimi, lint ve 23 birim testi temiz) | karar #46; T-061, T-062 |
| Masaüstü (Windows, macOS) | Kurulum dosyası ve otomatik güncelleme | 0.9.0, 0.9.1, 0.9.2 ve 1.0.0 (21.12.2026) yayımlandı. Kurulum dosyaları imzasız; macOS'ta otomatik güncelleme yok | karar #36; T-059, T-089; #316, #344; `docs/surum/v1.0.0.md` |
| E-posta (doğrulama, şifre sıfırlama) | Doğrulama ve sıfırlama e-postası (go-live #26) | v1.0'da gönderilmiyor; SMTP desteği kodda hazır | karar #51; #315; go-live #26 |
| TÜBİTAK 2209-A | Başvuru | Onaylanmadı, yürütülmez | karar #54 |
| Değerlendirme veri seti | 50 CV; tamamı en az bir kişi elle, 20'si çift etiketli (F1 ≥ 0,85) | 50 sentetik CV; etiketleri Claude üretti, 8'i ekipçe kontrol edildi | karar #20, #43; T-019 |

## 2. Ölçülenler (kayıtlardan)

- **Birleşen PR (24.10 – 21.12.2026):** 295 (Anıl 104, Ataberk 95, Burak 69, Dependabot 27).
- **Arka uç:** 301 otomatik test, kod kapsamı %97,95 (21.12.2026, main 9c5c552, yerelde Docker ile). CI'da arka ucu değiştiren her PR'da ve main'e her birleştirmede çalışır (`infra/ci.md`).
- **Yük testi (08.12.2026, prova ortamı, 30 dk; `tests/yuk/README.md`):** API yanıt süresi p95 80,5 ms (hedef < 300 ms). Analiz işleme süresi 160 sn ile go-live #32 hedefini (p95 < 120 sn) tutmadı; 16.12 düzeltmesinden sonra production'daki tek analizde `total_s` 93,1 sn (23.12.2026, duman testi; tek ölçümden p95 çıkmaz) (`docs/go-live.md` #32).
- **Erişilebilirlik:** axe-core 4.14.1, WCAG 2.x A/AA, açık ve koyu tema, web ve yasal site: 42 taramada ihlal yok (21.12.2026, `docs/go-live.md` kod dondurma güncellemesi).
- **Güvenlik:** sızma testinde bulunan açıklar düzeltildi (`ai/eval/sizma-testi.md`, T-073; 3'ü 06.12, süzgeç zincirleri 10.12); OWASP ZAP baseline sonucu kayıtta yok; haftalık bağımlılık ve imaj taraması (Dependabot, pip-audit, npm audit, Trivy).

## 3. Yaşanan sorunlar (kayıtlardan)

| Olay | Etkisi | Ne yapıldı | Kaynak |
|---|---|---|---|
| Aylık GitHub Actions kotası (3.000 dk) 17.11.2026'da doldu, CI durdu; CI çalışmadan birleşen iki PR main'i bozdu | Main'den derlenen API imajı açılmadı, Backend CI kırmızıya döndü | #128 (18.11) ve #134 (19.11) ile düzeltildi; CI artık sadece değişen modülü çalıştırıyor | #107, #86 → #128, #134; `infra/ci.md` |
| Takvim 18.01.2027'den 25.12.2026'ya çekildi | Beta, hypercare'in büyük kısmı ve son sprintler düştü; kalan dört günlük izleme de karar #56 ile iptal | Kod dondurma, Go/No-Go ve sürüm aynı haftaya sığdırıldı | karar #52, #53, #56 |
| Üretimde test hesabı açılmadı | Go-live #9, #10, #11, #38 yalnızca yerel otomatik testlerle kanıtlandı | Kabul edilen risk olarak Go/No-Go'ya | `docs/go-live.md` (21.12.2026) |
| Yedek imajındaki restic'te Go açıkları (21.12.2026 taraması) | Zamanlanmış Güvenlik taraması kırmızı (go-live #8) | Süreli Trivy istisnası alındı (bitiş 2027-01-31), Go/No-Go'da kabul edilen risk | #349; `docs/go-live.md` (21.12.2026, Go/No-Go) |
| Yedek yolla üretilen analiz sonucu önbelleğe giriyor | Tekrar analizde aynı yedek sonuç gelebilir | `analyses.degraded` hazırlığı v1.1'e bırakıldı; sürüm notunda sınırlama | #297; `docs/surum/v1.1-adaylari.md` madde 16 |

## 4. Ekip toplantısı

Toplantı yapılmadı; retrospektif 24.12.2026'da toplantısız kapatıldı. Ekipten görüşler #375'te soruldu (24.12.2026), kapanışa kadar cevap gelmedi; kayıtta olmayan bir görüş buraya yazılmadı. Ne iyi ve ne kötü gittiği §1–3'teki kayıtlardan okunur.

## 5. v1.1 yol haritası

Proje 28.12.2026'da biter (karar #52); v1.1 sonraki çalışmalara devredilen bir listedir ve bir destek programına bağlı değildir (karar #54). Kapsam ve öncelik ekipçe seçilmedi: aşağıdaki dört kalem T-100'ün kabul kriterinden gelir, sıra öncelik değildir. Adayların tamamı kaynaklarıyla [`docs/surum/v1.1-adaylari.md`](../surum/v1.1-adaylari.md)'de.

| Madde | Sahip (aday listesinden) | Kaynak |
|---|---|---|
| iOS sürümü (TestFlight, sonra App Store) | Burak | aday 1; karar #3; T-077 |
| LinkedIn PDF dışa aktarımını CV olarak içe aktarma | Burak (ayrıştırma), Anıl (yükleme akışı) | aday 2 |
| Mülakat soruları / mülakat hazırlığı | Burak, Anıl | aday 3 |
| Öğrenme ilerleme takibi | Anıl (backend, web), Ataberk (şema) | aday 4 |

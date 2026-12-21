# Proje retrospektifi ve v1.1 yol haritası (T-100)

> **TASLAK:** 21.12.2026'da repodaki kayıtlardan derlendi (`docs/kararlar.md`, görev dosyaları, `docs/go-live.md`, PR'lar). "Kayıtlardan" bölümleri olgudur; "Ekip toplantısı" bölümü toplantıda katılanlarca doldurulur, kayıtta olmayan bir görüş yazılmaz (`docs/sprint/sprint-ozetleri.md` ile aynı yöntem). Proje 28.12.2026'da biter (karar #52).

## 1. Plan ve gerçekleşen (kayıtlardan)

| Konu | Plan | Gerçekleşen | Kaynak |
|---|---|---|---|
| Canlıya çıkış (v1.0.0) | 18.01.2027 | 25.12.2026; kod dondurma 22.12, Go/No-Go 24.12 | karar #16, #52 |
| Beta / kullanıcı kabul testi | 28.12.2026 – 10.01.2027 | Yapılmadı; kullanılabilirlik yalnızca ekip içinde denendi | karar #53 |
| Mobil uygulama | Play Store kapalı test, sonra üretim | Mağazaya çıkmadı; emülatör ve cihaz denemesi de yapılmadı (kod, tip denetimi, lint ve 23 birim testi temiz) | karar #46; T-061, T-062 |
| Masaüstü (Windows, macOS) | Kurulum dosyası ve otomatik güncelleme | 0.9.0, 0.9.1, 0.9.2 yayımlandı; 1.0.0 main'den derleniyor. Kurulum dosyaları imzasız; macOS'ta otomatik güncelleme yok | karar #36; T-059, T-089 |
| E-posta (doğrulama, şifre sıfırlama) | Var | v1.0'da gönderilmiyor; SMTP desteği kodda hazır | karar #48, #51; #315 |
| TÜBİTAK 2209-A | Başvuru | Onaylanmadı, yürütülmez | karar #54 |
| Değerlendirme veri seti | 50 CV, çift etiketleme | 50 sentetik CV; etiketleri Claude üretti, 8'i ekipçe kontrol edildi | karar #20, #43; T-019 |

## 2. Ölçülenler (kayıtlardan)

- **Birleşen PR (24.10 – 21.12.2026):** 295 (Anıl 104, Ataberk 95, Burak 69, Dependabot 27).
- **Arka uç:** 301 otomatik test, kod kapsamı %97,95 (21.12.2026, main 9c5c552); her PR'da ve main'e her birleştirmede CI'da.
- **Yük testi:** API yanıt süresi p95 80,5 ms (analiz hariç; `tests/yuk/README.md`).
- **Erişilebilirlik:** axe-core 4.14.1, WCAG 2.x A/AA, açık ve koyu tema, web ve yasal site: 42 taramada ihlal yok (21.12.2026, `docs/go-live.md` kod dondurma güncellemesi).
- **Güvenlik:** sızma testinde 3 bulgu düzeltildi (`ai/eval/sizma-testi.md`, T-073); haftalık bağımlılık ve imaj taraması (Dependabot, pip-audit, npm audit, Trivy).

## 3. Yaşanan sorunlar (kayıtlardan)

| Olay | Etkisi | Ne yapıldı | Kaynak |
|---|---|---|---|
| Repo özel olunca GitHub Actions ödeme sınırına takıldı (17–18.11.2026); CI çalışmadan birleşen iki PR main'i bozdu | Main'den derlenen API imajı açılmadı, Backend CI kırmızıya döndü | Ertesi gün düzeltildi; repo bir süre herkese açık tutuldu | #107, #86 → #128, #134 |
| Takvim 18.01.2027'den 25.12.2026'ya çekildi | Beta, hypercare'in büyük kısmı ve son sprintler düştü | Kod dondurma, Go/No-Go ve sürüm aynı haftaya sığdırıldı | karar #52, #53 |
| Üretimde test hesabı açılmadı | Go-live #9, #10, #11, #38 yalnızca yerel otomatik testlerle kanıtlandı | Kabul edilen risk olarak Go/No-Go'ya | `docs/go-live.md` (21.12.2026) |
| Yedek imajındaki restic'te yeni Go açıkları (21.12.2026) | Zamanlanmış Güvenlik taraması kırmızı (go-live #8) | Süreli istisna veya gerekçeli kabul (Ataberk) | `docs/go-live.md` (21.12.2026) |
| Yedek yolla üretilen analiz sonucu önbelleğe giriyor | Tekrar analizde aynı yedek sonuç gelebilir | `analyses.degraded` hazırlığı v1.1'e bırakıldı; sürüm notunda sınırlama | #297; `docs/surum/v1.1-adaylari.md` madde 16 |

## 4. Ekip toplantısı (katılanlar doldurur)

| | Notlar |
|---|---|
| İyi giden | … |
| Kötü giden | … |
| Bir dahaki projede değiştirilecek | … |

Tarih ve katılanlar: …

## 5. v1.1 yol haritası

Adayların tamamı kaynaklarıyla [`docs/surum/v1.1-adaylari.md`](../surum/v1.1-adaylari.md)'de. Proje 28.12.2026'da bittiği için (karar #52) v1.1 bir taahhüt değil, sonraki çalışmalara devredilen listedir; kapsam ve öncelik toplantıda seçilirse buraya yazılır.

| Öncelik | Madde | Sahip |
|---|---|---|
| … | … | … |

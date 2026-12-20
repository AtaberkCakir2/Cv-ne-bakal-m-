# Gold kontrol listesi (T-019)

Model çıktısı: `eval/results/2026-12-17-seviye-kisa.jsonl`. Kontrol adımları: `ai/eval/README.md` → Kontrol. Liste sadece model ile gold'un ayrıldığı yerleri gösterir; CV'yi baştan oku.

## syn-014 (tr, single_column, metinli, intern)

PDF: `dataset/synthetic/syn-014.pdf` · gold: `dataset/gold/syn-014.json` (17 yetkinlik, hakem claude)

**Model buldu, gold'da yok (2):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Linux komut satırı | `Yetenekler › Git, GitHub, Linux komut satırı` |
| OpenAPI | `Projeler › Yurt Yemekhane Rezervasyon Servisi · Dönem projesi · 3 kişilik ekip › API dokümantasyonunu Swagger ile hazırladım.` |

**Gold'da var, model bulmadı (1):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Swagger UI | — (adıyla geçmiyor) |

**Seviyesi farklı (1):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| REST API | beginner | unknown | `Hakkımda › Sunucu tarafı geliştirmeye ilgi duyan, yaz stajı arayan bir öğrenciyim. Okul projelerinde Java ve Spring Boot ile REST servisleri yazdım. Bu yıl Go …` |

## syn-008 (tr, multi_column, metinli, experienced)

PDF: `dataset/synthetic/syn-008.pdf` · gold: `dataset/gold/syn-008.json` (22 yetkinlik, hakem claude)

**Model buldu, gold'da yok (0):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|

**Gold'da var, model bulmadı (2):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| ?SHAP | `Deneyim › Junior Data Scientist — Finans Lab (örnek) · Eylül 2023 – Aralık 2023 › Kredi başvurularında dolandırıcılık tespiti için XGBoost modeli; SHAP ile açı…` |
| ?Zaman Serisi Analizi | — (adıyla geçmiyor) |

**Seviyesi farklı (6):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| A/B Testi | intermediate | advanced | `İstatistik › A/B testi` |
| Apache Airflow | intermediate | advanced | `Deneyim › Veri Bilimci — Ornek Market Zinciri · Ocak 2024 – halen › Airflow ile günlük model yeniden eğitim hattı kurdum; modeller MLflow ile sürümleniyor.` |
| İstatistik | unknown | beginner | `İstatistik › Hipotez testleri`<br>`İstatistik › A/B testi`<br>`İstatistik › Zaman serisi (ARIMA, Prophet)` |
| LightGBM | intermediate | advanced | `Yetkinlikler › XGBoost, LightGBM`<br>`Deneyim › Veri Bilimci — Ornek Market Zinciri · Ocak 2024 – halen › Mağaza bazında haftalık talep tahmini modeli (LightGBM); MAPE %18'den %11'e indi.` |
| Makine Öğrenmesi | advanced | unknown | `Özet › 3 yıldır perakende ve fintech alanlarında makine öğrenmesi modelleri geliştirip canlıya alıyorum. Talep tahmini ve müşteri kaybı (churn) modellerinde de…` |
| MLflow | intermediate | advanced | `Deneyim › Veri Bilimci — Ornek Market Zinciri · Ocak 2024 – halen › Airflow ile günlük model yeniden eğitim hattı kurdum; modeller MLflow ile sürümleniyor.` |

## syn-029 (en, single_column, metinli, experienced)

PDF: `dataset/synthetic/syn-029.pdf` · gold: `dataset/gold/syn-029.json` (20 yetkinlik, hakem claude)

**Model buldu, gold'da yok (3):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Coroutines | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Implemented offline-first sync with Room, WorkManager and Kotlin Coroutines/Flow.`<br>`Skills › Coroutines, Flow, Retrofit, OkHttp` |
| Flow | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Implemented offline-first sync with Room, WorkManager and Kotlin Coroutines/Flow.`<br>`Skills › Coroutines, Flow, Retrofit, OkHttp` |
| Test Otomasyonu | `Summary › Android developer with 4 years of experience in e-commerce and telecom apps. Strong in Kotlin, Jetpack Compose and clean architecture; experienced wi…` |

**Gold'da var, model bulmadı (3):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Kod İnceleme | — (adıyla geçmiyor) |
| ?Kotlin Coroutines | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Implemented offline-first sync with Room, WorkManager and Kotlin Coroutines/Flow.` |
| ?MVVM | `Experience › Mobile Developer — Sample Retail (sample) · Jan 2022 – Feb 2024 › Developed shopping app features in Kotlin with MVVM and Retrofit.` |

**Seviyesi farklı (6):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Android SDK | unknown | intermediate | `Skills › Android SDK, Jetpack Compose, Room, WorkManager, Hilt` |
| ?Hilt | intermediate | advanced | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Introduced Hilt for dependency injection and raised unit test coverage to 70%.`<br>`Skills › Android SDK, Jetpack Compose, Room, WorkManager, Hilt` |
| Java | unknown | intermediate | `Skills › Kotlin, Java` |
| ?Retrofit | intermediate | advanced | `Experience › Mobile Developer — Sample Retail (sample) · Jan 2022 – Feb 2024 › Developed shopping app features in Kotlin with MVVM and Retrofit.`<br>`Skills › Coroutines, Flow, Retrofit, OkHttp` |
| ?Room | intermediate | advanced | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Implemented offline-first sync with Room, WorkManager and Kotlin Coroutines/Flow.`<br>`Skills › Android SDK, Jetpack Compose, Room, WorkManager, Hilt` |
| ?WorkManager | intermediate | advanced | `Experience › Android Developer — Example Telecom · Mar 2024 – present › Implemented offline-first sync with Room, WorkManager and Kotlin Coroutines/Flow.`<br>`Skills › Android SDK, Jetpack Compose, Room, WorkManager, Hilt` |

## syn-047 (en, multi_column, metinli, experienced)

PDF: `dataset/synthetic/syn-047.pdf` · gold: `dataset/gold/syn-047.json` (15 yetkinlik, hakem claude)

**Model buldu, gold'da yok (6):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| AppSec | `Expertise › AppSec / SDLC`<br>`Experience › Senior AppSec Engineer — Example Payments · Feb 2022 – present`<br>`Experience › Senior AppSec Engineer — Example Payments · Feb 2022 – present › Built a security champions program across 12 teams.` |
| Burp Suite Pro | `Tools › Burp Suite Pro` |
| Cloud security | `Expertise › Cloud security (AWS)`<br>`Summary › Security engineer with 7 years of experience in application security and cloud security for fintech companies. I embed security into the development …` |
| OWASP | `Tools › OWASP ZAP` |
| SDLC | `Expertise › AppSec / SDLC` |
| Vault | `Tools › Vault` |

**Gold'da var, model bulmadı (3):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| CI/CD | — (adıyla geçmiyor) |
| HashiCorp Vault | — (adıyla geçmiyor) |
| Siber Güvenlik | — (adıyla geçmiyor) |

**Seviyesi farklı (4):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| AWS | unknown | advanced | `Expertise › Cloud security (AWS)`<br>`Certs › AWS Security Specialty` |
| AWS IAM | unknown | advanced | `Expertise › IAM` |
| ?DAST | unknown | advanced | `Expertise › SAST / DAST` |
| ?SAST | unknown | advanced | `Expertise › SAST / DAST` |

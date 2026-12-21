# Gold kontrol listesi (T-019)

Model çıktısı: `eval/results/2026-12-05-llama3.1-8b-v3-ocr.jsonl`. Kontrol adımları: `ai/eval/README.md` → Kontrol. Liste sadece model ile gold'un ayrıldığı yerleri gösterir; CV'yi baştan oku.

## syn-007 (tr, single_column, metinli, new_grad)

PDF: `dataset/synthetic/syn-007.pdf` · gold: `dataset/gold/syn-007.json` (17 yetkinlik, hakem claude)

**Model buldu, gold'da yok (2):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Swift | `Hakkımda › Kotlin ve Flutter ile Android uygulamaları geliştiriyorum. Mezuniyet projemde çevrimdışı çalışan bir not uygulaması yazdım. iOS tarafını da öğrenmek…` |
| UI/UX Tasarım | `Yetenekler › UI tasarımı için Figma (temel)` |

**Gold'da var, model bulmadı (3):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Liderlik | `Gönüllü Çalışma › Google Developer Student Club — Mobil ekip lideri · 2024 – 2025`<br>`Gönüllü Çalışma › Google Developer Student Club — Mobil ekip lideri · 2024 – 2025 › 12 kişilik ekiple Flutter atölyeleri düzenledim; sunum ve iletişim becerile…` |
| MVVM | `Projeler › NotDefteri+ (bitirme projesi) › Kotlin, Jetpack Compose ve Room veritabanı; MVVM mimarisi.` |
| Sunum Becerisi | — (adıyla geçmiyor) |

**Seviyesi farklı (5):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Android Studio | beginner | unknown | `Eğitim › Bilgisayar Mühendisliği, Lisans · 2022 – 2026 › Mobil Programlama dersinde Android Studio ile 3 uygulama geliştirdim.` |
| Firebase | beginner | unknown | `Projeler › NotDefteri+ (bitirme projesi) › Firebase Authentication ile giriş, Firestore ile senkronizasyon.`<br>`Yetenekler › Firebase, REST, Git` |
| Jetpack Compose | beginner | unknown | `Projeler › NotDefteri+ (bitirme projesi) › Kotlin, Jetpack Compose ve Room veritabanı; MVVM mimarisi.`<br>`Yetenekler › Android SDK, Jetpack Compose, Room` |
| REST API | beginner | unknown | `Projeler › Hava Durumu Uygulaması › Flutter (Dart) ile iOS ve Android için tek kod tabanı; REST API'den veri çekme, Provider ile durum yönetimi.` |
| ?Room | beginner | unknown | `Projeler › NotDefteri+ (bitirme projesi) › Kotlin, Jetpack Compose ve Room veritabanı; MVVM mimarisi.`<br>`Yetenekler › Android SDK, Jetpack Compose, Room` |

## syn-011 (tr, multi_column, metinli, experienced)

PDF: `dataset/synthetic/syn-011.pdf` · gold: `dataset/gold/syn-011.json` (19 yetkinlik, hakem claude)

**Model buldu, gold'da yok (5):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Doğal dil işleme (NLP) | `Alanlar › Doğal dil işleme (NLP)` |
| Gözlemlenebilirlik | — (adıyla geçmiyor) |
| LLM ince ayarı (LoRA) | `Alanlar › LLM ince ayarı (LoRA)` |
| Makine Öğrenmesi | `Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen`<br>`Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen › BERTurk tabanlı müşteri şikâyeti sınıflandırma modeli; F1 0,87 → 0,93.`<br>`Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen › Modelleri FastAPI + Docker ile servis ettim; Kubernetes'te otomatik ölçekleme.` |
| Üretken Yapay Zeka | `Alanlar › LLM ince ayarı (LoRA)` |

**Gold'da var, model bulmadı (3):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| ?LoRA | `Alanlar › LLM ince ayarı (LoRA)`<br>`Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen › Llama tabanlı bir modeli LoRA ile ince ayarladım; vLLM ile sunum maliyetini %35 düşürdük.` |
| MLOps | `Beceriler › MLOps: MLflow, DVC` |
| vLLM | `Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen › Llama tabanlı bir modeli LoRA ile ince ayarladım; vLLM ile sunum maliyetini %35 düşürdük.` |

**Seviyesi farklı (9):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| AWS SageMaker | unknown | advanced | `Beceriler › AWS SageMaker` |
| Bilgisayarlı Görü | intermediate | unknown | `Alanlar › Bilgisayarlı görü` |
| Docker | advanced | beginner | `Beceriler › Docker, k8s (temel)`<br>`Deneyim › ML Engineer — Ornek Yapay Zeka Ltd. · 2023 – halen › Modelleri FastAPI + Docker ile servis ettim; Kubernetes'te otomatik ölçekleme.` |
| Doğal Dil İşleme | advanced | unknown | `Alanlar › Doğal dil işleme (NLP)` |
| Hugging Face Transformers | unknown | advanced | `Beceriler › Hugging Face Transformers` |
| Keras | unknown | advanced | `Beceriler › PyTorch, TensorFlow/Keras` |
| OpenCV | intermediate | unknown | `Deneyim › Araştırma Asistanı — Üniversite Yapay Zeka Laboratuvarı · 2021 – 2023 › OpenCV ve PyTorch ile tarım görüntülerinde hastalık tespiti (CNN).` |
| Python | advanced | intermediate | `Beceriler › Python (5 yıl)` |
| TensorFlow | unknown | advanced | `Beceriler › PyTorch, TensorFlow/Keras` |

## syn-023 (en, single_column, metinli, new_grad)

PDF: `dataset/synthetic/syn-023.pdf` · gold: `dataset/gold/syn-023.json` (17 yetkinlik, hakem claude)

**Model buldu, gold'da yok (1):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Microsoft Excel | `Internship › Software Intern — Sample Logistics (sample) · Summer 2025 · 2 months › Added filtering and export-to-Excel features to an internal Vue.js dashboar…` |

**Gold'da var, model bulmadı (0):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|

**Seviyesi farklı (12):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Docker | beginner | intermediate | `Projects › Graduation project: Clinic Appointment System · 2025 – 2026 › Containerised with Docker Compose for the jury demo.`<br>`Skills › PostgreSQL, Prisma, Docker` |
| JavaScript | unknown | intermediate | `Skills › TypeScript, JavaScript, Java, PHP (basic), SQL` |
| Next.js | beginner | intermediate | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Next.js front end with TypeScript; API routes backed by PostgreSQL via Pris…`<br>`Skills › React, Next.js, Vue.js, Spring Boot, Laravel` |
| OAuth | beginner | unknown | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Authentication with OAuth (Google sign-in) and email magic links.` |
| PostgreSQL | beginner | intermediate | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Next.js front end with TypeScript; API routes backed by PostgreSQL via Pris…`<br>`Skills › PostgreSQL, Prisma, Docker` |
| Prisma | beginner | intermediate | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Next.js front end with TypeScript; API routes backed by PostgreSQL via Pris…`<br>`Skills › PostgreSQL, Prisma, Docker` |
| React | beginner | intermediate | `Projects › Graduation project: Clinic Appointment System · 2025 – 2026 › Spring Boot REST API and a React client; role-based access for doctors and patients.`<br>`Skills › React, Next.js, Vue.js, Spring Boot, Laravel` |
| REST API | beginner | unknown | `Projects › Graduation project: Clinic Appointment System · 2025 – 2026 › Spring Boot REST API and a React client; role-based access for doctors and patients.` |
| Spring Boot | beginner | intermediate | `Projects › Graduation project: Clinic Appointment System · 2025 – 2026 › Spring Boot REST API and a React client; role-based access for doctors and patients.`<br>`Skills › React, Next.js, Vue.js, Spring Boot, Laravel` |
| TypeScript | beginner | intermediate | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Next.js front end with TypeScript; API routes backed by PostgreSQL via Pris…`<br>`Skills › TypeScript, JavaScript, Java, PHP (basic), SQL` |
| Vercel | beginner | unknown | `Projects › SplitBill — expense sharing app · 2026 · live at splitbill.example.com › Deployed on Vercel; database on a managed Postgres service.` |
| Vue.js | beginner | intermediate | `Internship › Software Intern — Sample Logistics (sample) · Summer 2025 · 2 months › Added filtering and export-to-Excel features to an internal Vue.js dashboar…`<br>`Skills › React, Next.js, Vue.js, Spring Boot, Laravel` |

## syn-040 (en, single_column, taranmış, new_grad)

PDF: `dataset/synthetic/syn-040.pdf` · gold: `dataset/gold/syn-040.json` (14 yetkinlik, hakem claude)

**Model buldu, gold'da yok (2):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Exploratory testing | `Skills › Manual testing, test case design, exploratory testing` |
| Test case design | `Skills › Manual testing, test case design, exploratory testing` |

**Gold'da var, model bulmadı (1):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| CI/CD | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…` |

**Seviyesi farklı (11):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Agile | unknown | intermediate | `Skills › Jira, Agile` |
| Cypress | beginner | advanced | `Experience › QA Intern — Sample Travel (sample) · Jul 2025 – Sep 2025 › Automated login and search scenarios with Cypress and JavaScript.`<br>`Skills › Cypress, Selenium, pytest` |
| GitHub Actions | beginner | unknown | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…` |
| JavaScript | beginner | unknown | `Experience › QA Intern — Sample Travel (sample) · Jul 2025 – Sep 2025 › Automated login and search scenarios with Cypress and JavaScript.` |
| Jira | beginner | intermediate | `Experience › QA Intern — Sample Travel (sample) · Jul 2025 – Sep 2025 › Reported 70+ bugs in Jira with clear reproduction steps.`<br>`Skills › Jira, Agile` |
| Postman | beginner | intermediate | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…`<br>`Skills › Postman, SQL (basic)` |
| pytest | beginner | advanced | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…`<br>`Skills › Cypress, Selenium, pytest` |
| Python | beginner | unknown | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…` |
| Selenium | beginner | advanced | `Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…`<br>`Skills › Cypress, Selenium, pytest` |
| Test Otomasyonu | beginner | unknown | `Profile › Detail-oriented graduate with a passion for software quality. Completed a QA internship and a test automation bootcamp. Comfortable with manual testi…`<br>`Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks`<br>`Training › Test Automation Bootcamp — Example Academy · 2026 · 12 weeks › Selenium with Python, pytest, API testing with Postman, basics of CI with GitHub Acti…` |
| Yazılım Testi | beginner | intermediate | `Profile › Detail-oriented graduate with a passion for software quality. Completed a QA internship and a test automation bootcamp. Comfortable with manual testi…`<br>`Experience › QA Intern — Sample Travel (sample) · Jul 2025 – Sep 2025`<br>`Experience › QA Intern — Sample Travel (sample) · Jul 2025 – Sep 2025 › Executed regression and smoke tests for the booking website.` |

## Kontrol kararları (21.12.2026)

Karşılaştırmayı Claude kılavuza göre yaptı, düzeltmeleri Anıl onayladı. CV'ler insan tarafından okunmadığı için gold'da `adjudicator: claude` kaldı; bu 4 CV insan kontrolü oranına sayılmaz (oran 8/50).

- **syn-007:** + UI/UX Tasarım (beginner; "UI tasarımı için Figma (temel)", "(temel)" iki öğeye birden bağlandı), + ?Provider (beginner; ?Room emsali); Android SDK unknown → beginner ("android" eş anlamlı, Ataberk'in syn-029 emsali). "Gönüllü Çalışma" bölümündeki GDSC mobil ekip liderliği iş sayıldı: Sunum Becerisi ve İletişim → intermediate (aynı görevdeki Liderlik ve syn-024 emsali).
- **syn-011:** PyTorch advanced → intermediate (sadece 2021–2023 araştırma asistanlığında geçiyor). + Üretken Yapay Zeka (advanced; Alanlar'da "LLM ince ayarı (LoRA)", 2023 – halen işte Llama'yı LoRA ile ince ayar). Unvandaki "Makine Öğrenmesi Mühendisi" tek başına etiket verilmedi (syn-042, syn-044 emsali).
- **syn-023:** + Veri Modelleme (unknown; "database design", taksonomide Türkçesi "veritabanı tasarımı" eş anlamlı; İngilizcesi sözlükte yok).
- **syn-040:** düzeltme yok.

Diğer CV'ler için notlar: syn-042'de "yerel bir LLM ile soru-cevap sistemi (RAG)" için Üretken Yapay Zeka eksik görünüyor (Burak). syn-026'da Android SDK syn-007 ile aynı örüntüde unknown kalmış (Ataberk). `scraper/taxonomy/skills.csv`'ye "database design" eş anlamlısı önerilir (Ataberk).

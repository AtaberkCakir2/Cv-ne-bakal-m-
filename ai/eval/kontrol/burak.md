# Gold kontrol listesi (T-019)

Model çıktısı: `eval/results/2026-12-05-llama3.1-8b-v3-ocr.jsonl`. Kontrol adımları: `ai/eval/README.md` → Kontrol. Liste sadece model ile gold'un ayrıldığı yerleri gösterir; CV'yi baştan oku.

## syn-004 (tr, single_column, metinli, new_grad)

PDF: `dataset/synthetic/syn-004.pdf` · gold: `dataset/gold/syn-004.json` (20 yetkinlik, hakem claude)

**Model buldu, gold'da yok (1):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Algoritmalar ve Veri Yapıları | `Projeler › Ders projesi: Veri Yapıları`<br>`Projeler › Ders projesi: Veri Yapıları › C dili ile bağlı liste ve ikili arama ağacı uygulamaları.` |

**Gold'da var, model bulmadı (2):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| CI/CD | — (adıyla geçmiyor) |
| Unit Testing | — (adıyla geçmiyor) |

**Seviyesi farklı (12):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| C | beginner | unknown | `Projeler › Ders projesi: Veri Yapıları › C dili ile bağlı liste ve ikili arama ağacı uygulamaları.` |
| Django | beginner | unknown | `Eğitim › Bilgisayar Mühendisliği, Lisans · 2022 – 2026 · GNO 3,21/4 › Bitirme projesi: Django REST Framework ve PostgreSQL ile kampüs etkinlik yönetim sistemi.`<br>`Yetenekler › Django, FastAPI, Spring Boot` |
| Docker | beginner | unknown | `Staj › Stajyer Yazılım Geliştirici — Ornek Lojistik A.Ş. · Temmuz 2025 – Eylül 2025 › Servisleri Docker compose ile lokalde ayağa kaldırdım; CI tarafında Jenki…`<br>`Yetenekler › Git, Linux, Docker` |
| FastAPI | beginner | unknown | `Projeler › Kişisel finans API'si › FastAPI + SQLAlchemy ile yazdım, JWT ile kimlik doğrulama ekledim. Redis'i önbellek olarak kullandım.`<br>`Yetenekler › Django, FastAPI, Spring Boot` |
| Jenkins | beginner | unknown | `Staj › Stajyer Yazılım Geliştirici — Ornek Lojistik A.Ş. · Temmuz 2025 – Eylül 2025 › Servisleri Docker compose ile lokalde ayağa kaldırdım; CI tarafında Jenki…` |
| JUnit | beginner | unknown | `Staj › Stajyer Yazılım Geliştirici — Ornek Lojistik A.Ş. · Temmuz 2025 – Eylül 2025 › Servisleri Docker compose ile lokalde ayağa kaldırdım; CI tarafında Jenki…` |
| JWT | beginner | unknown | `Projeler › Kişisel finans API'si › FastAPI + SQLAlchemy ile yazdım, JWT ile kimlik doğrulama ekledim. Redis'i önbellek olarak kullandım.` |
| PostgreSQL | beginner | unknown | `Eğitim › Bilgisayar Mühendisliği, Lisans · 2022 – 2026 · GNO 3,21/4 › Bitirme projesi: Django REST Framework ve PostgreSQL ile kampüs etkinlik yönetim sistemi.`<br>`Yetenekler › PostgreSQL, Redis` |
| Redis | beginner | unknown | `Projeler › Kişisel finans API'si › FastAPI + SQLAlchemy ile yazdım, JWT ile kimlik doğrulama ekledim. Redis'i önbellek olarak kullandım.`<br>`Yetenekler › PostgreSQL, Redis` |
| REST API | beginner | unknown | `Hakkımda › Ege bölgesinde bir üniversitenin Bilgisayar Mühendisliği bölümünden 2026'da mezun oldum. Ölçeklenebilir REST servisleri yazmayı seviyorum; ileride G…` |
| Spring Boot | beginner | unknown | `Staj › Stajyer Yazılım Geliştirici — Ornek Lojistik A.Ş. · Temmuz 2025 – Eylül 2025 › Spring Boot ile sipariş takip servisine yeni uç noktalar ekledim (Java 17…`<br>`Yetenekler › Django, FastAPI, Spring Boot` |
| SQLAlchemy | beginner | unknown | `Projeler › Kişisel finans API'si › FastAPI + SQLAlchemy ile yazdım, JWT ile kimlik doğrulama ekledim. Redis'i önbellek olarak kullandım.` |

## syn-016 (en, single_column, metinli, experienced)

PDF: `dataset/synthetic/syn-016.pdf` · gold: `dataset/gold/syn-016.json` (28 yetkinlik, hakem claude)

**Model buldu, gold'da yok (1):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Express | `Experience › Software Developer — Example Commerce · Jul 2021 – Jan 2023 › Built order and inventory endpoints with Node.js (Express) and MongoDB.`<br>`Skills › Frameworks: FastAPI, Django, Express` |

**Gold'da var, model bulmadı (1):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Express.js | — (adıyla geçmiyor) |

**Seviyesi farklı (13):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Amazon ECS | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Deployed services on AWS ECS with Docker; infrastructure described in CloudFormati…`<br>`Skills › Infra: Docker, AWS (ECS, S3, RDS), GitHub Actions` |
| AWS | advanced | unknown | `Summary › Backend engineer with 4 years of experience building APIs for SaaS products. Comfortable with Python and Node.js, cloud deployments on AWS and writin…`<br>`Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Deployed services on AWS ECS with Docker; infrastructure described in CloudFormati…`<br>`Skills › Infra: Docker, AWS (ECS, S3, RDS), GitHub Actions` |
| AWS CloudFormation | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Deployed services on AWS ECS with Docker; infrastructure described in CloudFormati…` |
| Celery | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Moved background jobs from cron scripts to Celery with RabbitMQ; cut failed jobs b…` |
| Docker | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Deployed services on AWS ECS with Docker; infrastructure described in CloudFormati…`<br>`Skills › Infra: Docker, AWS (ECS, S3, RDS), GitHub Actions` |
| GraphQL | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Designed and maintained REST and GraphQL APIs in Python (FastAPI) serving 40k dail…` |
| Kod İnceleme | intermediate | unknown | `Experience › Software Developer — Example Commerce · Jul 2021 – Jan 2023 › Participated in weekly code reviews and on-call rotation.`<br>`Skills › Practices: TDD, code review, Agile/Scrum` |
| MongoDB | intermediate | unknown | `Experience › Software Developer — Example Commerce · Jul 2021 – Jan 2023 › Built order and inventory endpoints with Node.js (Express) and MongoDB.`<br>`Skills › Data: PostgreSQL, MongoDB, Redis` |
| Node.js | intermediate | unknown | `Summary › Backend engineer with 4 years of experience building APIs for SaaS products. Comfortable with Python and Node.js, cloud deployments on AWS and writin…`<br>`Experience › Software Developer — Example Commerce · Jul 2021 – Jan 2023 › Built order and inventory endpoints with Node.js (Express) and MongoDB.`<br>`Skills › Languages: Python (4 yrs), JavaScript/Node.js (2 yrs), SQL` |
| PostgreSQL | intermediate | unknown | `Experience › Software Developer — Example Commerce · Jul 2021 – Jan 2023 › Wrote SQL reports for the finance team on a PostgreSQL read replica.`<br>`Skills › Data: PostgreSQL, MongoDB, Redis` |
| pytest | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Introduced contract tests with pytest and improved test coverage from 45% to 85%.` |
| RabbitMQ | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Moved background jobs from cron scripts to Celery with RabbitMQ; cut failed jobs b…` |
| REST API | advanced | unknown | `Experience › Backend Engineer — Sample Analytics Ltd. · Feb 2023 – present › Designed and maintained REST and GraphQL APIs in Python (FastAPI) serving 40k dail…` |

## syn-019 (tr, multi_column, metinli, experienced)

PDF: `dataset/synthetic/syn-019.pdf` · gold: `dataset/gold/syn-019.json` (21 yetkinlik, hakem claude)

**Model buldu, gold'da yok (3):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Apollo | `Teknik › GraphQL (Apollo)` |
| Vue 3 | `Teknik › Vue 3`<br>`Deneyim › Kıdemli Frontend Geliştirici — Ornek Medya · Ocak 2020 – Şubat 2024 › Haber sitesinin Vue 2'den Vue 3'e geçişini planladım.` |
| Web performansı | `Teknik › Web performansı` |

**Gold'da var, model bulmadı (5):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Apollo GraphQL | — (adıyla geçmiyor) |
| Liderlik | — (adıyla geçmiyor) |
| ?Micro Frontends | — (adıyla geçmiyor) |
| ?Module Federation | `Deneyim › Frontend Ekip Lideri — Örnek Pazaryeri · Mart 2024 – halen › Module Federation ile ödeme sayfasını ayrı bir mikro ön yüze taşıdık.` |
| Performans Optimizasyonu | — (adıyla geçmiyor) |

**Seviyesi farklı (9):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Bootstrap | intermediate | unknown | `Deneyim › Web Geliştirici — Örnek Yazılım Evi · Haziran 2018 – Aralık 2019 › jQuery ve Bootstrap ile kurumsal siteler geliştirdim.` |
| jQuery | intermediate | unknown | `Deneyim › Web Geliştirici — Örnek Yazılım Evi · Haziran 2018 – Aralık 2019 › jQuery ve Bootstrap ile kurumsal siteler geliştirdim.` |
| Kod İnceleme | intermediate | unknown | `Deneyim › Frontend Ekip Lideri — Örnek Pazaryeri · Mart 2024 – halen › Ekibin kod inceleme ve sürüm süreçlerini düzenledim.` |
| Nuxt | advanced | unknown | `Deneyim › Kıdemli Frontend Geliştirici — Ornek Medya · Ocak 2020 – Şubat 2024 › SEO için sunucu taraflı render (Nuxt) uyguladım.` |
| SEO | advanced | unknown | `Deneyim › Kıdemli Frontend Geliştirici — Ornek Medya · Ocak 2020 – Şubat 2024 › SEO için sunucu taraflı render (Nuxt) uyguladım.` |
| Storybook | intermediate | advanced | `Teknik › Storybook`<br>`Deneyim › Frontend Ekip Lideri — Örnek Pazaryeri · Mart 2024 – halen › Şirketin React tabanlı tasarım sistemini Storybook ile kurdum; 4 ürün ekibi kullanıyor.` |
| TypeScript | unknown | advanced | `Teknik › TypeScript` |
| Uçtan Uca Test | advanced | unknown | `Deneyim › Kıdemli Frontend Geliştirici — Ornek Medya · Ocak 2020 – Şubat 2024 › Playwright ile uçtan uca test altyapısını kurdum.` |
| Vue.js | advanced | unknown | `Teknik › Vue 3`<br>`Deneyim › Kıdemli Frontend Geliştirici — Ornek Medya · Ocak 2020 – Şubat 2024 › Haber sitesinin Vue 2'den Vue 3'e geçişini planladım.` |

## syn-009 (tr, single_column, taranmış, experienced)

PDF: `dataset/synthetic/syn-009.pdf` · gold: `dataset/gold/syn-009.json` (23 yetkinlik, hakem claude)

**Model buldu, gold'da yok (2):** gold'a eklenmeli mi? (kılavuz: CV'de açıkça geçiyor mu?)

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| GitLab | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › GitLab CI hatlarında güvenlik taraması (Trivy) ekledim.`<br>`Teknik › GitLab CI, Jenkins` |
| Gözlemlenebilirlik | `Özet › 5 yıllık sistem yönetimi ve 2 yıllık DevOps deneyimi. Linux sunucularda başladığım kariyerimi bulut altyapısı, otomasyon ve izleme üzerine sürdürüyorum.`<br>`İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Prometheus + Grafana ile izleme ve alarm; nöbet (on-call) süreçlerini yazdım.` |

**Gold'da var, model bulmadı (2):** CV'de gerçekten var mı, yoksa gold'dan silinmeli mi?

| Yetkinlik | CV'de geçtiği yer |
|---|---|
| Infrastructure as Code | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Terraform ile Azure üzerinde altyapı kodlaması (IaC); ortam kurulum süresi 2 günden 4…` |
| ?Trivy | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › GitLab CI hatlarında güvenlik taraması (Trivy) ekledim.` |

**Seviyesi farklı (14):** hangisi kılavuzdaki seviye tablosuna uyuyor?

| Yetkinlik | Gold | Model | CV'de geçtiği yer |
|---|---|---|---|
| Ansible | advanced | unknown | `İş Deneyimi › Sistem Yöneticisi — Ornek Üretim A.Ş. · 2019 – 2024 › Ansible ile yapılandırma yönetimi; Bash ve Python ile otomasyon betikleri.`<br>`Teknik › Terraform, Ansible` |
| Argo CD | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Kubernetes (AKS) kümelerinde Helm ile 30+ servisin dağıtımı; ArgoCD ile GitOps.`<br>`Teknik › Docker, Kubernetes, Helm, ArgoCD` |
| Azure Kubernetes Service | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Kubernetes (AKS) kümelerinde Helm ile 30+ servisin dağıtımı; ArgoCD ile GitOps.` |
| Bash | advanced | intermediate | `İş Deneyimi › Sistem Yöneticisi — Ornek Üretim A.Ş. · 2019 – 2024 › Ansible ile yapılandırma yönetimi; Bash ve Python ile otomasyon betikleri.`<br>`Teknik › Linux (ileri), Bash, Python (orta)` |
| DevOps | intermediate | unknown | `Özet › 5 yıllık sistem yönetimi ve 2 yıllık DevOps deneyimi. Linux sunucularda başladığım kariyerimi bulut altyapısı, otomasyon ve izleme üzerine sürdürüyorum.`<br>`İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen`<br>`İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Terraform ile Azure üzerinde altyapı kodlaması (IaC); ortam kurulum süresi 2 günden 4…` |
| GitLab CI | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › GitLab CI hatlarında güvenlik taraması (Trivy) ekledim.`<br>`Teknik › GitLab CI, Jenkins` |
| Grafana | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Prometheus + Grafana ile izleme ve alarm; nöbet (on-call) süreçlerini yazdım.`<br>`Teknik › Prometheus, Grafana, ELK` |
| HAProxy | advanced | unknown | `İş Deneyimi › Sistem Yöneticisi — Ornek Üretim A.Ş. · 2019 – 2024 › Nginx ve HAProxy ile yük dengeleme; yedekleme ve felaket kurtarma planları.` |
| Helm | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Kubernetes (AKS) kümelerinde Helm ile 30+ servisin dağıtımı; ArgoCD ile GitOps.`<br>`Teknik › Docker, Kubernetes, Helm, ArgoCD` |
| Kubernetes | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Kubernetes (AKS) kümelerinde Helm ile 30+ servisin dağıtımı; ArgoCD ile GitOps.`<br>`Sertifikalar › CKA — Certified Kubernetes Administrator (2025)`<br>`Teknik › Docker, Kubernetes, Helm, ArgoCD` |
| Nginx | advanced | unknown | `İş Deneyimi › Sistem Yöneticisi — Ornek Üretim A.Ş. · 2019 – 2024 › Nginx ve HAProxy ile yük dengeleme; yedekleme ve felaket kurtarma planları.` |
| Prometheus | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Prometheus + Grafana ile izleme ve alarm; nöbet (on-call) süreçlerini yazdım.`<br>`Teknik › Prometheus, Grafana, ELK` |
| Terraform | intermediate | unknown | `İş Deneyimi › DevOps Engineer — Ornek Yazılım Hizmetleri · 2024 – halen › Terraform ile Azure üzerinde altyapı kodlaması (IaC); ortam kurulum süresi 2 günden 4…`<br>`Teknik › Terraform, Ansible` |
| Windows Server | advanced | unknown | `İş Deneyimi › Sistem Yöneticisi — Ornek Üretim A.Ş. · 2019 – 2024 › 150+ Linux (Ubuntu, CentOS) ve Windows Server sunucusunun bakımı.` |

# Taksonomiye eklenmesi önerilen yetkinlikler (T-019 → T-017)

<!-- Üretildi: python ai/eval/scripts/taksonomi_onerileri.py --out ai/eval/taksonomi-onerileri.md -->

Gold etiketlerinde (50 sentetik CV, 50 dosya) listede olmayan `?` işaretli **81** ad var.
Bunlar uyum puanına girmiyor; taksonomi içi F1 (0,94) ile tüm F1 (0,90) arasındaki farkın kaynağı da bunlar.

Karar Ataberk'te (taksonomi sahibi). Öneri: en az 2 CV'de geçen ve ilanlarda da aranan adlar eklensin.

"v1'in bulduğu" sütunu, bugünkü sözlüğün bu adın içinde bulduğu başka bir yetkinliktir (ör. "SQL Injection" → SQL). Bunlar olası yanlış pozitiftir: CV'de sadece bu ad geçiyorsa v1 o yetkinliği de bulunmuş sayar. Ad taksonomiye eklenirse en uzun eşleşme kuralıyla bu da düzelir.
Sentetik CV'ler belirli pozisyonlar için yazıldığından sayılar gerçek talebi göstermez; ilan verisiyle (`role_skill_stats`) karşılaştırılmalı.

| Ad | CV | Pozisyonlar | v1'in bulduğu |
|---|---|---|---|
| MVVM | 3 | mobile-developer (3) | — |
| Room | 3 | mobile-developer (3) | — |
| DVC | 2 | ml-engineer (2) | — |
| OWASP ZAP | 2 | security-engineer (2) | OWASP |
| Page Object Model | 2 | qa-engineer (2) | — |
| Retrofit | 2 | mobile-developer (2) | — |
| Shader Graph | 2 | game-developer (2) | — |
| SHAP | 2 | data-scientist (2) | — |
| Trivy | 2 | devops-engineer, security-engineer | — |
| Addressables | 1 | game-developer | — |
| Alertmanager | 1 | devops-engineer | — |
| Appium | 1 | qa-engineer | — |
| Chart.js | 1 | full-stack-developer | — |
| Combine | 1 | mobile-developer | — |
| Core Data | 1 | mobile-developer | — |
| D3.js | 1 | frontend-developer | — |
| DAST | 1 | security-engineer | — |
| Digital Forensics | 1 | security-engineer | — |
| DOTS | 1 | game-developer | — |
| Elastic Security | 1 | security-engineer | Elasticsearch |
| Espresso | 1 | mobile-developer | — |
| Expo | 1 | mobile-developer | — |
| Fastlane | 1 | mobile-developer | — |
| Gatling | 1 | qa-engineer | — |
| GDScript | 1 | game-developer | — |
| Google Colab | 1 | ml-engineer | — |
| Google Maps SDK | 1 | mobile-developer | — |
| Gradio | 1 | ml-engineer | — |
| Hilt | 1 | mobile-developer | — |
| HLSL | 1 | game-developer | — |
| Incident Management | 1 | devops-engineer | — |
| Incident Response | 1 | security-engineer | — |
| İspanyolca | 1 | frontend-developer | — |
| Kotlin Coroutines | 1 | mobile-developer | Kotlin |
| Loki | 1 | devops-engineer | — |
| LoRA | 1 | ml-engineer | — |
| Micro Frontends | 1 | frontend-developer | — |
| MITRE ATT&CK | 1 | security-engineer | — |
| MockK | 1 | mobile-developer | — |
| Module Federation | 1 | frontend-developer | — |
| Multiplayer Networking | 1 | game-developer | Ağ Temelleri |
| Newman | 1 | qa-engineer | — |
| OkHttp | 1 | mobile-developer | — |
| ONNX | 1 | ml-engineer | — |
| Pact | 1 | qa-engineer | — |
| Perforce | 1 | game-developer | — |
| Photon | 1 | game-developer | — |
| Pi-hole | 1 | security-engineer | — |
| Plastic SCM | 1 | game-developer | — |
| PlayFab | 1 | game-developer | — |
| React Testing Library | 1 | frontend-developer | React |
| REST Assured | 1 | qa-engineer | REST API |
| SAST | 1 | security-engineer | — |
| Semgrep | 1 | security-engineer | — |
| sentence-transformers | 1 | ml-engineer | — |
| Seviye Tasarımı | 1 | game-developer | — |
| SFML | 1 | game-developer | — |
| SIEM | 1 | security-engineer | — |
| Sigma | 1 | security-engineer | — |
| SOAR | 1 | security-engineer | — |
| SQL Injection | 1 | security-engineer | SQL |
| styled-components | 1 | frontend-developer | — |
| Supertest | 1 | full-stack-developer | — |
| Suricata | 1 | security-engineer | — |
| Swift Package Manager | 1 | mobile-developer | Swift |
| Teknik Mülakat | 1 | game-developer | — |
| Tersine Mühendislik | 1 | security-engineer | — |
| TestNG | 1 | qa-engineer | — |
| TestRail | 1 | qa-engineer | — |
| Threat Modeling | 1 | security-engineer | — |
| Unreal Insights | 1 | game-developer | Unreal Engine |
| VirtualBox | 1 | security-engineer | — |
| vLLM | 1 | ml-engineer | — |
| WorkManager | 1 | mobile-developer | — |
| XCTest | 1 | mobile-developer | — |
| XR Interaction Toolkit | 1 | game-developer | — |
| XSS | 1 | security-engineer | — |
| xUnit | 1 | backend-developer | — |
| YAML | 1 | devops-engineer | — |
| Zaman Serisi Analizi | 1 | data-scientist | — |
| Zeek | 1 | security-engineer | — |

## Pozisyona göre

| Pozisyon | Listede olmayan farklı ad |
|---|---|
| security-engineer | 20 |
| mobile-developer | 16 |
| game-developer | 15 |
| qa-engineer | 8 |
| ml-engineer | 7 |
| frontend-developer | 6 |
| devops-engineer | 5 |
| data-scientist | 2 |
| full-stack-developer | 2 |
| backend-developer | 1 |

## Eş anlamlı kaynaklı hatalar (taksonomideki yetkinlikler)

Kaynak: `eval/results/2026-12-17-seviye-kulup.jsonl`. Sözlüğün (v1) bulduğu ama gold'da olmayan yetkinlikler ve CV'de eşleşen yazım. Yazım yetkinliği değil başka bir şeyi anlatıyorsa (ör. "UI tests", iş unvanındaki "DevOps") o eş anlamlı daraltılmalı veya bağlam şartı konmalı. Gold'un kendisi de hatalı olabilir (T-019 kontrolü sürüyor).

| Yetkinlik | CV | Eşleşen yazım |
|---|---|---|
| Gözlemlenebilirlik | 7 | "izleme" (2), "Monitoring" (2), "monitoring" (2), "observability" |
| UI/UX Tasarım | 7 | "UI" (4), "Kullanıcı deneyimi", "Kullanıcı deneyimine", "UX" |
| Makine Öğrenmesi | 5 | "Makine Öğrenmesi" (2), "ML", "Machine Learning", "machine learning" |
| DevOps | 4 | "DevOps" (4) |
| İstatistik | 2 | "statistics", "İstatistik" |
| Kubernetes | 2 | "Kubernetes" (2) |
| Sızma Testi | 2 | "sızma testi", "penetration testing" |
| Üretken Yapay Zeka | 2 | "LLM", "büyük dil modelleriyle" |
| Algoritmalar ve Veri Yapıları | 1 | "Veri Yapıları" |
| Amazon ECS | 1 | "ECS" |
| Android SDK | 1 | "Android" |
| AWS | 1 | "AWS" |
| Derin Öğrenme | 1 | "Deep learning" |
| Elasticsearch | 1 | "Elastic" |
| ETL | 1 | "data pipelines" |
| GitLab | 1 | "GitLab" |
| Google Cloud | 1 | "Google Cloud" |
| Infrastructure as Code | 1 | "infrastructure as code" |
| Java | 1 | "Java" |
| Liderlik | 1 | "liderlik" |

Hattın kaçırdığı taksonomi yetkinlikleri (eş anlamlı eksiği adayı; CV'deki yazım elle bakılır, ör. "Node.js (Express)" → Express.js, "istatistiksel" → İstatistik, "app performance" → Performans Optimizasyonu):

| Yetkinlik | CV | CV'ler |
|---|---|---|
| Performans Optimizasyonu | 5 | syn-013, syn-015, syn-019, syn-027, syn-051 |
| CI/CD | 4 | syn-004, syn-010, syn-040, syn-047 |
| Liderlik | 3 | syn-007, syn-019, syn-041 |
| Test Otomasyonu | 3 | syn-038, syn-039, syn-041 |
| Express.js | 2 | syn-016, syn-022 |
| İstatistik | 2 | syn-031, syn-032 |
| Mentorluk | 2 | syn-021, syn-027 |
| Siber Güvenlik | 2 | syn-047, syn-048 |
| Apollo GraphQL | 1 | syn-019 |
| Duyarlı Tasarım | 1 | syn-018 |
| GitLab CI | 1 | syn-021 |
| HashiCorp Vault | 1 | syn-047 |
| Infrastructure as Code | 1 | syn-009 |
| Kod İnceleme | 1 | syn-029 |
| MLOps | 1 | syn-011 |
| Scrum | 1 | syn-041 |
| Sunum Becerisi | 1 | syn-007 |
| Swagger UI | 1 | syn-014 |
| Uçtan Uca Test | 1 | syn-021 |
| Veri Analizi | 1 | syn-030 |

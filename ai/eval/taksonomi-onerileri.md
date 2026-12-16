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

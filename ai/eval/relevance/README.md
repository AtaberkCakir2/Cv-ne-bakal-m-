# Öneri alakalılığı değerlendirmesi (T-055)

Kabul kriteri: **3 değerlendirici, 1–5 ölçeği, ortalama ≥ 4,0.** Betik: `ai/eval/scripts/relevance.py`.

## 1. Analizleri al (prova ortamının çalıştığı bilgisayarda, tek komut)

Aşağıdaki 10 sentetik CV (`ai/eval/dataset/synthetic/`), prova ortamında (`careerai-staging`, production dökümüyle;
karar #40) kendi hedef pozisyonuyla analiz edilir. `topla` bunu tek komutla yapar: her CV için geçici bir hesap açar
(`alakalilik+…@example.com`, saatlik 5 analiz sınırına takılmamak için), yükler, sonucu
`ai/eval/relevance/sonuclar/<cv_id>.json` dosyasına yazar ve hesabı analiziyle birlikte siler. Production adresi
reddedilir. Analiz başına ~2–3 dk, toplam ~25 dk. `ai/` klasöründe:

```powershell
python eval/scripts/relevance.py topla --base http://127.0.0.1:<prova API portu>
```

Yarıda kalırsa düşen CV'ler `--cv syn-022 --cv syn-027` ile tekrar alınır. Pozisyonlar `manifest.csv`'den gelir:

| CV | Dil | Pozisyon | Deneyim |
|---|---|---|---|
| syn-004 | tr | backend-developer | new_grad |
| syn-019 | tr | frontend-developer | experienced |
| syn-022 | tr | full-stack-developer | intern |
| syn-027 | en | mobile-developer | experienced |
| syn-032 | en | data-scientist | new_grad |
| syn-034 | tr | devops-engineer | new_grad |
| syn-041 | en | qa-engineer | experienced |
| syn-043 | en | ml-engineer | intern |
| syn-046 | tr | security-engineer | intern |
| syn-052 | en | game-developer | new_grad |

Sonra formu üret (`ai/` klasöründe):

```powershell
python eval/scripts/relevance.py form (Get-ChildItem eval/relevance/sonuclar/*.json) --out eval/relevance/form.csv
```

Sonuç dosyalarında CV metni yoktur, sadece yetkinlik adları ve kaynak kayıtları; CV'ler sentetiktir.
Analizden sonra prova ortamındaki kayıtlar silinebilir.

## 2. Puanla (Burak, Ataberk, Anıl; her biri ayrı)

`form.csv`'yi `form-<adın>.csv` adıyla kopyala (`form-burak.csv`, `form-ataberk.csv`, `form-anil.csv`) ve Excel'de
aç. Her satır bir öneridir: CV'de eksik bulunan bir yetkinlik ve onun için önerilen kaynak. Sadece `puan`
(1–5) ve istersen `not` sütununu doldur. Başkalarının puanına bakmadan puanla. Bağlantıyı açıp kaynağa en az
bir dakika göz at.

Soru: **"Bu CV'ye sahip bir öğrenci, bu pozisyon için bu yetkinliği öğrenmek istese, bu kaynak ona ne kadar
uygun?"**

| Puan | Anlamı |
|---|---|
| 5 | Tam uygun: konu doğru, seviye ve dil öğrenciye uyuyor, gerekçe doğru ve kaynak iyi. Kendim de bunu önerirdim. |
| 4 | Uygun: konu doğru ve işe yarar; seviye, süre veya dilde küçük bir uyumsuzluk var. |
| 3 | Kısmen: konu ilgili ama çok genel ya da çok ileri, gerekçe zayıf veya daha iyi bir kaynak açıkça var. |
| 2 | Zayıf: konu sadece dolaylı ilgili veya kaynak bu öğrenci için büyük ölçüde kullanışsız. |
| 1 | Alakasız veya bozuk: yanlış konu, açılmayan bağlantı, ya da gerekçe yanlış bilgi içeriyor. |

Puanı sadece **kaynağa** ver. Eksik yetkinliğin gerçekten eksik olup olmadığı (çıkarım hatası) burada
puanlanmaz; öyle düşünüyorsan `not` sütununa yaz ("CV'de Docker var").

## 3. Sonucu hesapla (Burak)

Üç form `ai/eval/relevance/` altına gelince:

```powershell
python eval/scripts/relevance.py score eval/relevance/form-burak.csv eval/relevance/form-ataberk.csv eval/relevance/form-anil.csv
```

Çıktı (ortalama, değerlendirici başına ortalama, Krippendorff α, pozisyon / dil / sağlayıcı kırılımı, en düşük
puanlı öneriler) `ai/eval/report.md` → "Öneri alakalılığı" bölümüne yapıştırılır. Ortalama, önce her önerinin üç
puanının ortalaması alınarak, sonra öneriler üzerinden hesaplanır.

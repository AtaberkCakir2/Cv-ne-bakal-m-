# Model değerlendirme raporu (T-055)

> **Durum: 05.12.2026 ölçümü** (prompt `skill_extraction` v3, OCR açık). Gold etiketleri şu an Claude'un
> etiketleri (karar #43); ekibin kontrolü (kişi başı 3–4 CV) bitince `report` aynı komutla tekrarlanır. Öneri
> alakalılığı ve production gecikmesi henüz ölçülmedi (aşağıda "Eksikler"). İlk ölçüm (27.11.2026, v2, OCR'sız)
> karşılaştırma için tablolarda duruyor.

## Özet

| Ölçüt | Hedef (T-055) | 05.12 (v3 + OCR) | 27.11 (v2, OCR yok) | |
|---|---|---|---|---|
| Yetkinlik çıkarımı F1, 50 CV | ≥ 0,80 | **0,88** | 0,83 | ✓ |
| Yetkinlik çıkarımı F1, metinli 44 PDF | ≥ 0,80 | **0,88** | 0,88 | ✓ |
| Yetkinlik çıkarımı F1, taranmış 6 PDF (OCR) | — | **0,87** | 0 (okunamıyordu) | |
| Seviye doğruluğu | — | %36 | %35 | zayıf, aşağıda |
| Öneri alakalılığı (3 değerlendirici, 1–5) | ≥ 4,0 | ölçülmedi | | form hazır: [`relevance/`](relevance/README.md) |
| Gecikme p50 / p95, çıkarım adımı (GPU) | analiz < 180 sn | 3,7 / 5,6 sn | 4,7 / 7,7 sn | production ayrıca ölçülecek |

## Kurulum

| | |
|---|---|
| Zincir | Üretimdeki `pipeline.analyze_cv`'nin ilk üç adımı aynen: PDF → `parsing.extract_text` (metin yoksa `ocr.extract_with_ocr`, Tesseract `tur+eng`) → `pii.mask` (BERTurk ad tespitiyle) → `extraction.llm.extract_skills_v2` (v1 sözlük + LLM birleşimi) |
| Model | `llama3.1:8b` (46e0c10c039e, q4_K_M; karar #26), prompt `skill_extraction` v3 (v2'den farkı: `years` istenmiyor, T-056), JSON şeması zorunlu, temperature 0.1, seed 42 |
| Ollama | 0.40.21 (yerel kurulum; production'daki sabit sürüm 0.40.13, #45) |
| OCR | Tesseract 5.4, 300 DPI gri sayfa görüntüsü (karar #44) |
| Donanım | i7-13700H, 32 GB RAM, RTX 4060 Laptop 8 GB (model tamamı GPU'da) |
| Veri | `eval/dataset`: 50 sentetik CV (karar #20), 25 Türkçe / 25 İngilizce, 21'i çok sütunlu, 6'sı taranmış |
| Gold | `eval/dataset/gold/*.json`, 822 yetkinlik; şu an hepsi Claude etiketi (karar #43), ekip kontrolü sürüyor |
| Komut | `python eval/scripts/evaluate.py run --tag 2026-12-05-llama3.1-8b-v3-ocr --prompt v3` ve `... report --tag ...` (ai/ klasöründe; v3 prompt'u `burak/cikarim-performans` dalında, T-056) |
| Ham sonuç | [`results/2026-12-05-llama3.1-8b-v3-ocr.jsonl`](results/2026-12-05-llama3.1-8b-v3-ocr.jsonl), önceki: [`results/2026-11-27-llama3.1-8b.jsonl`](results/2026-11-27-llama3.1-8b.jsonl). Sadece çıkarılan adlar, seviyeler, süreler; CV metni yok |

**Puanlama:** yetkinlik adı büyük/küçük harf ve gold'daki `?` işareti (taksonomi dışı) yok sayılarak karşılaştırılır.
Mikro ortalama: 50 CV'deki bütün yetkinlikler tek havuzda sayılır. "Taksonomi içi" satırı sadece gold'da `?`
olmayan ve modelin taksonomiye doğruladığı (`verified`) yetkinlikleri sayar; eşleştirme bu yetkinlikleri kullanır.

## Yetkinlik çıkarımı

| Kapsam | CV | Kesinlik | Duyarlılık | F1 | Doğru | Fazla | Eksik |
|---|---|---|---|---|---|---|---|
| Tüm CV'ler | 50 | 0,87 | 0,90 | **0,88** | 739 | 115 | 83 |
| Metinli PDF'ler | 44 | 0,87 | 0,90 | **0,88** | 650 | 100 | 71 |
| Taranmış PDF'ler (OCR) | 6 | 0,86 | 0,88 | **0,87** | 89 | 15 | 12 |
| Metinli, sadece taksonomi içi | 44 | 0,92 | 0,94 | **0,93** | 597 | 50 | 39 |

| Grup (metinli PDF'ler) | CV | Kesinlik | Duyarlılık | F1 |
|---|---|---|---|---|
| Türkçe | 22 | 0,90 | 0,88 | 0,89 |
| İngilizce | 22 | 0,83 | 0,93 | 0,88 |
| Tek sütun | 25 | 0,88 | 0,92 | 0,90 |
| Çok sütun | 19 | 0,84 | 0,88 | 0,86 |
| Yeni mezun | 15 | 0,91 | 0,93 | 0,92 |
| Stajyer | 14 | 0,86 | 0,93 | 0,89 |
| Deneyimli | 15 | 0,84 | 0,86 | 0,85 |

Metinli 44 PDF'te doğru / fazla / eksik sayıları v2 ölçümüyle birebir aynı (seviyeler biraz değişti): `years`
alanını kaldırmak bulunan yetkinlikleri etkilemedi, sadece hızlandırdı. Değişen tek şey taranmış CV'ler: OCR'la okununca F1'leri
metinli PDF'lere yakın (0,87), 50 CV'nin F1'i 0,83'ten 0,88'e çıktı.

T-018 benchmark'ında (10 CV, sadece LLM, taslak referans) F1 0,83'tü. v1 + LLM birleşimi duyarlılığı 0,70'ten
0,90'a çıkardı; T-032'deki birleşim kararının beklenen etkisi bu. Referanslar farklı olduğu için (taslak referans
ve gold) karşılaştırma yaklaşıktır.

**Hata analizi:**

- **Taranmış CV'ler artık okunuyor.** 6 CV'de 101 gold yetkinliğin 89'u bulundu. OCR'ın kaçırdıkları çoğunlukla
  metinli PDF'lerde de kaçan dolaylı yetkinlikler; harf hatası yüzünden kaçan ad görülmedi (sentetik taramalar
  temiz; gerçek, eğik veya düşük çözünürlüklü taramada sonuç daha kötü olabilir, model kartı sınırlılık 1).
- **Soyut / dolaylı yetkinlikler kaçıyor:** Performans Optimizasyonu (7), Liderlik (4), Kod İnceleme (3),
  Test Otomasyonu (3), CI/CD (3). Bunlar CV'de kavram olarak değil, cümle içinde anlatılıyor.
- **Fazla bulunanların çoğu tartışmalı, uydurma değil:** Gözlemlenebilirlik (6), DevOps (5), Makine Öğrenmesi (5),
  UI/UX Tasarım (5). Model genel alanı ayrıca yazıyor, gold yazmıyor. Kontrol eden ekip üyeleri kılavuza
  göre karar verince bu sayı değişebilir.
- **Taksonomi dışı adlar:** sertifikalar (OSCP, Certified ScrumMaster, ISTQB) ve Türkçe açıklamalar ("Ekip
  liderliği", "Çok oyunculu ağ kodu") `verified: false` olarak geliyor. Eşleştirme bunları sadece anlamsal
  benzerlikle kullanıyor; kesinliği en çok düşüren grup bu (taksonomi içi kesinlik 0,92).
- **"Express" → Express.js eşlenmiyor (3 CV).** Taksonomide `Express.js`'in eş anlamlısı sadece `expressjs`.
  `scraper/taxonomy/skills.csv`'ye `express` eş anlamlısı eklenmeli (Ataberk'e iletilecek).

## Seviye

Doğru bulunan 650 yetkinliğin (metinli PDF'ler) 483'ünde gold seviyesi belli; model bunların **%36**'sında aynı
seviyeyi verdi (v2: %35).

| Gold \ Model | beginner | intermediate | advanced | unknown |
|---|---|---|---|---|
| beginner | 42 | 51 | 16 | 123 |
| intermediate | 0 | 51 | 22 | 51 |
| advanced | 1 | 4 | 83 | 39 |
| unknown | 0 | 20 | 15 | 132 |

- Hatanın çoğu **"unknown" demek** (213 yetkinlik). Özellikle kılavuzun "kişisel projede veya 6 aydan kısa işte
  kullanıldıysa temel" kuralı modelde yok: gold'da beginner olan 232 yetkinliğin 123'üne model unknown diyor.
- Model ters yönde de hata yapıyor: beginner → intermediate (51) ve intermediate → advanced (22).
- Seviye arayüzde gösteriliyor ama eşleştirme puanını etkilemiyor (T-042). Yine de rapor ve sunumda seviyenin
  "tahmini" olduğu söylenmeli.
- **Hatanın kaynağı (27.11 ölçümü):** seviyesi yanlış veya eksik olan 313 yetkinliğin 126'sını sadece v1 sözlüğü
  buldu (LLM listesinde yok). v1 seviye çıkarmadığı için bunlar her zaman `unknown`.
- **Denenen (27.11): kılavuzun seviye kurallarını prompt'a eklemek.** F1 değişmedi, seviye doğruluğu %36'ya çıktı
  ama model bu kez fazla yüksek seviye verdi (gold'da beginner olan 53 yetkinliğe advanced). Kullanıcıya seviyesini
  olduğundan yüksek göstermek daha kötü olduğu için bu deneme yayımlanmadı.
- **Denenen (06.12, T-086): LLM'den seviye yerine kanıt istemek.** Prompt `skill_extraction:v4` (`burak/seviye-kanit`
  dalı, birleştirilmedi) modele sekiz kanıttan birini seçtiriyor (yazılı ifade ×3, iş/staj süresi ×3, proje, sadece
  liste); seviye kılavuz tablosuyla kodda hesaplanıyor. 50 CV'de
  ([`results/2026-12-06-llama3.1-8b-v4-kanit.jsonl`](results/2026-12-06-llama3.1-8b-v4-kanit.jsonl)) F1 aynı (0,88),
  seviye doğruluğu %36 → **%43**, ama fazla yüksek seviye çok arttı: gold'da beginner olan yetkinliğe advanced 16 → 51,
  gold'da seviyesi olmayana advanced 15 → 63. Ham kanıtlara bakıldığında (15 CV) sebep süre hesabı: model 59
  yetkinliğe "işte 3 yıldan fazla" dedi, bunların sadece 12'si gold'da advanced (15'i beginner, 12'si unknown);
  "1–3 yıl" ve "proje" kanıtlarını hiç seçmedi. 8B model, yetkinliği doğru işe bağlayıp tarih aralığından süre
  hesaplayamıyor. Kullanıcıya seviyesini olduğundan yüksek göstermek daha kötü olduğu için v4 yayımlanmadı.
- **Öneri (ayrı iş):** süreyi LLM'e bırakmamak. Deneyim bölümündeki tarih aralıklarını kodla okuyup her işin süresini
  hesaplamak, o işin metninde geçen yetkinliklere bu süreyi vermek; LLM'den sadece yazılı ifadeyi ve
  "işte / projede / sadece listede" ayrımını istemek. v1'in tek başına bulduğu yetkinliklere de aynı kural uygulanır.

## Gecikme

Geliştirme makinesinde (GPU), saniye:

| Adım | p50 | p95 | en fazla |
|---|---|---|---|
| PDF → metin (metinli 44) | 0,2 | 0,8 | 1,8 |
| Maskeleme (BERTurk dahil) | 1,2 | 7,2 | 14,9 |
| Çıkarım (v1 + LLM) | 3,7 | 5,6 | 8,7 |
| Toplam (1–3), metinli 44 | 5,3 | 15,3 | 21,4 |
| Toplam (1–3), taranmış 6 (OCR dahil; OCR 1,6–3,3 sn) | 8,1 | 13,6 | 13,6 |

- Çıkarım v2'ye göre ~1 sn hızlı (p50 4,7 → 3,7): `years` alanı olmadan model daha az token üretiyor (T-056).
- **Maskeleme sütunu bu ölçümde güvenilir değil:** ölçümün ilk ~15 CV'si sırasında aynı makinede CPU'yu yoğun
  kullanan başka işler (npm kurulumu) çalıştı. BERTurk CPU'da çalıştığı için p95 7,2 sn çıktı. 27.11'deki temiz
  ölçümde p50 / p95 0,7 / 0,9 sn idi; toplam süre için de o ölçüm (5,5 / 8,8 sn) daha doğru. GPU'da çalışan çıkarım
  adımı bundan etkilenmedi.
- Eşleştirme ve öneri adımları veritabanı istediği için burada yok. Analizin tamamı production'da ölçülmeli:
  production'da Ollama GTX 1650'de çalışıyor (#168), ve kabul kriteri p50/p95 bunun üzerinden verilmeli.

## Eksikler (T-055 bitmeden)

1. **Gold kontrolü (T-019, karar #43):** ekip 3–4'er CV kontrol edecek. Bitince `evaluate.py report` tekrar
   çalıştırılır; `run` tekrarı gerekmez, çünkü model çıktısı değişmez.
2. **Öneri alakalılığı:** 3 değerlendirici, 1–5 ölçeği, hedef ≥ 4,0. Form ve hesaplama betiği hazır
   ([`relevance/README.md`](relevance/README.md), `scripts/relevance.py`): 10 CV prova ortamında analiz edilir,
   üç kişi formu ayrı ayrı doldurur, `relevance.py score` sonucu bu rapora yazılır.
3. **Production gecikmesi:** tüm zincirin (eşleştirme ve öneri dahil) p50/p95 değerleri production'da ölçülecek.

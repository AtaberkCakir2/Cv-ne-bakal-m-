# Burak — Görevler

**Alan:** AI / NLP + Mobil · **28 görev · 260 saat**

Bu dosya Burak'ın görev listesidir ve görev durumlarının tek doğru kaynağıdır. Sadece Burak (veya onun Claude'u) günceller.

**Durum nasıl güncellenir:** İlgili görevin `- **Durum:**` satırını şu değerlerden biriyle değiştirin: `Yapılacak`, `Devam Ediyor`, `Engellendi`, `Tamamlandı`. Durum değişikliği, işin kendisiyle aynı PR'da gönderilir. `Engellendi` olursa sebebini **Not** satırına yazın ve gruba haber verin.

**Devam notu:** Yarım kalan görevin altına gün sonunda "bitiriyorum" rutiniyle `- **Devam notu (tarih):** Yapılan · Sıradaki adım · Açık sorular · Branch` satırı eklenir; görev bitince silinir. Not, görevin branch'inde durur ve "başlıyorum" rutini oradan okur.

Kaynak: `docs/plan/CareerAI_Proje_ve_GoLive_Plani.xlsx` (başlangıç planı, referans). Tarih veya kapsam değişirse Excel değil bu dosya güncellenir.

---

## Sprint 0

### T-018 · Ollama kurulumu ve model benchmark'ı

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 01.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-007 (Ataberk)
- **Destek:** —
- **Çıktı:** Benchmark raporu (poster için de kullanılacak)
- **Kabul kriteri:** Aday modeller: Llama 3.x 8B Instruct (q4_K_M), Gemma 9B, Qwen 7B. 10 Türkçe CV ile: JSON uyumu, yetkinlik doğruluğu, token/sn, RAM. CPU ve (varsa) GPU ölçümü. Kazanan model + yedek model seçildi.
- **Not:** Rapor `ai/eval/benchmark/README.md`, karar #26: Llama 3.1 8B (yedek Gemma 2 9B), JSON şeması zorunlu. Referans etiketler geçici (Claude); T-019 gold gelince ve VPS'te (T-056) tekrar ölçülmeli. Docker gerekmedi: Ollama Windows'a doğrudan kuruldu (0.40.13).

### T-019 · Etiketli değerlendirme veri seti (altın standart)

- **Durum:** Devam Ediyor
- **Tarih:** 19.10.2026 – 28.11.2026 · **Öncelik:** P0 · **Efor:** 12 saat (Burak; ekipçe toplam ~26–36 kişi-saat) · **Alan:** AI / NLP
- **Bağımlılık:** —
- **Destek:** Ataberk (şablon girdisi, etiketleme), Anıl (etiketleme)
- **Çıktı:** ai/eval/dataset (sentetik)
- **Kabul kriteri:** 50 sentetik CV (karar #20: gerçek kişilere ait CV toplanmaz): 25 TR + 25 EN; 10 pozisyon × 5; tek ve çok sütunlu; en az 5 taranmış; yeni mezun / stajyer / deneyimli dengeli. ~~Tamamı en az 1 kişi, 20'si 2 kişi tarafından bağımsız elle etiketlendi; anlaşmazlıklar 3. kişiyle çözüldü; çift etiketlenen alt kümede etiketleyiciler arası F1 ≥ 0,85.~~ **Karar #43 (22.11.2026):** 50 CV'nin tamamı Claude tarafından kılavuza göre etiketlendi (`labels/<cv_id>/claude.json`), gold başlangıçta bu etiket; ekipten her kişi kendi atamasından 3–4 CV'yi kontrol edip gold'a kendi adıyla yazdı. Çift etiketlenen 20 CV dengeli seçilir: en az 8 TR + 8 EN, en az 6 çok sütunlu, en az 2 taranmış, üç deneyim düzeyinden de. Etiketler sıfırdan verilir; şablonun yetkinlik listesi veya bir eşleyicinin çıktısı cevap anahtarı olarak kullanılmaz.
- **Not:** Plan #30'da Ataberk'le kararlaştırıldı (29.10.2026). İlk 10 Türkçe CV T-018 benchmark'ı için öncelikli (hedef 03.11). Şablon betiği `ai/eval/`'de; girdi listesi (pozisyon × yetkinlik × eş anlamlı, `role_skill_stats` oranlarıyla) Ataberk'ten JSON olarak gelir. CV üretiminde ÜYZ kullanılırsa araç adı ve sürümü TÜBİTAK beyanına eklenir.
- **Not (16.12.2026):** Listede olmayan `?` yetkinlikler Ataberk'in kararı için tek dosyada: `ai/eval/taksonomi-onerileri.md` (81 ad; CV sayısı, pozisyon, v1'in o adın içinde bulduğu olası yanlış pozitif, ör. "SQL Injection" → SQL). Yeniden üretmek: `python ai/eval/scripts/taksonomi_onerileri.py --out ai/eval/taksonomi-onerileri.md` (`burak/kalan-isler`).
- **Not (21.12.2026):** Karar #43 kontrolleri: Burak 4 CV (syn-004, 009, 016, 019) ve Ataberk 4 CV (syn-008, 014, 029, 047; #304) gold'da kendi adıyla; **Anıl'ın 3–4 CV'si bekleniyor** (`ai/eval/README.md` atama tablosu ve "Kontrol" adımları). O gelince `evaluate.py report` yeniden çalıştırılıp T-055 raporundaki kontrol oranı (şu an 8/50) güncellenir ve görev Tamamlandı yapılır. #308 (yeni 21 yetkinlik) için gold ve etiketlerdeki 48 `?` ad #321 ile listedeki adlara çevrildi.
- **Devam notu (29.11.2026):** Yapılan: karar #43 (ekip onayı): 50 CV Claude tarafından etiketlendi, 822 yetkinlik (`ai/eval/dataset/labels/*/claude.json`; kararsız kalınan yorumlar `etiketleme-kilavuzu.md` → "Claude etiketini kontrol eden için"), `agreement.py --write-gold` ile 50 gold (`adjudicator: claude`); `check_labels.py` 0 hata. Betikler `claude` etiketleyicisini tanıyor (`_common.py` `AI_ANNOTATOR`; Claude etiketi atama uyarısı vermez, sadece Claude etiketi olan çift etiketli CV de gold'a kopyalanır). Listede olmayan 70+ yetkinlik `?` ile işaretli (en sık: Room, MVVM, SHAP, Trivy, DVC, OWASP ZAP, Page Object Model). Ayrıca syn-001 örneğinin taşınmasıyla kırılan `tests/extraction/test_extract.py` yolu düzeltildi. Veri seti 50 CV'ye tamamlandı (syn-014…053, metinleri Claude Opus 5.5 ile yazıldı; PII maskeleme açığı `_first_name_header` ile düzeltildi). **29.11.2026: Burak'ın kontrolü bitti** (syn-004, 009, 016, 019; `adjudicator: burak`): 4 CV'de Claude'un 92 etiketinden +1 ekleme (syn-009 Gözlemlenebilirlik), 0 silme, 2 seviye (syn-004 ve syn-016'da SQL; iş/staj maddesinde SQL sorgusu yazılmışsa seviye işten gelir, listede seviyesiz olsa da). Modelin farklı bulduklarının çoğu taksonomi eş anlamlısı eksiği (Express, Vue 3, Apollo, Web performansı; Ataberk'e iletilecek). · Sıradaki adım: **kontrol (insan):** Ataberk ve Anıl kendi atamasından 3–4 CV'yi `ai/eval/README.md` → "Kontrol" adımlarıyla düzeltip gold'a yazar; sonra `evaluate.py report --tag 2026-11-27-llama3.1-8b` tekrar çalıştırılıp T-055 raporu güncellenir. Kontroller bitince durum Tamamlandı, PR açılır. `?` yetkinliklerin taksonomiye eklenip eklenmeyeceği Ataberk'le (T-017) konuşulur. · Açık sorular / engeller: T-055 raporunda etiketlerin yapay zekayla üretildiği ve kontrol oranı yazılmalı (karar #43). · Branch: `burak/sentetik-cv-etiketleme`

### T-024 · UML diyagramları

- **Durum:** Tamamlandı
- **Tarih:** 19.10.2026 – 25.10.2026 · **Öncelik:** P0 · **Efor:** 6 saat · **Alan:** Dokümantasyon
- **Bağımlılık:** T-011 (Ataberk)
- **Destek:** Ataberk, Anıl
- **Çıktı:** docs/diagrams
- **Kabul kriteri:** Use Case, Sequence (CV yükleme → sonuç), Component/Deployment ve ERD diyagramları. Poster ve final raporda kullanılacak.
- **Not:** ERD `docs/veritabani.md`'den çizildi; T-011 (Ataberk) kesinleşince karşılaştırılıp güncellenecek.

### T-020 · PDF metin çıkarma modülü

- **Durum:** Tamamlandı
- **Tarih:** 26.10.2026 – 01.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-007 (Ataberk)
- **Destek:** —
- **Çıktı:** ai/parsing modülü + testler
- **Kabul kriteri:** pdfplumber + PyMuPDF yedeği; çok sütunlu CV düzeni; tamamen bellek içi (BytesIO), diske yazma yok. Bozuk/şifreli PDF için anlamlı hata kodu.
- **Not:** Testler bellekte üretilen sentetik PDF'lerle (tek sütun, iki sütun, tablo, taranmış, şifreli, bozuk). Gerçek CV düzenleri (Word/Canva çıktıları) T-019 veri setiyle ayrıca denenmeli. T-007 (Docker) gerekmedi; modül saf Python.

---

## Sprint 1

### T-029 · OCR yedek akışı (Tesseract)

- **Durum:** Tamamlandı
- **Tarih:** 02.11.2026 – 08.11.2026 · **Öncelik:** P1 · **Efor:** 8 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-020
- **Destek:** —
- **Çıktı:** ai/ocr modülü
- **Kabul kriteri:** Çıkarılan metin 200 karakterden kısaysa OCR devreye girer: pdf2image 300 DPI + Tesseract (tur+eng). 5 taranmış CV'de karakter doğruluğu ≥ %95.
- **Not (29.11.2026):** `ai/ocr` (`extract_with_ocr`) analiz akışına bağlandı (`ai/pipeline/analyze.py`; Tesseract yoksa `INTERNAL`, OCR'dan sonra da metin yoksa `NO_TEXT_FOUND`). 5 CV'de karakter doğruluğu %97,6–98,7 (Tesseract 5.4, `eval/scripts/ocr_accuracy.py`), gerçek Tesseract testi geçiyor; Tesseract stdin/stdout modunda CV için geçici dosya açmıyor (Temp klasörü izlenerek denendi). `pdf2image` yerine PyMuPDF: karar önerisi #44 (ekip onayı bekleniyor). Kalan entegrasyon: AI worker imajına `tesseract-ocr tesseract-ocr-tur` (Burak, #176) ve CI'ın AI işine aynı paketler (Ataberk, `.github/workflows/ci.yml`; yoksa gerçek Tesseract testi CI'da atlanır).

### T-030 · Kişisel veri anonimleştirme (PII maskeleme)

- **Durum:** Tamamlandı
- **Tarih:** 02.11.2026 – 08.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** Güvenlik & KVKK
- **Bağımlılık:** T-020
- **Destek:** —
- **Çıktı:** ai/pii modülü + testler
- **Kabul kriteri:** LLM'e gitmeden ÖNCE ad-soyad, telefon, e-posta, adres, TC kimlik no, doğum tarihi maskelenir (regex + NER). Test: telefon/e-posta/TCKN için %100 maskeleme.
- **Not:** Ad tespiti kurallar + yerel BERTurk NER (karar #24). #37 incelemesi (Ataberk) düzeltildi: unvan satırındaki yetkinlikler ad sayılmıyor, adres ipucu tek başına adres değil, NER kütüphaneleri sabit sürümde. Ataberk'e devredilenler: worker-ai imajına `ai[ner]` (CPU torch) kurulup model derleme sırasında indirilmeli (`HF_HUB_OFFLINE=1`) (CI'daki mypy komutu ve ilan maskelemesi `pii.mask_posting` Ataberk'te yapıldı). #43 incelemesinde (Ataberk, gerçek ilanlar) bulunanlar düzeltildi: maskeleme idempotent (etiketler tekrar maskelenmez), İngilizce metinde "Bay" hitap değil, unvanla başlayan marka adları küçük bir istisna listesinde ("Dr. Squatch"), bağlantı içindeki ön eksiz sayı telefon/TCKN değil, hash içindeki 11 hane TCKN değil. #44 incelemesindeki üç sızıntı da kapatıldı: harfe bitişik TCKN ("TC12345678901") ve unvandan sonra tek soyadı ("Mr. Johnson") maskeleniyor, bağlantıdaki telefon biçimli numara (05…, +90…, `?phone=`) telefon sayılıyor.

### T-031 · Yetkinlik çıkarımı v1 (sözlük + kural)

- **Durum:** Tamamlandı
- **Tarih:** 02.11.2026 – 15.11.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-017 (Ataberk), T-020
- **Destek:** Ataberk
- **Çıktı:** ai/extraction v1
- **Kabul kriteri:** Taksonomi + eş anlamlılarla hızlı eşleme (FlashText/regex); deneyim yılı ve seviye ipuçları ("ileri düzey", "3 yıl"). LLM çalışmasa bile sonuç üretir (yedek yol).
- **Not:** `ai/extraction` (sözlük + kural, LLM'siz). 10 TR sentetik CV'de geçici referansa göre P 0,98 / R 0,97 (referans da sözlükle üretildiği için iyimser; T-019 gold ile tekrar ölç). Referans düzeltme önerileri: syn-012 Kriptografi CTF cümlesinde de geçiyor (geri eklenmeli); "GitHub Actions" içindeki GitHub ayrı sayılmamalı; MLOps/DevOps başlıkları tutarlı olmalı. Ataberk'le ortaklaştırma: `extraction/taxonomy.py` ve `scraper/etl/skills.py` aynı kurallar; CI mypy komutuna `extraction` eklenmeli.

### T-044 · Prompt versiyonlama

- **Durum:** Tamamlandı
- **Tarih:** 09.11.2026 – 15.11.2026 · **Öncelik:** P1 · **Efor:** 4 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-031
- **Destek:** —
- **Çıktı:** Prompt kütüphanesi
- **Kabul kriteri:** Prompt'lar /ai/prompts altında versiyonlu; her analizde model_name ve prompt_version kaydedilir (tekrarlanabilirlik).
- **Not (29.11.2026):** Prompt'lar `ai/prompts/` altında sürümlü (`CURRENT`: skill_extraction v2, recommendation v1); `ai/pipeline` her sonuçta `model: {name, prompt_version}` döndürüyor ve analiz işçisi (#173, `backend/app/services/analysis_runner.py`) bunları `analyses.model_name` / `analyses.prompt_version`'a yazıyor. İki prompt'un tek alanda yazılma biçimi karar #38'de; karar hâlâ Anıl ve Ataberk'in onayını bekliyor.

---

## Sprint 2

### T-032 · Yetkinlik çıkarımı v2 (LLM)

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 22.11.2026 · **Öncelik:** P0 · **Efor:** 14 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-031, T-018, T-030
- **Destek:** —
- **Çıktı:** ai/extraction v2
- **Kabul kriteri:** Ollama structured output (JSON şeması), temperature 0.1. v1 sonucu ile birleştirilir; taksonomide olmayan yetkinlik "doğrulanmamış" işaretlenir (halüsinasyon filtresi).
- **Not:** v1 ile v2'nin F1 karşılaştırması ve LLM'in tamamladığı seviyelerin doğruluğu T-019 altın standardı gelince ölçülecek (doğru değilse seviye tamamlama kapatılır). Ataberk'e taksonomi önerisi: "Express" (Express.js) tek başına eşleşmiyor.

### T-041 · Embedding servisi

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 22.11.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-013 (Ataberk), T-033 (Ataberk)
- **Destek:** Ataberk
- **Çıktı:** ai/embedding modülü
- **Kabul kriteri:** Çok dilli model (paraphrase-multilingual-MiniLM-L12-v2 veya multilingual-e5-small, 384 boyut). Yetkinlik ve ilan vektörleri toplu üretilip pgvector'e yazılır.
- **Not:** Model MiniLM yerine multilingual-e5-small (leave-one-out doğruluk %53 → %65; ölçüm `ai/README.md`), `docs/kararlar.md`'ye ekip kararı olarak yazılmalı. T-042 eşiği bu modelde ~0,90 (0,80 her şeyi eşler). Ataberk için: gece toplamasına `python -m embedding` adımı, işçi imajına modelin önceden indirilmesi, `catalog.py`'deki model yorumu ve T-013 ölçümünün gerçek vektörlerle tekrarı.

### T-042 · Eşleştirme algoritması

- **Durum:** Tamamlandı
- **Tarih:** 16.11.2026 – 29.11.2026 · **Öncelik:** P0 · **Efor:** 16 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-041, T-032, T-045 (Ataberk)
- **Destek:** —
- **Çıktı:** ai/matching modülü
- **Kabul kriteri:** Pozisyon için talep ağırlığı = ilan frekansı × TF-IDF; kosinüs benzerliği ile anlamsal eşleşme (eşik 0,80, ayarlanabilir); 0-100 uyum skoru; eksik yetkinlikler talep oranına göre sıralanır.
- **Not:** `ai/matching` (`match`, `load_role_demand`). Anlamsal eşik varsayılanı 0,90: kriterdeki 0,80 MiniLM içindi, T-041'de seçilen e5-small'da her şeyi eşliyor; eşik parametre olarak ayarlanabilir. Anlamsal eşleşme sadece taksonomide olmayan adlara uygulanır (farklı taksonomi yetkinlikleri vektörle eşlenmez). Sözleşmede `low_data` alanı yok; karar #23'teki uyarı için API'ye ayrı alan gerekirse sözleşme önerisi yapılmalı (Anıl). 10 sentetik CV'de hedef pozisyon 9'unda 1. sırada (README). #79 (T-041) birleşince PR açılır.

### T-043 · Kaynak öneri üretimi (RAG)

- **Durum:** Tamamlandı
- **Tarih:** 23.11.2026 – 29.11.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-042, T-046 (Ataberk)
- **Destek:** Ataberk
- **Çıktı:** ai/recommendation modülü
- **Kabul kriteri:** Eksik yetkinlik için aday kaynaklar DB'den çekilir; LLM SADECE bu listeden seçer ve Türkçe gerekçe yazar → uydurma link imkânsız. Örn: "İncelenen 150 ilanın %75'i Docker istiyor".
- **Not:** 17.11.2026. `ai/recommendation` (`load_candidates`, `recommend`): adaylar `resources`'tan (sadece `is_alive`); LLM sadece aday numarası seçer, numara o yetkinliğin adaylarında yoksa atılır, link/başlık her zaman DB kaydından gelir. İlan istatistiği cümlesi koddan üretilir (LLM sayı yazmaz); bozuk gerekçe veya LLM hatasında kurallı seçim ve gerekçe. Prompt `prompts/recommendation/v1.txt`. Deneme: `resources.csv` adayları + Llama 3.1 8B, 9/9 geçerli seçim, 9/9 LLM gerekçesi, 7,8 sn (ilk çağrı 85 sn). SQL geçici tablolarla test edildi; gerçek `resources` tablosuyla deneme T-057'de. Açık soru: analizde artık iki prompt var (`skill_extraction` v1, `recommendation` v1), sözleşmede tek `prompt_version` alanı; T-057'de nasıl yazılacağı kararlaştırılmalı (bkz. T-044).

---

## Sprint 3

### T-054 · AI modülü birim testleri

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P1 · **Efor:** 8 saat · **Alan:** Test & QA
- **Bağımlılık:** T-042
- **Destek:** —
- **Çıktı:** tests/ai
- **Kabul kriteri:** pytest; parsing, PII, çıkarım, eşleştirme için birim testler; kapsama ≥ %70; CI'da zorunlu.
- **Not:** 21.11.2026. Kapsama %96,6 (parsing, pii, extraction, matching, recommendation, embedding, prompts; 376 test). `ai/pyproject.toml`: pytest-cov ve `fail_under = 70`; eşik sadece `pytest --cov` ile devreye girer (tek dosya çalıştırma kırmızı olmasın, #157 incelemesi). Ataberk'e: CI'daki AI işinde komut `pytest -rs --cov` olmalı; AI işini zorunlu kontrollere eklemek (branch koruması); mypy kapsamı #159'da.

### T-055 · Model değerlendirme raporu

- **Durum:** Devam Ediyor
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-043, T-019
- **Destek:** Ataberk, Anıl
- **Çıktı:** eval/report.md
- **Kabul kriteri:** 50 etiketli CV üzerinde precision/recall/F1 (hedef F1 ≥ 0,80); öneri alakalılığı (3 değerlendirici, 1-5, hedef ≥ 4,0); gecikme p50/p95. Final rapor ve TÜBİTAK için.
- **Not (17.12.2026):** Seviye: kılavuzun "1 yıldan kısa iş/staj → beginner" kuralı koda alındı (`extraction/experience.py` `level_from_months`, `burak/seviye-kisa-deneyim`); 50 CV'de F1 aynı (0,90), seviye doğruluğu %74 → %87, unknown 72 → 33, LLM yokken %75 → %88 (`results/2026-12-17-seviye-kisa*.jsonl`, `report.md` → "Seviye"). Golden testlerde 21 yetkinlik unknown → beginner.
- **Not (17.12.2026, 2):** `burak/cikarim-iyilestirme` (#302'nin üstünde): `evaluate.py` "halen"i gold etiket gününe (29.11.2026) göre sayar (`GOLD_DATE`, `--today`; sonuç takvimle kaymaz), deneyim bölümündeki kulüp/CTF/hackathon kayıtları iş sayılmaz (gönüllü görev sayılır), "kalite" artık Kali Linux değil (`extraction/taxonomy.py` `_NO_INFLECT`; ilan ETL'i de bu eşleyiciyi kullanır, Ataberk onayı). 50 CV: F1 0,90 (fazla 104 → 100), seviye %89, LLM yokken %91 (`results/2026-12-17-seviye-kulup*.jsonl`). `taksonomi_onerileri.py --results`: eş anlamlı kaynaklı hatalar bölümü (yanlış eşleşen yazımlar: "izleme"/"monitoring" → Gözlemlenebilirlik, "UI tests" → UI/UX, unvandaki "DevOps"; kaçırılanlar: Performans Optimizasyonu 5, CI/CD 4, Liderlik 3, Test Otomasyonu 3, Express.js 2), Ataberk'e (T-017).
- **Not (21.12.2026):** Eşleyici büyük harfli eş anlamlıyı yazıldığı gibi eşler (`extraction/taxonomy.py`, `burak/harf-duyarli-es-anlamli`): Express.js'e "Express" eklenince "Node.js (Express)" bulunur, "express" fiili bulunmaz. Ataberk listeye ekleyince LLM'siz 50 CV'de +2 doğru (syn-016, syn-022), 0 yanlış pozitif. Bunun için `scraper/collector/taxonomy.py`'deki "eş anlamlı küçük harf olmalı" kuralının gevşemesi gerekiyor (Ataberk).
- **Devam notu (16.12.2026):** Yapılan: `ai/eval/scripts/evaluate.py` (üretim zinciri PDF → OCR → maskeleme → v1+LLM, gold'a göre P/R/F1, seviye, gecikme) ve rapor `ai/eval/report.md` `main`'de (#289). Son ölçüm 16.12, #290 (satır kayması, Türkçe ekler, sertifika adları) ve #293 (akışlı LLM yanıtı) dahil (`results/2026-12-16-akis-tam.jsonl`): 50 CV F1 0,90 (metinli 0,90, taranmış 0,89; hedef ≥ 0,80 ✓), taksonomi içi 0,94, seviye doğruluğu %74, çıkarım p50/p95 3,6/5,5 sn (GPU), maskeleme sonrası açıkta kalan ad/iletişim 0/0. Yanıt üçte birde kesilince F1 0,89, LLM yokken 0,88 (`results/2026-12-16-akis-2sn.jsonl`, `-llm-yok.jsonl`). · Sıradaki adım: (1) Ataberk ve Anıl 3–4'er CV kontrol eder (T-019), sonra `evaluate.py report --tag 2026-12-16-akis-tam` tekrarlanır; (2) öneri alakalılığı: 10 CV prova ortamında, 3 değerlendirici (`ai/eval/relevance/README.md`); (3) production'da tüm zincirin gecikmesi (`ai/eval/scripts/log_ozeti.py`, T-056). Üçü bitince durum Tamamlandı. · Açık sorular / engeller: (1) ve (2) ekip üyelerine, (3) production'a bağlı. Ataberk'e: taksonomide Express.js'e `express` eş anlamlısı. · Branch: — (iş main'de)

### T-057 · AI worker'ının kuyruğa entegrasyonu

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-039 (Anıl), T-043
- **Destek:** Anıl
- **Çıktı:** worker servisi
- **Kabul kriteri:** Celery worker eşzamanlılık = 1 (RAM koruması), görev zaman aşımı, başarısız işler için hata kaydı ve kullanıcıya anlamlı mesaj; LLM düşerse v1 sözlük sonucuyla devam.
- **Not:** 05.12.2026. AI zinciri `ai/pipeline` (`analyze_cv`): PDF (taranmışsa Tesseract OCR) → maskeleme → çıkarım v2 → eşleştirme → öneri; sözleşme hata kodları, 165 sn bütçe, LLM düşerse v1 sözlük + kurallı öneri. Eşzamanlılık 1, 180 sn sınır ve hata kaydı Anıl'ın işçisinde (T-039, #123); `AiAnalyzer` (#173). İşçi imajı `ai/Dockerfile` (bağlam repo kökü: `docker build -f ai/Dockerfile .`; CPU torch, NER ve embedding modelleri imaja gömülü, çalışırken çevrimdışı; Tesseract + `tur`). Uçtan uca deneme (Anıl, #176): imaj gerçek Postgres, Redis ve Ollama (llama3.1:8b, CPU) ile syn-004 → Backend Developer `done` (19 mevcut, 55 eksik, 41 ilan); çıkarım 78,5 sn, öneri LLM'i zaman aşımına düştü ve kurallı öneriyle tamamlandı (LLM düşünce devam kriteri); işçinin en yüksek belleği 1,44 GB. İnceleme düzeltmeleri: NER'in sadece safetensors ağırlığı indirilir (~850 MB az; imaj 6,1 GB ölçüldü), model klasörü işçi kullanıcısına ait. CPU'da süre T-056'da. Altyapı (Ataberk): CI'da imaj derleme (#177), `deploy.yml`/`security.yml` matrisi ve `infra/pc/compose.yml`'de `worker-ai` (OLLAMA_MODEL, CV_REDIS_URL, start_period ≥ 120 sn, `depends_on: ollama`).

### T-060 · React Native (Expo) proje kurulumu

- **Durum:** Tamamlandı
- **Tarih:** 30.11.2026 – 06.12.2026 · **Öncelik:** P0 · **Efor:** 6 saat · **Alan:** Mobil
- **Bağımlılık:** T-040 (Anıl)
- **Destek:** Anıl
- **Çıktı:** mobile/ iskeleti
- **Kabul kriteri:** Expo + TypeScript; web ile ortak API istemcisi ve tipler; expo-secure-store ile token saklama; EAS Build yapılandırması.
- **Not:** 21.11.2026. `mobile/`: Expo SDK 58 + TypeScript (5.9, web ile aynı ana sürüm; openapi-typescript TS 6'yı desteklemiyor). Tipler web'in `openapi.json`'ından `npm run gen:api` ile üretilir, istemci web'deki gibi `openapi-fetch` + aynı yenileme kuralları (`src/auth/session.ts`). Refresh token `expo-secure-store`'da (bu cihaza özel), access token bellekte. `eas.json`: `preview` (APK) ve `production` (AAB), API `https://api.cvnebakalim.com`; ilk EAS derlemesi için Expo hesabı ve `eas init` gerekir. `npm run typecheck` temiz, `expo export --platform android` paketliyor. `package-lock.json` eklendi (güvenlik raporu G-8); `npm audit`: 3 orta seviye, Expo'nun derleme aracındaki minimatch (uygulamaya girmiyor, düzeltme Expo güncellemesiyle). Ekran şimdilik backend sağlığı; giriş ve CV yükleme T-061.

### T-061 · Mobil ekranlar — giriş, KVKK onayı, CV yükleme

- **Durum:** Devam Ediyor
- **Tarih:** 07.12.2026 – 13.12.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** Mobil
- **Bağımlılık:** T-060, T-039 (Anıl)
- **Destek:** Anıl
- **Çıktı:** Mobil akış (1/2)
- **Kabul kriteri:** Giriş/kayıt, KVKK onayı, CV seçme (expo-document-picker), analiz bekleme ekranı. Android cihazda test.
- **Devam notu (15.12.2026):** Yapılan: ekranların tamamı `main`'de (#161 ve sonrası; kayıtta açık rıza yok, karar #45). 16.12 (`burak/olcum-araclari`): API tipleri #288'den sonra yeniden üretildi (`npm run gen:api`), deneme listesine önbellek kopyası, 401 yenileme, ağ yokken ve canlı backend (T-096) adımları eklendi (`mobile/README.md`). #269 15.12'de `main`'e birleşti (CV yüklemesi Expo SDK 58 `fetch`'iyle uyumlu, `src/analysis/uploadForm.ts`; zaman aşımı, ağ hatası, hata ekranı, erişilebilirlik); main CI ve sunucuya yükleme yeşil; `npm test`, typecheck ve lint temiz. · Sıradaki adım: Android emülatöründe (karar #46) uçtan uca deneme: kayıt → giriş → PDF seç → yükle → bekleme → sonuç/hata; yüklemeden sonra önbellek kopyasının silindiğini ve 401'den sonra yüklemenin yenilendiğini doğrula. Sorun yoksa durum Tamamlandı. · Açık sorular / engeller: bu bilgisayarda Android SDK/emülatör kurulu değil (Android Studio indirmesi Burak'ın onayını bekliyor); kod tarafında açık iş yok. · Branch: — (iş main'de)

---

## Sprint 4

### T-056 · Çıkarım performans optimizasyonu

- **Durum:** Devam Ediyor
- **Tarih:** 14.12.2026 – 20.12.2026 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-055
- **Destek:** Ataberk
- **Çıktı:** Performans notu
- **Kabul kriteri:** Modeli bellekte tutma (keep_alive), num_ctx sınırlama, prompt kısaltma, aynı CV hash + pozisyon için sonuç önbelleği. Hedef analiz süresi p95 < 120 sn (CPU) / < 30 sn (GPU).
- **Devam notu (17.12.2026):** Yapılan: #293 (akışlı LLM yanıtı, bütçe 165 → 110 sn), #295 (`log_ozeti.py`, `OLLAMA_NUM_CTX`) ve #296 (logda `stats.num_ctx`, pencere karşılaştırması, yarım yanıtın doğrulanması) `main`'de. Sonuç önbelleği #294 ile backend'de (Anıl): aynı CV + pozisyon tekrar yüklenince kuyruğa girmeden kopyalanır, POST yanıtı `done`. `burak/onbellek-uyumu`: LLM'in düştüğü adım `prompt_version`'da `-yedek` ile işaretlenir (`pipeline.prompt_version`, `Recommendation.rule_only`); yedek sonuç tam sonuç yerine kopyalanmaz; `geri_bildirim.py` "LLM yolu" kırılımı; `duman_testi.py` önbellek adımı (`--onbellek-yok`); mobil bekleme ekranı anında `done`'u zaten karşılıyor (API tipleri yeniden üretildi). 50 CV: tam yanıt F1 0,90, yarım 0,89, LLM yok 0,88 (`ai/eval/performans.md`). · Sıradaki adım: Ataberk production'da `python ai/eval/scripts/log_ozeti.py ai-log.txt --since 2026-12-16T18:00` (komut `ai/eval/README.md` → "Production analiz süresi"); p95 < 120 sn ise go-live #32 Uygun ve durum Tamamlandı; değilse önce işçiye `OLLAMA_NUM_CTX=4096`, sonra Ollama'ya `OLLAMA_FLASH_ATTENTION=1` + `OLLAMA_KV_CACHE_TYPE=q8_0`, her adımdan sonra aynı ölçüm. · Açık sorular / engeller: ölçüm Ataberk'e bağlı. Anıl'a öneri: `copy_cached`'in güncel sürüm sorgusu `-yedek` sürümleri atlayabilir (`ai/eval/performans.md` → "Sonuç önbelleği"). · Branch: `burak/onbellek-uyumu`

### T-062 · Mobil ekranlar — sonuç panosu, kaynaklar, profil

- **Durum:** Devam Ediyor
- **Tarih:** 14.12.2026 – 20.12.2026 · **Öncelik:** P0 · **Efor:** 12 saat · **Alan:** Mobil
- **Bağımlılık:** T-061, T-048 (Anıl)
- **Destek:** Anıl
- **Çıktı:** Android emülatöründe (Expo) uçtan uca çalışan uygulama (karar #46)
- **Kabul kriteri:** Sonuç panosu, kaynak detayı, geçmiş analizler, profil ve hesap silme; Android AAB üretimi (EAS Build).
- **Not (06.12.2026):** Karar #46 (Burak onayladı): mobil uygulama mağazaya çıkmıyor; kabul kriterindeki "Android AAB üretimi (EAS Build)" maddesi kalktı, yerine uygulamanın Android emülatöründe (Expo) uçtan uca çalıştırılması gelir. Expo hesabı ve `eas init` gerekmez.
- **Not (06.12.2026):** Karar #45'e uyum (`burak/mobil-acik-riza`, #209'dan sonra birleşir): kayıtta açık rıza istenmiyor, profildeki açık rıza ver/geri al düğmeleri ve `CONSENT_WITHDRAWN` ipucu kalktı, onay sürümü `2026-12`, API tipleri #209'un şemasından.
- **Not (16.12.2026):** #288 (hesap ve analiz silme anında ve kalıcı) sonrası profil ekranındaki silme metni web'le aynı yapıldı (\"30 gün sonra\" ifadesi kalktı; `src/screens/ProfileScreen.tsx`, `burak/olcum-araclari`).
- **Devam notu (15.12.2026):** Yapılan: sonuç panosu (`src/analysis/ResultView.tsx`), kaynak detayı, geçmiş (sayfalama, silme), profil ve hesap silme `main`'de; bu ekranların hata ve yükleme durumları #269 ile 15.12'de `main`'e girdi. · Sıradaki adım: T-061 ile aynı emülatör denemesinde sonuç → kaynak → geçmiş → profil → hesap silme akışı; sorun yoksa durum Tamamlandı (AAB ve Expo hesabı gerekmez, karar #46). · Açık sorular / engeller: emülatör kurulumu (T-061 ile aynı); verileri indirme mobilde yok, web'e yönlendiriliyor. · Branch: — (iş main'de)

### T-074 · Prompt injection koruması ve çıktı doğrulama

- **Durum:** Tamamlandı
- **Tarih:** 14.12.2026 – 20.12.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-032
- **Destek:** —
- **Çıktı:** ai/guard modülü
- **Kabul kriteri:** CV metni veri olarak işaretlenir (talimatlar yok sayılır); çıktı Pydantic ile doğrulanır; 2 başarısız denemede sözlük tabanlı sonuca düşülür.
- **Not:** Ayrı `ai/guard` yerine koruma LLM çağrısının yanında, `ai/extraction/llm.py` içinde (tek LLM çağrı noktası). Prompt `skill_extraction:v2`: CV `<cv>…</cv>` arasında veri, içindeki talimatlar yok sayılır; metindeki `<cv>`/`</cv>` taklitleri ve `<|...|>` sohbet belirteçleri gönderilmeden silinir. Yanıt Pydantic (`LlmResponse`, öğe bazında tolerans) ile doğrulanır; görünmez karakterler (U+200B vb.) de silinir; bozuk yanıtta 1 kez daha, farklı seed ile sorulur (çıkarımın 90 sn sınırı içinde kalırsa, #158 incelemesi), 2. başarısızlıkta v1 sözlük sonucu (`llm_error=INTERNAL`); zaman aşımında tekrar yok. Gerçek Ollama (llama3.1:8b) denemesi: model enjeksiyona kısmen uydu ve 7 uydurma yetkinlik önerdi, hepsi birleştirme kuralıyla atıldı (metinde/v1'de yok). Kalan risk: LLM, v1'de seviyesi bilinmeyen yetkinliklerin seviyesini doldurduğu için enjeksiyon seviyeyi şişirebilir; bu sadece CV sahibinin kendi analizini etkiler (CV'ye "ileri düzey" yazmakla aynı). `prompt_version` artık `skill_extraction:v2`.

### T-058 · Uçtan uca pipeline testleri (golden test)

- **Durum:** Tamamlandı
- **Tarih:** 21.12.2026 – 27.12.2026 · **Öncelik:** P1 · **Efor:** 6 saat · **Alan:** Test & QA
- **Bağımlılık:** T-057
- **Destek:** —
- **Çıktı:** tests/e2e_pipeline
- **Kabul kriteri:** 10 örnek CV: PDF → sonuç JSON; beklenen yetkinlikler sabit; şema doğrulaması. Prompt/model değişikliğinde regresyon yakalar.
- **Not:** `ai/tests/e2e_pipeline/` (21.11.2026): `eval/dataset/synthetic` içindeki 10 sentetik PDF (8 metin, 2 taranmış) `analyze_cv` ile çalıştırılır; sonuçlar `golden/<cv_id>.json` ile birebir karşılaştırılır (prompt sürümü hariç), `jsonschema` ile sözleşmeye göre doğrulanır, CV başlığındaki uydurma kişisel bilgilerin sonuçta olmadığı denetlenir. CI'da LLM yok sayılır (belirleyici); `CAREERAI_OLLAMA_TEST=1` ile gerçek modelde golden yetkinliklerin kaybolmadığı denetlenir (llama3.1:8b, 8 CV, 92 sn, geçti). Pozisyon talebi `roles.json`'da sabit sahte veri. Taranmış CV'ler OCR (T-029) gelince golden yenilenmeli. PR, T-057 (#155) birleştikten sonra açılır (onun dalına kurulu).

### T-073 · Temel sızma testi

- **Durum:** Tamamlandı
- **Tarih:** 21.12.2026 – 27.12.2026 · **Öncelik:** P0 · **Efor:** 8 saat · **Alan:** Güvenlik & KVKK
- **Bağımlılık:** T-064 (Ataberk)
- **Destek:** Ataberk
- **Çıktı:** Sızma testi raporu
- **Kabul kriteri:** OWASP ZAP baseline; manuel: başkasının analizine erişim (IDOR), kötü amaçlı PDF yükleme, aşırı büyük dosya, JWT manipülasyonu, CV içine gömülü prompt injection.
- **Not (06.12.2026):** Rapor `ai/eval/sizma-testi.md`; kötü amaçlı PDF testleri `ai/tests/parsing/test_malicious_pdf.py`. Düzeltilen 3 bulgu: sıkıştırma bombası ve kelime yığını (PyMuPDF ön ölçümü, `MAX_CONTENT_BYTES` 10 MB / `MAX_TEXT_CHARS` 50 bin → `PDF_TOO_LARGE`), LLM penceresini aşan metin (`MAX_LLM_CHARS` 16 bin, ölçüldü 5.664 token). IDOR ve JWT backend testleriyle karşılanıyor (raporda liste). **OWASP ZAP baseline Ataberk'e devredildi** (Burak'ın dizüstünde Docker yok; komut ve hedefler raporun "Kalan" bölümünde); bulgular rapora eklenir.

### T-081 · Model kartı ve sınırlılıklar

- **Durum:** Tamamlandı
- **Tarih:** 21.12.2026 – 27.12.2026 · **Öncelik:** P1 · **Efor:** 3 saat · **Alan:** Dokümantasyon
- **Bağımlılık:** T-055
- **Destek:** —
- **Çıktı:** docs/model-card
- **Kabul kriteri:** Kullanılan modeller, değerlendirme sonuçları, bilinen sınırlılıklar ve yanlılık riskleri; kullanıcıya gösterilen sorumluluk reddi metni.
- **Not (05.12.2026):** `docs/model-card.md` (modeller, veri, T-055 sonuçları (06.12: v3 + OCR ölçümüyle güncellendi); 16.12: #290 ve #293 sonrası F1 0,90 ölçümüyle güncellendi, sınırlılık 10 production süresine göre yeniden yazıldı, 10 sınırlılık, yanlılık riskleri, TR/EN sorumluluk reddi). Sorumluluk reddi mobilde gösteriliyor (`ResultView` `DISCLAIMER`); web için aynı metin Anıl'a iletildi. Sayılar T-055 ön sonucu: T-055 son ölçümü bitince kartın değerlendirme tablosu güncellenir (kartın "Bakım" bölümü).

---

## Sprint 5

### T-083 · Beta hata düzeltmeleri — AI

- **Durum:** Yapılacak
- **Tarih:** 28.12.2026 – 10.01.2027 · **Öncelik:** P0 · **Efor:** 10 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-082 (Anıl)
- **Destek:** —
- **Çıktı:** Kapanmış issue'lar
- **Kabul kriteri:** Beta'da bulunan çıkarım/eşleştirme hataları; golden testlere yeni vakalar eklenir.

### T-077 · iOS TestFlight (v1.1 hazırlığı)

- **Durum:** İptal (karar #46: mobil uygulama mağazaya çıkmıyor, bilgisayarda çalıştırılarak gösteriliyor)
- **Tarih:** 04.01.2027 – 10.01.2027 · **Öncelik:** P2 · **Efor:** 6 saat · **Alan:** Mobil
- **Bağımlılık:** T-062
- **Destek:** Anıl
- **Çıktı:** TestFlight build
- **Kabul kriteri:** Apple Developer Program (yıllık ücret); EAS Build ile bulutta derleme (Mac gerekmez); TestFlight dahili test. Mağaza yayını v1.1'de.

### T-086 · Geri bildirime göre prompt ve eşik ayarı

- **Durum:** Yapılacak
- **Tarih:** 04.01.2027 – 10.01.2027 · **Öncelik:** P1 · **Efor:** 8 saat · **Alan:** AI / NLP
- **Bağımlılık:** T-082 (Anıl)
- **Destek:** —
- **Çıktı:** prompt v-next + eval sonucu
- **Kabul kriteri:** Kullanıcı puanları düşük analizler incelendi; eşik ve prompt güncellendi; değerlendirme yeniden koşturuldu (F1 düşmedi).
- **Not (06.12.2026):** Hazırlık: geri bildirim dışa aktarma sorgusu (`ai/eval/feedback/export.sql`, salt okunur, kimlik/hash almaz) ve rapor betiği (`ai/eval/scripts/geri_bildirim.py`: puan dağılımı, pozisyon/prompt kırılımı, düşük puanla sık geçen eksik yetkinlik/kaynak/sağlayıcı, maskelenmiş yorumlar). Beta (T-082) geri bildirimi gelince: Ataberk sorguyu çalıştırır, rapor üretilir, ayarlar yapılır. Adımlar: `ai/eval/feedback/README.md`.

---

## Sprint 6

### T-098 · Bitirme projesi final raporu

- **Durum:** Devam Ediyor
- **Tarih:** 11.01.2027 – 31.01.2027 · **Öncelik:** P0 · **Efor:** 16 saat · **Alan:** Dokümantasyon
- **Bağımlılık:** T-055
- **Destek:** Ataberk, Anıl
- **Çıktı:** Final raporu
- **Kabul kriteri:** Giriş, literatür, yöntem, mimari, uygulama, değerlendirme sonuçları, sonuç ve gelecek çalışmalar. Üniversite şablonuna uygun.
- **Devam notu (17.12.2026):** Yapılan: 17.12: 5.4'e sonuç önbelleği (#294) ve `-yedek` işareti paragrafı, 6.3'ten önbellek maddesi çıktı (yapıldı), test sayısı 993, 4.5'e mobil ayrıntılar (token yenileme, önbellek kopyasının silinmesi, 23 test; "onay yönetimi" → "onay kayıtları"), Tablo 2 17.12 sayımı (aynı: 76/97, 642/819; 270 birleştirilen değişiklik). 16.12 (3): iç kapak eklendi (öğrenci numaraları `[DOLDUR]`, teslim kopyasında), test sayısı 987, 5.4'e production süresinin log kaynağı, 6.2'ye taksonomi dışı 81 ad; Word üretimi için `docs/ara-rapor/uret.py`'de gerekenler README'de (Anıl'ın betiği: kaynak/çıktı parametresi, `###` başlık, şekil tablosu). 16.12 (2): ortak bölümlerin taslağı yazıldı: özet (181 kelime) ve abstract, 1. giriş (Cv'ne Bakalım!, karar #34/#46), 2. literatür (2.1 dil modeli ve RAG paragraflarıyla, 2.2), 3.1 genel mimari (canlı ortamdaki servisler, cv-redis, Cloudflare Tunnel), 4.7 iş bölümü Tablo 2 (görev dosyalarından: 76/97 görev, 642/819 saat; 267 birleştirilen değişiklik), 6.1 sonucun giriş paragrafı, 6.3'e donanım maddesi, kısaltmalar dizini, kaynakça ara raporla birleştirildi (15 künye, alfabetik), tablolar numaralandı (1–4); 3.2 ve 3.2.6'ya 110 sn bütçe ve akışlı yanıt eklendi. Özet ve abstract'taki production p95 `[DOLDUR]` (ölçülmedi). 16.12 (1): 5.1, 5.4, 6.1 ve test sayısı (957) T-055'in 16.12 ölçümüyle (F1 0,90, #290 dahil) güncellendi; 5.4'e production süre sorunu ve akışlı yanıt düzeltmesi (#293) eklendi. 15.12: yapay zekâ kaynaklarının künyeleri yayıncı kayıtlarından teyit edildi, metne atıflar eklendi (Akdeniz 2023 eklendi); dal main ile güncellendi; 5.1, 5.2, 5.4, 6.1, 6.2 ve test sayısı (879) T-055'in 15.12 ölçümüyle (F1 0,89, seviye %74, çıkarım p50/p95 3,5/5,3 sn) güncellendi. Önceki: `docs/final-rapor/final-rapor.md` iskeleti (ara raporla aynı yapı) ve yapay zekâ/mobil bölümleri tam metin (3.2 analiz hattı, 3.5 yöntem, 4.2, 4.5, 5.1, 5.3–5.5, 6.2–6.3); bölüm sahipleri `docs/final-rapor/README.md`'de. 06.12: 5.1 ve 5.4 T-055'in v3 + OCR ölçümüyle güncellendi. 10.12: 5.1, 5.4 son ölçümle (F1 0,88, seviye %72, 823 gold), 5.2 maskeleme (50 CV'de açıkta kalan ad/iletişim 0) yazıldı; test sayısı (510), imaj boyutu (6,1 GB), karar #46 mobil notu eklendi; 3.6 yapay zekâ araçları, 6.1 yapay zekâ sonucu, 6.3 yapay zekâ gelecek çalışmaları ve yapay zekâ kaynakları (künyeler teyit edilmeli) yazıldı. · Sıradaki adım: ekip ortak taslakları (özet, giriş, literatür, 3.1, 4.7) okuyup düzeltir; Ataberk (3.3, 4.1, 4.6) ve Anıl (3.4, 4.3, 4.4) bölümlerini yazar, kendi kaynaklarını ekler; production p95 (`ai/eval/scripts/log_ozeti.py`) özet, abstract ve 5.4'e; öneri alakalılığı (5.3); gold kontrolü bitince 5.1 teyidi; Android emülatör denemesi (4.5); Word'e aktarım (`docs/ara-rapor/uret.py` final rapora uyarlanacak: dosya adı, şekiller). · Açık sorular / engeller: teslim tarihi ve şablon hocadan teyit edilecek. · Branch: burak/final-rapor

### T-096 · Canlı smoke test

- **Durum:** Yapılacak
- **Tarih:** 18.01.2027 – 18.01.2027 · **Öncelik:** P0 · **Efor:** 3 saat · **Alan:** Go-Live
- **Bağımlılık:** T-094 (Ataberk)
- **Destek:** Ataberk, Anıl
- **Çıktı:** Smoke test kaydı
- **Kabul kriteri:** Gerçek hesapla: kayıt → CV yükle → sonuç → kaynak → hesap sil. Web, Windows, macOS, Android ayrı ayrı.
- **Not (06.12.2026):** Karar #46: Android denemesi mağaza sürümüyle değil, Android emülatöründe (Expo) canlı backend'e karşı yapılır.
- **Not (16.12.2026):** API akışının tamamını tek komutla deneyen duman testi `main`'de (#291): `python ai/eval/scripts/duman_testi.py --base https://api.cvnebakalim.com` (kayıt → giriş → sentetik CV → sonuç, kuyruk dahil en fazla 360 sn → kaynak → analiz ve hesap silme; `ai/eval/README.md`). Ataberk ilk çalıştırmayı prova ortamında yapacak. Web, Windows, macOS ve Android (emülatör, `mobile/README.md` deneme listesi) ayrıca elle denenir.

# ai/ — Sahibi: Burak

PDF ayrıştırma ve OCR, kişisel veri maskeleme, yetkinlik çıkarımı, embedding, eşleştirme, kaynak önerisi (Ollama).

Girdi: `contracts/job_posting.schema.json` · Çıktı: `contracts/analysis_result.schema.json`

## Kurulum ve test

Python 3.12 gerekir. `ai/` klasöründe:

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
mypy .                            # eval/tests dahil temiz (15.12); yeni modüller kendiliğinden girer
```

Testler gerçek CV kullanmaz; PDF'ler test sırasında bellekte üretilir. `pytest --cov` kapsamayı ölçer ve %70'in altında hata verir (T-054, `pyproject.toml`; CI bu komutla çalışır, düz `pytest` ve tek dosya çalıştırma eşiğe takılmaz); 10.12.2026'da %97,8 (torch ve veritabanı testleri dahil değil: `TEST_DATABASE_URL`, `CAREERAI_EMBEDDING_TEST`).

## Modüller

| Modül | Görev | Durum |
|---|---|---|
| `parsing/` | PDF → metin (T-020) | ✅ |
| `ocr/` | Taranmış CV için OCR (T-029) | Hazır; analiz akışına bağlı, 5 CV'de karakter doğruluğu %97,6–98,7 |
| `pii/` | Kişisel veri maskeleme (T-030) | ✅ |
| `extraction/` | Yetkinlik çıkarımı (T-031 v1 sözlük + kural; T-032 LLM; seviye süre/yer kuralı) | ✅ |
| `prompts/` | Versiyonlu LLM prompt'ları (T-044) | ✅ (`skill_extraction:v3`, `recommendation:v1`) |
| `embedding/` | Yetkinlik ve ilan vektörleri, pgvector (T-041) | ✅ |
| `matching/` | Uyum skoru ve eksik yetkinlikler (T-042) | ✅ |
| `recommendation/` | Eğitim kaynağı önerisi (T-043) | ✅ |
| `pipeline/` | Analiz zinciri (T-057), golden test (T-058) | ✅ |
| `eval/` | Etiketli değerlendirme seti ve araçları (T-019) | Devam ediyor |
| `eval/benchmark/` | Yerel LLM benchmark'ı (T-018): Llama 3.1 8B seçildi, karar #26 | ✅ |

### `pipeline` — analiz zinciri (T-057)

```python
from pipeline import AnalysisError, analyze_cv

try:
    out = analyze_cv(pdf_bytes, role_id=3, conn=psycopg_conn)  # embed=default_encoder().encode isteğe bağlı
except AnalysisError as e:
    e.code  # PDF_UNREADABLE | PDF_TOO_LARGE | NO_TEXT_FOUND | INTERNAL (sözleşmedeki error.code)
out.result  # target_role, postings_analyzed, match_score, present_skills, missing_skills, model
out.stats  # loglanabilir: sayfa, dil, maskelenen alan sayıları, adım süreleri, LLM hata kodları
```

- **Sıra:** PDF → metin (`parsing`) → dil tahmini → maskeleme (`pii`, NER kuruluysa BERTurk) → çıkarım v2 (`extraction.llm`) → eşleştirme (`matching`, `role_skill_stats`) → öneri (`recommendation`, `resources`). Backend'in `output_from_result` fonksiyonu `out.result`'ı doğrudan okur.
- **Gizlilik:** PDF ve ham metin sadece fonksiyonun içinde bellekte; yazılmaz, loglanmaz, sonuçta yok. LLM'e maskelenmiş metin, öneri adımına sadece yetkinlik adları gider. Hata mesajları sadece kod taşır.
- **Süre:** analiz işçisinin sınırı 180 sn; zincir 110 sn bütçeyle çalışır (hedef p95 < 120 sn, go-live #32). Çıkarım en fazla 55 sn bekler (yavaş makinede öneriye de süre kalsın), LLM çağrılarının zaman aşımı kalan süreye göre kısalır; 20 sn'den az kaldıysa LLM atlanır. LLM yanıtı akışla okunur: süre dolunca tamamlanmış yetkinlikler/seçimler kullanılır (`stats`: `*_llm_partial`), hiçbiri tamamlanmadıysa çıkarım v1 sözlük sonucuyla, öneri kurallı sıralamayla devam eder; analiz yine tamamlanır (`stats` hata kodunu taşır). Ölçüm: `eval/performans.md`; production loglarından p50/p95: `eval/scripts/log_ozeti.py`.
- **Taranmış PDF:** metin 200 karakterden azsa Tesseract OCR devreye girer (`extract_with_ocr`, T-029; `stats.ocr`, `stats.ocr_s`). OCR'dan sonra da metin yoksa `NO_TEXT_FOUND`, Tesseract çalışamazsa `INTERNAL`.
- **`model.prompt_version`:** iki prompt tek alanda, ör. `"skill_extraction:v3,recommendation:v1"` (karar önerisi #38). Bir adımın LLM'i sonuç üretemediyse (hata, zaman aşımı, süre kalmadı) o adımın sürümüne `-yedek` eklenir: `"skill_extraction:v3-yedek,recommendation:v1"`. Backend'in sonuç önbelleği (#294) aynı sürümdeki sonucu kopyaladığı için LLM'siz sonuç tam sonuç yerine kopyalanmaz; geri bildirim raporu da bunları ayrı gösterir. Yarım yanıt (`*_llm_partial`) işaretlenmez.
- **Deneme (21.11.2026):** 3 TR sentetik CV (`eval/dataset/cv_specs`, syn-005…007), gerçek Ollama (Llama 3.1 8B, bu bilgisayar), sahte veritabanı: CV başına 10–28 sn (çıkarım 7–16 sn, öneri 0–2,4 sn), LLM hatası yok; ad, e-posta, telefon maskelendi.

#### Golden test (T-058)

`tests/e2e_pipeline/`: 10 sentetik CV (`eval/dataset/synthetic/syn-004..013.pdf`) zincirden geçer, sonuç
`golden/<cv_id>.json` ile birebir karşılaştırılır ve `contracts/analysis_result.schema.json` ile doğrulanır; CV
başlığındaki uydurma ad/e-posta/telefon sonuçta geçmemeli. Pozisyon talebi ve kaynaklar sabit sahte veri
(`roles.json`), veritabanı gerekmez. CI'da LLM yok sayılır (v1 + kurallı öneri, belirleyici); ad tespiti sadece
kurallarla. Taranmış iki CV (syn-009, syn-012) `NO_TEXT_FOUND` bekler: OCR çıktısı Tesseract sürümüne göre değiştiği için golden testinde OCR kapalıdır (OCR'ın kendisi `tests/ocr` ve `ocr_accuracy.py` ile ölçülür).

```bash
CAREERAI_OLLAMA_TEST=1 pytest tests/e2e_pipeline     # gerçek model: golden yetkinlikler kaybolmamalı (~1,5 dk)
CAREERAI_GOLDEN_UPDATE=1 pytest tests/e2e_pipeline   # bilerek yapılan değişiklikten sonra golden'ı yenile, farkı incele
```

### `parsing` — PDF metin çıkarma

```python
from parsing import PdfError, extract_text

try:
    result = extract_text(pdf_bytes)  # bytes; dosya diske yazılmaz
except PdfError as err:
    err.code  # sözleşmedeki kod: PDF_UNREADABLE / PDF_TOO_LARGE
    err.message  # kullanıcıya gösterilecek Türkçe mesaj
else:
    result.text  # okuma sırasına dizilmiş metin
    result.needs_ocr  # < 200 karakter → OCR'a (T-029) gönder
    result.backend  # "pdfplumber" veya yedek "pymupdf"
    result.multi_column_pages  # sütunlu düzen algılanan sayfa sayısı
```

- **Kütüphaneler:** önce pdfplumber; hata verirse veya az metin çıkarsa PyMuPDF denenir, uzun sonuç alınır. İki kütüphane de kelimeleri koordinatlarıyla verir, okuma sırası tek yerde (`parsing/layout.py`) hesaplanır.
- **Çok sütunlu CV:** sayfanın ortasında dikey boşluk aranır; varsa önce üst başlık (ad, iletişim), sonra sol, sonra sağ sütun okunur. Satırları aynı hizada olan iki sütun tablo sayılır ve satır satır okunur ("Python Orta").
- **Sıra dışı PDF'ler (14.12.2026, `tests/parsing/test_unusual_pdfs.py`):** kalın görünsün diye iki kez basılmış harf bir kez okunur ("PPyytthhoonn" → "Python"); harf aralığı açılmış başlık ve ad birleştirilir ("D E N E Y İ M"); yan veya ters kaydedilmiş sayfa düzeltilir (`backends.upright`); fontunun harf eşlemesi bozuk PDF'te (karakterlerin %10'undan fazlası okunamıyorsa, `garbled`) PyMuPDF, o da okuyamazsa OCR denenir; bazı fontlarda gizli tire olarak çıkan "-" geri konur; "Java™", "C♯" gibi işaretler ada karışmaz. Değerlendirme setindeki 50 CV'nin metni bu değişikliklerle birebir aynı kaldı.
- **Hatalar:** PDF değil / bozuk / şifreli → `PDF_UNREADABLE`; > 5 MB veya > 5 sayfa → `PDF_TOO_LARGE`. Ayrıntılı sebep `err.reason`'da (loglar için).
- **KVKK:** girdi bellekte işlenir; CV metni hiçbir yerde loglanmaz (sadece hata türü loglanır). Testlerden biri dosya yazma ve geçici dosya açma çağrılarını engelleyerek bunu doğrular.
- **Lisans notu:** PyMuPDF AGPL lisanslıdır; akademik/açık kaynak kullanımda sorun yok, ticari kullanımda gözden geçirilmeli.

### `ocr` — taranmış CV için OCR (T-029)

```python
from ocr import OcrError, extract_with_ocr
from parsing import PdfError

try:
    result = extract_with_ocr(pdf_bytes)  # worker'ın giriş noktası; dijital PDF'te OCR çalışmaz
except PdfError as err:
    err.code  # PDF_UNREADABLE / PDF_TOO_LARGE / OCR'dan sonra da metin yoksa NO_TEXT_FOUND
except OcrError:
    ...  # Tesseract çalışmadı: dosyanın değil sistemin sorunu, sözleşmede INTERNAL
else:
    result.text
    result.backend  # "pdfplumber", "pymupdf" veya OCR kullanıldıysa "tesseract"
```

- **Akış:** `extract_text` metni 200 karakterden kısa bulursa sayfalar 300 DPI gri görüntüye çevrilip Tesseract'a (`tur+eng`) verilir; uzun olan metin alınır. Metinli CV'ye eklenmiş taranmış sayfa (metni yok, yarısından fazlası tek görsel) ayrıca OCR'dan geçer; bu sırada Tesseract çalışamazsa diğer sayfaların metniyle devam edilir.
- **KVKK:** görüntü stdin'den gider, metin stdout'tan gelir; geçici dosya yoktur. `pdf2image` ve `pytesseract` bu yüzden kullanılmaz: ikisi de CV'yi geçici dosyaya yazar. OCR metni ve Tesseract'ın stderr'i loglanmaz.
- **Kurulum:** Tesseract 5 ve Türkçe dil paketi gerekir. Debian/Ubuntu: `apt install tesseract-ocr tesseract-ocr-tur`. Windows: `winget install UB-Mannheim.TesseractOCR` sadece `eng` getirir; `tur.traineddata`'yı ([tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast), Debian paketiyle aynı kaynak) `eng`/`osd` ile birlikte bir klasöre koyup `TESSDATA_PREFIX` ile gösterin. PATH'te değilse `TESSERACT_CMD` ile yolunu verin. Kurulu değilse gerçek okuma testi atlanır, diğer testler sahte süreçle çalışır.
- **Ölçüm:** `python eval/scripts/ocr_accuracy.py` (eşik %95, kabul kriteri). 29.11.2026, Tesseract 5.4 (Windows), tessdata_fast: syn-004 %98,1 · syn-006 %98,3 · syn-007 %98,6 · syn-009 %97,6 · syn-010 %98,7. Uçtan uca (LLM'siz) taranmış syn-009: OCR 2,6 sn; gold'daki 24 yetkinliğin 22'si bulundu (eksik: Infrastructure as Code ve taksonomi dışı Trivy; fazla: GitLab).

### `pii` — kişisel veri maskeleme (T-030)

```python
from pii import mask, mask_text

from pii.ner import default_detector

result = mask(cv_text, "tr", detector=default_detector())  # LLM'e sadece result.text gider
result.counts  # {Kind.EMAIL: 1, Kind.PHONE: 1, Kind.NAME: 3, ...} — loglanabilir, kişisel veri içermez
mask_text(text, "en")  # sadece metin, sadece kurallar; scraper/etl/pipeline.py NameMasker imzasıyla aynı
```

| Tür | Etiket | Nasıl |
|---|---|---|
| E-posta | `[E-POSTA]` | düzenli ifade; @ çevresinde boşluk, tam genişlikli ＠, noktalarının çevresi açılmış adres ("ad . soyad @ site . com") ve bot'lardan saklanmış biçim ("ad [at] gmail [dot] com", "ad at gmail dot com") |
| Telefon | `[TELEFON]` | +90/0090/0 önekli 10 hane (cep ve sabit), parantez/nokta/tire; yurt dışı `+` ve `00` önekli numaralar; "Tel:", "Phone:", "Mobile:", "Cep:" etiketinden sonraki her numara (yıl aralığı hariç) |
| TCKN | `[TCKN]` | 11 haneli her sayı (sağlama kontrolü yapılmaz: kaçırmaktansa fazla maskele); "TC Kimlik No:" etiketinden sonra boşluklu yazılmış 11 hane |
| Kimlik no | `[KİMLİK NO]` | "Passport No:", "Pasaport:", "Ehliyet:", "Öğrenci No:", "Sicil No:", "SGK No:", "Vergi No:", "SSN:" etiketinden sonraki numara |
| IBAN | `[IBAN]` | TR IBAN; yurt dışı IBAN (ülke kodu + dörder karakter, en az 12 hane) |
| Bağlantı | `[BAĞLANTI]` | http/www ve küçük harfli alan adları; "Node.js", "ASP.NET", "socket.io" dokunulmaz; etiketli kullanıcı adı ("GitHub: @ad", "LinkedIn: in/ad"; virgüllü liste kullanıcı adı sayılmaz); Skype, Discord, Facebook hesabı |
| Doğum tarihi | `[DOĞUM TARİHİ]` | "Doğum Tarihi:", "D.T.", "Date of birth" sonrası; "Doğum Yılı:", "Doğum Yeri:", "Doğum:"; ayrıca yılı 1950–2012 olan her tam tarih |
| Özel bilgi | `[KİŞİSEL BİLGİ]` | etiketli alanın değeri: medeni hal, cinsiyet, askerlik, uyruk, yaş, din, kan grubu, engellilik ("Medeni Hali: …", "Nationality: …"); "24 yaşında", "24 years old" |
| Adres | `[ADRES]` | "Adres:" etiketi; Mah./Sok./Cad./Bulvarı/Street… ipucu ancak yanında kapı numarası, il veya posta kodu varsa ("Acme Street Labs" adres değil); posta kodu + il veya il + posta kodu ("İzmir 35040"); ABD eyalet + ZIP ve Birleşik Krallık posta kodu; Mahallesi/Sokak/Caddesi tek başına yeter |
| Ad soyad | `[AD SOYAD]` | kurallar (etiketli alan, belgenin ilk satırları, unvanlı adlar, bilinen ilk adla başlayan grup) + yerel BERTurk NER; bulunan adın kelimeleri metnin her yerinde (ör. "Mert'in"). Taksonomi ve unvan kelimeleri (Python, Backend, Developer, Kıdemli…) ad sayılmaz ve yayılmaz |

- **Kabul kriteri:** telefon, e-posta, TCKN %100. Testler 12 telefon biçimi × 6 bağlam, 4 e-posta × 6 bağlam ve 500 rastgele TCKN × 4 bağlamla bunu doğrular; `test_contact_formats.py` yurt dışı ve saklanmış biçimleri (22 vaka) ve bunlara benzeyen teknik metni (8 vaka); ayrıca yetkinlik metninin bozulmadığını (`KEEP` örnekleri) ve sentetik CV'lerde ad/iletişim kalmadığını (PDF → metin → maske) test eder.
- **Ad tespiti: kurallar + NER (karar #24).** `pii/ner.py` yerel `akdeniz27/bert-base-turkish-cased-ner` modelini (MIT, sürüm sabit) kullanır. Modelin parçaladığı kelimeler ("Post" + "##man") tam kelimeye genişletilir; yetkinlik taksonomisindeki kelimeler (`scraper/taxonomy/skills.csv`, başka yol için `CAREERAI_TAXONOMY`) ad sayılmaz. Uzun metin satır sınırlarından 1000 karakterlik parçalara bölünür.
  - Ölçüm (58 öğelik sentetik set, 63 ad kelimesi): kurallar %44 → kurallar + NER + filtre %100, gerçek yanlış pozitif 3. ~420 MB disk, ~760 MB bellek, CV başına ~170 ms (CPU).
  - Kurulum isteğe bağlı: `pip install -e ".[ner]"` (sunucuda torch'un CPU sürümü). Kurulu değilse `default_detector()` None döner ve sadece kurallar çalışır; CI bu şekilde çalışır, gerçek model testi atlanır.
  - Model ilk kullanımda Hugging Face'ten bir kez indirilir; sunucuda imaj derlenirken indirilip `HF_HUB_OFFLINE=1` ile çalıştırılmalı. Metin hiçbir zaman dışarı gönderilmez.

### `extraction` v2 — yerel LLM ile birleşik çıkarım (T-032)

```python
from extraction.llm import extract_skills_v2

result = extract_skills_v2(masked_text, "tr")  # OLLAMA_URL, OLLAMA_MODEL ortam değişkenleri; yoksa yerel llama3.1:8b
result.present_skills()  # sözleşmedeki present_skills (verified dahil)
result.model  # {"name": "llama3.1:8b", "prompt_version": "v3"}
result.llm_error  # None, "LLM_TIMEOUT" veya "INTERNAL"; hata olursa sonuç v1'dir
```

- İstek: JSON şeması (`format`), `temperature` 0,1, prompt `prompts/skill_extraction` (T-044). Zaman aşımı 150 sn.
- Ollama ayarları (T-056, `eval/performans.md`): `num_ctx` 8192 (5 sayfalık CV sığsın; öneri çağrısıyla aynı, yoksa model her çağrıda yeniden yüklenir), `num_predict` 1024, `keep_alive` 30 dk (`OLLAMA_KEEP_ALIVE` ile değişir; `-1` hep bellekte). Yavaş makinede pencere `OLLAMA_NUM_CTX=4096` ile küçültülür; LLM'e giden CV metni de orantılı kısalır (`max_llm_chars()`).
- **v1 temeldir.** LLM'in taksonomiye eşlenen yetkinliği sadece v1'de de varsa kullanılır ve v1'in bilinmeyen seviyesini tamamlar (prompt v3'ten beri LLM'den yıl istenmez; yıl v1'in metinden okuduğu değerdir, T-056). v1'de olmayan taksonomi yetkinliği alınmaz: ya v1 kuralı onu bilerek eledi (istek cümlesi, ders satırı) ya da metinde yok.
- **Halüsinasyon filtresi:** taksonomide olmayan yetkinlik `verified: false` ile eklenir, ama sadece adı CV metninde geçiyorsa. Metinde olmayan ad atılır.
- Model yanıtı ve CV metni loglanmaz; hata ayrıntısı da istisnaya taşınmaz.
- **Doğrulanmamış adların süzgeci (14.12.2026, `extraction/unverified.py`):** metinde geçse de şehir, tarih, firma, okul, unvan, bölüm başlığı ve yarım cümle yetkinlik sayılmaz; sadece "öğrenmek istiyorum/bilmiyorum" cümlesinde veya ders listesinde geçen ad da alınmaz (önceden bu kural yalnız taksonomidekilere uygulanıyordu). "Python 3.11", "REST APIs", "Basic AWS" taksonomideki ada bağlanır. En çok 15 ad (`MAX_UNVERIFIED`). Çıktı sınırına takılıp kesilen yanıtta tamamlanmış öğeler kullanılır. Gerçek modelle 15 sentetik CV'de süzgeç gerçek bir yetkinliği atmadı.
- **Deneme (10.11.2026, 10 TR sentetik CV, llama3.1:8b, geliştirici bilgisayarında GPU):** hata 0; CV başına ~6–9 sn (ilk çağrı model yüklemesiyle 46 sn); v1'in seviyesi bilinmeyen 44 yetkinliğine LLM seviye verdi; 12 doğrulanmamış ad eklendi (ör. Room, DVC, Plastic SCM, "Manuel test"). LLM'in verdiği seviyelerin doğruluğu ölçülmedi: T-019 altın standardı bekleniyor.

### `prompts` — versiyonlu LLM prompt'ları (T-044)

```python
from prompts import get_prompt, model_info

prompt = get_prompt("skill_extraction")  # CURRENT'taki sürüm; ("skill_extraction", "v1") ile sabitlenebilir
model = model_info("llama3.1:8b", prompt)  # {"name": "llama3.1:8b", "prompt_version": "v3"}
```

- Her prompt `prompts/<ad>/<sürüm>.txt` dosyasıdır. Yayımlanmış dosya değiştirilmez: yeni sürüm aç, `CURRENT`'ı güncelle, özetini `tests/prompts/test_library.py` içine ekle.
- `model_info` çıktısı `contracts/analysis_result.schema.json` içindeki `model` nesnesi ve `analyses.model_name` / `analyses.prompt_version` değerleridir.
- Örneklerde gerçek yetkinlik adı yazılmaz (karar #26).

### `matching` — uyum skoru ve eksik yetkinlikler (T-042)

```python
from matching import CvSkill, load_role_demand, match
from embedding import default_encoder

role = load_role_demand(conn, "backend-developer")  # role_skill_stats + skills.embedding (psycopg)
cv = [CvSkill(s["skill"], s.get("verified", True)) for s in result.present_skills()]  # extraction v2
m = match(cv, role.demands, corpus_postings=role.corpus_postings, embed=default_encoder())
(
    m.match_score,
    m.postings_analyzed,
    m.low_data,
    m.missing_skills(),
)  # contracts: match_score, postings_analyzed, missing_skills
```

- **Talep ağırlığı** = pozisyondaki talep oranı × IDF; IDF = ln((1+N)/(1+df)) + 1, N tüm pozisyonların ilanı, df yetkinliği isteyen ilan (`role_skill_stats`'tan). Her yerde istenen yetkinlik (Git, İngilizce) skoru az etkiler. Talep oranı %5'in altındaki uzun kuyruk hesaba katılmaz (`MIN_DEMAND_RATIO`).
- **Uyum skoru** (0–100) = eşleşen yetkinliklerin ağırlığı / pozisyonun toplam ağırlığı.
- **Eşleşme:** taksonomideki yetkinlik adıyla eşleşir (büyük/küçük harf duyarsız). Taksonomide olmayan ad (`verified=False`) kosinüs benzerliğiyle pozisyondaki en yakın yetkinliğe bağlanır, katkısı ağırlık × benzerlik. İki farklı taksonomi yetkinliği vektörle eşlenmez (Redux–Redis, Vite–Vitest çok yakın çıkıyor, T-041 ölçümü).
- **Eşik** ayarlanabilir (`threshold`); varsayılan **0,90**, çünkü e5-small'da 0,80 neredeyse her şeyi eşler (T-041 ölçümü). Kabul kriterindeki 0,80 MiniLM içindi.
- **Eksik yetkinlikler** talep oranına göre (eşitse pozisyona özgü olan önce); `resources` boş liste, T-043 doldurur. **`low_data`**: pozisyonda 50'den az ilan (karar #23, `scraper/etl/stats.py` ile aynı değer, test denetliyor); sözleşmede alanı yok, API/arayüz uyarısı için.
- **Deneme (17.11.2026):** 10 TR sentetik CV (v1 çıkarım) × 12 pozisyonun gerçek istatistiği (`scraper/exports/template_input.json`, pozisyon başına ilk 30 yetkinlik). Hedef pozisyon 9 CV'de 1., birinde 2. sırada; hedef skoru diğer pozisyonların ortalamasından medyan 39 puan yüksek. Skorlar 31–65. Not: en çok istenenler arasında kişisel beceriler (İletişim, Takım Çalışması) var ve CV'de açıkça yazılmadıkça eksik çıkıyor; T-043'te öneri listesinde nasıl sunulacağı düşünülmeli.

### `recommendation` — eğitim kaynağı önerisi (T-043, RAG)

```python
from recommendation import load_candidates, recommend

candidates = load_candidates(conn, [x.skill for x in m.missing])  # resources (sadece canlı link) + skills
rec = recommend(
    m.missing, candidates, role_name=role.name, postings_analyzed=m.postings_analyzed, present=[s.skill for s in cv]
)
rec.missing_skills()  # contracts: missing_skills, resources dolu
rec.model  # {"name": ..., "prompt_version": ...} (prompts/recommendation)
```

- **Aday:** eksik yetkinliğin `resources` kayıtları (`is_alive`). Kurallı sıra: Türkçe, başlangıç, ücretsiz, kısa süre önce; LLM'e yetkinlik başına en çok 5 aday gösterilir (`CANDIDATES_PER_SKILL`, T-056).
- **LLM sadece numara seçer** (Ollama, JSON şeması): seçilen `resource_id` o yetkinliğe gösterilen adaylardan değilse atılır. Başlık, link, sağlayıcı, seviye her zaman veritabanındaki kayıttan gelir; LLM'in yazdığı hiçbir şey link olamaz (karar #10). LLM'e link gösterilmez, CV metni gitmez (sadece pozisyon adı, eksik ve mevcut yetkinlik adları, kaynak bilgisi).
- **Gerekçe** = koddan üretilen ilan istatistiği ("İncelenen 150 Backend Developer ilanının %62'si PostgreSQL istiyor.", ek ses uyumuna göre) + LLM'in tek cümlesi. LLM gerekçesi boşsa, link/adres, kullanıcı adı veya yüzde içeriyorsa, Türkçe değilse ya da 240 karakteri aşıyorsa kurallı gerekçe yazılır.
- **LLM çalışmazsa** veya az seçerse boşluklar kurallı sırayla dolar (`llm_error` hata kodunu taşır); öneri her durumda çıkar. Yetkinlik başına 3 kaynak (`PER_SKILL`); LLM sadece ilk 5 eksik yetkinlik için ve her birinde 1 kaynak seçip gerekçe yazar (`LLM_SKILLS`, `LLM_PICKS_PER_SKILL`; CPU süresi için, T-056), kalanlar kurallı.
- **Deneme (17.11.2026):** `scraper/taxonomy/resources.csv` adayları, 5 eksik yetkinlik (Docker, PostgreSQL, Kubernetes, Redis, Linux), Llama 3.1 8B (bu bilgisayar, CPU): 9/9 seçim geçerli, 9 gerekçenin 9'u LLM'den, uydurma/atılan seçim 0. Süre 7,8 sn (model bellekteyken; ilk çağrıda modelin yüklenmesiyle 85 sn).

### `embedding` — yetkinlik ve ilan vektörleri (T-041)

```bash
pip install -e ".[embedding]"     # torch CPU: --index-url https://download.pytorch.org/whl/cpu
python -m embedding               # DATABASE_URL; vektörü olmayan yetkinlik ve aktif ilanlar
python -m embedding --hepsi       # model veya metin biçimi değişince hepsi yeniden
```

```python
from embedding import default_encoder, cosine

(cv_vec,) = default_encoder()(["Express"])  # sorgu tarafı (T-042): taksonomide olmayan ad, çıplak
```

- **Model:** `intfloat/multilingual-e5-small` (384 boyut, normalize; her metne `query: ` öneki). İlk çalışmada Hugging Face'ten indirilir (~470 MB), sonra önbellekten; çağrılar tamamen yereldir. Sunucuda/işçi imajında model önceden indirilmeli.
- **Metinler:** yetkinlik = "ad, eş anlamlılar" (`skills.csv`); ilan = başlık + maskelenmiş açıklamanın ilk 1.000 karakteri; pasif ilanlar atlanır. Yazım parti parti (256) commit'lenir; yarıda kesilen çalışma kaldığı yerden sürer. Metin loglanmaz.
- **Neden e5-small, MiniLM değil** (10.11.2026 ölçümü, 374 yetkinlik / 414 eş anlamlı): her eş anlamlı kendi yetkinliğinin metninden çıkarılıp "taksonomide olmayan ad" gibi sorgulandı (leave-one-out). En yakın yetkinliğin doğru çıkma oranı MiniLM'de %53 (çıplak adla %44), e5-small'da %65. MiniLM çıplak adda farklı yetkinlikleri de çok yakın buluyor (Vite–Vitest 0,95, Redux–Redis 0,93; 62 farklı çift ≥ 0,80).
- **Eşik (T-042 için):** e5 skorları dar bir aralıkta (0,85–0,95), bu yüzden kabul kriterindeki 0,80 bu modelde her şeyi eşler. Leave-one-out'ta eşik 0,90: doğru eşleşmelerin %38'i yakalanır, yanlış en yakın aday %3; 0,88: %55 / %10. Örnekler: Express → Express.js 0,92, React.js → React 0,95; Room, DNS, TryHackMe, Plastic SCM, Manuel test için en yakın aday ≤ 0,89 (eşleşmez, doğru). Kısaltmalar (k8s, py) vektörle bulunamaz; onları sözlük eşleyicisi (`extraction`) yakalıyor, vektör sadece sözlükte olmayan adlar için.
- **Hız (CPU):** 374 yetkinlik ~1 sn; ilan 19/sn (6.600 ilanın ilk yüklemesi ~6 dk, gece artışı birkaç saniye). Model yükleme ~10 sn.
- **Uçtan uca deneme (10.11.2026):** Postgres 16 + pgvector, `skills`/`job_postings` modeldeki sütunlar ve migration 0003'teki HNSW indeksiyle; taksonomi `skills.csv`'den, 600 sentetik ilan (60'ı pasif). `python -m embedding`: 374 yetkinlik 2,1 sn, 540 aktif ilan 4,4 sn; ikinci çalışma 0 satır (sadece eksikler); pasif ilanlar boş kaldı. İlan sorgusu `ORDER BY embedding <=> :v` HNSW indeksini kullanıyor (2,7 ms). Veritabanı testi `TEST_DATABASE_URL` ile çalışır (CI'ın AI işinde Postgres yok, orada atlanıyor).

### `extraction` — yetkinlik çıkarımı v1 (T-031)

```python
from extraction import extract_skills, to_present_skills

skills = extract_skills(masked_text, "tr")  # maskelenmiş CV metni (pii.mask)
skills[0].skill, skills[0].level, skills[0].years, skills[0].confidence  # "Python", "advanced", 4, 0.95
to_present_skills(skills)  # contracts/analysis_result.schema.json → present_skills
```

- **Sözlük:** `scraper/taxonomy/skills.csv` (başka yol için `CAREERAI_TAXONOMY`). İlan ETL'i (`scraper/etl/skills.py`) de aynı `Matcher`'ı kullanır; kural değişikliği iki tarafı etkiler. Kurallar: kelime sınırı ("Java" ≠ "JavaScript"), "C++"/"Node.js"/".NET", harf duyarlı adlar ("Go", "SOLID"), Türkçe harf katlama, çakışmada uzun ad ("Spring Boot" > "Spring"). LLM gerektirmez; LLM çalışmazsa yedek yoldur.
- **Yazım çeşitleri** (`tests/extraction/test_cv_formats.py`): bölüm başlıkları tek listede (`extraction/headings.py`; çıkarım ve süre hesabı ortak kullanır), yokluk bildiren yan cümle ("Kubernetes bilmiyorum") alınmaz, seviye "4/5", "★★★☆☆", "Python \| İleri" biçiminde de okunur; tarih aralığında "2024-03", "01.03.2024", "Mart '24", "Ocak 2024'ten beri" geçerli. 13.12.2026 ölçümü (44 metinli CV, LLM'siz v1 + süre): seviye doğruluğu %76,2 → %79,2, F1 0,873 (değişmedi).
- **Yazım çeşitleri, 2. tur (14.12.2026, `tests/extraction/test_cv_variants.py`):** "İş Geçmişi", "Eğitim Durumu", "Bilgi ve Beceriler" gibi başlıklar ve süslü/numaralı başlık ("● DENEYİM", "1. Deneyim"); "15 Haziran 2023 - 20 Eylül 2023", "06-2023", "03/22", "→", "2021-22", alt satıra düşmüş bitiş tarihi; tek tarihli iş ("Yaz 2018", "Haziran 2023 (2 ay)") artık üstündeki işin süresini almaz. Seviye: "%80", "9/10", "İleri düzey: Python, SQL", "Proficient in …", "Python'da ileri düzeydeyim"; "1,5 yıl" 1 yıl okunur (önceden 5). "Docker kullanmadım" sadece Docker'ı eler; "İngilizce - IELTS 7.5" dili sayar, seviyesini vermez. Değerlendirme setinde sonuç aynı (seviye %79,2, F1 0,873): setteki CV'ler bu yazımları içermiyor, kazanç testlerle doğrulandı.
- **CV kuralları** (`eval/etiketleme-kilavuzu.md` ile aynı): istek cümlesi ("ileride Go öğrenmek istiyorum", "Next.js öğreniyorum") ve ders listesi ("Dersler: Kriptografi") alınmaz; "DevOps: Docker, …" başlığı yetkinlik sayılmaz; konuşulan dil sadece Diller bölümünde veya seviyesiyle ("İngilizce: B2") alınır.
- **Seviye:** adın hemen yanındaki ipucu: "Python (ileri düzey)", "Java — orta", "ileri düzey SQL", CEFR (A1–A2 beginner, B1–B2 intermediate, C1–C2/ana dil advanced). Yoksa `unknown`.
- **Deneyim yılı:** ipucundan ("(4 yıl)") veya aynı cümle parçasındaki "N yıl/yıllık/yıldır/years"; "2022 – 2026" gibi tarih aralıkları sayılmaz.
- **Güven:** sözlük eşleşmesi kesin olduğu için güven, yetkinliğin CV'de ne kadar desteklendiğini gösterir: 0,6 + Yetenekler bölümünde 0,15 + 2 kez geçiyorsa 0,1 + seviye/yıl varsa 0,1 (en çok 0,95). `verified` her zaman `true`.
- **Ölçüm** (10 TR sentetik CV, T-018'deki geçici referans): kesinlik 0,98, duyarlılık 0,97; Llama 3.1 8B tek başına duyarlılık 0,69. Referans da sözlükle üretildiği için bu sayılar iyimser; T-019 gold etiketleriyle tekrar ölçülecek. Kalan fark çoğunlukla referanstan: "GitHub Actions" içindeki GitHub'ı ayrıca sayması gibi.


# Model kartı: Cv'ne Bakalım! analiz akışı (T-081)

> **Sürüm: 16.12.2026.** Değerlendirme sayıları T-055'in 16.12.2026 ölçümüdür (`main` kodu: prompt v3, OCR açık,
> seviye süre kuralı, ad maskeleme, sıra dışı PDF'ler #276, çıkarım kuralları #277, doğrulanmamış yetkinlik süzgeci
> #278, eşleştirme kuralları #290, akışlı LLM yanıtı; `ai/eval/report.md`). Gold etiketlerinin ekip kontrolü (T-019, karar #43) ve production ölçümleri
> bitince sayılar güncellenir (bkz. Bakım).

## Ne yapar, ne yapmaz

Öğrencinin yüklediği CV'den (PDF) yetkinlikleri çıkarır. Bunları seçilen pozisyonun güncel ilan istatistikleriyle
karşılaştırır, 0–100 arası bir uyum puanı ve eksik yetkinlik listesi verir, her eksik için eğitim kaynağı önerir.

- **Amaç:** kariyer planlamasına yardımcı, **tahmini** bir geri bildirim.
- **Amaç değil:** işe alım kararı, aday sıralama veya eleme, kişinin yetkinliğini sınama ya da belgeleme.
  Sistem işverenlere veya üçüncü kişilere sonuç vermez.
- **Hedef kullanıcı:** Türkçe veya İngilizce CV'si olan, bilişim alanındaki öğrenciler ve yeni mezunlar
  (12 pozisyon, taksonomide 395 yetkinlik).

## Akış ve modeller

| Adım | Yöntem / model | Kaynak | Not |
|---|---|---|---|
| PDF → metin | pdfplumber, yedek PyMuPDF; çok sütun düzeni; taranmış PDF'te **Tesseract** OCR (tur + eng) | `ai/parsing`, `ai/ocr` | Bellek içi; dosya diske yazılmaz (karar #9). En çok 5 MB, 5 sayfa; kötü amaçlı PDF'e karşı içerik ve metin uzunluğu sınırı (T-073) |
| Kişisel veri maskeleme | Kurallar + **BERTurk NER** `akdeniz27/bert-base-turkish-cased-ner` (MIT, revizyon sabit) | `ai/pii`, karar #24 | Ad-soyad, e-posta, telefon, T.C. kimlik no, IBAN, adres, doğum tarihi, kişisel bağlantılar. LLM maskelenmiş metni görür |
| Yetkinlik çıkarımı | v1 taksonomi sözlüğü + **Llama 3.1 8B Instruct** (q4_K_M, Ollama, yerel), prompt `skill_extraction` v3 (T-056; `years` istenmez), JSON şeması zorunlu, temperature 0.1; seviye: yazılı ifade > deneyim süresi/yeri (kodla, `extraction/experience.py`) > LLM | `ai/extraction`, karar #26 | Dış yapay zekâ API'si yok. LLM düşerse sadece v1 sonucu kullanılır |
| Eşleştirme | Talep oranı × IDF ağırlıklı puan; taksonomi dışı adlar **multilingual-e5-small** (384 boyut) ile kosinüs ≥ 0,90 | `ai/matching`, `ai/embedding` | Puan kuraldır, LLM üretmez |
| Kaynak önerisi | Veritabanındaki aday kaynaklardan Llama 3.1 8B seçer ve gerekçe yazar (prompt `recommendation` v1) | `ai/recommendation` | Link ve başlık her zaman veritabanı kaydından gelir (karar #10); ilan istatistiği cümlesini kod yazar |

Analizde kullanılan model ve prompt sürümleri her sonuçla birlikte kaydedilir (`model.name`,
`model.prompt_version`, karar #38).

## Veri

- **İlanlar:** gece toplanan uzaktan çalışma ilanları (Remotive, Himalayas, Remote OK, Hacker News, Arbeitnow,
  Jobicy), yetkinlik adları taksonomiye eşlenir. Bir pozisyonda 50'den az ilan varsa sonuç "az veri" olarak
  işaretlenir (karar #23).
- **Eğitim kaynakları:** veritabanındaki kaynak havuzu (YouTube, kurs siteleri, resmî dokümanlar; `resources`),
  sadece canlı linkler. Yetkinlik taksonomisi ESCO kavramlarına bağlanır.
- **Model eğitimi yok:** hiçbir model bu projenin verisiyle eğitilmedi veya ince ayarlanmadı. Kullanıcı CV'leri
  hiçbir modele eğitim verisi olarak gitmez ve saklanmaz (sadece SHA-256 hash ve çıkarılan yetkinlikler, karar #9).

## Değerlendirme (T-055, 21.12.2026)

50 sentetik CV (karar #20: 25 Türkçe / 25 İngilizce, 21'i çok sütunlu, 6'sı taranmış), 828 gold yetkinlik
(42 CV Claude etiketi, 8 CV ekip kontrolünden geçti; karar #43).

| Ölçüt | Sonuç | Hedef |
|---|---|---|
| Yetkinlik çıkarımı F1, 50 CV (kesinlik 0,91, duyarlılık 0,94) | 0,93 | ≥ 0,80 |
| Yetkinlik çıkarımı F1, metinli 44 PDF | 0,93 | ≥ 0,80 |
| Yetkinlik çıkarımı F1, taranmış 6 PDF (OCR) | 0,91 | — |
| Metinli PDF'ler, sadece taksonomi içi yetkinlikler | 0,96 | — |
| Seviye doğruluğu (beginner/intermediate/advanced; süre/yer kuralıyla) | %88 (17.12: %89; önce %74, ilk %36) | — |
| Maskeleme sonrası açıkta kalan CV sahibi adı / iletişim bilgisi (50 CV) | 0 / 0 | 0 |
| Gecikme, çıkarım adımı, p50 / p95 (geliştirme GPU'su) | 3,5 / 5,2 sn | analiz p95 < 120 sn |
| Gecikme, PDF'ten çıkarıma kadar, p50 / p95 (geliştirme GPU'su) | 4,1 / 6,2 sn | analiz p95 < 120 sn |
| Öneri alakalılığı (3 değerlendirici, 1–5) | ölçülmedi (sınırlılık, karar #55) | ≥ 4,0 |

Gruplara göre F1 (metinli PDF'ler): Türkçe 0,94 · İngilizce 0,92 · tek sütun 0,93 · çok sütun 0,92 ·
yeni mezun 0,94 · stajyer 0,91 · deneyimli 0,92. Taksonomi ve kurallar bu setteki hatalara bakılarak
iyileştirildiği için değerler iyimserdir; yeni CV'lerde daha düşük olabilir. Ayrıntı ve hata analizi: `ai/eval/report.md`.

## Bilinen sınırlılıklar

1. **Taranmış (görüntü) PDF'ler OCR ile okunur; gerçek taramalarda daha az doğru olabilir.** Değerlendirmedeki
   6 taranmış CV'de F1 0,91 (metinli PDF'lerde 0,93), ama bu taramalar sentetik ve temiz. Tesseract düşük
   çözünürlüklü, eğik veya gölgeli taramada harf hatası yapar; yanlış okunan yetkinlik adı bulunamaz. OCR sayfa
   başına ~2–3 sn ekler.
2. **Seviye tahmini yaklaşık (%88).** Seviye CV'deki yazılı ifadeden, yoksa deneyim süresi ve yerinden kodla
   (≥ 3 yıl iş → ileri, 1–3 yıl → orta, 1 yıldan kısa iş/staj veya sadece proje/eğitim → başlangıç), o da yoksa
   LLM'in tahmininden gelir. Deneyim bölümündeki kulüp, topluluk, CTF ve hackathon kayıtları iş sayılmaz (gönüllü
   görev sayılır). Gold'da seviyesi olmayan (sadece listede geçen) yetkinliğe seviye verebilir.
   Tarihleri okunamayan veya alışılmadık biçimde yazılmış deneyimde ve sadece yetenek listesinde geçen yetkinlikte
   hata yapabilir; "halen" süren işin süresi analiz gününe göre hesaplanır. Seviye arayüzde gösterilir, ama uyum
   puanını etkilemez. Kullanıcıya "tahmini" olduğu söylenmeli.
3. **Dolaylı anlatılan yetkinlikler kaçabilir:** liderlik, kod incelemesi, performans iyileştirme gibi
   cümle içinde anlatılan beceriler, ayrıca liste halinde yazılmadıkça sıkça bulunamıyor.
4. **Taksonomi dışı adlar** (sertifikalar, Türkçe açıklamalar) "tahmini" olarak işaretlenir. Bunlar
   eşleştirmede sadece anlamsal benzerlikle ve kısmi puanla kullanılır.
5. **Değerlendirme seti sentetik.** CV metinleri ve gold etiketleri yapay zekâyla üretildi (karar #20 ve #43);
   sistemdeki model (Llama) farklı olsa da ölçüm gerçek CV'lere göre iyimser olabilir. Gerçek CV'lerle ölçüm yok.
6. **Puan ilan istatistiğine bağlı.** Uyum puanı "bu pozisyonun ilanlarında en sık istenen yetkinliklere ne kadar
   sahipsin" sorusunu yanıtlar. Kişinin işe uygunluğunu veya iş bulma olasılığını ölçmez.
7. **LLM hatası.** Model CV'de olmayan bir yetkinlik yazabilir (ölçülen kesinlik 0,87) veya olanı atlayabilir.
   Taksonomi doğrulaması ve JSON şeması bu riski azaltır, ama ortadan kaldırmaz.
8. **Çok uzun CV'nin sonu LLM'e gitmez.** Bağlam penceresi taşmasın diye LLM'e en çok 16 bin karakter gider
   (~5–6 sayfa yoğun metin; T-073). Kalan kısım sadece sözlükle (v1) taranır; orada anlatılan dolaylı yetkinlikler
   kaçabilir. 50 bin karakteri veya 10 MB açılmış içeriği aşan PDF reddedilir.
9. **Gizli yazı sonucu etkileyebilir.** Beyaz veya çok küçük puntolu metin de CV metni sayılır. Kullanıcı kendi
   CV'sine görünmez bir yetkinlik adı yazarsa sistem onu bulur. Bu sadece kullanıcının kendi sonucunu etkiler;
   CV'de geçmeyen yetkinlik ise LLM'e talimat verilse bile sonuca giremez (T-074, T-073 S-8).
10. **Süre.** Analiz GPU'da ~8 sn sürer; yavaş makinede (production PC) en fazla ~110 sn'de biter (T-056, go-live #32; 23.12.2026: p95 105 sn, öneri LLM yanıtı 10/10 yarım).
    LLM yanıtı süre içinde tamamlanmazsa o ana kadar tamamlanan kısmı kullanılır; hiç yanıt gelmezse sonuç sadece
    sözlükle (v1) ve kurallı öneriyle üretilir. 50 CV'de F1: tam yanıt 0,93, yanıtın ~1/3'ü 0,92, LLM yok 0,92;
    kayıp çoğunlukla taksonomi dışı adlar ve bilinmeyen seviyelerdir.
11. **Ad maskeleme kurallara ve yerel modele dayanır.** 50 sentetik CV'de açıkta kalan ad yok. Soyadı aynı zamanda bir
    yetkinlik kelimesi olan adlar ("İrem Bulut") bir adın yanındayken maskelenir; ama "Nehir Bulut Bilişim ekibinde"
    gibi soyadının hemen ardından yetkinlik kelimesi gelen cümlede soyadı açıkta kalır ("Bulut Bilişim" yetkinliğini
    korumak için bilerek, #236). Sözlükte olmayan adlarla 400 sentetik başlık ölçümünde sadece kurallarla 1, BERTurk açıkken 0 sızıntı (biçimler `tests/pii/test_rare_names.py`'de sabit); 2 harfli ad ("Su") başlıkta maskelenir ama metnin geri kalanına yayılmaz. Maskelenmeyen ad yerel modele
    gider; dışarı çıkmaz (karar #1), saklanmaz.

## Yanlılık riskleri

- **İlan kaynağı yanlılığı:** ilanlar uzaktan çalışma sitelerinden ve çoğunlukla İngilizce. Türkiye'deki yerel
  iş piyasasının talebi eksik temsil ediliyor olabilir (risk R-11). Bir yetkinliğin "eksik" görünmesi, yerel
  piyasada da aranmadığı anlamına gelmeyebilir; tersi de olabilir.
- **Dil:** Türkçe ve İngilizce CV'lerde F1 yakın (0,94 / 0,92), ama İngilizce CV'lerde kesinlik daha düşük
  (0,88 / 0,94). Diğer diller desteklenmiyor.
- **CV biçimi:** çok sütunlu ve görsel ağırlıklı tasarımlar biraz daha düşük sonuç veriyor (0,92 / 0,93). Taranmış PDF
  OCR'la okunuyor (sentetik taramalarda 0,91); gerçek, kötü kalitedeki taramalarda daha düşük olabilir. Bu, tasarım şablonu kullanan veya CV'sini taratan öğrencileri dezavantajlı
  bırakabilir.
- **Deneyim düzeyi:** deneyimli profillerde F1 daha düşük (0,92 / yeni mezun 0,94). Uzun CV'lerde yetkinlik daha
  çok cümle içinde anlatılıyor.
- **Ad tespiti:** NER modeli Türkçe adlarda ölçüldü (karar #24). Başka kökenden adlar daha zor yakalanabilir.
  Kurallar e-posta, telefon gibi alanları dilden bağımsız maskeler; kaçan bir ad sadece yerel LLM'e gider, saklanmaz.
- **Cinsiyet, yaş, köken:** akış bu bilgileri girdi olarak kullanmaz, doğum tarihi ve ad maskelenir. Ancak
  maskelemeden kaçan dolaylı ipuçlarının (okul, dernek, hobi) LLM çıktısını etkilemediği ayrıca ölçülmedi.

## Kullanıcıya gösterilecek sorumluluk reddi (öneri)

Sonuç ekranında (web `ResultDashboard`, mobil `ResultView`) puanın yanında veya altında:

> Bu sonuç yapay zekâ destekli, **tahmini** bir değerlendirmedir. Uyum puanı, seçtiğin pozisyonun güncel
> ilanlarında en sık istenen yetkinliklere göre hesaplanır; bir işe uygunluğunu veya işe alınma olasılığını
> göstermez. Yetkinlikler ve seviyeleri CV'nden otomatik çıkarıldı ve hatalı ya da eksik olabilir. Sonucu bir
> kariyer danışmanı veya öğretim üyesiyle birlikte değerlendirmeni öneririz. CV'n saklanmaz; sadece çıkarılan
> yetkinlikler kaydedilir.

İngilizce:

> This is an AI-assisted, **estimated** assessment. The match score reflects how many of the skills most often
> requested in current job postings for the selected role you have; it does not indicate your suitability for a
> job or your chances of being hired. Skills and levels were extracted automatically from your CV and may be
> wrong or incomplete. Your CV is not stored; only the extracted skills are saved.

Mobilde eklendi (`mobile/src/analysis/ResultView.tsx`, `DISCLAIMER`; danışman cümlesi kısalık için çıkarıldı).
Web'de `web/src/analysis/ResultDashboard.tsx`'e aynı metni Anıl ekler. KVKK aydınlatma metniyle (#71) çelişmemeli.

## Bakım

- Model, prompt veya taksonomi değişince `ai/eval/scripts/evaluate.py` ile ölçüm tekrarlanır ve bu kart ile
  `ai/eval/report.md` güncellenir. Production'daki model etiketi v1.0.0'da digest'le sabitlenecek (go-live #33).
- Production'da süre ve LLM durumu işçi loglarından izlenir: `ai/eval/scripts/log_ozeti.py` (toplam p50/p95, LLM
  tam/yarım/zaman aşımı oranı). Yarım yanıt ya da zaman aşımı oranı yüksekse sonuçlar "LLM yok" ölçümüne (F1 0,92)
  yaklaşır; bu kartın değerlendirme tablosu tam yanıtla ölçülmüştür.
- Bağlam penceresi `OLLAMA_NUM_CTX` ile küçültülürse (ör. 4096) LLM'e uzun CV'lerin sadece başı gider (sözlük yine
  tamamını okur); değişiklikten sonra ölçüm `evaluate.py run` ile tekrarlanmalı. Pencere her analizin logunda yazar.
- Aynı CV aynı pozisyon için tekrar yüklenirse backend sonucu yeniden üretmez, kopyalar (#294; model/prompt sürümü
  aynıysa ve ilan istatistiği o sonuçtan sonra yenilenmediyse). LLM'in düştüğü adımlar `prompt_version`'da `-yedek`
  ile işaretlenir (ör. `skill_extraction:v3-yedek`): bu sonuçlar tam sonuç sayılmaz, geri bildirim raporunda
  (`geri_bildirim.py`, "LLM yolu") ayrı gösterilir.
- Listede olmayan yetkinlikler (gold'da 60 ad) taksonomi sahibine `ai/eval/taksonomi-onerileri.md` ile iletilir.
- Sorumlu: Burak (`ai/`).

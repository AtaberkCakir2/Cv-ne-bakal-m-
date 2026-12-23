# Model değerlendirme raporu (T-055)

## Sonuç (23.12.2026)

Son ölçüm 21.12.2026, `main`'deki kodla ve 395 yetkinlikli taksonomiyle (#308); gold 828 yetkinlik (#337). Ayrıntılar
aşağıdaki ölçüm notlarında ve tablolarda.

| Kabul kriteri (T-055) | Hedef | Sonuç | Durum |
|---|---|---|---|
| Yetkinlik çıkarımı F1, 50 sentetik CV | ≥ 0,80 | **0,93** (kesinlik 0,91, duyarlılık 0,94); metinli 0,93, taranmış 0,91; TR 0,94, EN 0,92 | ✓ |
| Dil modeli yanıt veremezse (yarım yanıt / LLM yok) | — | F1 0,92 / 0,92 | ✓ |
| Seviye doğruluğu | — | %88 | bilgi |
| Maskeleme sonrası açıkta kalan ad / iletişim | 0 | 0 / 0 | ✓ |
| Gecikme p50 / p95, çıkarım adımı (GPU, yerel) | — | 3,5 / 5,2 sn | ✓ |
| Gecikme, tüm analiz, dizüstü (10 CV; ortalama / en çok) | p95 < 30 sn GPU, < 120 sn CPU | GPU 6,1 / 9,1 sn (model yüklüyken), CPU 48,4 / 69,4 sn ([`performans.md`](performans.md), 23.12; sahte öneri verisi) | ✓ |
| Gecikme p50 / p95, tüm analiz (production PC, prova ortamı, 10 CV) | p95 < 120 sn (go-live #32) | **105,0 / 105,0 sn** (en çok 105,0); öneri LLM yanıtı 10/10 yarım ([`performans.md`](performans.md), 23.12) | ✓ |
| Öneri alakalılığı (3 değerlendirici, 1–5) | ≥ 4,0 | ölçülmedi; kabul edilen risk (karar #55, go-live #30). Form hazır: [`relevance/`](relevance/README.md) | **sınırlılık** |

**Okurken dikkat:**

- Set sentetiktir (karar #20); gold etiketleri Claude üretti, 50 CV'nin 8'i insan kontrolünden geçti (karar #43, T-019).
- Taksonomi ve kurallar aynı setteki hatalara bakılarak iyileştirildiği için 0,93 iyimserdir; ayrı bir test seti yoktur.
- Öneri alakalılığı ölçülmeden yayına çıkıldı (karar #55); final raporunda sınırlılıktır (Bölüm 5.3, 6.2).

## Ölçüm notları

> **16.12.2026 ölçümü**, `main`'deki kodla (prompt `skill_extraction` v3, OCR, seviye süre kuralı #235, ad
> maskeleme #236, T-056 #258, sıra dışı PDF'ler #276, çıkarım kuralları #277, maskeleme ve doğrulanmamış yetkinlik
> süzgeci #278, eşleştirme kuralları #290) ve LLM yanıtının akışla okunmasıyla (go-live #32, `burak/kismi-llm-yaniti`). Gold: 46 CV Claude etiketi (karar #43), 4 CV Burak'ın kontrolünden geçti; Ataberk ve
> Anıl'ın kontrolü (kişi başı 3–4 CV) bitince `report` aynı komutla tekrarlanır. Öneri alakalılığı ve production
> gecikmesi henüz ölçülmedi (aşağıda "Açık kalanlar"). Önceki ölçümler (27.11 v2, 05.12 v3 + OCR, 06.12 seviye) karşılaştırma
> için tablolarda duruyor.
>
> **17.12.2026 seviye ölçümü** (`burak/seviye-kisa-deneyim`): kılavuzun "1 yıldan kısa iş/staj → beginner" kuralı
> koda alındı; aynı zincir, 50 CV ([`results/2026-12-17-seviye-kisa.jsonl`](results/2026-12-17-seviye-kisa.jsonl)).
> F1 değişmedi (0,90), seviye doğruluğu %74 → **%87** (aşağıda "Seviye").
>
> **17.12.2026 son ölçüm** (`burak/cikarim-iyilestirme`): ölçüm günü sabitlendi (gold etiket günü 29.11.2026,
> `evaluate.GOLD_DATE`), deneyim bölümündeki kulüp/CTF kayıtları iş sayılmıyor, "kalite" Kali Linux sayılmıyor.
> F1 0,90 (fazla 104 → 100), seviye **%89**, LLM yokken %91
> ([`results/2026-12-17-seviye-kulup.jsonl`](results/2026-12-17-seviye-kulup.jsonl), `-llm-yok.jsonl`).
>
> **21.12.2026 yeniden puanlama:** Ataberk'in gold kontrolünden (#304) sonra aynı sonuç dosyaları güncel gold'la (824
> yetkinlik) yeniden puanlandı; kontrol edilen CV 8/50, 166 etikette +3 / −1 yetkinlik ve 3 seviye düzeltmesi. Tam
> yanıt F1 0,90 (753 / 98 / 71; metinli 0,90, taksonomi içi 0,94), seviye %89; LLM yok F1 0,89 (698 / 54 / 126), seviye
> %90. Yarım yanıt güncel kodla yeniden ölçüldü: F1 0,89 (725 / 74 / 99), seviye %90
> ([`results/2026-12-21-akis-2sn.jsonl`](results/2026-12-21-akis-2sn.jsonl), 50 CV'nin hepsinde yanıt kesildi). Kısa
> `--llm-timeout` ölçümünden önce Ollama'nın çalıştığını ve modelin yüklü olduğunu doğrula; yoksa her CV sessizce
> `llm_fallback` olur.
>
> **21.12.2026 taksonomi ölçümü (#308, 395 yetkinlik):** 50 CV baştan ölçüldü, gold 824 yetkinlik (taksonomi dışı 59 ad).
>
> | Durum | Kesinlik | Duyarlılık | F1 | Doğru | Fazla | Eksik | Taksonomi içi F1 | Seviye |
> |---|---|---|---|---|---|---|---|---|
> | Tam yanıt | 0,90 | 0,95 | **0,93** | 780 | 82 | 44 | 0,96 | %89 |
> | Yarım yanıt (`--llm-timeout 2`) | 0,93 | 0,92 | **0,92** | 757 | 60 | 67 | 0,96 | %88 |
> | LLM yok | 0,95 | 0,90 | **0,92** | 740 | 40 | 84 | 0,96 | %89 |
>
> Metinli 0,93, taranmış 0,91; Türkçe 0,94, İngilizce 0,92; çıkarım p50/p95 3,5/5,2 sn (GPU). Taksonomi adaylarının bir
> kısmı bu setin hatalarından çıktığı için değer iyimser. LLM'in F1'e katkısı küçüldü (0,92 → 0,93): taksonomi dışı 38 doğru
> ad ekliyor, 42 fazla ad da getiriyor. Aşağıdaki tablolar 16–17.12 ölçümüdür. Sonuçlar:
> [`tam`](results/2026-12-21-taksonomi-308.jsonl), [`2 sn`](results/2026-12-21-taksonomi-308-2sn.jsonl),
> [`LLM yok`](results/2026-12-21-taksonomi-308-llm-yok.jsonl).
>
> **#337 sonrası (gold 828 yetkinlik, taksonomi dışı 60 ad):** aynı dosyalar yeniden puanlandı. Tam yanıt F1 **0,93**
> (782 / 80 / 46), yarım yanıt 0,92 (759 / 58 / 69), LLM yok 0,92 (742 / 38 / 86); taksonomi içi 0,96; seviye %88 / %88 / %89.
> Anıl'ın 4 CV'sinin karşılaştırmasını Claude yaptı, CV'leri insan okumadı; insan kontrolü oranı 8/50 kalır.

## Özet

| Ölçüt | Hedef (T-055) | 16.12 | 15.12 | 10.12 | 05.12 (v3 + OCR) | 27.11 (v2, OCR yok) | |
|---|---|---|---|---|---|---|---|
| Yetkinlik çıkarımı F1, 50 CV | ≥ 0,80 | **0,90** | 0,89 | 0,88 | 0,88 | 0,83 | ✓ |
| Yetkinlik çıkarımı F1, metinli 44 PDF | ≥ 0,80 | **0,90** | 0,89 | 0,88 | 0,88 | 0,88 | ✓ |
| Yetkinlik çıkarımı F1, taranmış 6 PDF (OCR) | — | **0,89** | 0,88 | 0,87 | 0,87 | 0 (okunamıyordu) | |
| Seviye doğruluğu | — | **%89** (17.12 son; kısa staj kuralıyla %87; 16.12: %74) | %74 | %72 (süre/yer kuralı) | %36 | %35 | aşağıda |
| Maskeleme sonrası açıkta kalan ad / iletişim (50 CV) | 0 | **0 / 0** (kod 15.12'den beri aynı) | 0 / 0 | 0 / 0 | 1 ad (syn-038) | — | aşağıda |
| Öneri alakalılığı (3 değerlendirici, 1–5) | ≥ 4,0 | ölçülmedi | | | | | form hazır: [`relevance/`](relevance/README.md) |
| Gecikme p50 / p95, çıkarım adımı (GPU) | analiz < 180 sn | **3,6 / 5,5 sn** | 3,5 / 5,3 sn | 3,5 / 5,0 sn | 3,7 / 5,6 sn | 4,7 / 7,7 sn | production ayrıca ölçülecek |

## Kurulum

| | |
|---|---|
| Zincir | Üretimdeki `pipeline.analyze_cv`'nin ilk üç adımı aynen: PDF → `parsing.extract_text` (metin yoksa `ocr.extract_with_ocr`, Tesseract `tur+eng`) → `pii.mask` (BERTurk ad tespitiyle) → `extraction.llm.extract_skills_v2` (v1 sözlük + LLM birleşimi) |
| Model | `llama3.1:8b` (46e0c10c039e, q4_K_M; karar #26), prompt `skill_extraction` v3 (v2'den farkı: `years` istenmiyor, T-056), JSON şeması zorunlu, temperature 0.1, seed 42 |
| Ollama | 0.40.22 (yerel kurulum; production'daki sabit sürüm 0.40.13, #45) |
| OCR | Tesseract 5.4, 300 DPI gri sayfa görüntüsü (karar #44) |
| Donanım | i7-13700H, 32 GB RAM, RTX 4060 Laptop 8 GB (model tamamı GPU'da) |
| Veri | `eval/dataset`: 50 sentetik CV (karar #20), 25 Türkçe / 25 İngilizce, 21'i çok sütunlu, 6'sı taranmış |
| Gold | `eval/dataset/gold/*.json`, 823 yetkinlik; 46 CV Claude etiketi (karar #43), 4 CV Burak'ın kontrolünden geçti (syn-004, 009, 016, 019: +1 yetkinlik, 2 seviye düzeltmesi); Ataberk ve Anıl'ın kontrolü sürüyor |
| Komut | `python eval/scripts/evaluate.py run --tag 2026-12-16-akis-tam` ve `... report --tag ...` (ai/ klasöründe, 16.12 `main` kodu + akışlı yanıt) |
| Ham sonuç | [`results/2026-12-16-akis-tam.jsonl`](results/2026-12-16-akis-tam.jsonl) (50 CV'nin hepsinde LLM tam yanıt verdi), önceki: [`results/2026-12-15-llama3.1-8b-v3.jsonl`](results/2026-12-15-llama3.1-8b-v3.jsonl), [`results/2026-12-10-llama3.1-8b-v3.jsonl`](results/2026-12-10-llama3.1-8b-v3.jsonl), [`results/2026-12-05-llama3.1-8b-v3-ocr.jsonl`](results/2026-12-05-llama3.1-8b-v3-ocr.jsonl), [`results/2026-11-27-llama3.1-8b.jsonl`](results/2026-11-27-llama3.1-8b.jsonl). Sadece çıkarılan adlar, seviyeler, süreler; CV metni yok |

**Puanlama:** yetkinlik adı büyük/küçük harf ve gold'daki `?` işareti (taksonomi dışı) yok sayılarak karşılaştırılır.
Mikro ortalama: 50 CV'deki bütün yetkinlikler tek havuzda sayılır. "Taksonomi içi" satırı sadece gold'da `?`
olmayan ve modelin taksonomiye doğruladığı (`verified`) yetkinlikleri sayar; eşleştirme bu yetkinlikleri kullanır.

## Yetkinlik çıkarımı

| Kapsam | CV | Kesinlik | Duyarlılık | F1 | Doğru | Fazla | Eksik |
|---|---|---|---|---|---|---|---|
| Tüm CV'ler | 50 | 0,88 | 0,91 | **0,90** | 751 | 104 | 72 |
| Metinli PDF'ler | 44 | 0,88 | 0,92 | **0,90** | 660 | 92 | 61 |
| Taranmış PDF'ler (OCR) | 6 | 0,88 | 0,89 | **0,89** | 91 | 12 | 11 |
| Metinli, sadece taksonomi içi | 44 | 0,92 | 0,95 | **0,94** | 607 | 51 | 29 |

| Grup (metinli PDF'ler) | CV | Kesinlik | Duyarlılık | F1 |
|---|---|---|---|---|
| Türkçe | 22 | 0,90 | 0,90 | 0,90 |
| İngilizce | 22 | 0,85 | 0,93 | 0,89 |
| Tek sütun | 25 | 0,88 | 0,93 | 0,91 |
| Çok sütun | 19 | 0,87 | 0,89 | 0,88 |
| Yeni mezun | 15 | 0,91 | 0,94 | 0,93 |
| Stajyer | 14 | 0,86 | 0,94 | 0,90 |
| Deneyimli | 15 | 0,86 | 0,88 | 0,87 |

16.12'de (#290: satıra bölünmüş ve Türkçe ekli adlar, İngiliz yazımı, sertifika adları) doğru 740 → 751, fazla 107 →
104, eksik 83 → 72; F1 0,89 → 0,90, taksonomi içi 0,93 → 0,94. Kurallar bu veri setindeki hatalara bakılarak
yazıldığı için kazanç biraz iyimser olabilir. LLM yanıtı artık akışla okunuyor (go-live #32); 50 CV'nin hepsinde yanıt
süresinde tamamlandı, sonuç 15.12'deki #290 ölçümüyle aynı (fark 2 fazla yetkinlik, Ollama'nın küçük
belirlenimsizliği).

**Yanıt yarıda kesilirse (yavaş makine, go-live #32):** çıkarım çağrısına 2 sn verildi (`--llm-timeout 2`; GPU'da
yanıtın ~1/3'ü), 50 CV'nin hepsinde yanıt kesildi, tamamlanmış yetkinlikler kullanıldı: F1 **0,89** (720 doğru / 76
fazla / 103 eksik), seviye %75. LLM hiç yanıt veremezse (`--llm-timeout 0.05`, production'daki bugünkü durum: v1
sözlük sonucu) F1 **0,88** (696 / 57 / 127), "unknown" seviye 72 → 98. Taksonomi içi F1 üçünde de 0,94: LLM taksonomi
yetkinliklerini tek başına ekleyemez, katkısı taksonomi dışı adlar ve seviyedir. Sonuçlar
[`results/2026-12-16-akis-2sn.jsonl`](results/2026-12-16-akis-2sn.jsonl),
[`results/2026-12-16-llm-yok.jsonl`](results/2026-12-16-llm-yok.jsonl).

15.12'de (#276–#278 birleştikten sonra) doğru 739 → 740, fazla 112 → 107, eksik 84 → 83; F1 0,88 → 0,89. Fazladaki
azalma küçük ve CV'lere dağılmış (ör. syn-041'de "ISTQB Advanced Test Manager" artık fazla değil, syn-048'de SOAR
artık bulunuyor); hangi değişikliğin ne kadar etkilediği ayrı ayrı ölçülmedi, LLM'in küçük oynamaları da payda. Gold
aynı (10.12).

10.12 sayıları 05.12'den sadece gold düzeltmeleri (Burak'ın kontrolü: syn-009'a Gözlemlenebilirlik eklendi) ve
LLM'in küçük oynamalarıyla farklı (doğru 739 aynı, fazla 115 → 112). 05.12'de metinli 44 PDF'te doğru / fazla / eksik
sayıları v2 ölçümüyle birebir aynıydı (seviyeler biraz değişti): `years`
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

**17.12 (2): ölçüm günü sabit, kulüp kayıtları iş değil.** Kalan "gold intermediate → advanced" hatalarının çoğu
(13'ün 9'u) "Ocak 2024 – halen", "2024 – halen" gibi süren işlerdi: gold 29.11'de etiketlendiğinde 35 ay
(intermediate), ölçüm 17.12'de yapılınca 36 ay (advanced). Kod doğru, ölçüm takvimle kayıyordu; `evaluate.py` artık
"halen"i gold'un etiket gününe göre sayıyor (`GOLD_DATE`, başka gün için `--today`; production yine analiz gününü
kullanır). Ayrıca deneyim bölümündeki "CTF Takımı Üyesi — … Siber Güvenlik Kulübü | 2024 – halen" gibi kulüp,
topluluk, CTF ve hackathon kayıtları iş sayılıyordu (syn-046'da 6 yetkinlik beginner yerine advanced); kılavuz süreye
göre seviyeyi sadece iş, staj ve gönüllü iş için veriyor. Bu kayıtlar artık proje gibi sayılıyor (beginner); kulüpteki
**gönüllü** görev ("Gönüllü Web Sorumlusu — … Kulübü") iş olarak kalıyor, gold da öyle etiketlemiş (syn-014, syn-035).

| Ölçüt (metinli 44 PDF, gold seviyesi belli 492) | 16.12 | 17.12 (1) kısa staj | 17.12 (2) son |
|---|---|---|---|
| Seviye doğruluğu | %74 | %87 | **%89** (438) |
| Gold intermediate → advanced | 13 | 13 | 7 |
| Gold beginner → intermediate / advanced | 20 / 14 | 5 / 7 | 5 / 1 |
| LLM yokken seviye | %75 | %88 | **%91** |
| F1 / fazla bulunan (50 CV) | 0,90 / 104 | 0,90 / 104 | 0,90 / 100 |

| Gold \ Model (17.12 son) | beginner | intermediate | advanced | unknown |
|---|---|---|---|---|
| beginner | 213 | 5 | 1 | 18 |
| intermediate | 1 | 111 | 7 | 6 |
| advanced | 2 | 5 | 114 | 9 |
| unknown | 11 | 22 | 20 | 115 |

Not: aynı kod ve ayarla iki çalıştırma arasında LLM'in seviyesi nadiren değişebiliyor (GPU'da seed sabit olsa da;
syn-005'te Git/npm/Vite bir çalıştırmada unknown, ötekinde advanced). Gold'da seviyesi olmayanlar doğruluğa girmez.

**17.12 (1): 1 yıldan kısa iş/staj → beginner** (`extraction/experience.py` `level_from_months`). Kılavuz bunu açıkça
söylüyor ("1 yıldan kısa iş/staj deneyiminde kullanılmış (ör. 3 aylık yaz stajı)" → beginner; "6 aya kadar iş" →
beginner) ama kural 06.12'de "kılavuz bir şey söylemiyor" diye yazılmamıştı: kısa işte geçen yetkinlik ya unknown
kalıyor (v1'in bulduğu) ya da LLM'in tahminini (çoğu zaman intermediate/advanced) alıyordu. 16.12 sonucundaki hataların
incelemesinde görüldü: gold beginner → unknown 57 hatanın ve gold beginner → intermediate/advanced 34 hatanın çoğu
3–6 aylık stajdı (syn-004, 018, 032, 034, 036, 040, 042). Tarihi okunamayan işte geçen yetkinliğe yine karar verilmez.

| Ölçüt (metinli 44 PDF, gold seviyesi belli 492 yetkinlik) | 16.12 | 17.12 |
|---|---|---|
| Seviye doğruluğu | %74 (365) | **%87** (426) |
| F1 (50 CV / metinli 44) | 0,90 / 0,90 | 0,90 / 0,90 (aynı yetkinlikler) |
| Seviyesi unknown verilen | 72 | 33 |
| Gold beginner → model intermediate / advanced (fazla yüksek) | 20 / 14 | 5 / 7 |
| Gold'da seviyesi yok → model beginner | 9 | 11 |

| Gold \ Model (17.12, son) | beginner | intermediate | advanced | unknown |
|---|---|---|---|---|
| beginner | 207 | 5 | 7 | 18 |
| intermediate | 1 | 106 | 13 | 6 |
| advanced | 2 | 5 | 113 | 9 |
| unknown | 11 | 21 | 15 | 121 |

Kalan en büyük hata grupları: gold beginner → unknown 18 (sadece yetenek listesi/özette geçen; kılavuza göre unknown
olabilir, T-019 kontrolünde bakılacak), gold intermediate → advanced 13 (çoğu "2024 – halen" gibi süren işte ~3 yıl
sınırında). Golden testlerde (10 CV) 21 yetkinlik unknown → beginner oldu, başka değişiklik yok.

Aşağısı önceki ölçümler. Doğru bulunan 649 yetkinliğin (metinli PDF'ler) 484'ünde gold seviyesi belli.

**06.12: seviye kodla, deneyim süresi ve yerinden** (`extraction/experience.py`, `burak/seviye-sure`). Kılavuzun
kuralı kodla uygulanıyor: deneyim bölümündeki her işin tarih aralığı okunur ("Mart 2022 – halen", "2019 – 2024",
"Jan 2017 – May 2021"), o işin satırlarında geçen yetkinliğe süre verilir (birden çok işte geçerse aylar birleşim);
≥ 3 yıl → advanced, 1–3 yıl → intermediate, sadece proje/eğitim bölümünde geçiyorsa → beginner. Sıra: CV'de yazılı
ifade ("Python (ileri düzey)") > süre/yer kuralı > LLM'in tahmini. 1 yıldan kısa işte geçen yetkinliğe kural karar
vermiyordu, LLM'inki kalıyordu (17.12'de düzeltildi, yukarıda). Aynı zincir, aynı prompt (v3), 50 CV
([`results/2026-12-06-llama3.1-8b-v3-sure2.jsonl`](results/2026-12-06-llama3.1-8b-v3-sure2.jsonl)). Kuralın ilk
sürümü %65 vermişti ([`results/2026-12-06-llama3.1-8b-v3-sure.jsonl`](results/2026-12-06-llama3.1-8b-v3-sure.jsonl)):
"İş Deneyimi", "Staj Deneyimi" gibi başlıkları deneyim bölümü saymıyordu; PR incelemesinde bulundu ve düzeltildi.

| Ölçüt | 05.12 (LLM'in seviyesi) | 06.12 (süre/yer kuralı) |
|---|---|---|
| Seviye doğruluğu | %36 | **%72** |
| F1 (50 CV / metinli 44) | 0,88 / 0,88 | 0,88 / 0,88 (fazla bulunan 115 → 114) |
| Seviyesi unknown verilen (gold'da belli olanlarda) | 213 | 72 |
| Gold beginner → model advanced (fazla yüksek) | 16 | 14 |
| Gold'da seviyesi yok → model advanced | 15 | 15 |

| Gold \ Model (15.12, son) | beginner | intermediate | advanced | unknown |
|---|---|---|---|---|
| beginner | 144 | 20 | 14 | 55 |
| intermediate | 1 | 105 | 13 | 6 |
| advanced | 2 | 5 | 112 | 8 |
| unknown | 9 | 21 | 15 | 120 |

10.12 ölçümü (main + T-056 kodu, Burak'ın gold düzeltmeleriyle) aynı sonucu verdi: seviye doğruluğu %72 (484 yetkinliğin 348'i),
unknown 69, gold beginner → advanced 16. 15.12'de (#277'nin başlık, tarih ve seviye yazımı kurallarıyla) %74 (485'in 361'i),
gold beginner → advanced 14, gold'da seviyesi olmayana advanced 22 → 15.

- En büyük kazanç "sadece projede → beginner" kuralından (gold beginner'da doğru 42 → 142) ve süre hesabından
  (advanced 83 → 111, intermediate 51 → 94). Fazla yüksek seviye artmadı; v4 denemesinin (aşağıda) aksine.
- Kalan hata (15.12'deki yorum): gold'da beginner olup unknown verilen 55 yetkinliğin sadece yetenek listesinde
  geçtiği sanılmıştı; 17.12 incelemesinde çoğunun kısa stajda geçtiği görüldü ve kural düzeltildi (18'e indi).
- "Halen" süren işin bitişi analiz günüdür; aynı CV'nin seviyesi zamanla (ör. 2 yıl 11 ay → 3 yıl) değişebilir.
  Golden testte tarih sabit.

**Önceki denemeler:**

- **27.11: kılavuzun seviye kurallarını prompt'a eklemek.** F1 değişmedi, seviye doğruluğu %36'ya çıktı ama model bu
  kez fazla yüksek seviye verdi (gold'da beginner olan 53 yetkinliğe advanced). Yayımlanmadı.
- **06.12 (v4): LLM'den seviye yerine kanıt istemek.** Prompt `skill_extraction:v4` (`burak/seviye-kanit` dalı,
  birleştirilmedi) modele sekiz kanıttan birini seçtiriyor; seviye kodda hesaplanıyor. 50 CV'de
  ([`results/2026-12-06-llama3.1-8b-v4-kanit.jsonl`](results/2026-12-06-llama3.1-8b-v4-kanit.jsonl)) F1 aynı,
  seviye doğruluğu %43, ama fazla yüksek seviye çok arttı (gold beginner → advanced 16 → 51, seviyesi olmayana
  advanced 15 → 63). Model 59 yetkinliğe "işte 3 yıldan fazla" dedi, sadece 12'si gold'da advanced; "1–3 yıl" ve
  "proje" kanıtlarını hiç seçmedi. 8B model yetkinliği doğru işe bağlayıp tarih aralığından süre hesaplayamıyor; bu
  yüzden süre hesabı koda alındı (yukarıda).
- 05.12'de seviyenin çoğu hatası "unknown" demekti (213); seviyesi eksik yetkinliklerin bir kısmını sadece v1
  sözlüğü buluyor ve v1 seviye çıkarmıyordu. Süre/yer kuralı v1'in bulduklarına da uygulanıyor.
- Seviye arayüzde gösteriliyor ama eşleştirme puanını etkilemiyor (T-042).

## Gecikme

16.12 ölçümü (son; `main` + akışlı yanıt, aynı makine): çıkarım p50 / p95 / en fazla 3,6 / 5,5 / 7,1 sn, toplam (1–3)
metinli 44 PDF'te 4,7 / 6,8 / 14,2 sn, taranmış 6'da 6,5 / 7,8 sn. Akışla okuma ölçülebilir süre eklemedi.

Geliştirme makinesinde (GPU), saniye:

| Adım | p50 | p95 | en fazla |
|---|---|---|---|
| PDF → metin (metinli 44) | 0,2 | 0,8 | 1,8 |
| Maskeleme (BERTurk dahil) | 1,2 | 7,2 | 14,9 |
| Çıkarım (v1 + LLM) | 3,7 | 5,6 | 8,7 |
| Toplam (1–3), metinli 44 | 5,3 | 15,3 | 21,4 |
| Toplam (1–3), taranmış 6 (OCR dahil; OCR 1,6–3,3 sn) | 8,1 | 13,6 | 13,6 |

10.12 ölçümü (son; main + T-056 kodu, aynı makine, yanında başka iş yok):

| Adım | p50 | p95 | en fazla |
|---|---|---|---|
| PDF → metin (metinli 44) | 0,1 | 0,1 | 0,3 |
| Maskeleme (BERTurk dahil) | 0,5 | 0,8 | 7,7 |
| Çıkarım (v1 + LLM + süre kuralı) | 3,5 | 5,0 | 5,9 |
| Toplam (1–3), metinli 44 | 4,2 | 6,4 | 11,5 |
| Toplam (1–3), taranmış 6 (OCR dahil) | 5,5 | 7,2 | 7,2 |

Maskelemedeki en fazla 7,7 sn ilk CV'de BERTurk modelinin yüklenmesidir.

15.12 ölçümü (son; `main` kodu, aynı makine):

| Adım | p50 | p95 | en fazla |
|---|---|---|---|
| PDF → metin (metinli 44) | 0,2 | 0,2 | 0,3 |
| Maskeleme (BERTurk dahil) | 0,6 | 0,9 | 7,2 |
| Çıkarım (v1 + LLM + süre kuralı) | 3,5 | 5,3 | 12,3 |
| Toplam (1–3), metinli 44 | 4,4 | 6,2 | 19,8 |
| Toplam (1–3), taranmış 6 (OCR dahil) | 5,6 | 7,0 | 7,0 |

En fazla değerler (çıkarım 12,3, toplam 19,8 sn) ilk CV'de: BERTurk ve LLM modelinin belleğe yüklenmesi. p50/p95
10.12 ile aynı düzeyde; #276–#278 ölçülebilir süre eklemedi.

06.12 ölçümü (aynı makine, yanında başka iş yok; süre kuralı dahil):

| Adım | p50 | p95 | en fazla |
|---|---|---|---|
| PDF → metin (metinli 44) | 0,1 | 0,2 | 0,3 |
| Maskeleme (BERTurk dahil) | 0,6 | 0,8 | 7,2 |
| Çıkarım (v1 + LLM + süre kuralı) | 3,5 | 5,3 | 7,0 |
| Toplam (1–3), metinli 44 | 4,3 | 6,2 | 14,3 |
| Toplam (1–3), taranmış 6 (OCR dahil) | 5,4 | 6,7 | 6,7 |

- Çıkarım v2'ye göre ~1 sn hızlı (p50 4,7 → 3,7): `years` alanı olmadan model daha az token üretiyor (T-056).
- Süre kuralı ölçülebilir süre eklemiyor (metin üzerinde birkaç düzenli ifade).
- **05.12 maskeleme sütunu güvenilir değil:** ölçümün ilk ~15 CV'si sırasında aynı makinede CPU'yu yoğun
  kullanan başka işler (npm kurulumu) çalıştı. BERTurk CPU'da çalıştığı için p95 7,2 sn çıktı. 27.11'deki temiz
  ölçümde p50 / p95 0,7 / 0,9 sn idi; toplam süre için de o ölçüm (5,5 / 8,8 sn) daha doğru. GPU'da çalışan çıkarım
  adımı bundan etkilenmedi.
- Eşleştirme ve öneri adımları veritabanı istediği için burada yok. Analizin tamamı production'da ölçülmeli:
  production'da Ollama GTX 1650'de çalışıyor (#168), ve kabul kriteri p50/p95 bunun üzerinden verilmeli.

## Maskeleme

50 CV'nin maskelenmiş metninde CV sahibinin adının herhangi bir kelimesi ve başlıktaki iletişim bilgileri (e-posta,
telefon) arandı (15.12, main'deki `pii` kodu, #278 dahil; büyük/küçük harf ve Türkçe karakter farkı yok sayılarak, kelime
sınırıyla). BERTurk ad tespiti açıkken de kapalıyken (sadece kurallar) de **açıkta kalan ad 0, iletişim bilgisi 0**.

06.12'ye kadar 1 CV'de ad açıkta kalıyordu: syn-038'de "Bulut" soyadı taksonomide de bir kelime olduğu ("bulut
bilişim") için ad sayılmıyordu (kurallarla tamamen, BERTurk ile soyadı açıkta). #236 ile düzeltildi: kişi adı da olan
yetkinlik kelimeleri bir adın yanındaysa maskelenir, "Bulut Bilişim" gibi yetkinlikler yerinde kalır. Bilinen sınır:
"Nehir Bulut Bilişim ekibinde" gibi soyadının hemen ardından yetkinlik kelimesi gelen cümlede soyadı açıkta kalır
(yetkinliği korumak için bilerek; model kartı). Sentetik CV'lerin adları yaygın Türkçe ve İngilizce adlardır; nadir
adlarda kurallar daha çok BERTurk'e dayanır.

## Açık kalanlar (rapor 23.12.2026'da kapandı)

1. **Gold kontrolü (T-019, karar #43):** 8/50 CV insan kontrolünden geçti (Burak 4, Ataberk 4); görev 21.12.2026'da bu
   oranla kapatıldı. Kalan 42 CV'nin etiketi yalnızca Claude'undur; sonuçlar bu sınırlılıkla okunmalıdır.
2. **Öneri alakalılığı:** 3 değerlendirici, 1–5 ölçeği, hedef ≥ 4,0. Form ve hesaplama betiği hazır
   ([`relevance/README.md`](relevance/README.md), `scripts/relevance.py`): 10 CV prova ortamında analiz edilir,
   üç kişi formu ayrı ayrı doldurur, `relevance.py score` sonucu hesaplar. Proje süresinde yapılmadı; kabul edilen risk
   (karar #55).
3. **Production gecikmesi:** production PC'de prova ortamında ölçüldü (23.12.2026, p95 105,0 sn). Canlı ortamdaki
   tek analiz (T-096 duman testi, 23.12) kuyruk ve sorgu aralığı dahil 108,3 sn sürdü.

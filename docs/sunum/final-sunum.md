# Final sunumu: slayt akışı ve konuşma metni (T-099)

> **Taslak, 20.12.2026 (Anıl).** Demo planı ve prova listesi: [`final-demo.md`](final-demo.md). Bu dosya slaytların
> sırasını ve her slaytta söylenecekleri verir; slayt tasarımı ayrı yapılır.
>
> **Sayı kuralı:** her sayının yanında repodaki kaynağı yazar. Kaynağı olmayan sayı söylenmez. Henüz ölçülmemiş veya
> final raporunda (T-098, Burak) netleşecek değerler **[eksik: …]** olarak işaretli; sunumdan önce ya doldurulur ya da
> cümle çıkarılır. Tarihli sayılar (ilan sayısı, PR sayısı) sunum haftasında aynı kaynaktan tazelenir.

**Süre hedefi:** ~15 dk anlatım + 5 dk canlı demo + soru-cevap. [eksik: bölüm takvimi — sunum tarihi ve süre sınırı]

| # | Slayt | Anlatan | Süre |
|---|---|---|---|
| 1 | Başlık | Anıl | 0:30 |
| 2 | Problem | Anıl | 1:30 |
| 3 | Çözüm: Cv'ne Bakalım! | Anıl | 1:30 |
| 4 | Mimari | Anıl | 2:00 |
| 5 | Backend, web ve masaüstü | Anıl | 2:00 |
| 6 | Yapay zekâ hattı ve mobil | Burak | 2:30 |
| 7 | Veri ve altyapı | Ataberk | 2:30 |
| 8 | Sonuçlar | Burak | 2:00 |
| 9 | Güvenlik ve kişisel veri | Anıl | 1:00 |
| 10 | Canlı demo | Üçü | 5:00 |
| 11 | Sınırlılıklar ve sonraki adımlar | Ataberk | 1:00 |
| 12 | Kapanış | Anıl | 0:30 |

---

## 1. Başlık

**Slaytta:** Cv'ne Bakalım! — Yapay zekâ destekli kariyer ve eğitim yönlendirme sistemi · Anıl Akyıl, Burak, Ataberk
Çakır · danışman · tarih · `cvnebakalim.com` logosu.

**Konuşma:**
> Merhaba, biz Cv'ne Bakalım! ekibiyiz. Projemiz bir öğrencinin CV'sini okuyup hedeflediği pozisyonun güncel iş
> ilanlarıyla karşılaştırıyor, eksik yetkinliklerini buluyor ve bu eksikleri kapatacak kaynakları öneriyor. Sunumda
> önce problemi, sonra sistemi ve her birimizin yaptığı kısmı anlatacağız; en sonda canlı demo var.

[eksik: danışman adı ve unvanı, ekip üyelerinin tam adları sunum dosyasında yazılacak]

## 2. Problem

**Slaytta:** "Bilgiye erişim sorun değil; hangi bilgiye öncelik verileceği sorun." · Mevcut platformlar: "eksiksin"
der, "şuradan öğren" demez. · Araçlar işverenin tarafında (aday eleme). Kaynak: `docs/fizibilite-raporu.md` §2.1, §3.

**Konuşma:**
> Teknoloji sektörü çok hızlı değişiyor; müfredat bu hıza yetişemiyor. Öğrenci binlerce saatlik ücretsiz eğitime
> ulaşabiliyor ama kendi hedefi için hangisine öncelik vereceğini bilmiyor. LinkedIn veya kariyer siteleri anahtar
> kelime eşleştiriyor, en fazla "şu konuda eksiksin" diyor; nereden öğreneceğini söylemiyor. Türkiye'deki yazılımlar da
> çoğunlukla İK'nın adayı elemesi için kurgulanmış. Biz sistemi adayın tarafına koyduk: bir eleme aracı değil, bir
> geliştirme aracı.

## 3. Çözüm: Cv'ne Bakalım!

**Slaytta:** 4 adım şeması — CV yükle (PDF) → yetkinlikleri çıkar → hedef pozisyonun ilanlarıyla karşılaştır → eksikler
için kaynak öner. Örnek çıktı cümlesi: "İncelenen N ilanın %X'i Docker istiyor; CV'nde bulunamadı." Üç istemci: web,
masaüstü (Electron), mobil. Kaynak: `docs/fizibilite-raporu.md` §2.2, `docs/mimari.md` "Bir analizin yaşam döngüsü".

**Konuşma:**
> Kullanıcı hedef pozisyonu seçip CV'sini yüklüyor. Sistem yetkinliklerini ve seviyesini çıkarıyor, o pozisyon için
> her gece toplanan ilanlarda en çok istenen yetkinliklerle karşılaştırıyor. Sonuçta bir uyum puanı, bulunan ve eksik
> yetkinlikler, her eksiğin ilanlarda ne kadar istendiği ve onu kapatacak kaynaklar görünüyor. Önerilen kaynaklar
> veritabanımızdaki havuzdan seçiliyor; yapay zekâ link uyduramıyor, sadece listeden seçip Türkçe gerekçe yazıyor.

Not: slayttaki örnek cümlede N ve X demodaki gerçek analizin panosundan alınır; uydurma örnek yazılmaz.

## 4. Mimari

**Slaytta:** `docs/mimari.md` "Akış" diyagramı: İstemci → Cloudflare Tunnel → FastAPI → Redis kuyruğu → AI işçisi
(PDF → maskeleme → çıkarım → embedding → eşleştirme → öneri, Ollama) → PostgreSQL 16 + pgvector; yanda gece 03:00
toplayıcısı. Alt satır: "Tek PC, Docker Compose, gelen port yok (karar #30)".

**Konuşma:**
> Üç istemci aynı API'yi kullanıyor. API, CV'yi diske yazmadan kuyruğa atıyor ve hemen bir analiz numarası dönüyor;
> analiz CPU'da birkaç dakika sürebildiği için senkron istek değil kuyruk işi. AI işçisi metni çıkarıyor, kişisel
> verileri maskeliyor, yetkinlikleri sözlük ve yerel dil modeliyle buluyor, ilan istatistikleriyle karşılaştırıp
> kaynak öneriyor. Dış yapay zekâ API'si kullanmıyoruz; dil modeli Ollama ile yerelde çalışıyor. Ayrı bir toplayıcı
> her gece ilanları topluyor. Hepsi tek bir bilgisayarda Docker Compose ile çalışıyor ve internete Cloudflare
> Tunnel'la çıkıyor; bilgisayarda dışarıya açık port yok.

| Sayı | Değer | Kaynak |
|---|---|---|
| Production servisleri | 8 servis + izleme | `docs/mimari.md` "Production servisleri" |
| Dil modeli | `llama3.1:8b` q4_K_M | `ai/eval/report.md` "Kurulum", karar #26 |
| Production PC | i7-9750H, CPU; analiz ~1–2 dk | `docs/mimari.md` |

## 5. Backend, web ve masaüstü (Anıl)

**Slaytta:** FastAPI + JWT oturum · kuyruk ve analiz durumu · sonuç panosu (uyum halkası, eksiklerin talep çubukları,
kaynak kartları, geri bildirim) · geçmiş · KVKK: hesap/analiz silme anında ve kalıcı · Electron masaüstü uygulaması,
otomatik güncelleme. Kaynak: `docs/gorevler/anil.md`, `CHANGELOG.md`.

**Konuşma:**
> Ben API'yi, web arayüzünü ve masaüstü uygulamasını yaptım. API kimlik doğrulama, CV yükleme, kuyruk ve sonuç
> uçlarını sağlıyor. Yükleme sadece PDF kabul ediyor, boyut ve sayfa sınırı var, dosyanın gerçekten PDF olduğu içeriğinden
> kontrol ediliyor. Bir kullanıcı başkasının analizine erişemiyor; giriş, kayıt ve analizde hız sınırı var. Aynı CV ve
> pozisyon tekrar gönderilirse sonuç önbellekten geliyor. Web arayüzü sonuç panosunu, geçmişi ve profili gösteriyor;
> hesap ve analiz silme anında ve kalıcı. Masaüstü uygulaması aynı arayüzü Electron'la paketliyor ve güncellemeleri
> kendisi alıyor.

| Sayı | Değer | Kaynak |
|---|---|---|
| Yükleme sınırları | PDF, ≤ 5 MB, ≤ 5 sayfa | `docs/go-live.md` #10, `docs/mimari.md` |
| Backend test fonksiyonu | 256 (20.12.2026) | `backend/tests/` içinde `def test` sayımı; sunum haftasında `pytest` çıktısıyla değiştir |
| API yanıt süresi hedefi | p95 < 300 ms; ölçüm [eksik: production `duration_ms` p95] | `docs/go-live.md` SLO |

## 6. Yapay zekâ hattı ve mobil (Burak)

**Slaytta:** PDF → metin (pdfplumber/PyMuPDF; taranmışsa Tesseract OCR) → kişisel veri maskeleme (kural + BERTurk) →
yetkinlik çıkarımı (taksonomi sözlüğü + LLM) → seviye (deneyim süresi ve yerinden, kodla) → eşleştirme → öneri (LLM
sadece DB'deki adaylardan seçer). Mobil: React Native (Expo), bilgisayarda/emülatörde gösterilir (karar #46).
Kaynak: `ai/eval/report.md` "Kurulum", `docs/mimari.md`.

**Konuşma:**
> CV'nin metni çıkarılıyor; taranmış bir CV'yse OCR devreye giriyor. Dil modeline gitmeden önce ad, e-posta, telefon
> gibi kişisel veriler maskeleniyor. Yetkinlikleri iki yolla buluyoruz: taksonomi sözlüğü ve yerel dil modeli; ikisinin
> birleşimi tek başına modelden daha iyi sonuç verdi. Seviyeyi başta modele sorduk, ama 8 milyar parametreli model
> tarih aralığından süre hesaplayamadı; bu yüzden seviyeyi deneyim süresinden ve yetkinliğin geçtiği yerden kodla
> hesaplıyoruz. Öneri adımında model sadece veritabanından gelen aday kaynaklardan seçiyor. Mobil uygulama aynı API'yi
> kullanıyor.

| Sayı | Değer | Kaynak |
|---|---|---|
| Değerlendirme seti | 50 sentetik CV (25 TR / 25 EN, 21 çok sütunlu, 6 taranmış), 823 gold yetkinlik | `ai/eval/report.md` "Kurulum" |
| Birleşimin etkisi | duyarlılık 0,70 → 0,90 (yaklaşık karşılaştırma, referanslar farklı) | `ai/eval/report.md` "Yetkinlik çıkarımı" |
| Seviye: LLM'e sormak vs. kod | %36 (05.12) → %89 (17.12) | `ai/eval/report.md` "Özet" |

## 7. Veri ve altyapı (Ataberk)

**Slaytta:** Kullanım şartlarına uygun ilan kaynakları, gece 03:00 toplama → temizleme → yetkinlik etiketleme →
pozisyon istatistikleri · Yetkinlik taksonomisi (TR+EN eş anlamlılar, ESCO bağlantısı) · Kaynak havuzu · pgvector ·
Tek PC'de production, Cloudflare Tunnel, yedekleme, izleme (Grafana), geri dönüş provası.
Kaynak: `docs/gorevler/ataberk.md`, `docs/runbook/operasyon.md`, `docs/go-live.md`.

**Konuşma:**
> İlanları sadece kullanım şartları izin veren kaynaklardan, istekler arasında bekleyerek ve kimliğimizi belirterek
> topluyoruz. Her gece ilanlar temizleniyor, CV'deki eşleyicinin aynısıyla yetkinlikleri etiketleniyor ve pozisyon
> başına talep oranları yenileniyor. Taksonomi Türkçe ve İngilizce eş anlamlıları kapsıyor, bir kısmı ESCO'ya bağlı.
> Production benim bilgisayarımda Docker Compose ile çalışıyor; gelen port açık değil, yedekler alınıyor, Grafana ile
> izleniyor ve sürüm geri dönüşünü prova ettik.

| Sayı | Değer | Kaynak |
|---|---|---|
| Taksonomi | 374 yetkinlik, 8 kategori, 12 pozisyon; 61 yetkinlik ESCO'ya bağlı (25–26.10) | `docs/gorevler/ataberk.md` T-017 notu |
| İlan ve kaynak (production kopyası) | 8.056 ilan, 1.804 kaynak (08.12.2026) | `docs/runbook/operasyon.md` "Prova (T-091)" |
| Vektör arama | 6.422 ilanda p95 12,3 ms, recall@10 0,989–1,000 | `docs/architecture/adr/0002-vektor-arama-pgvector.md` |
| Geri dönüş provası | 59 sn (08.12) | `docs/runbook/operasyon.md` |
| Güncel ilan sayısı | [eksik: sunum haftasında production sayım sorgusu, go-live #16] | `docs/go-live.md` #16 |

## 8. Sonuçlar

**Slaytta:** Özet tablo (aşağıda) · "Hedef ≥ 0,80 → 0,90" vurgusu · Eksik ölçümler açıkça yazılır.

**Konuşma:**
> Yetkinlik çıkarımını 50 sentetik CV'lik etiketli sette ölçtük. Hedefimiz F1 0,80'di; son ölçümde 0,90. Taranmış
> CV'lerde de OCR sayesinde 0,89. Seviye doğruluğu, seviyeyi koda aldıktan sonra yüzde 89. Maskelemeden sonra 50 CV'nin
> hiçbirinde ad veya iletişim bilgisi açıkta kalmadı. Bu sayılar sentetik CV'lerde; gerçek ve düzensiz CV'lerde sonuç
> daha düşük olabilir, bunu model kartımızda yazıyoruz.

| Ölçüt | Hedef | Sonuç | Kaynak |
|---|---|---|---|
| Yetkinlik çıkarımı F1, 50 CV | ≥ 0,80 | **0,90** (kesinlik 0,88, duyarlılık 0,91) | `ai/eval/report.md` (16–17.12.2026) |
| F1, taranmış 6 PDF (OCR) | — | 0,89 | `ai/eval/report.md` |
| Seviye doğruluğu | — | %89 | `ai/eval/report.md` (17.12.2026) |
| Maskeleme sonrası açıkta ad / iletişim | 0 | 0 / 0 | `ai/eval/report.md` "Maskeleme" |
| Çıkarım gecikmesi (geliştirme GPU'su) | analiz < 180 sn | p50 3,6 / p95 5,5 sn | `ai/eval/report.md` "Gecikme" |
| Analiz süresi, production PC | p95 < 120 sn | [eksik: T-098 / production ölçümü] | `docs/go-live.md` SLO, `ai/eval/report.md` "Eksikler" 3 |
| Öneri alakalılığı (3 değerlendirici, 1–5) | ≥ 4,0 | [eksik: T-098] | `ai/eval/report.md` "Eksikler" 2 |
| Beta (ekip içi kabul testi, karar #52): açık hata, analiz başarı oranı; kullanılabilirlik (SUS) dış kullanıcıyla ölçülmedi, sınırlılık | — | [eksik: T-082 beta raporu] | `docs/gorevler/anil.md` T-082 |
| Analiz başarı oranı | ≥ %95 | [eksik: production `analyses.status`] | `docs/go-live.md` SLO |
| Birleşen PR | — | 240 ekip PR'ı (267, 27'si Dependabot; 20.12.2026) | `gh pr list --state merged`; sunum haftasında tazele |

## 9. Güvenlik ve kişisel veri

**Slaytta:** CV dosyası ve ham metin hiçbir yerde saklanmaz (sadece SHA-256 hash ve yetkinlikler) · LLM'e gitmeden
maskeleme · Dış yapay zekâ API'si yok · Sızma testi ve prompt injection denemeleri · KVKK metinleri, silme hakkı.
Kaynak: `CLAUDE.md` kural 4–6, `ai/eval/sizma-testi.md`, `docs/go-live.md` "Güvenlik".

**Konuşma:**
> CV kişisel veri olduğu için baştan şu kuralı koyduk: CV dosyası ve ham metni hiçbir yerde saklanmıyor; sadece hash'i
> ve çıkarılan yetkinlikler kalıyor. CV kuyrukta sadece bellekte bekliyor. Dil modeline gitmeden kişisel veriler
> maskeleniyor ve model kendi bilgisayarımızda çalışıyor, veri dışarı çıkmıyor. Kötü amaçlı PDF'lere ve CV içine
> gizlenmiş talimatlara karşı temel bir sızma testi yaptık.

[eksik: go-live güvenlik maddelerinin (#7–#14) son durumu; Go/No-Go (15.01.2027) sonrası yazılır]

## 10. Canlı demo

Akış, ortam (A/B/C planı), demo öncesi LLM kontrolü ve prova listesi: [`final-demo.md`](final-demo.md) §1–§6.

**Geçiş cümlesi:**
> Şimdi sistemi canlı göstereceğiz. Kullandığımız CV sentetik, hesap da test hesabı.

Analiz beklerken (final-demo §1, adım 3 → 5) Ataberk durum sayfasını ve ilan kaynak atfını anlatır. Demo bozulursa
B planına, o da olmazsa yedek videoya geçilir; hata sunumda ayıklanmaz.

## 11. Sınırlılıklar ve sonraki adımlar

**Slaytta:** Sentetik değerlendirme seti · CPU'da analiz süresi (R-01) · PC açıkken erişilebilirlik (7/24 değil,
karar #30) · Mobil mağazada değil (karar #46) · v1.1 yol haritası (T-100).

**Konuşma:**
> Sonuçlarımız sentetik CV'lerde ölçüldü; gerçek ve taranmış kötü kaliteli CV'lerde daha düşük olabilir. Dil modeli
> CPU'da yavaş; kullanıcı artarsa ilk adım modeli GPU'ya almak. Sistem bir PC'de çalıştığı için PC açıkken erişilebilir.
> Mobil uygulama bu sürümde mağazaya çıkmadı. Sonraki sürümde [eksik: T-100 yol haritası] üzerinde çalışmayı
> planlıyoruz.

## 12. Kapanış

**Slaytta:** `app.cvnebakalim.com` · masaüstü indirme sayfası · "Teşekkürler — sorular?"

**Konuşma:**
> Özetle: öğrencinin CV'sini güncel ilanlarla karşılaştırıp eksiklerini ve onları kapatacak kaynakları gösteren, kişisel
> veriyi dışarı çıkarmayan, web, masaüstü ve mobilde çalışan bir sistem kurduk ve canlıya aldık. Dinlediğiniz için
> teşekkürler; sorularınızı alalım.

## Sık gelecek sorular

Kongre belgesindeki cevaplar (`docs/kongre/sunum-ve-demo.md`) ve `final-demo.md` §5 geçerli. Ek olarak:

| Soru | Cevap | Kaynak |
|---|---|---|
| Neden dış API değil yerel model? | CV kişisel veri; veri dışarı çıkmasın, maliyet olmasın | `CLAUDE.md` kural 6, karar #26 |
| Etiketleri kim yaptı? | 46 CV Claude etiketi, ekip kontrolü (karar #43); kontrol sonuçları T-019 | `ai/eval/report.md` "Kurulum" |
| Neden seviye kodla? | LLM'e kanıt seçtirme denemesi %43'te kaldı, fazla yüksek seviye arttı; kodla %89 | `ai/eval/report.md` "Seviye" |

## Sunumdan önce yapılacaklar

- [ ] T-098 (Burak) netleşince **[eksik: …]** işaretli yerleri doldur veya cümleyi çıkar.
- [ ] Tarihli sayıları (ilan, kaynak, PR, test sayısı) sunum haftasında aynı kaynaklardan tazele.
- [ ] Slayt dosyasını hazırla; her üye kendi slaytının metnini kendi ağzına göre düzeltsin (6: Burak, 7: Ataberk).
- [ ] `final-demo.md` prova listesi.

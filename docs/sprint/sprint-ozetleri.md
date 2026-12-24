# Sprint özetleri (T-005)

T-005'in çıktısı sprint notlarıdır; kabul kriterinde "notlar wiki'de" yazıyor ama repoda wiki kapalı. Notlar bu dosyada tutulur.

Bu dosyada iki tür bilgi var:

- **Kayıtlardan çıkarılanlar** (20.12.2026'da derlendi, 21.12 ve 24.12.2026'da güncellendi): sprint tarihleri ve hedefleri (`docs/plan/` Sprint Takvimi), görev durumları (`docs/gorevler/*.md`, main), merge edilen PR sayıları (GitHub, birleşme tarihine göre) ve kararlar (`docs/kararlar.md`, karar tarihine göre; "Öneri" durumunda olanlar dahil, güncel durumları orada). Görevler, görev dosyasında hangi sprint başlığı altındaysa orada sayılır; o görevin işinin bir kısmı sonraki sprintlere taşmış olabilir.
- **Toplantı notları** (planlama, demo, retro): toplantıya katılanlar doldurur. Boş bırakılan yerler `…` ile gösterilir; kayıtta olmayan bir şey yazılmaz.

Planda sprintler iki haftalıktır ve pazartesi başlar; Sprint 6 üç haftadır (canlıya çıkış + hypercare). Karar #52 ile Sprint 4 28.12.2026'da biten son sprint oldu, Sprint 5 ve 6 iptal edildi.

## Toplam (24.12.2026)

| | Ataberk | Burak | Anıl | Diğer | Toplam |
|---|---|---|---|---|---|
| Merge edilen PR (24.10–24.12, #376 ile birlikte) | 101 | 77 | 122 | 27 | 327 |

"Diğer": Dependabot ve otomatik PR'lar. Görev durumlarının yüzdesi görev dosyalarından her an hesaplanabildiği için burada tekrarlanmaz.

---

## Sprint 0 · 19.10 – 01.11.2026

**Hedef (plan):** Temel: repo, ortamlar, şema, model testi, poster. **Kilometre taşı:** poster baskıya hazır (04.11.2026).

**Gerçekleşen (kayıtlardan):**

- Görevler: 21 görevden 20'si tamamlandı. Devam eden: T-019 değerlendirme seti (Burak).
- Kilometre taşı: poster (T-025) tamamlandı.
- Merge edilen PR: 43 (Ataberk 21, Anıl 12, Burak 10).
- Kararlar: #1–#28 (#29 yok). Başlıcaları: yerel LLM, dış yapay zeka API'si yok (#1); React Native (#2); v1.0 kapsamı, iOS v1.1 (#3); sözleşmelerle paralel geliştirme (#5); CV saklanmaz (#9); kuyrukla analiz (#11); pgvector (#12); canlıya çıkış 18.01.2027 (#16); gerçek CV toplanmaz (#20); LLM Llama 3.1 8B, yedek Gemma 2 9B (#26); tek dal `main` (#27).

**Toplantı notları:** Planlama: … · Demo: … · Retro (iyi giden / kötü giden / değiştirilecek): …

## Sprint 1 · 02.11 – 15.11.2026

**Hedef (plan):** Kongre + çekirdek pipeline (PDF → yetkinlik). **Kilometre taşı:** 20. Bilişim Kongresi + TÜBİTAK 2209-A başvurusu.

**Gerçekleşen (kayıtlardan):**

- Görevler: 17 görevin 17'si tamamlandı.
- Kilometre taşı: kongre sunumu (T-027) ve TÜBİTAK başvuru dosyası (T-028) tamamlandı.
- Merge edilen PR: 32 (Ataberk 13, Anıl 13, Burak 6).
- Kararlar: #30 (VPS kiralanmaz, production ekip bilgisayarında), #31 (production PC'sinde Docker Desktop elle açılır), #32 (izleme sadece Grafana panosu, uyarı gönderilmez), #33 (yönetim paneli Ataberk'te), #34 (ürün adı "Cv'ne Bakalım!").

**Toplantı notları:** Planlama: … · Demo: … · Retro: …

## Sprint 2 · 16.11 – 29.11.2026

**Hedef (plan):** Eşleştirme + öneri motoru + sonuç ekranı. **Kilometre taşı:** MVP demo (29.11.2026).

**Gerçekleşen (kayıtlardan):**

- Görevler: 13 görevin 13'ü tamamlandı. Uçtan uca akışın görevleri (eşleştirme T-042, kaynak önerisi T-043, sonuç panosu T-053) bu sprintte bitti.
- Merge edilen PR: 86, dönemin en yoğun sprinti (Ataberk 40, Anıl 19, Burak 13, diğer 14).
- Kararlar: #35 (embedding modeli multilingual-e5-small), #36 (masaüstü sürümleri ayrı, açık bir repodan), #37 (başka bilgisayarda felaket kurtarma tatbikatı iptal; T-087 prosedür ve geri yükleme testiyle kapatıldı), #38–#41 (prompt sürümü, gece toplaması ölçütü, yavaş sorgu ölçümü, hypercare nöbeti), #42 (web adresi `app.cvnebakalim.com`), #43 (değerlendirme setini Claude etiketler), #44 (OCR'da PyMuPDF).

**Toplantı notları:** Planlama: … · MVP demosu: … · Retro: …

## Sprint 3 · 30.11 – 13.12.2026

**Hedef (plan):** İstemciler, güvenlik, izleme, yedekleme. **Kilometre taşı:** özellik tamamlama (feature complete).

**Gerçekleşen (kayıtlardan):**

- Görevler: 15 görevden 13'ü tamamlandı. Devam eden: T-055 model değerlendirme raporu ve T-061 mobil ekranlar (Burak).
- Masaüstü uygulaması (T-059), yasal metinler (T-065), izleme, log ve yedekleme (T-066–T-068) bu sprintte bitti.
- Merge edilen PR: 61 (Burak 21, Anıl 20, Ataberk 12, diğer 8).
- Kararlar: #45 (yasal metinler hukuk kontrolü olmadan kesinleşir), #46 (mobil uygulama mağazalara çıkmaz; T-076, T-090, T-095 iptal).

**Toplantı notları:** Planlama: … · Demo: … · Retro: …

## Sprint 4 · 14.12 – 28.12.2026 (son sprint, karar #52)

**Hedef (plan):** Sertleştirme: test, güvenlik, production ortamı. **Kilometre taşı (plan):** Play Store kapalı test başlangıcı (21.12.2026). Karar #46 ile iptal oldu.

**Gerçekleşen (kayıtlardan; 24.12.2026'ya kadar):**

- Görevler: 13 görevden 11'i tamamlandı, 2'si iptal (T-076, karar #46; T-078, karar #53).
- Production ortamı (T-075), E2E (T-071), yük testi (T-072), sızma testi (T-073), mimari doküman (T-079), çıkarım performansı (T-056) ve mobil ekranlar (T-062) bitti.
- Sprint 5 ve 6 başlıklarındaki görevlerden bu sprintte kapananlar (takvimi karar #52 öne çekti): go-live provası (T-091, 15.12), masaüstü dağıtım (T-089, 1.0.0 21.12), kod dondurma ve v1.0.0 adayı (T-092; kod dondurma 22.12, kapanış 23.12), Go/No-Go (T-093, karar #55 ile PR üzerinden; Go 23.12), production deploy (T-094; v1.0.0 23.12.2026 14:15'te production'da), canlı duman testi (T-096, 23.12), final raporu (T-098, 24.12) ve retrospektif (T-100, 24.12). İptal: T-097 yakın izleme (karar #56).
- Merge edilen PR: 105 (Anıl 58, Burak 27, Ataberk 15, diğer 5; #376 ile birlikte).
- Kararlar: #47 (beta için etik kurul başvurusu yok), #48 (alan adında e-posta kurulmaz), #49 (silme anında ve kalıcı), #50 (beta formları Google Forms'ta), #51 (v1.0'da e-posta gönderilmez), #52–#54 (proje 28.12'de biter, beta yapılmaz, TÜBİTAK projesi yürütülmez; #339), #55 (Go/No-Go toplantı yerine PR ile ve öne çekilerek; #357), #56 (yakın izleme yapılmaz; #376).

**Toplantı notları:** Planlama: … · Demo: … · Retro: …

## Sprint 5 · 28.12.2026 – 10.01.2027

**İptal (karar #52, #53):** proje 28.12.2026'da biter, beta yapılmaz.

**Hedef (plan):** Beta / UAT ve hata düzeltme. **Kilometre taşı:** beta kapanışı (10.01.2027).

## Sprint 6 · 11.01 – 31.01.2027

**İptal (karar #52):** canlıya çıkış Sprint 4'e çekildi; kod dondurma (22.12), Go/No-Go (23.12, karar #55) ve v1.0.0 (23.12) Sprint 4'e girdi; hypercare (25–28.12) karar #56 ile iptal.

**Hedef (plan):** Go-live + hypercare + final teslim. **Kilometre taşı:** canlıya çıkış (18.01.2027).

Retrospektif ve v1.1 yol haritası: [`retrospektif.md`](retrospektif.md) (T-100).

---

## Güncelleme

Her sprint sonunda kayıtlardan çıkarılan kısım aynı yöntemle eklenir:

- **Görevler:** görev dosyalarında sprint başlıklarının altındaki `Durum:` satırları.
- **PR'lar:** `gh pr list --state merged --limit 1000 --json number,author,mergedAt`, birleşme tarihi (UTC) sprint aralığında olanlar.
- **Kararlar:** `docs/kararlar.md` tablosunda tarihi sprint aralığında olanlar.

Toplantı notları toplantı günü yazılır.

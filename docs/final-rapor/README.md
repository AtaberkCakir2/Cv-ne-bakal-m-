# Final raporu (T-098)

- `final-rapor.md`: taslak. Yapı ara sınav raporuyla aynı (LEE kılavuzu: dış kapak, iç kapak, özet...); Word'e aktarma
  ve biçim kuralları `docs/ara-rapor/README.md`'de.
- **Word/PDF üretimi:** `docs/ara-rapor/uret.py` (Anıl) final rapora doğrudan uygulanamıyor. Gerekenler (Anıl'a
  iletildi): (1) kaynak dosya, çıktı klasörü ve dosya adı parametre olsun (şu an `ara-sinav-raporu.md` ve
  `CareerAI_Ara_Sinav_Raporu` sabit); (2) üçüncü düzey başlık (`### 3.2.1. ...`, içindekilerde 1 cm girinti) desteği;
  (3) şekil tablosu (`FIGURES`) rapora göre verilsin: final raporda şimdilik Şekil 1–4, 1–3'ün görselleri ara raporla aynı
  (`docs/ara-rapor/img/sekil1-3.png`), Şekil 4 `backend/app/db/erd.svg`. Şekil 3'ün final kopyası
  `img/sekil3.png`: ara rapordakiyle aynı, sistem kutusunun başlığı "CareerAI" yerine "Cv'ne Bakalım!" (22.12.2026). Teslim kopyasındaki öğrenci numarası kuralı (`--teslim`, `kapak.json`) aynen kalır.
- `[DOLDUR: ...]` olan yerler bilinmiyor veya ilgili kişi yazacak:

| Bölüm | Yazacak |
|---|---|
| 3.2 Yapay zekâ analiz hattı, 3.5 değerlendirme yöntemi, 4.2 yapay zekâ modülleri, 4.5 mobil, 5.1, 5.3–5.5, 6.2 | Burak (taslağı yazıldı) |
| 4.1 veri toplama, 4.6 canlı ortam | Ataberk |
| 3.3 veri modeli | Ataberk: taslağı ara rapordan yazıldı (21.12.2026), okuyup düzeltecek |
| 4.3 arka uç, 4.4 web ve masaüstü | Anıl |
| 3.4 kişisel veriler | Anıl: taslağı ara rapor ve kararlardan yazıldı (21.12.2026), okuyup düzeltecek |
| Özet, abstract, giriş, literatür, 3.1 genel mimari, 4.7 iş bölümü, kısaltmalar, kaynaklar | Ortak: taslağı 16.12.2026'da yazıldı (Burak), ekipçe okunup düzeltilecek |
| 6.1 sonuç | Ortak: yapay zekâ kısmı yazıldı, veri / arka uç / canlı ortam cümleleri eklenecek |

- Sayılar kaynaklarından alındı: `ai/eval/report.md` (T-055), `ai/eval/performans.md` (T-056),
  `ai/eval/sizma-testi.md` (T-073), `docs/model-card.md` (T-081). 5.1 T-055'in 21.12.2026 ölçümü (#308'in 21 yeni
  yetkinliği dahil: 395 yetkinlik, gold'da taksonomi dışı 60 ad), #337'nin
  gold düzeltmeleriyle puanlandı (828 yetkinlik); öneri alakalılığı puanlaması bitince 5.3 güncellenir.
  Production süresi (5.4, özet) `ai/eval/scripts/log_ozeti.py` çıktısından doldurulur.
- Tablo 4 (iş bölümü) görev dosyalarındaki durum ve efor satırlarından sayıldı (İptal hariç); teslimden önce tekrar
  sayılır; birleştirilen değişiklik sayısı GitHub'da `is:pr is:merged base:main` aramasından. Kaynaklar ara rapor ve yapay zekâ kaynaklarının birleşimidir (alfabetik); diğer bölümlerin kaynakları eklenir.

# Final raporu (T-098)

- `final-rapor.md`: taslak. Yapı ara sınav raporuyla aynı (LEE kılavuzu: dış kapak, iç kapak, özet...); Word'e aktarma
  ve biçim kuralları `docs/ara-rapor/README.md`'de.
- **Word/PDF üretimi:** repo kökünde `python docs/ara-rapor/uret.py --rapor final` (pymupdf, python-docx ve Chrome
  gerekir; #341). Çıktı `docs/final-rapor/cikti/` altına yazılır ve commit'lenmez: taslak `[DOLDUR]` içerir, teslim
  kopyası 28.12'de `--teslim` ile (öğrenci numaraları repo dışındaki `kapak.json`'dan) üretilir. 22.12.2026 denemesi:
  53 sayfa, PDF ve Word sorunsuz. Şekil 3'ün final kopyası `img/sekil3.png` (sistem kutusunda "Cv'ne Bakalım!"). Şekil 1'in final kopyası `img/sekil1.png`
  (eşdeğer Mermaid tanımı `diyagram/sekil1.mmd`): SSE kutusu, Playwright ve öneri okundaki "maskelenmiş metin" etiketi çıkarıldı.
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

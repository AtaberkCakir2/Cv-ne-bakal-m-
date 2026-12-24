# Final raporu (T-098)

- `final-rapor.md`: rapor metni. Yapı ara sınav raporuyla aynı (LEE kılavuzu: dış kapak, iç kapak, özet...); Word'e aktarma
  ve biçim kuralları `docs/ara-rapor/README.md`'de.
- **Word/PDF üretimi:** repo kökünde `python docs/ara-rapor/uret.py --rapor final` (pymupdf, python-docx ve Chrome
  gerekir; #341). Çıktı `docs/final-rapor/cikti/` altına yazılır ve commit'lenmez: taslak `[DOLDUR]` içerir, teslim
  kopyası teslimden önce `--teslim` ile (öğrenci numaraları repo dışındaki `kapak.json`'dan) üretilir. 22.12.2026 denemesi:
  53 sayfa, PDF ve Word sorunsuz. Şekil 3'ün final kopyası `img/sekil3.png` (sistem kutusunda "Cv'ne Bakalım!"). Şekil 1'in final kopyası `img/sekil1.png`
  (eşdeğer Mermaid tanımı `diyagram/sekil1.mmd`): SSE kutusu, Playwright ve öneri okundaki "maskelenmiş metin" etiketi çıkarıldı.
- Şekil 2 (`img/sekil2.png`: üst üste binen iki yazı ayrıldı) ve Şekil 4 (`img/sekil4.png`: "rıza" etiketi "onay" oldu) ara
  rapordaki görsellerin düzeltilmiş kopyalarıdır.
- Son okuma 23.12.2026'da yapıldı (Burak). Kalan `[DOLDUR]` yalnızca iç kapaktaki öğrenci numaralarıdır.
- Sayılar kaynaklarından alındı: `ai/eval/report.md` (T-055), `ai/eval/performans.md` (T-056),
  `ai/eval/sizma-testi.md` (T-073), `docs/model-card.md` (T-081). 5.1 T-055'in 21.12.2026 ölçümü (#308'in 21 yeni
  yetkinliği dahil: 395 yetkinlik, gold'da taksonomi dışı 60 ad), #337'nin
  gold düzeltmeleriyle puanlandı (828 yetkinlik).
  Production süresi (5.4, özet) `ai/eval/scripts/log_ozeti.py` çıktısından doldurulur.
- Tablo 4 (iş bölümü) görev dosyalarındaki durum ve efor satırlarından sayıldı (İptal hariç); teslimden önce tekrar
  sayılır; birleştirilen değişiklik sayısı GitHub'da `is:pr is:merged base:main` aramasından. Kaynaklar ara rapor ve yapay zekâ kaynaklarının birleşimidir (alfabetik); diğer bölümlerin kaynakları eklenir.

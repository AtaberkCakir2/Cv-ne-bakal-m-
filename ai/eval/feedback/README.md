# Geri bildirim incelemesi (T-086)

Kabul kriteri: kullanıcı puanları düşük analizler incelenir; eşik ve prompt güncellenir; değerlendirme yeniden
koşturulur (F1 düşmemeli). Bu klasör ilk adım içindir: düşük puanlı analizlerde neyin ortak olduğunu bulmak.

## 1. Veriyi al (veritabanı erişimi olan kişi, Ataberk)

Sorgu salt okunurdur ([`export.sql`](export.sql)); kullanıcı/analiz kimliği, CV hash'i ve e-posta almaz. Yorum
serbest metin olduğu için çıktı `veri/` altına yazılır; bu klasör `.gitignore`'dadır, **commit'lenmez**, sadece
analizi yapan kişiyle paylaşılır ve iş bitince silinir.

```powershell
psql $env:DATABASE_URL -At -f ai/eval/feedback/export.sql -o ai/eval/feedback/veri/feedback.jsonl
```

## 2. Raporu üret (Burak, `ai/` klasöründe)

```powershell
python eval/scripts/geri_bildirim.py eval/feedback/veri/feedback.jsonl --out eval/feedback/veri/rapor.md
```

Rapor: puan dağılımı; pozisyon, model/prompt sürümü ve hata koduna göre ortalama; düşük (≤ 2) ve yüksek (≥ 4) puanlı
analizlerin karşılaştırması (uyum puanı, bulunan/doğrulanmamış/eksik yetkinlik, öneri sayısı); düşük puanla birlikte
sık geçen eksik yetkinlik, kaynak, sağlayıcı ve bulunan yetkinlik; düşük puanlı her analizin özeti ve **maskelenmiş**
yorumu (`pii.mask_posting`: ad, e-posta, telefon, TCKN, IBAN).

## 3. Ne yapılır

- Bir kaynak veya sağlayıcı düşük puanla sık geçiyorsa: kaynak havuzunda (Ataberk) kontrol edilir; öneri prompt'u
  veya sıralama kuralı (`recommendation/`) ayarlanır.
- Bir eksik yetkinlik düşük puanla sık geçiyorsa: çıkarım onu kaçırıyor olabilir (kullanıcı "CV'mde var" diyor mu?
  yoruma bakın); `eval/kontrol` adımıyla benzer sentetik CV'de denenir.
- Düşük puanlılarda bulunan yetkinlik sayısı belirgin azsa: çıkarım kaçırıyor (prompt) veya PDF okunamıyor (OCR).
- Her değişiklikten sonra `evaluate.py run` + `report` tekrar koşulur ve sonuç `report.md`'ye yazılır (F1 düşmemeli).

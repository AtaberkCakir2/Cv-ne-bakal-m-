# Final sunumu: canlı demo planı ve prova listesi (T-099)

> Taslak, 14.12.2026 (Anıl). Kongre için yazılan `docs/kongre/sunum-ve-demo.md` temel alındı; farkı: artık analiz akışı gerçek AI işçisiyle uçtan uca çalışıyor, örnek veriye gerek yok. Sunum metni ve slaytlar T-098 (final raporu, Burak) netleşince eklenir. Tarih bölüm takvimine göre güncellenecek.

## 1. Demo akışı (hedef 5 dakika)

| Adım | Ekran | Anlatan | Gösterilen |
|---|---|---|---|
| 1 | Giriş sayfası → Profil | Anıl | Sahte demo hesabıyla giriş; oturum yenileme, KVKK onay listesi |
| 2 | CV yükle: hedef pozisyon seçimi | Anıl | Pozisyon listesi ve "az ilan" uyarısı (ilan sayısı veritabanından) |
| 3 | Sentetik CV yükleme → "Analiz ediliyor" | Burak | PDF okuma, kişisel veri maskeleme, yerel LLM ile yetkinlik çıkarımı; CV dosyası saklanmıyor |
| 4 | Sonuç panosu | Burak | Uyum puanı, bulunan/eksik yetkinlikler, ilanlardaki talep oranı, kaynak önerileri |
| 5 | Panodaki ilan kaynak atfı + Durum sayfası | Ataberk | Gece toplanan ilanlar, kaynaklar, sistem durumu |
| 6 | Masaüstü uygulaması (Electron) ve mobil (emülatör, karar #46) | Anıl / Burak | Aynı hesap, aynı analiz geçmişi |

Analiz CPU'da 2–3 dakika sürebilir (R-01). Bekleme süresini boşa harcamamak için adım 3'te analiz başlatılınca adım 5'e geçilir, sonra panoya dönülür. Yedek olarak demodan önce aynı hesapla yapılmış bir analiz Geçmiş'te hazır durur.

## 2. Demo ortamı

- **A planı:** production (`app.cvnebakalim.com`), Ataberk'in PC'si (karar #30).
- **B planı:** aynı PC'de yerel arayüz (`infra/pc/deploy.md` §6, `make prod-local`); internet yoksa da çalışır.
- **C planı:** yedek video (bölüm 4).
- Sadece sahte hesap (`…@example.com`) ve sentetik CV (`ai/eval/dataset/synthetic/` veya `contracts/examples/`) kullanılır. Gerçek CV, gerçek e-posta, tarayıcı yer imleri ve bildirimler ekranda olmaz.

## 3. LLM gerçekten çalışıyor mu? (demo öncesi zorunlu kontrol)

Analizin `done` olması LLM'in çalıştığını göstermez: LLM adımları zaman aşımına düşerse işçi sonucu kural tabanlı yedekle üretir ve analiz yine `done` olur (R-01 gözlemi, 14.12.2026). Bu durumda panoda LLM'in eklediği yetkinlikler ve kaynak önerileri eksik kalır.

Prova analizinden sonra analiz işçisinin logunda son satıra bakılır:

```bash
docker compose logs <analiz işçisi servisi> | grep "analiz tamam" | tail -1
```

- `extraction_llm_error` ve `recommendation_llm_error` alanları **yoksa**: LLM çalıştı, demo bu ortamla yapılır.
- Biri **`LLM_TIMEOUT`** ise: R-01 B planı (GPU hızlandırması veya küçük model, Burak) devreye alınmadan canlı demo yapılmaz; sonuç ekranı yedek videodan gösterilir.

## 4. Yedek video (C planı)

Kongre videosunun (`docs/kongre/sunum-ve-demo.md` §2) yapısı korunur; farklar:

- Bütün ekranlar gerçek uygulamadan, gerçek analiz sonucuyla çekilir. "Örnek veri" etiketi gerekmez; ancak çekimde LLM kontrolü (bölüm 3) temiz olmalı, değilse ekranda bu söylenir.
- Analiz bekleme süresi videoda kesilir ve bu ekranda yazılır ("bekleme kısaltıldı").
- Masaüstü ve mobil için 10'ar saniyelik ekler.
- MP4, internetsiz oynatılabilir; sunum bilgisayarında ve USB bellekte durur.

## 5. Sık gelecek sorulardaki güncellemeler

Kongre belgesindeki cevaplar geçerli; şu iki cevap sunumdan önce ölçümle güncellenir:

| Soru | Güncellenecek | Kaynak |
|---|---|---|
| Analiz ne kadar sürüyor? | Production PC'de ölçülen süre (p50/p95) ve LLM'in süreye sığıp sığmadığı | Grafana / işçi logu, R-01 |
| Yetkinlik çıkarımı ne kadar doğru? | Elle etiketlenmiş setteki F1 sonucu | Burak (`ai/eval/`) |

Ölçülmemiş sayı söylenmez; ölçüm yoksa cümle çıkarılır.

## 6. Prova listesi

**Sunum haftasından önce**

- [ ] Demo hesabı production'da hazır, Geçmiş'te bir tamamlanmış analiz var.
- [ ] LLM kontrolü (bölüm 3) production'da temiz.
- [ ] Yedek video çekildi, ekipçe izlendi, iki ayrı yerde duruyor.
- [ ] B planı (`make prod-local`) son bir kez denendi.
- [ ] Her ekip üyesi kendi bölümünü süre tutarak anlattı.

**Sunum günü**

- [ ] PC prize takılı, Windows güncellemeleri duraklatılmış (go-live #51), Docker açık.
- [ ] Sunum bilgisayarında bildirimler kapalı, demo hesabıyla giriş yapılmış, video açık sekmede.
- [ ] Bir prova analizi yapıldı ve LLM kontrolü temiz.

**Canlı demo bozulursa:** B planına geç; o da olmazsa yedek videoyu oynat. Hatayı sunumda ayıklamaya çalışma.

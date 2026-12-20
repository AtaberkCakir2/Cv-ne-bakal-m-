# Beta formları ve duyuru (T-078)

Bu dosya [beta-uat-plani.md](beta-uat-plani.md)'deki kayıt formunun, gözlemci kaydının ve duyuruların forma kopyalanacak son hâlidir. Formlar Google Forms'ta açılır (karar #50); metinler forma aynen kopyalanır.

**Üç form birbirinden ayrıdır ve birbirine bağlanmaz:**

| Form | Kim doldurur | E-posta toplanır mı | Ne zaman silinir |
|---|---|---|---|
| A. Kayıt | Katılımcı, duyurudan | Evet (sadece iletişim için) | Beta bitince (10.01.2027), rapordan önce |
| B. Onam (TÜBİTAK Ek 1) | Katılımcı, oturum başında | Hayır | Anket yanıtlarından ayrı saklanır (Ek 1) |
| C. Gözlemci kaydı | Gözlemci | Hayır, katılımcı kodu kullanılır | Beta raporuyla birlikte anonim tutulur |
| Anket (TÜBİTAK Ek 2) | Katılımcı, oturum sonunda | Hayır | Anonim; plan §8 |

**Katılımcı kodu:** Oturumu ayarlarken gözlemci her katılımcıya `K-01`, `K-02`… kodunu verir. Kod gözlemci kaydında (C) ve ankette kullanılır. Kayıt formundaki e-postayla eşleştiren bir liste tutulmaz; geri çekilme için gereken tek eşleşme onam formundadır (Ek 1) ve çalışma bitince yok edilir.

**Form aracında açılacak ayarlar:** kayıt formunda (A) yanıtları sadece ekip görür, yanıt düzenleme kapalı. Onam (B), gözlemci kaydı (C) ve ankette e-posta toplama ve giriş zorunluluğu kapalı.

---

## A. Kayıt formu

**Başlık:** Cv'ne Bakalım! beta testi: kayıt

**Açıklama (formun en üstü):**

> Cv'ne Bakalım!, CV'ni hedeflediğin pozisyonun güncel iş ilanlarıyla karşılaştırıp eksik yetkinliklerini ve bunları kapatacak ücretsiz kaynakları gösteren bir bitirme projesidir. Beta testinde yaklaşık 35 dakikalık bir oturumda uygulamayı kullanıp kısa bir anket dolduruyorsun.
>
> Bu formda adını sormuyoruz. E-posta adresini sadece oturum günü ve saati için sana yazmak amacıyla alıyoruz; anket yanıtlarınla eşleştirilmez ve beta bitince (en geç 10.01.2027) silinir. Bu formdaki bilgiler kimseyle paylaşılmaz. Sorun olursa sana yazdığımız oturum e-postasını yanıtlayabilirsin.

**Sorular:**

| # | Soru | Tür | Seçenekler / not | Zorunlu |
|---|---|---|---|---|
| 1 | E-posta adresin | Kısa yanıt (e-posta doğrulamalı) | | Evet |
| 2 | 18 yaşından büyük müsün? | Tek seçim | Evet / Hayır. "Hayır" seçilirse form bitiş mesajına gider: "İlgin için teşekkürler; beta testi sadece 18 yaş ve üzeri için." | Evet |
| 3 | Okuduğun bölüm | Tek seçim | Bilgisayar Mühendisliği / Yazılım Mühendisliği / Yönetim Bilişim Sistemleri / Bilgisayar Programcılığı (ön lisans) / Diğer: ___ | Evet |
| 4 | Sınıfın | Tek seçim | Hazırlık / 1 / 2 / 3 / 4 / Yüksek lisans / Yeni mezun | Evet |
| 5 | Hedeflediğin pozisyona en yakın olan | Tek seçim | Backend / Frontend / Full-stack / Mobil / Veri bilimi / Veri mühendisliği / Yapay zekâ ve makine öğrenmesi / DevOps ve bulut / Siber güvenlik / Henüz karar vermedim | Evet |
| 6 | Oturumda hangi cihazı kullanırsın? | Çoklu seçim | Windows bilgisayar / macOS bilgisayar / Sadece tarayıcı (hangisi olursa) | Evet |
| 7 | Oturum nasıl olsun? | Tek seçim | Yüz yüze / Çevrim içi (ekran paylaşımlı) / İkisi de olur | Evet |
| 8 | Hangi günler uygunsun? | Çoklu seçim | 28.12 – 31.12 hafta içi / 02.01 – 03.01 hafta sonu / 04.01 – 08.01 hafta içi / 09.01 – 10.01 hafta sonu | Evet |
| 9 | Günün hangi saatleri? | Çoklu seçim | 10.00 – 12.00 / 13.00 – 15.00 / 15.00 – 17.00 / 18.00 sonrası | Evet |

Pozisyon seçenekleri (5. soru) katılımcıyı yönlendirmek içindir; uygulamadaki pozisyon listesi oturumda seçilir. Plan, en az üç farklı pozisyonun temsil edilmesini istiyor (§2); dağılım bu soruya bakarak dengelenir.

**Bitiş mesajı:**

> Kaydın alındı, teşekkürler! 21.12.2026'ya kadar e-postayla oturum günü ve saatini bildireceğiz. Oturumda kendi CV'ni kullanmak zorunda değilsin; istersen sana örnek bir CV veririz. CV'n hiçbir yerde kaydedilmez.

---

## B. Bilgilendirilmiş onam formu

Etik kurul başvurusu yapılmadığı için (karar #47) TÜBİTAK Ek 1 taslağı kullanılmaz; kayıt formunun ikinci sayfasında aşağıdaki metin verilir. Anket TÜBİTAK Ek 2'dir: [ek2-anket.md](../tubitak/ek2-anket.md).

> **Cv'ne Bakalım! beta testi: bilgilendirme ve onay**
>
> Bu test, Cv'ne Bakalım! bitirme projesinin kullanılabilirliğini ölçmek ve hatalarını bulmak için yapılır. Bilimsel bir araştırma değildir; sonuçlar yalnızca uygulamayı geliştirmek ve bitirme raporunda özet olarak kullanılır.
>
> - **Ne yapacaksın:** 30–40 dakikalık bir oturumda uygulamada birkaç görevi yapacak ve kısa bir anket dolduracaksın. Ekran, ses veya görüntü kaydı yapılmaz.
> - **Ne kaydedilir:** Yalnızca anonim anket yanıtların ve görevlerin tamamlanıp tamamlanmadığı ile süresi. Bunlar adınla veya e-postanla eşleştirilmez; bir katılımcı koduyla tutulur.
> - **CV'n:** Hiçbir yerde kaydedilmez. İstersen kendi CV'n yerine sana verdiğimiz örnek CV'yi kullanabilirsin.
> - **Hesabın:** Uygulamada açtığın hesabı Profil sayfasından istediğin an silebilirsin; beta bitince silmen için hatırlatma gönderiyoruz.
> - **E-postan:** Yalnızca oturum gününü bildirmek için kullanılır, beta bitince (en geç 10.01.2027) silinir. Kayıt formu Google Forms üzerinden toplanır; bu nedenle e-posta adresin yurt dışındaki sunucularda tutulur.
> - **Gönüllülük:** Katılım gönüllüdür, ücret ya da not karşılığı yoktur. İstediğin an bırakabilirsin; bırakırsan yanıtların kullanılmaz.
> - **Veri sorumlusu ve iletişim:** Ataberk Çakır, Burak Doğan ve Anıl Akyıl (proje ekibi). KVKK m. 11'deki haklarını oturumdaki gözlemciye söyleyerek ya da sana yazdığımız oturum e-postasını yanıtlayarak kullanabilirsin.
>
> ☐ Yukarıdakileri okudum, beta testine gönüllü katılıyorum ve e-postamın oturum bildirimi için kullanılmasına açık rıza veriyorum. *(zorunlu)*

---

## C. Gözlemci kaydı

Her katılımcı için bir kez doldurulur. Görev metinleri ve "tamamlandı" ölçütleri planın 5. bölümündedir; gözlemci onları okur, yorum yapmaz. Takılan katılımcıya 3 dakika sonra ipucu verilir.

| Alan | Tür |
|---|---|
| Katılımcı kodu | Kısa yanıt (`K-01`…) |
| Tarih | Tarih |
| Oturum | Yüz yüze / Çevrim içi |
| Platform | Web / Windows / macOS / Mobil (bilgisayarda emülatör) |
| CV | Kendi CV'si / Örnek CV |
| Seçilen pozisyon | Kısa yanıt (uygulamadaki ad) |
| G1 metni | Asıl (e-posta doğrulamalı) / Yedek (doğrulamasız); planın 5. bölümü |
| G1 … G6 sonucu (her görev ayrı soru) | Yardımsız tamamlandı / Yardımla tamamlandı / Tamamlanamadı / Ölçülmedi (G6, planın 5. bölümündeki yeni hesap durumu) |
| G1 … G6 süresi | Sayı (saniye); G3'te analiz bekleme süresi **hariç** |
| G3 analiz bekleme süresi | Sayı (saniye): "Analiz başladı" anından sonuç ekranına kadar |
| G4 cevapları | Üç kutu: puan / en öncelikli eksik / yüzde. Ekrandakiyle aynı mı? Evet / Hayır |
| Karşılaşılan hata | Uzun yanıt. Ekrandaki hata kodu (8 karakter) varsa yazılır. Kişisel bilgi yazılmaz |
| Gözlemci notu | Uzun yanıt: takıldığı yer, söylediği önemli şeyler |

Hata varsa gözlemci aynı gün `beta` etiketli GitHub issue'su açar (planın 6. bölümü); issue'ya katılımcı kodu yazılır, e-posta veya ad yazılmaz.

---

## Duyuru metinleri

Kısa duyuru plandaki (§2) metindir. Kanala göre uzun hâlleri:

**Bölüm WhatsApp / Telegram grupları:**

> 📄 **CV'ne bakalım mı?**
> Staj veya ilk iş için CV'ni hazırlıyorsan, bitirme projemiz Cv'ne Bakalım!'ın beta testine katılır mısın?
>
> Uygulama CV'ni seçtiğin pozisyonun (backend, frontend, veri, mobil…) güncel iş ilanlarıyla karşılaştırıyor; hangi yetkinliklerin eksik olduğunu, bunların ilanların yüzde kaçında istendiğini ve her biri için ücretsiz eğitim kaynaklarını gösteriyor.
>
> 🗓 28 Aralık – 10 Ocak arasında, yüz yüze veya çevrim içi, yaklaşık 35 dakika
> 🔒 CV'n kaydedilmiyor; istersen bizim verdiğimiz örnek CV ile de deneyebilirsin
>
> Kayıt (2 dakika): _(form bağlantısı)_

**Danışman / bölüm sekreterliği e-postası:**

> **Konu:** Bitirme projesi beta testi için öğrenci duyurusu ricası
>
> Sayın [unvan ve ad],
>
> [bölüm] öğrencileri Anıl Akyıl, Ataberk Çakır ve Burak Doğan olarak bitirme projemiz Cv'ne Bakalım!'ın beta testini 28.12.2026 – 10.01.2027 arasında yapacağız. Uygulama, öğrencinin CV'sini hedeflediği pozisyonun güncel iş ilanlarıyla karşılaştırıp eksik yetkinlikleri ve bunlar için ücretsiz eğitim kaynaklarını gösteriyor.
>
> 20–30 gönüllü öğrenciye ihtiyacımız var. Katılım yaklaşık 35 dakika sürüyor; ad-soyad alınmıyor, CV kaydedilmiyor, sadece anonim bir kullanılabilirlik anketi dolduruluyor. Aşağıdaki kısa duyuruyu öğrencilerle paylaşabilirseniz çok seviniriz.
>
> [Kısa duyuru metni ve form bağlantısı]
>
> Saygılarımızla,
> Anıl Akyıl, Ataberk Çakır, Burak Doğan

**Oturum daveti (kayıt olanlara e-posta):**

> **Konu:** Cv'ne Bakalım! beta oturumun: [gün], [saat]
>
> Merhaba,
>
> Beta testine kaydın için teşekkürler. Oturumun **[gün, saat]**, **[yer / çevrim içi bağlantı]**.
>
> - Yanına [Windows / macOS bilgisayar] al (kayıtta seçtiğin).
> - Kendi CV'ni PDF olarak getirebilirsin; istemezsen örnek CV veririz. CV'n kaydedilmez.
> - Oturumda yeni bir hesap açacaksın. E-postana doğrulama bağlantısı gelirse oturumda açabilmen için e-posta hesabına (ör. telefondan) erişebilmen iyi olur.
>
> Gelemeyeceksen bu e-postayı yanıtla, başka bir saat ayarlayalım.

**Beta sonu hatırlatması (10.01.2027, kayıt listesine; ardından liste silinir):**

> **Konu:** Cv'ne Bakalım! beta testi bitti, teşekkürler
>
> Beta testine katıldığın için teşekkürler. Uygulamayı kullanmaya devam edebilirsin. Beta için açtığın hesabı ve verilerini silmek istersen: uygulamada **Profil → Hesabımı sil**, ya da https://cvnebakalim.com/hesap-silme/
>
> Bu e-postayla birlikte kayıt formundaki e-posta adresin listemizden siliniyor.

---

_Ekip için:_ Köşeli parantezli yerler ([üniversite], [danışman], [gün, saat]) form açılırken doldurulur. Ataberk ve Burak'ın tam adı kayıtlardaki yazımla kontrol edilmeli.

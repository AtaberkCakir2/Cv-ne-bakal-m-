# Google Play mağaza kaydı ve formlar

T-076 (kapalı test) ve T-090 (mağaza kayıtları) için Play Console'a girilecek metinler ve form cevapları; go-live #42 ve #43. Metinler buradan kopyalanır; Play Console'da değiştirilen bir şey olursa önce bu dosya güncellenir.

Cevaplar kesinleşmiş yasal metinlere dayanır: [gizlilik politikası](../yasal/gizlilik-politikasi.md), [aydınlatma metni](../yasal/aydinlatma-metni.md), [kullanım koşulları](../yasal/kullanim-kosullari.md). Uygulama değişirse (yeni veri, yeni SDK, reklam, analitik) **Veri güvenliği** bölümü de güncellenmelidir; Play beyanla uygulamanın tutmamasını politika ihlali sayar.

**Sabit bilgiler**

| Alan | Değer |
|---|---|
| Paket adı | `com.cvnebakalim.app` (`mobile/app.json`) |
| Gizlilik politikası URL'si | https://cvnebakalim.com/gizlilik/ |
| Hesap silme URL'si | https://cvnebakalim.com/hesap-silme/ |
| Web sitesi | https://cvnebakalim.com/ |
| İletişim e-postası (mağazada görünür) | iletisim@cvnebakalim.com |
| Fiyat | Ücretsiz; uygulama içi satın alma yok, reklam yok |
| Varsayılan dil | Türkçe (tr-TR); ek çeviri: İngilizce (en-US) |

> **Açık nokta:** `iletisim@cvnebakalim.com` adresinin gerçekten posta aldığı doğrulanmadı (go-live #47). Play bu adresi herkese gösterir ve yazışma için kullanır; kayıttan önce Ataberk'le doğrulanmalı.

---

## 1. Mağaza kaydı (Ana mağaza girişi)

Play sınırları: uygulama adı 30, kısa açıklama 80, tam açıklama 4000 karakter. Başlıkta ve açıklamalarda "en iyi", "1 numara", emoji, büyük harfle bağırma ve fiyat/promosyon ifadesi kullanılmaz (Play meta veri politikası).

### Türkçe (tr-TR)

**Uygulama adı**

```
Cv'ne Bakalım!
```

**Kısa açıklama**

```
CV'ni güncel iş ilanlarıyla karşılaştır, eksik yetkinlik ve kaynakları gör.
```

**Tam açıklama**

```
CV'n hedeflediğin işe ne kadar hazır? Cv'ne Bakalım!, CV'ni seçtiğin pozisyonun güncel iş ilanlarıyla karşılaştırır; hangi yetkinliklerin eksik olduğunu, ilanların yüzde kaçının onları istediğini ve bu eksikleri kapatacak eğitim kaynaklarını gösterir.

Öğrenciler ve yeni mezunlar için bir bitirme projesi olarak geliştirildi.

NASIL ÇALIŞIR?
• CV'ni yükle: PDF, en fazla 5 MB ve 5 sayfa. Türkçe veya İngilizce.
• Pozisyonu seç: Backend, Frontend, Veri Bilimci, DevOps, Mobil ve diğerleri; 12 pozisyon.
• Sonucu gör: uyum puanın, CV'nde bulunan ve eksik yetkinliklerin, her eksik için ilanlardaki talep oranı.
• Eksiklerini kapat: her eksik yetkinlik için Türkçe öncelikli, çoğu ücretsiz eğitim kaynağı.

Analiz genellikle 1–2 dakika sürer. Uygulamayı kapatabilirsin; sonuç Geçmiş'te durur.

CV'N SAKLANMAZ
Dosya sadece analiz sırasında işlenir ve analiz biter bitmez silinir. Kalıcı olarak yalnızca CV'nden çıkarılan yetkinlikler tutulur.

YAPAY ZEKA ŞİRKETLERİNE GİTMEZ
Analiz, ekibin kendi bilgisayarında çalışan açık kaynak bir dil modeliyle yapılır. Ad, e-posta, telefon gibi bilgiler modele verilmeden önce otomatik olarak maskelenir.

GERÇEK İLANLAR, GERÇEK KAYNAKLAR
Talep oranları her gece toplanan güncel ilanlardan hesaplanır. Önerilen bağlantılar ekibin derlediği ve düzenli kontrol edilen listeden seçilir.

KONTROL SENDE
Reklam ve izleme yok, verilerin satılmaz. Analizlerini veya hesabını istediğin an uygulamadan silebilirsin.

Aynı hesabı web ve masaüstü (Windows, macOS) sürümlerinde de kullanabilirsin.

Bilmen gerekenler:
• Uygulamanın arayüzü Türkçedir.
• Hizmet 18 yaş ve üzeri kullanıcılar içindir.
• Uygulama ekibin bilgisayarında çalışır; bakım sırasında kısa süre erişilemeyebilir.
• Saatte en fazla 5 analiz yapılabilir.

Gizlilik politikası: https://cvnebakalim.com/gizlilik/
İletişim ve hata bildirimi: iletisim@cvnebakalim.com

Bu hizmet Avrupa Komisyonu'nun ESCO sınıflandırmasını kullanır.
```

### İngilizce (en-US)

Arayüz yalnızca Türkçe olduğu için İngilizce açıklama bunu açıkça söyler; yanıltıcı meta veri sayılmasın.

**App name**

```
Cv'ne Bakalım!
```

**Short description**

```
Compare your CV with current job ads; see skill gaps and learning resources.
```

**Full description**

```
How ready is your CV for the job you want? Cv'ne Bakalım! compares your CV with current job ads for the position you choose. It shows which skills you are missing, what share of the ads ask for each of them, and learning resources to close those gaps.

Built as a university graduation project for students and recent graduates in Turkey. The app interface is in Turkish.

HOW IT WORKS
• Upload your CV: PDF, up to 5 MB and 5 pages, in Turkish or English.
• Pick a position: Backend, Frontend, Data Scientist, DevOps, Mobile and more; 12 positions.
• See the result: your match score, the skills found in your CV and the missing ones, with how often each appears in job ads.
• Close the gaps: learning resources for every missing skill, mostly free, Turkish first.

An analysis usually takes 1–2 minutes. You can close the app; the result stays in your history.

YOUR CV IS NOT STORED
The file is processed only during the analysis and deleted right after. Only the skills extracted from it are kept.

NO THIRD-PARTY AI
The analysis runs on an open-source language model on the team's own computer. Personal details such as name, e-mail and phone number are automatically masked before they reach the model.

REAL JOB ADS, REAL RESOURCES
Demand rates are computed from job ads collected every night. Suggested links come only from a list curated and regularly checked by the team.

YOU ARE IN CONTROL
No ads, no tracking, your data is not sold. You can delete an analysis or your whole account in the app at any time.

The same account works on the web and desktop (Windows, macOS) versions.

Good to know:
• The app interface is in Turkish.
• The service is for users aged 18 and over.
• The service runs on the team's own computer and may be briefly unavailable during maintenance.
• Up to 5 analyses per hour.

Privacy policy: https://cvnebakalim.com/gizlilik/
Contact and bug reports: iletisim@cvnebakalim.com

This service uses the ESCO classification of the European Commission.
```

### Görseller

Görseller yalnızca **sahte CV** (`contracts/examples/`) ve test hesabıyla alınır; ekran görüntüsünde gerçek ad, e-posta veya CV görünmez.

| Görsel | Play gereksinimi | Durum |
|---|---|---|
| Uygulama simgesi | 512 × 512 PNG, en fazla 1 MB | `mobile/assets/icon.png`'den üretilecek (Burak'ın klasörü; dosya oradan okunur) |
| Öne çıkan görsel | 1024 × 500 PNG/JPEG | Hazırlanacak: logo + "CV'n hedeflediğin işe ne kadar hazır?" |
| Telefon ekran görüntüleri | En az 2, en fazla 8; 9:16 | Hazırlanacak: giriş, pozisyon seçimi + CV yükleme, analiz bekleme, sonuç panosu, eksik yetkinlik + kaynaklar, geçmiş |

Ekran görüntüleri T-062 (mobil sonuç panosu, Burak) bitince alınır.

### Kategori ve iletişim

- **Uygulama mı, oyun mu:** Uygulama
- **Kategori:** Eğitim (öneri). Alternatif: İş. Eğitim seçilirse uygulama yine çocuklara yönelik sayılmaz; hedef kitle aşağıda 18+ olarak bildirilir.
- **Etiketler:** Play'in listesinden kariyer / eğitim ile ilgili olanlar (Console'da seçilir).

---

## 2. Uygulama içeriği (App content) formları

### Gizlilik politikası

https://cvnebakalim.com/gizlilik/ — sayfa herkese açık, giriş istemiyor, PDF değil (Play şartı). Yasal metinler kesinleşip TASLAK uyarısı kalkmadan (#209) kapalı test başlatılmamalı.

### Uygulama erişimi (App access)

**Tüm işlevler veya bazı işlevler kısıtlı** → giriş gerekiyor. Play incelemecisi için:

- Talimat: "E-posta ve şifreyle giriş yapın. Profil ekranından hedef pozisyonu seçin, Yükle ekranından örnek PDF'i yükleyin; sonuç 1–2 dakika içinde Geçmiş'te görünür."
- Kullanıcı adı / şifre: inceleme için ayrı bir hesap açılır; bilgiler **sadece Play Console'a** girilir, bu dosyaya veya repoya yazılmaz. Hesabı ve şifreyi Anıl oluşturur.
- İncelemecinin yükleyeceği CV: `contracts/examples/` altındaki sahte CV (gerekirse Play'in istediği "talimat" alanına dosyanın herkese açık bir adresi yazılır).
- Not: inceleme sırasında production bilgisayarı açık olmalı; kapalıysa inceleme reddedilebilir.

### Reklamlar

**Hayır**, uygulama reklam içermiyor.

### İçerik derecelendirmesi (IARC anketi)

- **Kategori:** "Referans, haber veya eğitim" uygun değilse "Diğer tüm uygulama türleri".
- Şiddet, cinsellik, küfür, uyuşturucu/alkol/tütün, kumar, korku unsurları: **Hayır** (hepsi).
- Kullanıcılar birbiriyle iletişim kuruyor / içerik paylaşıyor mu: **Hayır** (kullanıcılar birbirini görmüyor; geri bildirim yalnızca ekibe gider).
- Kullanıcının konumu başkalarıyla paylaşılıyor mu: **Hayır**.
- Dijital ürün satışı: **Hayır**.
- Uygulama web tarayıcısı veya arama motoru mu: **Hayır** (önerilen kaynaklar sistem tarayıcısında açılır).
- Beklenen sonuç: herkese uygun (PEGI 3 / ESRB Everyone düzeyi). Hedef kitle ayrıca 18+ olarak sınırlanır.

### Hedef kitle ve içerik

- **Hedef yaş grubu:** 18 ve üzeri (kullanım koşulları: "18 yaşını doldurmuş olmalısınız").
- Uygulama çocukların ilgisini çekecek şekilde tasarlandı mı: **Hayır**.

### Haber uygulaması / Sağlık / Finans / Devlet uygulaması

Hepsi **Hayır**.

### Veri güvenliği (Data safety)

Play tanımları: **toplama**, verinin cihazdan geliştiricinin sunucusuna gitmesi demektir; **paylaşma**, verinin üçüncü tarafa aktarılmasıdır. Geliştirici adına hizmet veren tedarikçilere (Cloudflare: tünel ve HTTPS; Backblaze B2: şifreli yedek) aktarım Play'e göre **paylaşma sayılmaz**. YouTube'daki kaynak araması sunucuda kullanıcıdan bağımsız yapılır, YouTube'a kullanıcı verisi gitmez.

**Genel sorular**

| Soru | Cevap |
|---|---|
| Uygulama zorunlu kullanıcı veri türlerinden herhangi birini topluyor veya paylaşıyor mu? | Evet |
| Toplanan tüm veriler aktarım sırasında şifreleniyor mu? | Evet (yalnızca HTTPS) |
| Kullanıcılar verilerinin silinmesini isteyebiliyor mu? | Evet: uygulamada Profil → Hesabımı sil; web: https://cvnebakalim.com/hesap-silme/ |
| Veriler üçüncü taraflarla paylaşılıyor mu? | Hayır |

**Toplanan veri türleri**

| Play veri türü | Bizdeki karşılığı | Zorunlu mu | Geçici işleme mi | Amaç |
|---|---|---|---|---|
| Kişisel bilgiler → E-posta adresi | Hesap e-postası | Zorunlu | Hayır | Hesap yönetimi, Uygulama işlevselliği |
| Kişisel bilgiler → Ad | Ad soyad | İsteğe bağlı | Hayır | Hesap yönetimi |
| Kişisel bilgiler → Kullanıcı kimlikleri | Hesap kimliği (UUID) | Zorunlu | Hayır | Hesap yönetimi, Uygulama işlevselliği |
| Kişisel bilgiler → Diğer bilgiler | CV'den çıkarılan yetkinlikler, hedef pozisyon, uyum skoru | Zorunlu | Hayır | Uygulama işlevselliği |
| Dosyalar ve dokümanlar | CV (PDF) | Zorunlu | **Evet** (analiz sırasında bellekte işlenir, saklanmaz) | Uygulama işlevselliği |
| Uygulama etkinliği → Diğer kullanıcı içerikleri | Sonuç için isteğe bağlı puan ve yorum | İsteğe bağlı | Hayır | Analiz (hizmet kalitesini ölçme) |
| Uygulama etkinliği → Uygulama etkileşimleri | İşlem kayıtları (audit log: hesap silme, veri indirme, rıza geri alma), oturum kayıtları | Zorunlu | Hayır | Sahtekârlığı önleme, güvenlik ve uyumluluk |

**Toplanmayanlar (Hayır işaretlenir):** konum, finansal bilgiler, sağlık, mesajlar, fotoğraf ve video, ses, takvim, kişiler, web'de gezinme geçmişi, yüklü uygulamalar, kilitlenme günlükleri ve teşhis (dış hata izleme servisi yok), cihaz veya diğer kimlikler (reklam kimliği okunmaz).

Notlar:

- **IP adresi:** sunucuda yalnızca tuzlanmış özeti tutulur ve konum çıkarmak için kullanılmaz; Play IP adresini ayrı bir veri türü olarak saymaz. Konum işaretlenmez.
- **Tarayıcı/cihaz bilgisi (user agent):** oturum listesinde gösterilmek için tutulur; Play'in "cihaz veya diğer kimlikler" türü (reklam kimliği, Android kimliği vb.) değildir.
- **Cihazda saklanan oturum anahtarı** (`expo-secure-store`) cihazdan çıkmadığı için toplama sayılmaz.
- Beyan, mobil bağımlılıklarına (`mobile/package.json`: analitik, reklam veya kilitlenme SDK'sı yok) göre yapıldı. Böyle bir SDK eklenirse bu tablo değişir.

### Hesap silme (Data deletion)

- Uygulamada hesap oluşturuluyor mu: **Evet**.
- Hesap silme bağlantısı: https://cvnebakalim.com/hesap-silme/ (uygulamayı kurmadan da erişilebilir; Play şartı).
- Hesabı silmeden bazı verilerin silinmesi: **Evet**, tek tek analizler Geçmiş'ten silinebilir.
- Silinen veriler: hesap bilgileri, analizler ve onay kayıtları 30 gün içinde; işlem kayıtları 180 gün; yedeklerden en geç 65 gün içinde (gizlilik politikasıyla aynı).

---

## 3. Kapalı test sürüm notları

```
<tr-TR>
İlk kapalı test sürümü. CV yükleme, hedef pozisyon seçimi, sonuç panosu ve kaynak önerileri. Hata ve önerileri iletisim@cvnebakalim.com adresine bildirebilirsin.
</tr-TR>
<en-US>
First closed test release: CV upload, target position, results dashboard and learning resources. Please report bugs to iletisim@cvnebakalim.com.
</en-US>
```

---

## 4. Kayıttan önce kontrol

- [ ] #209 birleşti, yasal sayfalarda TASLAK uyarısı yok
- [ ] `iletisim@cvnebakalim.com` posta alıyor (go-live #47)
- [ ] Play Console geliştirici hesabı açıldı ve kimlik doğrulaması bitti (Anıl; ödeme ve kimlik bilgilerini kendisi girer)
- [ ] İnceleme hesabı açıldı, bilgileri sadece Play Console'a girildi
- [ ] Ekran görüntüleri ve öne çıkan görsel sahte CV ile hazırlandı (T-062 sonrası)
- [ ] AAB imzalı yüklendi (EAS build, Burak)
- [ ] Veri güvenliği beyanı son mobil bağımlılık listesine göre tekrar kontrol edildi

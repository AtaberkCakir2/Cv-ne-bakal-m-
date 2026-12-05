# Google Play: mağaza listesi ve Play Console formları

> **TASLAK** · T-076 (kapalı test, en geç 21.12.2026) ve T-090 (mağaza kaydı) için hazırlık. Sorumlu: Anıl; AAB ve uygulama tarafı Burak (T-062).
> Play Console'daki alan adları ve seçenekler hesabın arayüzüne göre değişebilir; doldururken ekranla karşılaştırın, farklıysa bu dosyayı güncelleyin.
> Buradaki cevaplar [Gizlilik Politikası](../yasal/gizlilik-politikasi.md) ve [Aydınlatma Metni](../yasal/aydinlatma-metni.md) ile birebir aynı olmalı; metinler değişirse bu dosya da değişir.

## 1. Mağaza listesi

| Alan | Değer |
|---|---|
| Uygulama adı (en fazla 30 karakter) | Cv'ne Bakalım! |
| Paket adı | `com.cvnebakalim.app` (`mobile/app.json`) |
| Varsayılan dil | Türkçe (tr-TR); ikinci dil İngilizce (en-US) |
| Uygulama / oyun | Uygulama |
| Ücretli / ücretsiz | Ücretsiz (sonradan ücretliye çevrilemez) |
| Kategori | Eğitim (öneri; alternatif "İş". Ekip kararı) |
| Etiketler | Kariyer, eğitim, iş arama (Play'in sunduğu listeden seçilir) |
| İletişim e-postası | [ekip iletişim adresi: alan adındaki adres, kişisel adres değil] |
| Web sitesi | [Cloudflare Pages ana sayfası, go-live #52] |
| Gizlilik politikası URL'si | [Pages adresi]/gizlilik/ |
| Hesap silme URL'si | [Pages adresi]/hesap-silme/ |
| Reklam içeriyor mu | Hayır |
| Uygulama içi satın alma | Yok |

### Kısa açıklama (en fazla 80 karakter)

- **TR:** CV'ni güncel iş ilanlarıyla karşılaştır; eksiklerini ve kaynakları gör.
- **EN:** Compare your CV with current job ads for your target role and close the gaps.

### Uzun açıklama (en fazla 4000 karakter)

**TR**

Cv'ne Bakalım!, CV'ni seçtiğin hedef pozisyon için toplanan güncel iş ilanlarıyla karşılaştırır ve kariyer hazırlığında nereye odaklanman gerektiğini gösterir.

Nasıl çalışır?
1. Hesap aç ve hedef pozisyonunu seç.
2. CV'ni PDF olarak yükle.
3. Uyum puanını, CV'nde bulunan yetkinlikleri ve eksik olanları gör. Her eksik yetkinliğin yanında, o pozisyonun güncel ilanlarında ne sıklıkla istendiği yazar.
4. Eksiklerini kapatmak için önerilen eğitim kaynaklarına göz at.

Gizliliğine önem veriyoruz:
- CV'n saklanmaz. Dosya sadece analiz sırasında işlenir; kalıcı olarak sadece çıkarılan yetkinlikler tutulur.
- CV'n yapay zeka şirketlerine gönderilmez. Analiz, kendi sunucumuzda çalışan yerel bir modelle yapılır; kişisel bilgilerin modele verilmeden önce maskelenir.
- Reklam yok, verilerin satılmaz.
- Verilerini indirebilir, analizlerini ve hesabını istediğin an silebilirsin.

Önerilen kaynaklar sadece ekibin doğruladığı listeden seçilir. Sonuçlar tahminidir; bir işe uygunluğunu veya işe alınma olasılığını göstermez.

Cv'ne Bakalım!, üniversite öğrencileri ve yeni mezunlar için bitirme projesi olarak geliştirilen ücretsiz bir hizmettir. Hizmet 18 yaş ve üzeri kullanıcılar içindir.

**EN**

Cv'ne Bakalım! compares your CV with current job ads collected for the role you are aiming for and shows where to focus your career preparation.

How it works:
1. Create an account and pick your target role.
2. Upload your CV as a PDF.
3. See your match score, the skills found in your CV and the ones missing. Each missing skill shows how often it is requested in current job ads for that role.
4. Browse learning resources suggested to close those gaps.

Your privacy matters:
- Your CV is not stored. The file is only processed during the analysis; only the extracted skills are kept.
- Your CV is not sent to AI companies. The analysis runs on a local model on our own server, and personal details are masked before the model sees them.
- No ads, and your data is never sold.
- You can download your data and delete your analyses or your account at any time.

Suggested resources come only from a list verified by the team. Results are estimates; they do not indicate your suitability for a job or your chance of being hired.

Cv'ne Bakalım! is a free service built as a university capstone project for students and recent graduates. The service is for users aged 18 and over.

> Sorumluluk reddi cümlesi T-081 metniyle (`docs/model-card.md`, web `DISCLAIMER`) aynı anlamda tutuldu.

### Görseller

| Görsel | Ölçü | Kaynak / durum |
|---|---|---|
| Uygulama simgesi | 512×512 PNG | `infra/marka/` (#213) |
| Öne çıkan görsel | 1024×500 PNG/JPG | [hazırlanacak] |
| Telefon ekran görüntüleri | en az 2 (öneri 4: giriş, hedef pozisyon, CV yükleme, sonuç) | Android cihaz veya emülatörde, **sahte test hesabı ve `contracts/examples/` altındaki sahte CV ile**; gerçek kişisel veri görünmemeli |

## 2. Uygulama içeriği formları

### Uygulama erişimi (App access)

Uygulamanın tüm işlevleri girişten sonra açılır; inceleme için Google'a bir test hesabı verilir.

- Seçim: "Tüm işlevler veya bazı işlevler kısıtlı" → giriş bilgisi eklenir.
- Hesap: inceleme için gerçek kişiye ait olmayan ayrı bir test hesabı açılır; bilgiler **sadece Play Console'a** girilir, bu repoya ve sohbetlere yazılmaz. Kayıt e-posta doğrulaması isterse hesabın adresi ekibin erişebildiği bir adres olmalı.
- Not alanı: "Giriş yaptıktan sonra hedef pozisyon seçin ve herhangi bir örnek PDF CV yükleyin."
- Dikkat: inceleme sırasında sunucu bilgisayarı (karar #30) açık olmalı; kapalıysa inceleme reddedilebilir.

### Reklamlar

Uygulama reklam içermez.

### İçerik derecelendirmesi (IARC anketi)

- Kategori: "Yardımcı program, verimlilik, iletişim veya diğer" (oyun değil).
- Şiddet, cinsellik, küfür, uyuşturucu, kumar: yok.
- Kullanıcılar arası etkileşim / içerik paylaşımı: yok (geri bildirim yorumu sadece ekibe gider, başka kullanıcılara gösterilmez).
- Kullanıcının konumunu paylaşma: yok.
- Dijital ürün satın alma: yok.
- Beklenen sonuç: en düşük yaş derecesi (ör. PEGI 3 / "Herkes"). Hedef kitle ayrıca 18+ seçilir.

### Hedef kitle ve içerik

- Hedef yaş grubu: **18 ve üzeri** (Kullanım Koşulları: "18 yaşını doldurmuş olmalısınız").
- Çocuklara hitap ediyor mu: Hayır.

### Veri güvenliği (Data safety)

Genel sorular:

| Soru | Cevap | Dayanak |
|---|---|---|
| Uygulama kullanıcı verisi topluyor veya paylaşıyor mu? | Evet (topluyor) | Hesap ve analiz sonuçları |
| Tüm veriler aktarım sırasında şifreleniyor mu? | Evet | HTTPS (Cloudflare) |
| Kullanıcı verilerinin silinmesini isteyebiliyor mu? | Evet; uygulama içinden ve hesap silme URL'sinden | Profil → Hesabını sil; `hesap-silme.md` |
| Veriler üçüncü taraflarla paylaşılıyor mu? | Hayır | Cloudflare, Backblaze ve e-posta servisi kullanıcı adına işlem yapan hizmet sağlayıcılardır; Play tanımında bu "paylaşım" sayılmaz. Doldurmadan önce Play'in güncel tanımıyla kontrol edin. |

Toplanan veri türleri:

| Play veri türü | Topluyor mu | Zorunlu / isteğe bağlı | Amaç | Not |
|---|---|---|---|---|
| Kişisel bilgiler → E-posta adresi | Evet | Zorunlu | Hesap yönetimi | Giriş ve hesap e-postaları |
| Kişisel bilgiler → Ad | Evet | İsteğe bağlı | Hesap yönetimi | Profilde ad soyad |
| Dosyalar ve dokümanlar | Evet | Zorunlu (analiz için) | Uygulama işlevi | CV PDF'i sunucuda sadece analiz sırasında işlenir, saklanmaz → **"geçici olarak işleniyor" (ephemeral) işaretlenir** |
| Kişisel bilgiler → Diğer bilgiler | Evet | Zorunlu (analiz için) | Uygulama işlevi | CV'den çıkarılan yetkinlikler ve hedef pozisyon. Ekip kararı: "Diğer bilgiler" mi, "Uygulama etkinliği → Kullanıcı tarafından oluşturulan diğer içerikler" mi seçilecek |
| Uygulama etkinliği → Kullanıcı tarafından oluşturulan diğer içerikler | Evet | İsteğe bağlı | Uygulama işlevi, analiz | Sonuç geri bildirimi (puan ve yorum) |
| Uygulama bilgileri ve performans → Kilitlenme günlükleri, tanılama | Hayır | — | — | Dış hata izleme servisi yok (gizlilik politikası) |
| Cihaz veya diğer kimlikler | [ekip kararı] | Zorunlu | Güvenlik, sahtekarlığı önleme | Oturum kayıtlarında cihaz bilgisi ve IP'nin tuzlanmış özeti tutuluyor. Play'in "cihaz kimliği" tanımına girip girmediğine bakılmalı; emin olunamazsa "Evet, güvenlik ve sahtekarlığı önleme" olarak beyan etmek daha güvenli |
| Konum, kişiler, fotoğraf/video, ses, takvim, SMS, finans, sağlık, web geçmişi | Hayır | — | — | Uygulama bu izinleri istemez |

Doldurmadan önce:
- Gizlilik politikasındaki "Hangi verileri tutuyoruz?" listesiyle satır satır karşılaştırın; politikada olmayan bir şey formda, formda olmayan bir şey politikada kalmasın.
- AAB'deki Android izinlerini (`AndroidManifest`) kontrol edin; formda "Hayır" denen bir veri türüne ait izin AAB'de olmamalı (Burak, T-062).
- Gizlilik politikası ve hesap silme sayfaları Pages'te yayında ve girişsiz açılır olmalı (go-live #42, #52).

## 3. Kapalı test (T-076)

- Başlangıç: en geç **21.12.2026** (karar #15); üretime başvuru için en az 12 testçi, 14 gün kesintisiz.
- Testçiler: beta listesinden ([kayıt formu](../uat/formlar.md), 7. soruya "Evet" diyenler); Play testçi listesine Google hesabı e-postaları girilir. Bu e-postalar repoya yazılmaz.
- Katılım bağlantısı beta duyurusuyla paylaşılır ([duyuru metinleri](../uat/formlar.md)).
- 12'nin altına düşme riskine karşı en az 15 testçi hedeflenir; 14 gün boyunca testçilerin katılımda kalması gerekir.

_Ekip için:_ Formlardaki köşeli parantezli yerler (iletişim adresi, Pages adresi, ekip kararları) doldurulmadan Play Console'a gönderilmez. Play Console hesabı ve inceleme hesabını Anıl açar; şifreler ve ödeme bilgisi repoya veya sohbete yazılmaz.

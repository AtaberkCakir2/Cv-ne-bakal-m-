# Cv'ne Bakalım! Kişisel Verilerin İşlenmesine İlişkin Aydınlatma Metni

**Sürüm:** 2026-12 · **Yürürlük:** 06.12.2026 · **Son güncelleme:** 21.12.2026

Bu metin, 6698 sayılı Kişisel Verilerin Korunması Kanunu'nun ("KVKK") 10. maddesi uyarınca, Cv'ne Bakalım! uygulamasını (web ve masaüstü) kullanırken kişisel verilerinizin nasıl işlendiğini açıklar.

## 1. Veri sorumlusu

Ataberk Çakır, Burak Doğan ve Anıl Akyıl (Cv'ne Bakalım! proje ekibi), birlikte veri sorumlusu olarak.

Cv'ne Bakalım!, İstanbul Nişantaşı Üniversitesi Bilgisayar Mühendisliği Bölümü bitirme projesi olarak geliştirilen ücretsiz bir hizmettir. Üniversite veri sorumlusu değildir.

## 2. Hangi verileri işliyoruz?

| Veri kategorisi | Veriler | Nereden |
|---|---|---|
| Kimlik | Ad soyad (isteğe bağlı) | Siz |
| İletişim | E-posta adresi | Siz |
| Hesap güvenliği | Şifrenizin geri döndürülemez özeti (şifrenin kendisi saklanmaz), oturum kayıtları, oturumun açıldığı tarayıcı/cihaz bilgisi | Siz / sistem |
| İşlem güvenliği | IP adresinizin tuzlanmış özeti (açık IP saklanmaz), işlem kayıtları (giriş, analiz başlatma, hesap silme gibi) | Sistem |
| Onay kayıtları | Onayladığınız metinlerin türü, sürümü, tarihi ve IP adresinin tuzlanmış özeti | Sistem |
| Mesleki bilgi | CV'nizden çıkarılan yetkinlikler ve seviyeleri, seçtiğiniz hedef pozisyon, uyum skoru, size önerilen eğitim kaynakları | CV'niz / sistem |
| Analiz kaydı | Analizin durumu, süresi, hata kodu, kullanılan model sürümü | Sistem |
| Geri bildirim | Analize verdiğiniz puan ve yorum (isteğe bağlı) | Siz |

**CV dosyanızı ve CV'nizin metnini kalıcı olarak saklamıyoruz.** Dosya sadece analiz sırasında işlenir ve analiz biter bitmez silinir; veritabanına, kayıtlara (log) veya yedeklere yazılmaz. Analizden sonra sadece çıkarılan yetkinlikler, dosyanın sayfa sayısı ve dosyanın parmak izi (SHA-256 özeti) hesabınızla ilişkili olarak tutulur; dosya içeriği bu özetten geri elde edilemez.

CV'nizde yer alan ad-soyad, telefon, e-posta, T.C. kimlik numarası, IBAN, adres, doğum tarihi ve kişisel bağlantılar (LinkedIn, GitHub vb.), yapay zeka modeline verilmeden önce otomatik olarak maskelenir; otomatik maskelemenin hata payı olabilir. Analiz, hizmeti barındırdığımız bilgisayarda (Türkiye) çalışan yerel bir yapay zeka modeliyle yapılır; CV'niz OpenAI, Google gibi üçüncü taraf yapay zeka hizmetlerine gönderilmez.

**Lütfen CV'nize sağlık, din, etnik köken, siyasi görüş, dernek/sendika üyeliği gibi özel nitelikli kişisel verileri koymayın; fotoğraf da gerekmez.** Bunlar analiz için gerekmez. Bulunurlarsa da saklanmaz, yetkinlik çıkarımı dışında hiçbir amaçla kullanılmaz.

Verileriniz, uygulama arayüzünden doldurduğunuz formlar ve yüklediğiniz dosya yoluyla ve sistem tarafından otomatik yollarla, elektronik ortamda toplanır.

## 3. Hangi amaçla ve hangi hukuki sebeple?

| Amaç | Hukuki sebep (KVKK md. 5/2) |
|---|---|
| Hesap oluşturma, giriş, şifre sıfırlama, e-posta doğrulama | (c) Sözleşmenin kurulması ve ifası |
| CV analizi: yetkinlik çıkarımı, ilanlarla karşılaştırma, kaynak önerisi, geçmiş analizlerin gösterilmesi | (c) Sözleşmenin kurulması ve ifası |
| Hesap ve sistem güvenliği, kötüye kullanımın önlenmesi, işlem kayıtları, uygulama hatalarının tespiti | (f) Meşru menfaat |
| Doğrulama ve şifre sıfırlama e-postalarının gönderilmesi (e-posta gönderimi açıldığında) | (c) Sözleşmenin kurulması ve ifası |
| Onaylarınızın ispatı, hukuki taleplere cevap | (e) Bir hakkın tesisi, kullanılması veya korunması |
| Hizmet kalitesinin ölçülmesi (puan/yorum, analiz süresi) | (f) Meşru menfaat |

Verileriniz pazarlama, reklam veya profil satışı amacıyla kullanılmaz. Analiz sonuçları bir işe alım kararı vermek için değil, size yol göstermek için üretilir; hiçbir işverenle paylaşılmaz.

## 4. Kimlere aktarılıyor?

Verileriniz satılmaz ve işverenlerle paylaşılmaz.

Uygulama ve veritabanı, proje ekibinden bir üyeye ait, Türkiye'de bulunan bir bilgisayarda çalışır; ayrı bir barındırma şirketi kullanılmaz. Verileriniz sadece hizmeti çalıştırmak için gereken ölçüde şu tedarikçilerle paylaşılır:

| Alıcı | Ne için | Hangi veri | Konum |
|---|---|---|---|
| Cloudflare, Inc. | Alan adı, DNS, HTTPS bağlantısı ve uygulamaya erişim tüneli (Cloudflare Tunnel); tanıtım ve yasal sayfaların yayını (Cloudflare Pages) | Uygulamayla aranızdaki trafiğin tamamı: IP adresiniz, istekleriniz ve yüklediğiniz CV dosyası dahil. Bağlantı şifrelidir; ancak HTTPS Cloudflare'in sunucularında açılıp tünelle yeniden şifrelendiği için içerik aktarım sırasında Cloudflare'in sistemlerinden geçer. Cloudflare, veri işleme şartlarına (Data Processing Addendum) göre bu veriyi sadece hizmeti sunmak için işler. | ABD; trafik Cloudflare'in size en yakın veri merkezinden geçer |
| Backblaze, Inc. (Backblaze B2) | Şifreli günlük yedek | Veritabanı yedeği (bizim tarafımızda şifrelenir; sağlayıcı içeriği okuyamaz) | AB, EU Central bölgesi (Amsterdam, Hollanda); şirket ABD merkezli |

Şu anda doğrulama ve şifre sıfırlama e-postaları gönderilmez; bir gönderim servisi kullanılmaz. E-posta gönderimi açılırsa servis bu tabloya eklenir ve metnin yeni sürümü yayımlanır.

Yetkili kamu kurum ve kuruluşlarına, kanunen zorunlu olduğu hallerde ve istenen ölçüde aktarılabilir.

Cloudflare ABD merkezli olduğu için bu paylaşım KVKK md. 9 kapsamında yurt dışına aktarımdır. Cloudflare ve Backblaze ile aramızdaki ilişkiye bu şirketlerin veri işleme şartları uygulanır; bu şartlar AB standart sözleşme hükümlerine dayanır. KVKK md. 9'da öngörülen standart sözleşme bu şirketlerle ayrıca imzalanmamıştır. Sağlayıcı ve ülke yukarıdaki tablodadır.

## 5. Ne kadar süre saklıyoruz?

| Veri | Süre |
|---|---|
| CV dosyası ve CV metni | Saklanmaz (sadece analiz sırasında bellekte) |
| Hesap bilgileri, analiz sonuçları, onay kayıtları | Hesabınız açık olduğu sürece. Hesabınızı sildiğinizde hemen kalıcı olarak silinir (onay kayıtları dahil). |
| Tek bir analizi sildiğinizde | Hemen kalıcı olarak silinir |
| Oturum kayıtları | 7 gün geçerli; süresi dolan kayıtlar en geç 1 gün içinde silinir |
| E-posta doğrulama / şifre sıfırlama bağlantıları | 24 saat / 1 saat geçerli; kullanıldıktan sonra geçersiz, süresi dolunca en geç 1 gün içinde silinir. Şu anda doğrulama bağlantısı kayıtta oluşturulur ama gönderilmez. |
| İşlem kayıtları | 180 gün. Hesabınızı sildiğinizde kayıtların hesabınızla bağı hemen koparılır; IP adresinin tuzlanmış özeti bu süre boyunca kayıtta kalabilir ve bu haliyle de kişisel veri sayılır. |
| Şifreli yedekler | En fazla 35 gün (son 7 günün günlük ve son 4 haftanın haftalık yedeği tutulur); silinen veriler, hesabın veya analizin silindiği tarihten itibaren en geç 40 gün içinde yedeklerden de çıkar |

## 6. Haklarınız (KVKK md. 11)

Veri sorumlusuna başvurarak:

- kişisel verilerinizin işlenip işlenmediğini öğrenme ve işlenmişse bilgi talep etme,
- işlenme amacını ve amacına uygun kullanılıp kullanılmadığını öğrenme,
- yurt içinde veya yurt dışında aktarıldığı üçüncü kişileri bilme,
- eksik veya yanlış işlenmişse düzeltilmesini isteme,
- KVKK md. 7'deki şartlar çerçevesinde silinmesini veya yok edilmesini isteme,
- düzeltme ve silme işlemlerinin aktarılan üçüncü kişilere bildirilmesini isteme,
- münhasıran otomatik sistemlerle analiz edilmesi sonucunda aleyhinize bir sonuç çıkmasına itiraz etme,
- kanuna aykırı işleme sebebiyle zarara uğramanız halinde zararın giderilmesini talep etme

haklarına sahipsiniz.

Uygulama içinden de: **Profil → Verilerim** bölümünden verilerinizi indirebilir, **Geçmiş** sayfasından analizlerinizi, **Profil → Hesabını sil** ile hesabınızı silebilirsiniz.

**Başvuru:** Başvurular yalnızca uygulama üzerinden alınır: hesabınıza giriş yaparak yukarıdaki adımları kullanabilirsiniz. Şu anda şifre sıfırlama yoktur ve e-posta adresleri doğrulanmaz. Bu nedenle giriş yapılamayan bir hesabın size ait olduğunu doğrulayamayız; kimliğiniz doğrulanamadığında, verilerin başkasına açıklanmasını veya yanlışlıkla silinmesini önlemek için o hesaba ilişkin talebinizi yerine getiremeyebiliriz. Başvurunuz en geç 30 gün içinde ücretsiz olarak sonuçlandırılır (işlemin ayrıca bir maliyet gerektirmesi halinde Kurul'un belirlediği tarife uygulanabilir). Başvurunuzun reddedilmesi, cevabı yetersiz bulmanız veya süresinde cevap verilmemesi halinde, cevabı öğrendiğiniz tarihten itibaren 30 gün, her halde başvuru tarihinden itibaren 60 gün içinde Kişisel Verileri Koruma Kurulu'na şikâyette bulunabilirsiniz (KVKK md. 14).

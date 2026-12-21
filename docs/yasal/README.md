# Yasal metinler (T-065)

Bu klasördeki metinler **yayındaki** metinlerdir (sürüm `2026-12`, karar #45). Hukuki görüş alınmadan, ekip kararıyla kesinleştirildi; danışman/hukuk birimi kontrolü yapılmadı (karar #45, kabul edilen risk). Metinler `docs/veritabani.md`, `docs/kararlar.md` ve `docs/go-live.md`'de yazan veri işleme biçimine göre hazırlandı. Sistem değişirse (yeni tablo, yeni hizmet sağlayıcı, farklı saklama süresi) metin de aynı PR'da güncellenmelidir.

| Dosya | Ne için | Uygulamadaki karşılığı |
|---|---|---|
| [aydinlatma-metni.md](aydinlatma-metni.md) | KVKK md. 10 aydınlatma yükümlülüğü | `consents.consent_type = kvkk_aydinlatma` |
| [acik-riza.md](acik-riza.md) | CV analizi için açık rıza (**kullanılmıyor**, karar #45; yayımlanmaz) | `acik_riza` (yeni kayıtta istenmez) |
| [kullanim-kosullari.md](kullanim-kosullari.md) | Hizmet sözleşmesi | `kullanim_kosullari` |
| [gizlilik-politikasi.md](gizlilik-politikasi.md) | Herkese açık özet; mağazaların istediği gizlilik URL'si | Onay alınmaz, link verilir |
| [hesap-silme.md](hesap-silme.md) | Uygulama dışından hesap silme yolu (Google Play şartı) | Onay alınmaz, link verilir |

## Sürümleme

Her metnin başında bir sürüm satırı var (`Sürüm: 2026-12`). Kullanıcının onayladığı sürüm `consents.version` sütununa yazılır. Metin değişince sürüm değişir ve kullanıcıdan yeni sürüm için tekrar onay alınır; eski onay satırı silinmez. Web'deki sabit (`CONSENT_VERSION`, `web/src/auth/consents.ts`; #72 ile, öncesinde `RegisterPage.tsx`) yayın sürümüyle aynı olmalı.

## Verilen kararlar (karar #45, 06.12.2026)

1. **Veri sorumlusu:** üç ekip üyesi (Ataberk Çakır, Burak Doğan, Anıl Akyıl) birlikte; üniversite veri sorumlusu değil. Adres yazılmaz. Alan adında e-posta yok (karar #48); KVKK başvuruları yalnızca uygulama içinden alınır (Profil → Verilerim, Geçmiş, Profil → Hesabını sil; giriş yapamayan kullanıcı için şu an yol yok: şifre sıfırlama ve e-posta yok, karar #51; uygulama dışı kanal karar #48'de açık). Önceki `kvkk@cvnebakalim.com` adresi metinlerden kaldırıldı.
2. **Yurt dışına aktarım:** Cloudflare (ABD) ve Backblaze (ABD şirketi, AB bölgesi) ile ilişkiye şirketlerin veri işleme şartları (AB standart sözleşme hükümleri) uygulanır. Cloudflare'in KVKK'ya özel bir standart sözleşmesi yok; KVKK md. 9'daki standart sözleşme imzalanmadı ve Kurum'a bildirim yapılmadı. Metinlere bu durum olduğu gibi yazıldı. **Kabul edilen risk.** E-posta gönderim servisi seçildiğinde (şu an e-postalar gönderilmiyor) sağlayıcı aydınlatma metnine eklenir, sürüm değişir.
3. **CV analizinin hukuki sebebi:** sözleşmenin kurulması ve ifası (md. 5/2-c). Kayıtta sadece aydınlatma metni "okudum" bildirimi ve kullanım koşulları kabulü istenir; açık rıza istenmez (KVK Kurulu'na göre açık rıza hizmetin ön şartı yapılamaz). `acik-riza.md` yayımlanmaz. Backend eski istemcilerden gelen `acik_riza` onayını reddetmez, kaydeder.
4. **Özel nitelikli veri.** CV'lerde fotoğraf, sağlık, din, dernek üyeliği gibi özel nitelikli veriler bulunabilir. Bunlar maskeleme ve yetkinlik çıkarımı dışında işlenmez ve saklanmaz; yine de metin kullanıcıyı CV'ye bu tür bilgi koymaması yönünde uyarıyor. Burak'ın PII maskeleme modülü (T-030) hangi alanları maskeliyorsa metindeki liste onunla aynı olmalı. md. 6 için "yeterli önlemler" (Kurul Kararı 2018/10: erişim yetkisi, şifreleme, kayıt tutmama) uygulanmalı; teyit edilmeli.
   - **"CV kalıcı olarak saklanmaz" sözünün kodda karşılığı olmalı:** CV baytları API'den worker'a Redis kuyruğuyla gidiyorsa Redis kalıcılığı kapalı olmalı (`save ""`, `appendonly no`) veya CV kuyruğa konmamalı; FastAPI `UploadFile` 1 MB üstünü geçici dosyaya yazar (tmpfs veya kesin silme). AI tarafı doğrulandı (Burak, 27.11.2026): `ai/parsing` PDF'i bellekten açar (pdfplumber `io.BytesIO`, PyMuPDF `stream=`), diske geçici dosya yazılmaz; OCR (T-029) birleşince yeniden doğrulanacak. CV Redis'i kalıcılığı kapalı ayrı bir Redis (`--save ""`, `--appendonly no`, `/data` tmpfs; Ataberk); production'a analiz işçisiyle aynı ayarla gelecek. `UploadFile` kısmı Anıl'da (T-038/T-039).
   - **Hata izleme:** Dış servis kullanılmıyor (karar #32: Sentry ve bilgisayar dışı izleyici yok); metinlerden çıkarıldı. Kullanılmaya başlanırsa `send_default_pii=False` ve CV parçalarını temizleyen `before_send` gerekir, metinler de güncellenir.
   - **Saklama süresi dolan kayıtlar:** günlük iş (`backend/scripts/purge_deleted_users.py` → `purge_expired_records`) süresi dolmuş oturum ve bağlantı token'larını (`refresh_tokens`, `user_tokens`) ve 180 günden eski işlem kayıtlarını (`audit_logs`) siler; metinlerdeki "en geç 1 gün" ve "180 gün" buna dayanır. İş günlük çalışmazsa (PC kapalı, cron kurulmadı) bu süreler tutmaz; yedeklerde kayıtlar en fazla 35 gün daha kalabilir (5. madde).
   - **Disk şifrelemesi** (R-17'deki BitLocker önlemi) teyit edilmedi; bu yüzden metinlerde disk şifrelemesinden söz edilmiyor. Teyit edilirse gizlilik politikasının "Güvenlik" bölümüne eklenebilir.
5. **Yedek saklama süresi.** Hesap ve analiz silme anında ve kalıcıdır (#214, karar #49); veri ancak şifreli yedeklerde yedek saklama süresi dolana kadar kalır. T-068'deki (#57) restic politikası 7 günlük + 4 haftalık yedek tutuyor, yani en eski yedek en fazla 35 günlük. Metinlere "silindiği tarihten itibaren en geç 40 gün" yazıldı (35 gün + B2 yaşam döngüsünün 1 günü + bilgisayarın kapalı kaldığı günler için pay). Bu ancak şu koşullarla doğru: her çalıştırmada `restic forget --prune` (#57'de var) ve B2 kovasında yaşam döngüsü kuralı "sadece son sürümü tut" (05.12.2026'da açıldı, Ataberk; B2 varsayılanı silinen dosyaların eski sürümlerini süresiz saklar). Politika değişirse metin de değişmeli.
6. **VERBİS:** kayıt yapılmadı. Veri sorumluları çalışanı olmayan üç gerçek kişi, ana faaliyetleri özel nitelikli veri işlemek değil ve yıllık bilanço/çalışan eşiklerinin çok altında; Kurul'un muafiyet kararları (2018/87 ve sonraki değişiklikler) kapsamında muaf sayıldı (karar #45). Muafiyet aydınlatma, güvenlik ve silme yükümlülüklerini kaldırmaz.
6a. **Google Play:** Data safety formunda uygulama dışından erişilebilen bir hesap silme bağlantısı istenir; [hesap-silme.md](hesap-silme.md) bu iş için (talimat; e-postayla talep yok, karar #48). Form, gizlilik politikasıyla birebir uyumlu doldurulur.
7. **Yaş sınırı.** Hedef kitle üniversite öğrencisi; kullanım koşulları 18 yaş sınırı koyuyor. Farklı karar alınırsa (ör. 16+ ve veli onayı) metinler değişir.

## Yayın (Cloudflare Pages)

Karar #30'a göre tanıtım ve yasal sayfalar uygulamanın çalıştığı bilgisayardan bağımsız olarak Cloudflare Pages'te durur; bilgisayar kapalıyken de açılır (go-live #52). Google Play'e gizlilik politikası ve hesap silme adresleri buradan verilir (go-live #42); web, masaüstü ve mobil uygulama da aynı adreslere link verir.

Sayfalar bu klasördeki Markdown dosyalarından üretilir; elle HTML yazılmaz, böylece metin tek yerde kalır:

```bash
cd web
npm run build:yasal   # çıktı: web/yasal-site/dist/
```

| Sayfa | Kaynak |
|---|---|
| `/` | Tanıtım ve sayfa listesi (`web/yasal-site/build.mjs` içinde) |
| `/aydinlatma/` | aydinlatma-metni.md |
| `/gizlilik/` | gizlilik-politikasi.md |
| `/kullanim-kosullari/` | kullanim-kosullari.md |
| `/hesap-silme/` | hesap-silme.md |
| `/acik-riza/` | acik-riza.md (yayımlanmaz, karar #45; `ACIK_RIZA=1` ile üretilebilir) |

Dosyalar arasındaki `.md` bağlantıları bu adreslere çevrilir. Bir metin "> TASLAK" satırı içerirse her sayfanın üstünde taslak uyarısı görünür ve arama motorlarına kapalıdır (`noindex`). Cloudflare Pages ayarı: derleme komutu `cd web && npm ci && npm run build:yasal`, çıktı klasörü `web/yasal-site/dist`, ortam değişkenleri `NODE_VERSION=22` ve `APP_URL` (uygulamanın adresi; varsayılan `https://app.cvnebakalim.com`, karar #42).

**Yayından önce:** karar #30 kabul edilmiş olmalı (#67); Profil ekranında verileri indirme ve hesap silme düğmeleri bulunmalı, çünkü metinler "Profil → Verilerim / Hesabını sil" yolunu anlatıyor ve Google Play incelemesi bu yolu arar; metinlerde `[…]` kalmamalı (06.12.2026 itibarıyla kalmadı).

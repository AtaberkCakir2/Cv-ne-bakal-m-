<!--
TASLAK (T-098). Teslim: 28 Aralık 2026 (final sınavı, imza karşılığı; issue #336).
Hocanın duyurusu (issue #336): final raporu TÜBİTAK 2209-A formatında, "son fizibilite raporu" şeklinde; tamamen bitmiş
projenin raporu; yapılan bütün çalışmalar ve yazılan kodlar yer alır; kodlar CD veya USB bellekte; sunum yok.
Yapı: 2209-A başvuru başlıkları (docs/tubitak/2209a-basvuru-taslagi.md) esas alındı, ara rapordaki LEE düzeni korundu,
final rapor olduğu için Bulgular ve Sonuç eklendi. Biçim kuralları: docs/ara-rapor/README.md.
Word/PDF üretimi: docs/ara-rapor/uret.py'nin işaretleri kullanıldı (üç parçalı kapak, "• " madde imi, **Tablo N. ...** /
**Şekil N. ...** başlıkları, [Görsel: ...] satırları, ### yok, satır içi kalın yok). Betikteki dosya adı ve FIGURES
tablosu bu rapora göre uyarlanmalı (README'ye bakın).
Sayıların durum tarihi: 21 Aralık 2026 (main ddbca86). Her paragrafın kaynağı sonundaki HTML yorumunda.
[DOLDURULACAK: ...] ile işaretli yerler kaynağı olmadığı için boş bırakıldı; tahminle doldurulmadı.
Öğrenci numaraları repoya yazılmaz (kişisel veri); iç kapaktaki [DOLDUR: öğrenci no] işaretleri teslim kopyasında
uret.py --teslim ile repo dışındaki kapak.json'dan doldurulur.
-->

<!-- DIŞ KAPAK: öğrenci adları ve basım ayı dışındaki yazılar büyük harf -->

T.C.
İSTANBUL NİŞANTAŞI ÜNİVERSİTESİ
MÜHENDİSLİK MİMARLIK FAKÜLTESİ
BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ

YAPAY ZEKÂ DESTEKLİ KARİYER VE EĞİTİM YÖNLENDİRME SİSTEMİ

Ataberk ÇAKIR
Burak DOĞAN
Anıl AKYIL

BİTİRME PROJESİ FİNAL RAPORU

İSTANBUL
Aralık 2026

---

<!-- İÇ KAPAK -->

YAPAY ZEKÂ DESTEKLİ KARİYER VE EĞİTİM YÖNLENDİRME SİSTEMİ

Ataberk ÇAKIR ([DOLDUR: öğrenci no])
Burak DOĞAN ([DOLDUR: öğrenci no])
Anıl AKYIL ([DOLDUR: öğrenci no])

İstanbul Nişantaşı Üniversitesi
Mühendislik Mimarlık Fakültesi
Bilgisayar Mühendisliği Bölümü

Bitirme Projesi Final Raporu

Danışman: Prof. Dr. Yaşar HOŞCAN

İstanbul
Aralık 2026

---

# ÖZET

Ataberk ÇAKIR, Burak DOĞAN, Anıl AKYIL

Yapay Zekâ Destekli Kariyer ve Eğitim Yönlendirme Sistemi

Bitirme Projesi Final Raporu, İstanbul, 2026

Yazılım sektöründe işverenlerin aradığı teknolojiler hızla değişmekte, öğrenciler ise hangi yetkinliğe öncelik vermeleri gerektiğini nesnel verilere dayanarak belirlemekte zorlanmaktadır. Bu projede geliştirilen Cv'ne Bakalım! (çalışma adı CareerAI), öğrencinin özgeçmişini seçtiği hedef pozisyona ait güncel iş ilanlarıyla karşılaştırmakta, eksik yetkinlikleri ilanlardaki talep oranlarıyla birlikte göstermekte ve bu eksikler için doğrulanmış eğitim kaynakları önermektedir. İlanlar kullanım koşullarına uygun altı kaynaktan her gece toplanmakta, 395 yetkinlikli iki dilli bir taksonomiyle etiketlenmekte ve pozisyon bazlı talep istatistiklerine dönüştürülmektedir. Özgeçmiş tarafında PDF metni çıkarılmakta, taranmış belgeler optik karakter tanımayla okunmakta, kişisel veriler maskelenmekte ve yetkinlikler sözlük tabanlı bir yöntemle yerel olarak çalışan 8 milyar parametreli bir dil modelinin birleşimiyle çıkarılmaktadır. Uyum puanı açıklanabilir bir kuralla hesaplanmakta, kaynak bağlantıları yalnızca doğrulanmış bir veri tabanından alınmaktadır. Özgeçmiş dosyası ve ham metni saklanmamakta, dış yapay zekâ servisi kullanılmamaktadır. Sistem bir arka uç, iş kuyruğu ile web, masaüstü ve mobil istemcilerden oluşmakta; bir ekip bilgisayarında çalıştırılıp güvenli bir tünel üzerinden yayımlanmaktadır. 50 sentetik özgeçmişlik değerlendirme setinde yetkinlik çıkarımının F1 değeri 0,93 (hedef 0,80), seviye doğruluğu %89 olarak ölçülmüş; maskelemeden sonra açıkta kalan ad ve iletişim bilgisi bulunmamıştır. Etiketlerin büyük bölümünün yapay zekâyla üretilmesi ve setin sentetik olması nedeniyle bu değerler iyimserdir. Öneri alakalılığı, üretim bilgisayarındaki analiz süresi ve dış kullanıcılarla kullanılabilirlik ölçülmemiştir.

<!-- kaynak: ai/eval/report.md (origin/burak/final-rapor, 21.12.2026 ölçümü); scraper/taxonomy/README.md; scraper/collector/nightly.py; docs/kararlar.md #1, #9, #10, #30, #52 -->

Anahtar Kelimeler: Yetkinlik çıkarımı, iş ilanı analizi, yerel dil modeli, kişisel verilerin korunması, kariyer yönlendirme

# ABSTRACT

Ataberk ÇAKIR, Burak DOĞAN, Anıl AKYIL

AI-Assisted Career and Education Guidance System

Graduation Project Final Report, Istanbul, 2026

In the software industry, the technologies employers require change quickly, and students find it difficult to decide on objective grounds which skills to prioritize. Cv'ne Bakalım! (working title CareerAI) compares a student's résumé with current job postings for a chosen target position, shows missing skills with their demand rates, and recommends verified learning resources. Postings are collected nightly from six sources whose terms permit it, tagged with a bilingual taxonomy of 395 skills and turned into position-level demand statistics. PDF text is extracted, scanned documents are read with optical character recognition, personal data is masked, and skills are extracted by combining a dictionary-based method with an 8-billion-parameter language model running locally. The match score is computed with an explainable rule, and resource links come only from a verified database. Neither the résumé file nor its raw text is stored, and no external AI service is used. The system consists of a back end, a job queue and web, desktop and mobile clients; it runs on a team member's computer and is published through a secure tunnel. On an evaluation set of 50 synthetic résumés, skill extraction reached an F1 score of 0.93 (target 0.80) and a level accuracy of 89%, and no names or contact details remained after masking. These values are optimistic because most labels were produced with AI assistance and the set is synthetic. Recommendation relevance, analysis time on the production computer and usability with external users were not measured.

Keywords: Skill extraction, job posting analysis, local language model, personal data protection, career guidance

# İÇİNDEKİLER

[Word'de otomatik üretilecek: birinci derece büyük harf, ikinci derece 0,5 cm girintili.]

# TABLOLAR DİZİNİ

[Word'de otomatik üretilecek.]

# ŞEKİLLER DİZİNİ

[Word'de otomatik üretilecek.]

# KISALTMALAR DİZİNİ

API: Uygulama programlama arayüzü (*application programming interface*)

CI: Sürekli entegrasyon (*continuous integration*)

CSP: İçerik güvenlik politikası (*content security policy*)

ESCO: Avrupa beceri, yeterlilik ve meslek sınıflandırması (*European Skills, Competences, Qualifications and Occupations*)

HNSW: Hiyerarşik gezinilebilir küçük dünya (*hierarchical navigable small world*)

HTTPS: Güvenli hiper metin aktarım protokolü (*hypertext transfer protocol secure*)

IDF: Ters belge sıklığı (*inverse document frequency*)

IDOR: Güvensiz doğrudan nesne başvurusu (*insecure direct object reference*)

JSON: JavaScript nesne gösterimi (*JavaScript object notation*)

JWT: JSON web belirteci (*JSON web token*)

KVKK: Kişisel Verilerin Korunması Kanunu

NER: İsim varlığı tanıma (*named entity recognition*)

OCR: Optik karakter tanıma (*optical character recognition*)

OWASP: Açık Dünya Çapında Uygulama Güvenliği Projesi (*Open Worldwide Application Security Project*)

PDF: Taşınabilir belge biçimi (*portable document format*)

RAG: Geri getirme destekli üretim (*retrieval-augmented generation*)

RFC: Yorum talebi (*request for comments*)

SHA-256: 256 bitlik güvenli özet algoritması (*secure hash algorithm*)

SLO: Hizmet seviyesi hedefi (*service level objective*)

SUS: Sistem Kullanılabilirlik Ölçeği (*system usability scale*)

TÜBİTAK: Türkiye Bilimsel ve Teknolojik Araştırma Kurumu

UUID: Evrensel benzersiz tanımlayıcı (*universally unique identifier*)

WCAG: Web İçeriği Erişilebilirlik Yönergeleri (*web content accessibility guidelines*)

---

# 1. PROJENİN BİLİMSEL NİTELİĞİ

## 1.1. Konunun Önemi ve Problem Tanımı

Konteyner teknolojileri, bulut altyapıları ve yeni yazılım çatıları birkaç yıl içinde sektör standardı hâline gelebilmekte, üniversite müfredatlarının bu hıza anında uyum sağlaması ise güçleşmektedir. Öğrenci binlerce saatlik ücretsiz eğitim içeriğine erişebilmekte, ancak kariyer hedefi için hangisine öncelik vermesi gerektiğini belirlemekte zorlanmaktadır. Dolayısıyla sorun artık bilgiye erişim değil, hangi bilgiye erişileceğinin seçimidir. Mevcut çözümler çoğunlukla işverenin aday elemesine yöneliktir ve öğrenciye neyi, nereden öğrenmesi gerektiği sorusunun cevabını vermemektedir.
<!-- kaynak: docs/fizibilite-raporu.md §1, §2.1, §3; docs/tubitak/2209a-basvuru-taslagi.md "ÖZET" -->

Projenin konusu, öğrencinin özgeçmişini hedef pozisyonun güncel iş ilanlarıyla karşılaştırarak eksik yetkinlikleri veriye dayalı biçimde gösteren ve bu eksikleri kapatacak doğrulanmış eğitim kaynaklarına yönlendiren bir sistemin geliştirilmesidir. Sistem fizibilite ve ara raporda CareerAI çalışma adıyla anılmış, kullanıcıya sunulan adı alan adıyla uyumlu olacak biçimde Cv'ne Bakalım! olarak belirlenmiştir. Teknik adlar (veri tabanı, imaj ve paket adları) değiştirilmemiştir.
<!-- kaynak: docs/kararlar.md #34 -->

Sistemin özgün yönleri dört başlıkta toplanmaktadır. Birincisi, sistem bir eleme aracı olarak değil, adayın tarafında bir geliştirme aracı olarak konumlanmaktadır; eksik yetkinlik, hedef pozisyonun güncel ilanlarındaki talep oranıyla birlikte ("incelenen ilanların %75'i bu yetkinliği istiyor") gösterilmektedir. İkincisi, eğitim kaynağı bağlantıları yalnızca doğrulanmış bir veri tabanından gelmekte, dil modeli bağlantı üretmemekte ve yalnızca bu listeden seçim yapmaktadır. Üçüncüsü, dil modeli çağrılarının tamamı ekibin kendi bilgisayarında çalışan açık kaynak bir modelle yapılmakta, kişisel veriler modele gitmeden maskelenmekte, özgeçmiş dosyası ve ham metni saklanmamaktadır. Dördüncüsü, talep istatistikleri her gece toplanan ilanlarla güncellenmektedir.
<!-- kaynak: docs/tubitak/2209a-basvuru-taslagi.md §1.1 "Projenin getireceği çözüm"; docs/kararlar.md #1, #9, #10 -->

Projenin araştırma sorusu, öğrenci özgeçmişinden çıkarılan yetkinlikler güncel iş ilanlarından hesaplanan pozisyon bazlı talep istatistikleriyle karşılaştırıldığında, kişisel veriyi kurum dışına göndermeyen yerel bir dil modeliyle hangi doğrulukta yetkinlik açığı tespiti yapılabileceği ve ne düzeyde alakalı kaynak önerisi üretilebileceğidir. Kapsam, yazılım ve veri alanındaki 10 hedef pozisyon ile Türkçe ve İngilizce özgeçmişlerle sınırlıdır; ilanların sınıflandırılması için taksonomiye veri mühendisi ve veri analisti pozisyonları da eklenmiş, toplam pozisyon sayısı 12 olmuştur. Proje, TÜBİTAK öncelikli alanlarından "Yapay zekâ" alanında yer almakta, "Eğitimde dijitalleşme ve yenilikçilik" ve "Büyük veri ve bulut bilişim" alanlarıyla ilişkilidir.
<!-- kaynak: docs/tubitak/2209a-basvuru-taslagi.md §1.1 "Araştırma sorusu", A6; scraper/taxonomy/README.md -->

Bu rapor, fizibilite raporu (Ekim 2026) ve ara sınav raporundan (Kasım 2026) sonra projenin tamamlanmış hâlini sunmaktadır. Rapordaki durumlar ve sayılar, aksi belirtilmedikçe 21 Aralık 2026 tarihli ana dal (main) kayıtlarına dayanmaktadır. Bölüm 2'de ilgili çalışmalar, Bölüm 3'te yöntem ve sistemin bütün bileşenleri, Bölüm 4'te bulgular, Bölüm 5'te proje yönetimi, Bölüm 6'da yaygın etki, Bölüm 7'de bütçe ele alınmış, Bölüm 8'de sonuçlar, sınırlılıklar ve öneriler değerlendirilmiştir. Kaynak kodun yapısı Ek A'da, API uç noktaları Ek B'de, ekranlar Ek C'de verilmiştir.

## 1.2. Amaç ve Hedefler

Projenin amacı, öğrencilerin özgeçmişlerini hedef pozisyonun güncel sektör talebiyle nesnel olarak karşılaştıran, eksik yetkinlikleri talep oranına göre önceliklendiren ve her eksik için doğrulanmış öğrenme kaynakları öneren, kişisel veriyi koruyan bir sistem geliştirmek ve bu sistemin doğruluğunu, öneri kalitesini, performansını ve kullanılabilirliğini ölçmektir. Fizibilite raporunda, ara raporda ve TÜBİTAK 2209-A başvuru taslağında verilen ölçülebilir hedefler ve gerçekleşme durumları Tablo 1'de verilmiştir.
<!-- kaynak: docs/tubitak/2209a-basvuru-taslagi.md §1.2; docs/ara-rapor/ara-sinav-raporu.md §3.5 -->

**Tablo 1. Hedefler ve gerçekleşme durumu (21 Aralık 2026)**

| Hedef | Ölçüt | Sonuç | Kanıt |
|---|---|---|---|
| İlan havuzu | ≥ 3.000 aktif ilan | Gerçekleşti: 24 Kasım 2026'da 3.105 aktif ilan; 20 Aralık 2026'da pozisyonu belli 3.876 aktif ilan | docs/go-live.md #16; scraper/taxonomy/README.md |
| Pozisyon kapsamı | 10 hedef pozisyonun en az 8'inde ≥ 50 ilan | [DOLDURULACAK: güncel pozisyon başına ilan sayısı]; 29 Ekim 2026'da 12 pozisyonun 7'si eşiğin altındaydı | docs/gorevler/ataberk.md T-045 |
| Yetkinlik taksonomisi | ≥ 300 yetkinlik, ≥ 10 pozisyon | Gerçekleşti: 395 yetkinlik, 12 pozisyon, 61 yetkinlik ESCO'ya bağlı | scraper/taxonomy/README.md |
| Eğitim kaynağı havuzu | ≥ 900 doğrulanmış kaynak, yetkinlik başına ≥ 3 | Gerçekleşti: 1.804 kaynak (8 Aralık 2026); 374 yetkinliğin tamamında ≥ 3 kaynak (12 Kasım 2026) | docs/runbook/operasyon.md; T-046 |
| Yetkinlik çıkarımı | 50 sentetik özgeçmişte mikro F1 ≥ 0,80 | Gerçekleşti: F1 0,93 (taksonomi güncellemesinden önce 0,90); iyimser (Bölüm 4.1) | ai/eval/report.md |
| Etiketleyiciler arası uyum | Çift etiketlenen 20 özgeçmişte F1 ≥ 0,85 | Ölçülmedi: etiketleme yöntemi değişti (karar #43) | docs/kararlar.md #43 |
| Öneri kalitesi | Üç değerlendirici ortalaması ≥ 4,0; uydurma bağlantı %0 | Uydurma bağlantı tasarım gereği %0; alakalılık ölçülmedi | ai/eval/report.md "Eksikler" |
| Kişisel veri | Maskeleme sonrası açık ad ve iletişim 0; saklanan özgeçmiş 0 | Gerçekleşti (50 sentetik özgeçmiş): 0 / 0; özgeçmiş diske ve veri tabanına yazılmıyor | ai/eval/report.md; docs/go-live.md #37 |
| Analiz süresi | Üretim bilgisayarında p95 < 120 sn | 8 Aralık provasında ~160 sn (tutmadı); 110 saniyelik bütçeyle yeniden ölçüm [DOLDURULACAK: üretimde p50 / p95, ai/eval/scripts/log_ozeti.py] | tests/yuk/README.md; ai/eval/performans.md |
| Güvenilirlik | Analiz başarı oranı ≥ %95; erişilebilirlik ≥ %95 (duyurulan saatlerde) | [DOLDURULACAK: T-082 ölçümü] | docs/go-live.md SLO |
| Kullanılabilirlik | 20–30 öğrenciyle SUS ≥ 70 | Yapılmadı: katılımcılı beta yerine ekip içi kabul testi | karar #52 |
| Platformlar | Web, Windows ve macOS masaüstü, Android | Web ve Windows masaüstü yayında; macOS kurulum dosyası derleniyor, denenmedi; Android uygulaması mağazada değil | T-059; karar #46 |
| 12 aylık talep eğilimi | ≥ 330 günlük veri | Kapsam dışı: TÜBİTAK proje dönemine (v1.0 sonrası 12 ay) bırakıldı | karar #22 |

Tabloya göre teknik çekirdek hedefleri (ilan ve kaynak havuzu, taksonomi, yetkinlik çıkarımı ve kişisel veri koruması) sağlanmıştır. İnsan değerlendiricilere veya dış kullanıcılara dayanan hedefler (etiketleyiciler arası uyum, öneri alakalılığı, kullanılabilirlik) ekip kararlarıyla kaldırılmış ya da ertelenmiştir. Üretim bilgisayarındaki analiz süresi ve güvenilirlik ölçümleri ise ekip içi kabul testine kalmıştır.
<!-- kaynak: Tablo 1'deki kaynaklar -->

# 2. LİTERATÜR VE MEVCUT UYGULAMALAR

## 2.1. İlgili Çalışmalar

Çevrim içi iş ilanlarından yetkinlik tespiti son yıllarda yoğun biçimde çalışılan bir alandır. Khaouja vd. (2021), ilanlardan yetkinlik tanımlama yöntemlerini sözlük tabanlı, makine öğrenmesi tabanlı ve hibrit olarak sınıflandırmış; standart taksonomilere eşleme ve dil çeşitliliğini açık sorunlar olarak belirtmiştir. Zhang vd. (2022), İngilizce ilanlarda yetkinlik çıkarımı için etiketli bir veri seti oluşturmuş ve görevin uzman etiketlemesine rağmen zor olduğunu göstermiştir. Bu çalışmaların büyük kısmı işveren veya piyasa analizi perspektifindedir, İngilizce metinlere odaklanmaktadır ve çıkarılan bilgiyi bireyin gelişimi için eyleme dönüştürmemektedir. Bu projede ilan ve özgeçmiş tarafı aynı iki dilli taksonomi ve aynı eşleyiciyle etiketlenmiş, yani hibrit sınıfa giren bir yaklaşım izlenmiştir: sözlük eşlemesi taksonomideki yetkinlikleri, dil modeli ise taksonomi dışı adları ve bağlamdan anlaşılan bilgileri yakalamaktadır. Taksonominin bir kısmı Avrupa Komisyonu'nun ESCO sınıflandırmasına bağlanmıştır (Avrupa Komisyonu, t.y.).
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §2.1; docs/tubitak/2209a-basvuru-taslagi.md §1.1; docs/kararlar.md #28 -->

Büyük dil modelleri metinden yapılandırılmış bilgi çıkarmada güçlü olmakla birlikte gerçekte olmayan bilgi üretme eğilimindedir (Ji vd., 2023). Açık ağırlıklı modeller (Grattafiori vd., 2024) yerel olarak çalıştırılabildiği için kişisel veri içeren metinlerin dış servislere gönderilmesine gerek bırakmamakta, ancak küçük boyutlu modellerde bu eğilim daha belirgin olabilmektedir. Bu nedenle projede dil modelinin çıktısı doğrudan kullanılmamış, metinde ve taksonomide doğrulanan adlar kabul edilmiştir. Öneri sistemlerinde aynı eğilim uydurma kurs bağlantılarına dönüşebilir. Geri getirme destekli üretim (Lewis vd., 2020), modelin yanıtını dışarıdan getirilen belgelere dayandırarak bu riski azaltan bir yaklaşımdır; bu projede kapalı bir kaynak kümesiyle ve daha sıkı bir biçimde uygulanmıştır: model yalnızca aday listesinden numara seçmekte, bağlantıyı hiç yazmamaktadır.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §2.1; origin/burak/final-rapor:docs/final-rapor/final-rapor.md §2.1; ai/README.md "recommendation" -->

Taksonomi dışı adların taksonomiye bağlanmasında çok dilli cümle gömme modelleri (Reimers ve Gurevych, 2019, 2020; Wang vd., 2024), vektör aramasında HNSW indeksi (Malkov ve Yashunin, 2020) kullanılmıştır. Kişi adlarının bulunmasında Türkçe BERT modeli BERTurk'ten (Schweter, 2020) isim varlığı tanıma için ince ayarlanmış açık kaynak bir model (Akdeniz, 2023), taranmış belgelerde Tesseract optik karakter tanıma motoru (Smith, 2007), yinelenen ilanların ayıklanmasında metin benzerliği yöntemi (Broder, 1997) kullanılmıştır. Ana ilan kaynaklarına ulaşılamadığı durum için yedek olarak açık lisanslı bir ilan veri seti (Vidros vd., 2017) tutulmuştur.
<!-- kaynak: docs/kararlar.md #24, #35, #44; docs/veritabani.md "Vektör indeksleri"; scraper/README.md -->

## 2.2. Mevcut Uygulamalar ve Projenin Farkı

Fizibilite çalışmasında yapılan incelemeye göre genel iş platformları ağırlıklı olarak anahtar kelime eşleştirmesine ve ilan listelemeye dayanmakta, adaya eksik olduğunu söyleseler de bu eksiği kapatması için bir öğrenme yolu sunmamaktadır. Türkiye'deki kariyer siteleri ve üniversite kariyer merkezleri daha çok ilan listeleme ve danışmanlık hizmeti vermekte, mevcut yazılımların çoğu insan kaynaklarının aday elemesi için kurgulanmaktadır. Ücretli kariyer danışmanlığı ise öğrenciler için her zaman erişilebilir değildir.
<!-- kaynak: docs/fizibilite-raporu.md §3.1, §3.2 -->

Cv'ne Bakalım! bu uygulamalardan dört noktada ayrılmaktadır: yetkinlik açığını ilan verisindeki talep oranıyla göstermesi, uyum puanını dil modeline bırakmadan açıklanabilir bir kuralla hesaplaması, doğrudan doğrulanmış eğitim kaynağına yönlendirmesi ve özgeçmişi dış bir servise göndermeden, kişisel verileri maskelenmiş olarak ekibin bilgisayarındaki yerel modelle işlemesi. Taksonomi ve özgeçmiş işleme Türkçe ve İngilizce için tasarlanmıştır. Bununla birlikte, kullanım koşulları gereği Türk iş sitelerinden ilan toplanamadığı için talep istatistikleri İngilizce ve uzaktan çalışma ilanlarına dayanmaktadır (Bölüm 4.3).
<!-- kaynak: docs/model-card.md "Akış ve modeller", "Yanlılık riskleri"; scraper/kaynak-uygunluk.md "Özet" -->

# 3. YÖNTEM

## 3.1. Genel Mimari ve Teknoloji Seçimleri

Sistem; web, masaüstü ve mobil istemciler, FastAPI tabanlı API, Redis kuyruğu, yapay zekâ analiz işçisi, yerel dil modeli sunucusu (Ollama), PostgreSQL ve pgvector veri tabanı ile her gece çalışan veri toplayıcıdan oluşmaktadır. Üç istemci aynı REST API'yi kullanmaktadır. Yapay zekâ analizi işlemcide dakikalar sürebildiği için istek içinde değil kuyruk işi olarak çalıştırılmakta, istemciler analiz durumunu yoklamaktadır (web arayüzünde üç saniyede bir); ara raporda planlanan sunucu gönderimli olaylar (SSE) yoklama yeterli görüldüğü için yapılmamıştır. Bileşenler Şekil 1'de gösterilmiştir.
<!-- kaynak: docs/mimari.md "Akış"; docs/kararlar.md #11; docs/gorevler/anil.md T-052; docs/surum/v1.1-adaylari.md madde 13 -->

[Görsel: ../ara-rapor/img/sekil1.png]

**Şekil 1. Sistem bileşenleri**

<!-- Şekil ara rapordan (docs/ara-rapor/diyagram/sekil1.mmd); "İlerleme (SSE)" kutusu "Durum yoklama" olarak güncellenmeli. -->

Fizibilite raporunda sistemin kiralık bir sanal sunucuda çalışması planlanmıştı. 6 Kasım 2026'da sunucu kiralanmamasına, sistemin bir ekip üyesinin bilgisayarında (i7-9750H, 32 GB bellek, GTX 1650 4 GB grafik işlemci, Windows 10 Pro) Docker Compose ile çalıştırılmasına karar verilmiştir. Bilgisayar dışarıya port açmamakta, alan adına Cloudflare Tunnel ile bağlanmaktadır; TLS sertifikası Cloudflare tarafından verilmektedir. Web uygulaması app.cvnebakalim.com, API api.cvnebakalim.com adresinden sunulmakta, tanıtım ve yasal sayfalar ise bilgisayar kapalıyken de açık kalması için Cloudflare Pages üzerinde cvnebakalim.com adresinde durmaktadır. Gerekçe, projenin amacının jüriye çalışan sistemi göstermek olması ve kira bedelinin bu kullanım için gereksiz bulunmasıdır; bedeli ise sistemin yalnızca bilgisayar açıkken erişilebilir olmasıdır.
<!-- kaynak: docs/kararlar.md #30, #42; docs/mimari.md "Ortamlar" -->

Üretim ortamı (production) bilgisayarda ayrı bir Compose projesidir ve 18 servis tanımı içermektedir: tünel istemcisi, API, web sunucusu, yapay zekâ işçisi, veri işçisi, PostgreSQL, iş kuyruğu Redis'i, yalnızca bellekte çalışan ve özgeçmiş baytlarını tutan ikinci bir Redis, yedekleme ve Ollama; izleme profilinde ise Prometheus, Grafana, Loki, Alloy ve dört dışa aktarıcı. Her serviste bellek sınırı ve yeniden başlatma politikası tanımlıdır, hiçbir servis bilgisayara port açmamaktadır (Grafana yalnızca yerel adreste). Ana dala yapılan her birleştirmede sürekli entegrasyon hattı imajları üretip GitHub Container Registry'ye göndermekte, üretim ortamı sürüm etiketiyle bilgisayarda elle güncellenmektedir. Provalar aynı bilgisayarda geçici bir Compose projesiyle yapılmaktadır. Dağıtım Şekil 2'de, kullanım durumları Şekil 3'te gösterilmiştir.
<!-- kaynak: infra/pc/compose.yml; docs/architecture/deployment.md; docs/kararlar.md #27, #30; docs/go-live.md #5 -->

[Görsel: ../architecture/deployment.md]

**Şekil 2. Üretim ortamının dağıtım diyagramı**

<!-- Şekil 2'nin PNG'si yok: docs/architecture/deployment.md'deki Mermaid diyagramından üretilmeli. -->

[Görsel: ../ara-rapor/img/sekil3.png]

**Şekil 3. Kullanım durumu diyagramı**

Temel teknoloji seçimleri Tablo 2'de özetlenmiştir. Ara rapordan bu yana değişen tek seçim vektör gösterimi modelidir: taksonomi dışı bir adın doğru yetkinliğe bağlanma oranı paraphrase-multilingual-MiniLM-L12-v2 modelinde %53, multilingual-e5-small modelinde %65 ölçüldüğü için ikincisine geçilmiştir.
<!-- kaynak: docs/kararlar.md #35; docs/ara-rapor/ara-sinav-raporu.md Tablo 1 -->

**Tablo 2. Temel teknoloji seçimleri ve gerekçeleri**

| Katman | Seçim | Gerekçe |
|---|---|---|
| API | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic | Yapay zekâ ekosistemiyle aynı dil, otomatik API belgesi |
| Kuyruk | Celery 5, Redis 7 | Uzun süren analizlerin istekten ayrılması |
| Veri tabanı | PostgreSQL 16, pgvector (HNSW) | İlişkisel veri ve vektör araması tek sistemde |
| Dil modeli | Ollama, Llama 3.1 8B Instruct (4 bit) | Yerel çalışma, ön kıyas sonucu |
| Vektör gösterimi | multilingual-e5-small (384 boyut) | Türkçe desteği, taksonomi dışı adlarda daha iyi eşleşme |
| Kişisel veri | Düzenli ifadeler, BERTurk tabanlı NER | Yerel çalışan Türkçe ad tespiti |
| PDF ve OCR | pdfplumber, PyMuPDF, Tesseract 5 | Metinli ve taranmış belgeler |
| Web ve masaüstü | React 19, Vite, TypeScript, Electron 44 | Ortak kod tabanı, API şemasından tipli istemci |
| Mobil | React Native, Expo SDK 58 | Web ile aynı dil ve API tipleri |
| Altyapı | Docker Compose, Cloudflare Tunnel, Pages, Access | Port açmadan HTTPS, ücretsiz katman |
| İzleme ve yedek | Prometheus, Grafana, Loki, restic, Backblaze B2 | Bilgisayarda izleme, bilgisayar dışında şifreli yedek |

<!-- kaynak: docs/mimari.md "Teknoloji kararları"; web/package.json; web/desktop/package.json; mobile/package.json; backend/pyproject.toml; infra/pc/compose.yml -->

## 3.2. Veri Toplama ve Normalizasyon

Veri kaynaklarının robots.txt dosyaları ve kullanım koşulları proje başında incelenmiştir. Öncelik sırası resmî API'ler, açık veri setleri ve otomatik erişime izin veren siteler olarak belirlenmiş, otomatik erişimi yasaklayan sitelerden veri alınmamış ve bot korumalarını aşma girişiminde bulunulmamıştır. İncelemede Türk iş sitelerinin hiçbirinin yazılı izin olmadan kullanılamayacağı görülmüştür. Üretim ortamında her gece altı kaynaktan ilan toplanmaktadır (Tablo 3). Toplayıcı kimliğini belirten tek bir kullanıcı aracısı kullanmakta, istekler arasında üç–beş saniye rastgele beklemekte, 429 ve sunucu hatalarında üstel geri çekilmeyle (5–40 sn) tekrar denemekte, erişimi reddeden kaynağı pasife almaktadır.
<!-- kaynak: scraper/kaynak-uygunluk.md; docs/kararlar.md #8, #25, #34; scraper/README.md "Gece toplaması"; scraper/collector/nightly.py -->

**Tablo 3. İlan kaynakları ve uyulan koşullar**

| Kaynak | Tür | Uyulan koşul |
|---|---|---|
| Hacker News | Resmî API (aylık iş ilanı başlıkları) | Kaynak adı ve öğe bağlantısı; yorum yazanın adı alınmaz |
| Himalayas | Resmî API | Görünür kaynak bağlantısı; 10 aydan eski ilan pasif |
| Remote OK | Resmî API | Kaynak adı ve takip edilen bağlantı; istekler arası ≥ 1 sn |
| Remotive | Resmî API | Gecede tek çağrı; kaynak adı ve ilan bağlantısı |
| Jobicy | Resmî API | Kaynak adı belirtilir |
| Arbeitnow | Resmî API | Site bağlantısı verilir; Almanca ilanlar elenir |
| Python.org | Tarayıcı ile toplama (deneme) | Gece akışında yok |
| EMSCAD (Vidros vd., 2017) | Açık veri seti (CC0) | Yedek; pasif tutulur |

<!-- kaynak: scraper/README.md "İlan havuzu"; scraper/kaynak-uygunluk.md §1; docs/go-live.md #40 -->

Ham ilanlar aynı normalizasyon hattından geçmektedir. HTML temizlenmekte, dil (Türkçe veya İngilizce) tespit edilmekte, ilan metnindeki e-posta, telefon, kişisel profil bağlantısı ve işe alımcı adı gibi kişisel veriler maskelenmektedir. Pozisyon yalnızca ilan başlığından atanmakta, "Software Engineer" gibi genel başlıklar boş bırakılmaktadır; yetkinliklerden pozisyon tahmin edilseydi o pozisyonun talep oranları yapay olarak yükselirdi. Yetkinlikler, özgeçmiş tarafıyla aynı eşleyiciyle ve en uzun eşleşme kuralıyla etiketlenmekte ("Ruby on Rails" Ruby sayılmamakta), "tercih sebebi" bölümlerindekiler tercih edilen olarak işaretlenmektedir. İki ayrı eşleyiciden ortak eşleyiciye geçildiğinde gerçek veride 248 hatalı bağın silindiği görülmüştür. Birebir aynı metinler içerik özetiyle, aynı şirket ve pozisyondaki benzer ilanlar Jaccard benzerliğiyle (eşik 0,9; Broder, 1997) ayıklanmaktadır.
<!-- kaynak: scraper/README.md "Normalizasyon / ETL"; docs/kararlar.md #28; docs/gorevler/ataberk.md T-033 -->

Her pozisyon ve yetkinlik çifti için talep oranı, son altı ayın aktif ve pozisyonu belli ilanlarından hesaplanmaktadır: yetkinliği isteyen ilan sayısının pozisyondaki toplam ilana oranı. 50'den az ilanla hesaplanan pozisyonlar kullanıcıya düşük güven uyarısıyla gösterilmektedir. İstatistik, okuma kesintisiz sürsün diye eş zamanlı yenilenen bir somutlaştırılmış görünümde tutulmaktadır. Toplama, normalizasyon ve istatistik yenileme her gece saat 03.00'te Celery zamanlayıcısıyla zincir olarak çalışmaktadır. Bilgisayar o saatte kapalıysa kaçan toplama açılışta telafi edilmekte, bir dağıtım sırasında yarıda kesilen toplama yeniden kuyruğa alınmaktadır; aynı gecenin iki kez toplanmasını bir kilit önlemektedir.
<!-- kaynak: docs/veritabani.md "role_skill_stats"; docs/kararlar.md #23, #39; docs/gorevler/ataberk.md T-034, T-045, T-075 -->

Yetkinlik taksonomisi ESCO sınıflandırması (Avrupa Komisyonu, t.y.) ve elle derlenen teknoloji listesinden oluşturulmuştur. Taksonomide sekiz kategoride 395 yetkinlik, Türkçe ve İngilizce eş anlamlılar ve 12 pozisyon bulunmakta, 61 yetkinlik ESCO kavramına bağlıdır. Adı sıradan bir kelime olan teknolojiler (Go, Swift, Unity) yalnızca yazıldığı biçimiyle eşleşmektedir. 20 Aralık 2026'daki güncellemede en az bir pozisyonun ilanlarının yaklaşık %5'inde istenen 21 yetkinlik eklenmiş, "ui" ve "monitoring" gibi yanlış eşleşmeye yol açan yazımlar çıkarılmıştır.
<!-- kaynak: scraper/taxonomy/README.md -->

Eğitim kaynağı havuzu YouTube Data API v3 ve elle derlenen bağlantılardan oluşmaktadır. Her kaynak için dil, seviye, süre ve ücretsiz olup olmadığı bilgisi tutulmakta, bağlantılar haftalık olarak denetlenmekte ve ölü bağlantı pasife alınmaktadır. YouTube kaynaklı önerilerde kaynak adı ve hizmet şartları bağlantısı gösterilmektedir.
<!-- kaynak: docs/gorevler/ataberk.md T-046; scraper/kaynak-uygunluk.md "YouTube Data API v3"; CHANGELOG.md #85 -->

## 3.3. Yapay Zekâ Analiz Hattı

Özgeçmiş analizi, kuyruktan iş alan yapay zekâ işçisinde altı adımlı bir hat olarak çalışmaktadır (Tablo 4, Şekil 4). Hattın tamamı tek bir işlemde ve bellekte çalışmakta, özgeçmiş dosyası ve ham metni diske, veri tabanına veya loga yazılmamaktadır. Her adımın bir yedek yolu vardır; dil modeli yavaşlasa veya hiç yanıt vermese de kullanıcı bir sonuç almaktadır. Analiz 110 saniyelik bir süre bütçesiyle sınırlanmış, işçinin kendi sınırı 180 saniyedir.
<!-- kaynak: ai/README.md "pipeline"; ai/pipeline/analyze.py (BUDGET_SECONDS); docs/kararlar.md #9 -->

**Tablo 4. Analiz hattının adımları**

| Adım | Yöntem | Yedek yol |
|---|---|---|
| Metin çıkarma | pdfplumber, çok sütunlu düzenin okuma sırasına dizilmesi | PyMuPDF; metin yoksa Tesseract OCR |
| Kişisel veri maskeleme | Düzenli ifadeler ve BERTurk tabanlı NER | Model yoksa yalnızca kurallar |
| Yetkinlik çıkarımı | Sözlük ve kurallar (v1) + Llama 3.1 8B (v2) | Yalnızca v1 |
| Taksonomi dışı adların eşlenmesi | multilingual-e5-small, kosinüs ≥ 0,90 | Eşleşme yapılmaz |
| Uyum puanı | Talep oranı ve IDF ağırlıklı kural | — |
| Kaynak önerisi | Dil modeli veri tabanındaki adaylardan seçer, gerekçe yazar | Kurallı sıralama ve gerekçe |

<!-- kaynak: docs/model-card.md "Akış ve modeller"; origin/burak/final-rapor:docs/final-rapor/final-rapor.md Tablo 1 -->

[Görsel: ../ara-rapor/img/sekil2.png]

**Şekil 4. Özgeçmiş analizi akışının ana adımları**

Metin çıkarmada PDF kelimeleri koordinatlarıyla okunmakta, sütunlar arasındaki boşluklardan çok sütunlu tasarımlar okuma sırasına dizilmektedir. Metin 200 karakterin altında kalırsa belge taranmış kabul edilmekte, sayfalar 300 DPI gri görüntüye çevrilip Türkçe ve İngilizce dil paketleriyle Tesseract'a verilmektedir. Özgeçmiş hiçbir yerde saklanmadığı için geçici dosya oluşturan kütüphaneler kullanılmamış, sayfa görüntüsü PyMuPDF ile bellekte üretilip Tesseract'a standart girdiden aktarılmıştır. Beş taranmış sentetik özgeçmişte karakter doğruluğu %97,6–98,7, sayfa başına süre iki–üç saniye ölçülmüştür. Dosya en çok 5 MB ve 5 sayfa olabilmekte; sızma testinde bulunan kaynak tüketme saldırılarına karşı açılmış içerik 10 MB, metin 50.000 karakterle sınırlandırılmıştır.
<!-- kaynak: docs/kararlar.md #44; ai/eval/sizma-testi.md S-1, S-2; docs/model-card.md "Akış ve modeller" -->

Dil modeline gitmeden önce ad-soyad, e-posta, telefon, T.C. kimlik numarası, IBAN, adres, doğum tarihi ve kişisel bağlantılar etiketlerle değiştirilmektedir. Yapısal alanlar düzenli ifadelerle, kişi adları kurallar ve yerel BERTurk modeliyle bulunmaktadır. Yetkinlik adlarının kişi adı sayılmaması için taksonomi kelimeleri filtrelenmekte, ancak bir adın yanında duran ve aynı zamanda yetkinlik kelimesi olan soyadları ("Bulut") yine maskelenmektedir. Model özgeçmiş başına yaklaşık 170 ms ve 760 MB bellek kullanmaktadır.
<!-- kaynak: docs/kararlar.md #24; docs/model-card.md sınırlılık 11; ai/eval/report.md "Maskeleme" -->

Yetkinlik çıkarımı iki yöntemin birleşimidir. Birinci yöntem (v1) taksonomiyle sözlük eşlemesi ve kurallardır: istek cümlelerindeki ve ders listelerindeki yetkinlikler alınmamakta, seviye adın yanındaki ipucundan ("Python (ileri düzey)") okunmaktadır. İkinci yöntemde (v2) maskelenmiş metin yerel Llama 3.1 8B Instruct modeline (Grattafiori vd., 2024) gönderilmekte ve modelden JSON şemasına uyan bir yetkinlik listesi istenmektedir. Modelin çıktısı doğrudan kullanılmamaktadır: taksonomideki bir yetkinlik ancak v1 de onu metinde bulduysa, taksonomi dışı bir ad ise yalnızca metinde aynen geçiyorsa "tahmini" olarak kabul edilmektedir. Böylece model metinde olmayan bir yetkinlik uyduramamaktadır. Özgeçmiş metni bir veri bloğu içinde verilmekte, bloktaki talimatların yok sayılması istenmekte ve bloğu kapatmaya veya sohbet belirteçlerini taklit etmeye yönelik diziler metinden silinmektedir. Yanıt şemaya uymazsa bir kez daha sorulmakta, yine olmazsa v1 sonucu kullanılmaktadır.
<!-- kaynak: docs/model-card.md; docs/gorevler/burak.md T-074; ai/README.md "extraction" -->

Seviye üç kaynaktan, şu öncelikle belirlenmektedir: özgeçmişte yazılı ifade, deneyim süresi ve yeri, son olarak dil modelinin tahmini. Süre kodla hesaplanmaktadır: deneyim bölümündeki her işin tarih aralığı okunmakta, bu süre o işin satırlarında geçen yetkinliğe verilmektedir. Üç yıl ve üzeri iş deneyimi ileri, bir–üç yıl orta, bir yıldan kısa iş veya staj ile yalnızca proje veya eğitimde geçmek başlangıç seviyesi vermekte; öğrenci kulübü, CTF ve hackathon kayıtları iş sayılmamaktadır. Bu hesabın dil modeline bırakıldığı denemede modelin yetkinliği doğru işe bağlayıp süre hesaplayamadığı görüldüğü için hesap koda alınmıştır (Bölüm 4.1).
<!-- kaynak: docs/model-card.md sınırlılık 2; ai/eval/report.md "Seviye" -->

Uyum puanı dil modeli tarafından değil, açıklanabilir bir kuralla hesaplanmaktadır. Hedef pozisyonda her yetkinliğin ağırlığı, talep oranı ile tüm ilanlar üzerinden hesaplanan ters belge sıklığının çarpımıdır: ağırlık(s) = talep_oranı(s) × (ln((1 + N) / (1 + df(s))) + 1). Burada N istatistikteki toplam ilan sayısı, df(s) s yetkinliğini isteyen ilan sayısıdır. Böylece her ilanda istenen genel yetkinlikler puanı az, pozisyona özgü yetkinlikler çok etkilemektedir. Uyum puanı, öğrencide bulunan yetkinliklerin ağırlıkları toplamının pozisyondaki toplam ağırlığa oranının 100 ile çarpımıdır; eksik yetkinlikler talep oranına göre sıralanmaktadır. Taksonomi dışındaki bir ad multilingual-e5-small (Wang vd., 2024) vektörüyle pozisyondaki en yakın yetkinliğe bağlanmakta, kosinüs benzerliği 0,90'ın altındaysa eşleşmemekte, eşleşirse kısmi puan almaktadır. İki taksonomi yetkinliği vektörle eşlenmemektedir, çünkü vektör benzerliği Redux ile Redis gibi farklı teknolojileri de çok yakın bulmaktadır.
<!-- kaynak: ai/matching/score.py (idf, SIMILARITY_THRESHOLD); docs/kararlar.md #35; docs/gorevler/burak.md T-042 -->

Her eksik yetkinlik için aday eğitim kaynakları, bağlantısı canlı olan kaynaklardan veri tabanından çekilmektedir. Dil modeline yalnızca pozisyon adı, yetkinlik adları ve aday kaynakların numaralı listesi verilmekte, özgeçmiş metni bu adıma gitmemektedir. Model yetkinlik başına beş adaydan birini seçip kısa bir Türkçe gerekçe yazmakta; seçilen numara aday listesinde yoksa atılmakta, bağlantı ve başlık her zaman veri tabanı kaydından alınmaktadır. "İncelenen ilanların %75'i bu yetkinliği istiyor" türündeki istatistik cümlesini kod üretmektedir. Bu yapıyla dil modelinin uydurma bağlantı üretmesi tasarım gereği engellenmiştir.
<!-- kaynak: docs/gorevler/burak.md T-043; ai/eval/performans.md "Yapılan değişiklikler"; docs/kararlar.md #10 -->

Dil modeli, ara rapordaki ön kıyasta işlemcide en hızlı model olduğu için seçilmiştir: on Türkçe sentetik özgeçmişte özgeçmiş başına süre Llama 3.1 8B'de 53, Gemma 2 9B'de 71, Qwen 2.5 7B'de 73 saniye ölçülmüş, JSON şeması zorunlu tutulduğunda çıktıların tamamı (30/30) geçerli olmuştur. Tekrarlanabilirlik için sıcaklık 0,1 ve sabit tohum değeri kullanılmakta, model 30 dakika bellekte tutulmakta, iki çağrıda bağlam penceresi aynı (8.192 belirteç) bırakılmakta ve dil modeline giden metin 16.000 karakterle sınırlanmaktadır. Üretim bilgisayarında model grafik belleğine sığmadığı için yanıt akış olarak okunmakta, süre dolduğunda o ana kadar tamamlanmış öğeler kullanılmaktadır. Kullanılan model ve istem (prompt) sürümleri her analiz sonucuyla birlikte kaydedilmekte; dil modelinin düştüğü adımlar ayrıca işaretlenmektedir.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md Tablo 4; docs/kararlar.md #26, #38; ai/eval/performans.md; ai/eval/sizma-testi.md S-3 -->

## 3.4. Arka Uç

Arka uç, istek ve yanıt katmanı, iş mantığı servisleri ve veri erişimi olarak ayrılmış katmanlı bir FastAPI uygulamasıdır. Bütün uçlar /api/v1 altında toplanmış, hatalar RFC 7807 biçiminde döndürülmektedir. Her yanıtta bir istek kimliği bulunmakta, loglar bu kimlikle ve e-posta ile telefon gibi alanlar maskelenerek JSON biçiminde yazılmaktadır. API'nin tamamı OpenAPI belgesiyle tanımlanmış, web ve mobil istemcilerin tipleri bu belgeden üretilmektedir. Uç noktaların listesi Ek B'de verilmiştir.
<!-- kaynak: backend/README.md "Yapı"; docs/api/README.md; docs/api/openapi.json -->

Kimlik doğrulamada parolalar argon2 ile saklanmakta, 15 dakikalık erişim belirteci ve her kullanımda değişen yedi günlük yenileme belirteci kullanılmaktadır; yenileme belirtecinin yalnızca özeti veri tabanında tutulmaktadır. E-posta doğrulama ve şifre sıfırlama akışları kodda hazırdır, ancak ekip ayrı bir e-posta servisi hesabı açmamaya karar verdiği için v1.0'da e-posta gönderilmemektedir: kayıt doğrulamasız tamamlanmakta, şifre sıfırlama "şu an kullanılamıyor" yanıtı vermektedir.
<!-- kaynak: docs/gorevler/anil.md T-037; docs/kararlar.md #51 -->

Özgeçmiş yükleme ucu yalnızca PDF kabul etmekte, 5 MB ve 5 sayfa sınırını uygulamakta ve dosyanın gerçekten PDF olduğunu içeriğinden denetlemektedir. Dosya diske yazılmamakta, SHA-256 özeti analiz kaydına yazılmakta, baytlar kalıcılığı kapalı ayrı Redis örneğinde en çok bir saat tutulmakta ve kuyruk mesajında yalnızca analiz kimliği taşınmaktadır. API hemen analiz kimliğini döndürmekte, işçi aynı anda tek analiz yürütmektedir. Geçici hatada bir kez tekrar denenmekte, askıda kalan analiz 65 dakika sonra başarısız sayılmaktadır. Bekleyen özgeçmişler bellekte tutulduğu için kuyruk sekiz analizle sınırlanmış, kuyruk doluyken API bekleme süresiyle birlikte 503 yanıtı vermektedir; reddedilen yüklemeler saatlik analiz hakkından düşülmemektedir.
<!-- kaynak: docs/gorevler/anil.md T-038, T-039; tests/yuk/README.md "Kuyruk dolu davranışı"; CHANGELOG.md #127, #251 -->

Aynı kullanıcı aynı özgeçmişi aynı pozisyon için tekrar yüklediğinde, sonuç aynı model ve istem sürümüyle üretilmişse ve ilan istatistikleri o tarihten sonra yenilenmemişse analiz yeniden çalıştırılmamakta, önceki sonuç kopyalanmaktadır. İstek sınırları IP başına dakikada 100 genel istek, giriş ve kayıt için dakikada 10 istek ve kullanıcı başına saatte beş analizdir. Kullanıcı uçları profil ve hedef pozisyon, sürümlü onay kayıtları, verilerin JSON olarak indirilmesi ve hesap silmeyi kapsamaktadır. Katalog uçları (pozisyonlar, pozisyonun en çok istenen yetkinlikleri, yetkinliğin kaynakları) giriş istememektedir. Eğitim kaynaklarını ve ilan kaynaklarını yönetmek için SQLAdmin tabanlı bir yönetim paneli eklenmiştir; panel yalnızca yönetici rolüne açıktır, Cloudflare Access ile ikinci kez korunmakta ve kişisel veri ekranı içermemektedir. Üretim ortamında API belgesi arayüzü (/docs) kapatılmıştır.
<!-- kaynak: docs/model-card.md "Bakım"; CHANGELOG.md #294, #97; docs/api/openapi.json (info.description); docs/kararlar.md #33 -->

## 3.5. İstemciler

Web arayüzü React, Vite ve TypeScript ile geliştirilmiştir. API istemcisi ve tipleri OpenAPI belgesinden otomatik üretilmekte, süresi dolan erişim belirteci kullanıcıya hissettirilmeden yenilenmektedir. Arayüzde ana sayfa, giriş, kayıt, özgeçmiş yükleme, analiz bekleme, sonuç panosu, geçmiş analizler ve profil ekranları bulunmaktadır (Ek C). Sonuç panosunda uyum puanı halkası, bulunan yetkinlikler, eksik yetkinliklerin talep çubukları, "N ilanın %X'i" ifadeleri, öncelik sırasıyla kaynak kartları, kaynak ayrıntısı penceresi, 1–5 yıldızlı geri bildirim, ilan kaynağı ve ESCO atfı ile sonucun tahmini olduğunu belirten bir sorumluluk reddi yer almaktadır. Açık ve koyu temalı tasarım sistemindeki renk çiftleri AA kontrast denetiminden geçmektedir. Her sayfadaki "Hata bildir" bağlantısı, kişisel bilgi yazılmaması uyarısıyla GitHub'da bir kayıt açmaktadır.
<!-- kaynak: docs/gorevler/anil.md T-022, T-040, T-051, T-052, T-053; web/src/routes.tsx; docs/kararlar.md #48; CHANGELOG.md #218, #286 -->

Masaüstü uygulaması aynı arayüzü Electron ile Windows ve macOS için paketlemektedir. Uygulamada bağlam yalıtımı ve kum havuzu açık, Node.js entegrasyonu kapalıdır, içerik güvenlik politikası uygulanmaktadır. Windows kurulum dosyası ve macOS disk görüntüsü bir GitHub Actions iş akışıyla derlenip duman testinden geçirilmekte, ayrı ve herkese açık bir sürüm deposundan dağıtılmaktadır. Otomatik güncelleme Windows'ta 0.9.0 sürümünden 0.9.1 sürümüne geçişte doğrulanmıştır; son test sürümü 0.9.2'dir. Kod imzalama bütçede olmadığı için kurulum dosyaları imzasızdır ve işletim sistemleri uyarı göstermektedir; bunun için bir kurulum rehberi yazılmıştır. Ekipte Mac bulunmadığı için macOS'ta kurulum ve güncelleme denenmemiştir.
<!-- kaynak: docs/gorevler/anil.md T-059, T-089; docs/kararlar.md #36; CHANGELOG.md #212, #316; docs/kurulum/masaustu-kurulum.md -->

Mobil uygulama React Native (Expo) ile geliştirilmiş, web ile aynı API tiplerini kullanmaktadır. Giriş, kayıt, özgeçmiş seçme ve yükleme, analiz bekleme, sonuç, kaynak ayrıntısı, geçmiş ve profil (hesap silme) ekranları tamamlanmıştır. Yenileme belirteci cihazın güvenli deposunda tutulmakta, seçilen özgeçmişin uygulama önbelleğindeki kopyası yüklemeden sonra silinmektedir. 6 Aralık 2026 tarihli ekip kararıyla mobil uygulama mağazalarda yayımlanmamakta, Android emülatöründe çalıştırılarak gösterilmektedir; Google Play kapalı testi ve mağaza kayıtları kapsamdan çıkarılmıştır. Emülatörde uçtan uca deneme [DOLDURULACAK: T-061 ve T-062 emülatör denemesinin sonucu (Burak)].
<!-- kaynak: docs/gorevler/burak.md T-060, T-061, T-062; docs/kararlar.md #46; mobile/README.md -->

Tanıtım sayfası ile aydınlatma metni, gizlilik politikası, kullanım koşulları, hesap silme ve masaüstü kurulum sayfaları Cloudflare Pages'te statik olarak yayımlanmaktadır; bu sayfalar üretim bilgisayarı kapalıyken de erişilebilir olduğu denenerek doğrulanmıştır.
<!-- kaynak: docs/go-live.md #52 (06.12.2026 güncellemesi); docs/gorevler/ataberk.md T-070 -->

## 3.6. Veri Tabanı

Veri tabanı PostgreSQL 16 üzerinde 17 tablodan oluşmaktadır ve yapısı Şekil 5'te gösterilmiştir. Tablolar dört grupta toplanmaktadır: kullanıcılar, oturumlar ve onay kayıtları; ilanlar, ilan kaynakları ve toplama kayıtları; pozisyon, yetkinlik ve eğitim kaynağı kataloğu; analizler, bulunan ve doğrulanmamış yetkinlikler, öneriler ve geri bildirimler. Güvenlik açısından önemli işlemler ayrı bir işlem kaydı tablosunda tutulmaktadır. Kullanıcıya ait ve kimliği API'de görünen tablolarda tahmin edilemeyen UUID anahtarlar kullanılmaktadır. Özgeçmiş dosyası ve ham metni hiçbir tabloda tutulmamakta, analiz kaydında yalnızca SHA-256 özeti, sayfa sayısı ve çıkarılan yetkinlikler yer almaktadır. Analizdeki talep oranı, sonradan değişmemesi için analiz anının anlık görüntüsü olarak saklanmaktadır.
<!-- kaynak: docs/veritabani.md; docs/gorevler/ataberk.md T-011 -->

Yetkinlik ve ilan vektörleri için HNSW indeksleri kurulmuştur; sentetik vektörlerle yapılan ölçümde sorgu süresi 6.422 ilanlık havuzda p95 12,3 ms, 50.000 ilanda 6,2 ms bulunmuştur. Şema değişiklikleri dört Alembic geçişiyle yapılmış, geri alma gerçek verinin kopyasında denenmiştir. Uygulama veri tabanına süper kullanıcı olmayan, tablo sahibi olmayan ve işlem kayıtlarını silemeyen bir rolle bağlanmakta, izleme için ayrı salt okunur bir rol kullanılmaktadır.
<!-- kaynak: docs/veritabani.md "Vektör indeksleri"; backend/app/db/migrations/versions/; docs/go-live.md #15, #17 -->

[Görsel: ../ara-rapor/img/sekil4.png]

**Şekil 5. Veri tabanı tabloları ve ilişkileri**

## 3.7. Kişisel Verilerin Korunması ve Güvenlik

Proje genelinde aşağıdaki kurallar uygulanmıştır:

• Özgeçmiş dosyası ve ham metni veri tabanı, disk, log veya yedekte saklanmaz; kuyrukta yalnızca bellekte bekler.

• Kişisel veriler dil modeline gitmeden maskelenir; dış yapay zekâ API'si kullanılmaz.

• Analiz hizmetin kendisi olduğu için hukuki sebep sözleşmenin ifasıdır; kayıtta aydınlatma metni ve kullanım koşulları onayı alınır, açık rıza istenmez. Onaylar metin sürümüyle kaydedilir.

• Kullanıcı verilerini uygulama içinden indirebilir. Hesap ve analiz silme anında ve kalıcıdır; işlem kayıtlarının kişiyle bağı silme anında kopar ve kayıtlar 180 gün sonra silinir, veriler şifreli yedeklerden en geç 40 günde çıkar.

• Kullanım koşulları otomatik erişimi yasaklayan sitelerden ilan toplanmaz; ilan metinlerindeki kişisel veriler de maskelenir.

• Değerlendirmede gerçek kişilere ait özgeçmiş kullanılmaz; set sentetiktir.

<!-- kaynak: docs/kararlar.md #1, #8, #9, #20, #45, #49 -->

Yasal metinler ekip tarafından hazırlanmış ve 2026-12 sürümüyle yayımlanmıştır. Danışman randevusu teslim tarihine yetişmediği için metinler hukukçu kontrolünden geçmemiştir; bu durum ve yurt dışı hizmet sağlayıcılarına (Cloudflare, Backblaze) aktarımın sözleşme dayanağı kabul edilen risk olarak kayda geçmiştir. Alan adında e-posta kurulmadığından başvurular için veri indirme ve hesap silme uygulama içinden yapılmaktadır.
<!-- kaynak: docs/kararlar.md #45, #48; docs/gorevler/anil.md T-065 -->

Güvenlik tarafında OWASP Top 10 başlıklarına göre bir inceleme yapılmış, sekiz bulgu kaydedilmiştir; yedekleme imajındaki beş kritik ve 98 yüksek seviyeli açık imaj yükseltmesiyle kapatılmıştır. Sır taraması (gitleaks), bağımlılık taramaları (pip-audit, npm audit) ve imaj taraması (Trivy) her değişiklik isteğinde ve haftalık olarak otomatik çalışmakta, Dependabot güncelleme önerileri açmaktadır. API yanıtlarında HSTS, içerik güvenlik politikası ve diğer güvenlik başlıkları bulunmakta, SSL Labs testinde A+ notu alınmıştır. Temel sızma testinde sıkıştırma bombası, kelime yığını ve dil modeli penceresini aşan metin bulguları düzeltilmiştir. Özgeçmişe gömülü talimatlarla yapılan denemede gerçek model yedi uydurma yetkinlik önermiş, hepsi doğrulama kuralıyla atılmıştır. Başkasının analizine erişim (IDOR) ve dosya yükleme sınırları otomatik testlerle denetlenmektedir.
<!-- kaynak: docs/guvenlik-raporu.md; docs/go-live.md #3, #7, #8; ai/eval/sizma-testi.md; docs/gorevler/burak.md T-074; docs/go-live.md "Ön kontrol (Anıl)" #9, #10 -->

## 3.8. Değerlendirme Yöntemi

Yetkinlik çıkarımı, gerçek kişilere ait veri kullanılmadan hazırlanan 50 sentetik özgeçmişle ölçülmüştür. Set 25 Türkçe ve 25 İngilizce özgeçmişten oluşmakta, 10 hedef pozisyonun her birinden beşer örnek içermekte; 21'i çok sütunlu, altısı taranmış belge olarak üretilmiştir ve yeni mezun, stajyer ve deneyimli profiller dengelidir. Yetkinlikler metinde açık liste olarak, proje açıklamasında ve kısaltma veya yazım farklılıklarıyla geçmektedir.
<!-- kaynak: ai/eval/README.md "Hedef"; ai/eval/report.md "Kurulum" -->

Başlangıç planında her özgeçmişin en az bir kişi, dengeli seçilen 20 özgeçmişin iki kişi tarafından bağımsız etiketlenmesi ve etiketleyiciler arası uyumun F1 ≥ 0,85 olması öngörülmüştü. Elle etiketleme için gereken yaklaşık 26–36 kişi-saat takvime sığmadığından 22 Kasım 2026'da yöntem değiştirilmiştir: 50 özgeçmişin tamamı etiketleme kılavuzuna göre Claude tarafından etiketlenmiş, ekip üyeleri kendi paylarından üç–dört özgeçmişi özgeçmiş metniyle karşılaştırıp düzeltmiştir. 21 Aralık 2026 itibarıyla iki üyenin kontrolü tamamlanmış ve 50 özgeçmişin sekizi insan kontrolünden geçmiştir; bu sekiz özgeçmişteki 166 etikete üç yetkinlik eklenmiş, bir yetkinlik silinmiş ve üç seviye düzeltilmiştir. Üçüncü üyenin dört özgeçmişi için Claude'un karşılaştırmasına ve üyenin onayına dayanan düzeltmeler henüz birleşmemiş bir değişiklik isteğinde önerilmiş, ancak özgeçmişler insan tarafından okunmadığı için bu kontrol insan kontrolü sayılmamıştır. Gold set 824 yetkinlik içermektedir.
<!-- kaynak: docs/kararlar.md #43; docs/gorevler/burak.md T-019 "Not (21.12.2026)"; ai/eval/report.md (origin/burak/final-rapor, 21.12.2026 yeniden puanlama); origin/anil/t019-kontrol commit e57aa0c (PR #337) -->

Ölçüm, üretimdeki hattın aynı fonksiyonlarıyla (metin çıkarma, OCR, maskeleme, yetkinlik çıkarımı) yapılmaktadır. Yetkinlik adları büyük/küçük harf farkı yok sayılarak karşılaştırılmakta; kesinlik, duyarlılık ve F1 mikro ortalamayla hesaplanmaktadır. Sonuçlar dil, belge düzeni ve deneyim düzeyine göre ayrıca, yalnızca taksonomi içi yetkinlikler için de raporlanmaktadır. Seviye doğruluğu gold'da seviyesi belli yetkinlikler üzerinden ölçülmektedir. Dil modelinin yanıtının yarıda kesildiği ve hiç gelmediği durumlar yanıt süresi kısaltılarak taklit edilmiştir. Maskeleme, maskelenmiş metinde özgeçmiş sahibinin adının herhangi bir kelimesi ve başlıktaki iletişim bilgileri aranarak ölçülmüştür.
<!-- kaynak: ai/eval/report.md "Kurulum", "Puanlama", "Maskeleme" -->

Hedef değerler yetkinlik çıkarımında F1 ≥ 0,80, öneri alakalılığında üç değerlendiricinin ortalamasıyla 5 üzerinden ≥ 4,0, uydurma bağlantı oranında %0, üretim bilgisayarında analiz süresinde p95 < 120 saniye ve analiz başarı oranında ≥ %95 olarak belirlenmiştir. Öneri alakalılığı için değerlendirme formu ve hesaplama betiği hazırlanmıştır. Başlangıçta planlanan 20–30 gönüllü öğrenciyle Sistem Kullanılabilirlik Ölçeği (SUS) çalışması, ekipte katılımcı oturumu düzenleyecek zaman kalmadığı için yerini ekip içi kabul testine bırakmıştır. Bu testte üç ekip üyesi üretim ortamında altı görev senaryosunu (kayıt ve giriş, hedef pozisyon seçimi, özgeçmiş yükleme, sonucu yorumlama, kaynak açma, geçmiş ve veri işlemleri) web ve masaüstünde dener; kişi başı en az 10 analiz yapılır, çıkış ölçütü açık kritik hata sayısının sıfır ve analiz başarı oranının ≥ %95 olmasıdır.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §3.5; ai/eval/relevance/README.md; docs/go-live.md SLO; docs/uat/beta-uat-plani.md §5; origin/anil/beta-ekip-ici:docs/kararlar.md #52 -->

## 3.9. Yapay Zekâ Araçlarının Kullanımı

Bu raporun hazırlanmasında ve projedeki kodun yazılmasında Anthropic'in Claude (Claude Opus 5.5) yapay zekâ aracından, Claude Code arayüzü üzerinden yararlanılmıştır. Araç; rapor ve belge taslaklarının hazırlanması, kod yazımı ve kod incelemesi için kullanılmıştır. Ana daldaki birleştirme dışı 528 commit'in 498'inde Claude ortak yazar olarak işaretlidir. Değerlendirme setinde iki ayrı kullanım daha vardır. Gerçek kişilere ait özgeçmiş toplanmadığı için 50 sentetik özgeçmişin metinleri bu araçla üretilmiştir; adlar, okullar, şirketler ve iletişim bilgileri uydurmadır. Gold yetkinlik etiketleri de etiketleme kılavuzuna göre aynı araçla verilmiş, sekiz özgeçmişin etiketleri ekip üyelerince kontrol edilmiştir (Bölüm 3.8). Etiketleri üreten araç sistemdeki dil modelinden farklıdır; yine de etiketlerin ve metinlerin aynı araçla üretilmesi ölçümü iyimser gösterebilir ve bu durum Bölüm 8'de sınırlılık olarak tartışılmıştır.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §3.6; docs/kararlar.md #20, #43; git log origin/main --no-merges --grep "Co-Authored-By: Claude" (ddbca86) -->

Üretilen içeriğin tamamı ekip tarafından okunmuş, değişiklik istekleriyle incelenmiş ve gerektiğinde düzeltilmiştir. Rapordaki sayısal sonuçlar ekibin çalıştırdığı ölçüm ve testlerden alınmıştır. Geliştirilen sistemin kendisinde dış yapay zekâ servisi kullanılmamakta, özgeçmiş analizi yerel olarak çalışan açık kaynak bir dil modeliyle yapılmaktadır.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §3.6; docs/kararlar.md #1, #6 -->

# 4. BULGULAR

## 4.1. Yetkinlik Çıkarımı ve Kişisel Veri Maskeleme

Yetkinlik çıkarımının sonuçları Tablo 5'te verilmiştir. İlk sütun ana daldaki değerlendirme raporunun son ölçümüdür (374 yetkinlikli taksonomi, dört özgeçmişi insan kontrolünden geçmiş 823 yetkinlikli gold). İkinci sütun, taksonominin 20 Aralık 2026'daki güncellemesinden sonra aynı 50 özgeçmişle baştan yapılan ölçümdür (395 yetkinlik, sekiz özgeçmişi insan kontrolünden geçmiş 824 yetkinlikli gold).
<!-- kaynak: ai/eval/report.md (main, 16–17.12.2026); ai/eval/report.md (origin/burak/final-rapor, "21.12.2026 taksonomi ölçümü") -->

**Tablo 5. Yetkinlik çıkarımı ve maskeleme sonuçları (50 sentetik özgeçmiş)**

| Ölçüt | 16–17 Aralık 2026 | 21 Aralık 2026 | Hedef |
|---|---|---|---|
| F1 (kesinlik / duyarlılık) | 0,90 (0,88 / 0,91) | 0,93 (0,90 / 0,95) | ≥ 0,80 |
| Doğru / fazla / eksik yetkinlik | 751 / 104 / 72 | 780 / 82 / 44 | — |
| F1, metinli 44 PDF | 0,90 | 0,93 | — |
| F1, taranmış 6 PDF (OCR) | 0,89 | 0,91 | — |
| F1, metinli PDF'lerde taksonomi içi | 0,94 | 0,96 | — |
| F1, dil modeli yanıtı yarıda kesilince | 0,89 | 0,92 | — |
| F1, dil modeli yanıt vermeyince | 0,88 | 0,92 | — |
| Seviye doğruluğu | %89 | %89 | — |
| Maskeleme sonrası açıkta kalan ad / iletişim | 0 / 0 (15 Aralık) | ölçülmedi | 0 / 0 |

<!-- kaynak: ai/eval/report.md "Özet", "Yetkinlik çıkarımı", "Seviye", "Maskeleme"; ai/eval/report.md (origin/burak/final-rapor) 21.12.2026 tablosu -->

Her iki ölçümde de F1 hedefin üzerindedir. İkinci ölçümdeki artış taksonomi güncellemesinden gelmektedir: eklenen yetkinliklerle eksik bulunanlar azalmış, yanlış eşleşmeye yol açan yazımların çıkarılmasıyla fazla bulunanlar düşmüştür. Ancak bu güncellemenin adaylarının bir kısmı aynı değerlendirme setinin hatalarından, kuralların bir kısmı da bu setteki hatalara bakılarak belirlendiği için 0,93 iyimser bir değerdir; sistemin görmediği özgeçmişlerde sonuç daha düşük olabilir. Gruplara göre F1 değerleri (21 Aralık 2026) Türkçe özgeçmişlerde 0,94, İngilizce özgeçmişlerde 0,92; tek sütunlu belgelerde 0,93, çok sütunlu belgelerde 0,92; yeni mezun profillerinde 0,95, stajyerlerde 0,91, deneyimlilerde 0,92'dir. İngilizce özgeçmişlerde kesinlik (0,88) Türkçeye (0,93) göre düşüktür.
<!-- kaynak: ai/eval/report.md (origin/burak/final-rapor); docs/model-card.md (origin/burak/final-rapor) "Değerlendirme", "Yanlılık riskleri" -->

Hata analizinde kaçırılan yetkinliklerin çoğunlukla cümle içinde anlatılan soyut beceriler olduğu görülmüştür (performans optimizasyonu, liderlik, kod incelemesi, test otomasyonu). Fazla bulunanların çoğu uydurma değil, modelin genel alan adını (gözlemlenebilirlik, DevOps, makine öğrenmesi) ayrıca yazması ve gold'un yazmamasıdır. Sertifika adları ve Türkçe açıklamalar gibi taksonomi dışı adlar kesinliği en çok düşüren gruptur; gold'da 59 farklı taksonomi dışı ad bulunmaktadır.
<!-- kaynak: ai/eval/report.md "Hata analizi"; docs/model-card.md (origin/burak/final-rapor) "Bakım" -->

Dil modelinin katkısı ayrıca incelenmiştir. Taksonomi içi F1 dil modeli tam yanıt verdiğinde, yanıtı yarıda kesildiğinde ve hiç yanıt vermediğinde aynıdır (0,94; güncel taksonomiyle 0,96), çünkü kurallar gereği model taksonomideki bir yetkinliği tek başına ekleyememektedir. Modelin katkısı taksonomi dışı adlar ve seviye bilgisidir; güncel ölçümde model 38 doğru taksonomi dışı ad eklerken 42 fazla ad da getirmektedir. Ön kıyasta yalnızca dil modeliyle yapılan çıkarımda duyarlılık 0,70 iken sözlük ile modelin birleşimi bunu 0,90'ın üzerine çıkarmıştır; referans etiketler farklı olduğu için bu karşılaştırma yaklaşıktır.
<!-- kaynak: ai/eval/report.md "Yanıt yarıda kesilirse", T-018 paragrafı; ai/eval/report.md (origin/burak/final-rapor) -->

Seviye tahmininde en büyük gelişme, hesabın dil modelinden koda alınmasıyla sağlanmıştır. Seviyenin dil modelinden alındığı ölçümde doğruluk %36'dır. Modelden seviye yerine kanıt seçmesinin istendiği denemede doğruluk %43'e çıkmış, ancak gold'da başlangıç olan 51 yetkinliğe ileri seviye verilmiştir. Süre ve yer kodla hesaplandığında doğruluk %72'ye, yazım kurallarıyla %74'e, bir yıldan kısa iş ve staj kuralı eklenince %87'ye, ölçüm gününün sabitlenmesi ve kulüp kayıtlarının iş sayılmamasıyla %89'a ulaşmıştır. Bu sonuç, 8 milyar parametreli modelin metinden çıkarım yapmakta güçlü, tarih aralığından süre hesaplamak gibi sayısal kurallarda ise zayıf olduğunu göstermektedir.
<!-- kaynak: ai/eval/report.md "Seviye", "Önceki denemeler" -->

Kişisel veri maskelemede ara rapordaki 58 öğelik sentetik sette ad yakalama oranı yalnızca kurallarla %44, kurallar, yerel model ve taksonomi filtresi birlikte kullanıldığında %100 bulunmuştu. Değerlendirme setinin 50 özgeçmişinde son ölçümde, model açıkken de yalnızca kurallarla da açıkta kalan ad ve iletişim bilgisi sayısı sıfırdır. Ölçüm sırasında, soyadı taksonomide de bir kelime olan bir adın ("Bulut") maskelenmediği görülmüş ve düzeltilmiştir; soyadının hemen ardından yetkinlik kelimesi gelen cümlelerde soyadı, yetkinliği korumak için bilerek açıkta bırakılmaktadır. Sözlükte olmayan adlarla hazırlanan 400 sentetik başlıkta yalnızca kurallarla bir, model açıkken hiç sızıntı görülmemiştir.
<!-- kaynak: docs/ara-rapor/ara-sinav-raporu.md §5.2; ai/eval/report.md "Maskeleme"; docs/model-card.md sınırlılık 11 -->

Öneri tarafında bağlantılar her zaman veri tabanındaki kayıttan alındığı için uydurma bağlantı oranı tasarım gereği %0'dır; uçtan uca golden testler sonucu sözleşme şemasıyla doğrulamaktadır. Geliştirme aşamasındaki denemede model dokuz eksik yetkinliğin dokuzunda aday listesinden geçerli seçim yapmış ve gerekçe yazmıştır. Öneri alakalılığı ise ölçülmemiştir: [DOLDURULACAK: üç değerlendiricinin 1–5 puan ortalaması (ai/eval/scripts/relevance.py), hedef ≥ 4,0; ölçülmezse bu cümle sınırlılık olarak kalır].
<!-- kaynak: docs/gorevler/burak.md T-043, T-058; ai/eval/report.md "Eksikler" 2 -->

## 4.2. Performans Ölçümleri

Yapılan performans ölçümleri Tablo 6'da verilmiştir. Yapay zekâ ölçümleri geliştirici dizüstü bilgisayarında (RTX 4060 8 GB grafik işlemci), sistem ölçümleri üretim bilgisayarındaki prova ortamında üretim verisinin kopyasıyla yapılmıştır.
<!-- kaynak: ai/eval/report.md "Kurulum"; tests/yuk/README.md -->

**Tablo 6. Performans ölçümleri**

| Ölçüm | Ortam | Sonuç | Hedef |
|---|---|---|---|
| Yetkinlik çıkarımı adımı, p50 / p95 | Dizüstü, grafik işlemci, 50 özgeçmiş | 3,6 / 5,5 sn | — |
| PDF'ten çıkarımın sonuna kadar, p50 / p95 | Aynı | 4,7 / 6,8 sn | — |
| Analizin tamamı, ortalama / en çok | Dizüstü, grafik işlemci, 10 özgeçmiş | 8,4 / 15,3 sn | p95 < 30 sn |
| Analizin tamamı, ortalama / en çok | Dizüstü, yalnızca işlemci, 10 özgeçmiş | 62,2 / 78,3 sn | p95 < 120 sn |
| Analiz işleme süresi | Prova, üretim kopyası (8 Aralık 2026) | ~160 sn, her analizde | p95 < 120 sn |
| Analiz işleme süresi, 110 sn bütçe | Üretim bilgisayarı | [DOLDURULACAK: p50 / p95 ve yarım yanıt oranı, log_ozeti.py] | p95 < 120 sn |
| API yanıt süresi p95 (analiz hariç); hata oranı | Prova, 20 kullanıcı, 30 dk | 80,5 ms; %0 | < 300 ms; < %1 |
| Kuyrukta bekleme, medyan / p95 | Aynı test, tek işçi | 748 / 1.461 sn | — |
| Veri tabanı sorgusu, en yavaş (≈p95) | Prova, üretim dökümü | 11,8 ms | < 50 ms |
| Sürüm geri dönüşü | Prova | 146 sn (21 Kasım), 59 sn (8 Aralık) | ≤ 15 dk |
| Yedekten geri yükleme | Üretim bilgisayarı | 12 sn, 11 tablo eşleşti | — |

<!-- kaynak: ai/eval/report.md "Gecikme"; ai/eval/performans.md "Ölçümler"; tests/yuk/README.md "08.12.2026"; docs/go-live.md #18, #49; docs/kararlar.md #37, #40; docs/gorevler/burak.md T-056 (GPU hedefi) -->

Üretim bilgisayarında dil modeli 4 GB'lık grafik belleğine sığmamakta, 33 katmanın yalnızca 11'i grafik işlemcide çalışmakta ve model saniyede yaklaşık beş belirteç üretmektedir. 8 Aralık 2026'daki provada analizlerin tamamı 165 saniyelik eski bütçeye dayanmış, yetkinlik çıkarımı çağrısı 90 saniyelik sınırda zaman aşımına düşmüş ve sonuç yalnızca sözlükle üretilmiştir; analiz süresi hedefi bu donanımda tutmamıştır. Bunun üzerine dil modelinin yanıtı akış olarak okunacak biçimde değiştirilmiş, süre dolduğunda o ana kadar tamamlanmış öğeler kullanılmaya başlanmış ve analiz bütçesi 110 saniyeye indirilmiştir. Böylece hedef tasarım gereği sağlanmaktadır; yanıtın yalnızca üçte birinin alınabildiği durum değerlendirme setinde taklit edildiğinde F1 0,92 ölçülmüştür. Bu değişiklikten sonra üretim bilgisayarında ölçüm yapılmamıştır.
<!-- kaynak: ai/eval/performans.md "Akışlı yanıt ve 110 sn bütçe"; tests/yuk/README.md "İşleme süresi neden hep 160 sn"; ai/eval/report.md (origin/burak/final-rapor) -->

Eşzamanlı kullanımda belirleyici olan kuyrukta beklemedir. 20 kullanıcıyla 30 dakika süren yük testinde API hedefin çok altında yanıt vermiş, hata görülmemiş ve bellek kullanımı en çok %34 olmuştur; ancak tek işçiyle 11 analiz tamamlanmış, bekleyen özgeçmişler bellekte tutulduğu için kuyruk sınırı aşılınca 270 yükleme "kuyruk dolu" yanıtı almıştır. İki işçiyle tamamlanan analiz iki katına çıkmış, fakat iki analiz aynı dil modelini paylaştığı için öneri adımı da bozulmuştur; bu nedenle işçi sayısı bir olarak bırakılmıştır. Sistemin bu donanımdaki kapasitesi saatte yaklaşık 22 analizdir.
<!-- kaynak: tests/yuk/README.md "08.12.2026", "Karar: worker-ai eşzamanlılığı 1 kalır" -->

Ölçülmeyen başlıklar şunlardır: üretim bilgisayarında 110 saniyelik bütçeyle analiz süresi ve analiz başarı oranı, duyurulan saatlerde erişilebilirlik, yük testinin akışlı yanıtla tekrarı, öneri alakalılığı, yedeğin başka bir bilgisayara kurulma süresi (kurtarma tatbikatı karar #37 ile iptal edilmiştir), OWASP ZAP taraması ve macOS'ta kurulum ile otomatik güncelleme.
<!-- kaynak: docs/go-live.md SLO, #20, #28, #29; ai/eval/sizma-testi.md "Kalan"; ai/eval/report.md "Eksikler" -->

## 4.3. İlan ve Kaynak Verisi

İlan ve kaynak havuzunun proje boyunca kayıtlara geçen büyüklükleri Tablo 7'de verilmiştir. Ölçümler farklı veri tabanlarında (geliştirme, üretim ve üretim kopyası) ve farklı tanımlarla (aktif ilan, pasifler dahil bütün ilanlar, pozisyonu belli aktif ilan) yapıldığı için doğrudan toplanamaz.
<!-- kaynak: Tablo 7'deki kaynaklar -->

**Tablo 7. İlan ve kaynak havuzunun gelişimi**

| Tarih | Veri tabanı | İlan | Eğitim kaynağı |
|---|---|---|---|
| 26 Ekim 2026 | Geliştirme | 2.002 aktif; %39,6'sı pozisyonu belli, %88'inde yetkinlik var | — |
| 5 Kasım 2026 | Geliştirme | 2.733 aktif; %40,2'si pozisyonu belli, %90,8'inde yetkinlik var | 1.172 (7 Kasım) |
| 24 Kasım 2026 | Üretim | 3.105 aktif | 1.695 canlı |
| 26 Kasım 2026 | Üretim dökümü | 4.101 | 1.733 |
| 8 Aralık 2026 | Üretim kopyası | 8.056 | 1.804 |
| 20 Aralık 2026 | Üretim | 3.876 aktif ve pozisyonu belli | — |

<!-- kaynak: scraper/README.md "Normalizasyon"; docs/ara-rapor/ara-sinav-raporu.md §4.2, §5.1; docs/go-live.md #16, #18; docs/runbook/operasyon.md "Prova (T-091)"; scraper/taxonomy/README.md "20.12.2026 düzeltmesi" -->

Gece toplaması, bilgisayarın açık olduğu 18–24 Kasım 2026 arasındaki altı günde 42 çalışmada hatasız tamamlanmış, bilgisayarın kapalı kaldığı geceler açılışta telafi edilmiştir. Eğitim kaynağı havuzunda 12 Kasım 2026 itibarıyla 374 yetkinliğin tamamında en az üç kaynak, 230 yetkinlikte en az bir Türkçe kaynak bulunmaktadır; 24 Kasım 2026'daki bağlantı denetiminde ölü bağlantı oranı %0,24'tür (hedef < %2). 20 Aralık 2026'da eklenen 21 yetkinliğin kaynak durumu [DOLDURULACAK: yeni 21 yetkinlikte ≥ 3 kaynak olup olmadığı].
<!-- kaynak: docs/go-live.md #34, #35; docs/gorevler/ataberk.md T-046 -->

Talep istatistikleri pozisyona özgü yetkinlikleri öne çıkarmaktadır. Örneğin 20 Aralık 2026'daki taksonomi güncellemesinde, siber güvenlik ilanlarının %41'inde olay müdahalesi, %31'inde tehdit modelleme, mobil geliştirici ilanlarının %23'ünde MVVM istendiği görülmüştür. Aynı güncelleme yazım kurallarının istatistiği ne kadar etkilediğini de göstermiştir: "ui" yazımı çıkarıldığında arayüz tasarımı yetkinliğinin frontend ilanlarındaki talep oranı %63'ten %21'e düşmüştür. Havuzdaki ilanların tamamı İngilizcedir ve uzaktan çalışma ilanı ağırlıklıdır; oyun geliştirici gibi bazı pozisyonlarda ilan sayısı düşük güven eşiğinin çok altındadır (20 Aralık 2026'da dokuz ilan). Pozisyon başına güncel ilan sayıları ve en çok istenen yetkinlikler [DOLDURULACAK: üretimde python -m collector role-stats --top 1 çıktısından pozisyon, ilan sayısı ve en çok istenen yetkinliğin talep oranı tablosu].
<!-- kaynak: scraper/taxonomy/README.md "20.12.2026 düzeltmesi"; docs/model-card.md "Yanlılık riskleri"; scraper/README.md "Pozisyon-yetkinlik istatistikleri" -->

## 4.4. Testler ve Güvenlik Taramaları

Projede uygulanan testler ve taramalar Tablo 8'de özetlenmiştir. Ana dal korumalıdır: her değişiklik en az bir ekip onayı ve başarılı otomatik denetimler olmadan birleştirilememektedir. 21 Aralık 2026'da ana daldaki sürekli entegrasyon, güvenlik taraması ve dağıtım iş akışları başarıyla tamamlanmıştır.
<!-- kaynak: docs/gorevler/ataberk.md T-006; gh run list --branch main (21.12.2026) -->

**Tablo 8. Testler ve taramalar (21 Aralık 2026)**

| Katman | Araç | Kapsam ve sonuç |
|---|---|---|
| Arka uç | pytest, testcontainers | 301 test; kod kapsamı %97,98 |
| Yapay zekâ modülleri | pytest, golden test | 1.023 test (16'sı ek ortam istediği için varsayılanda atlanır); 10 sentetik özgeçmişle uçtan uca golden test |
| Veri toplama | pytest | 124 test fonksiyonu; kaynaklar uydurma yanıtlarla, ağa çıkmadan denenir |
| Mobil | Node test koşucusu | 22 test |
| Web | eslint, TypeScript, derleme, kontrast denetimi | Temiz; 60 renk çifti AA |
| Erişilebilirlik | axe-core 4.14, WCAG 2.2 AA | Bütün ekranlar ve yasal sayfalar, açık ve koyu tema: ihlal yok |
| Masaüstü | Duman testi | Kurulu uygulama açılıyor |
| Uçtan uca | Playwright, her gece | Kayıt, özgeçmiş yükleme, sonuç, kaynak açma, hesap silme; 13–21 Aralık arasında her gece başarılı |
| Yük | k6 | 20 kullanıcı, 30 dk; API p95 80,5 ms, hata %0 |
| Güvenlik | gitleaks, pip-audit, npm audit, Trivy, Dependabot | Her değişiklikte ve haftalık; kritik veya yüksek açık yok |
| Sızma testi | Elle ve test dosyalarıyla | Sekiz senaryo; üç bulgu düzeltildi |

<!-- kaynak: origin/anil/beta-ekip-ici:docs/kararlar.md #52 (301 test); PR #325 açıklaması ve docs/gorevler/anil.md T-084 (kapsam, web, axe); docs/gorevler/burak.md (origin/burak/final-rapor) T-098 devam notu (1.023); git grep "def test_" scraper (124, ddbca86); mobile/tests/*.test.ts (22); gh run list --workflow e2e.yml; tests/yuk/README.md; docs/go-live.md #8; ai/eval/sizma-testi.md -->

Yapay zekâ ve arka uç testleri kod kapsamı %70'in altına düştüğünde başarısız olacak biçimde ayarlanmıştır. Arka uçta başkasının analizine erişim her analiz ucu için, dosya yükleme sınırları ise boyut, sayfa sayısı, sahte uzantılı dosya ve şifreli PDF örnekleriyle denenmektedir. Uçtan uca test her gece, Docker Compose ile sıfırdan kurulup silinen geçici bir ortamda çalışmaktadır. Masaüstü kurulum dosyası temiz bir Windows makinesinde ve macOS'ta denenmemiş, üretim ortamına karşı yazılan canlı doğrulama betiği (başkasının analizine erişim, kötü dosya seti, giriş sınırı, güvenlik başlıkları) iki test hesabı beklediği için çalıştırılmamıştır.
<!-- kaynak: ai/README.md "Kurulum ve test"; backend/README.md "Test ve kod kalitesi"; docs/gorevler/ataberk.md T-071; docs/go-live.md #28, "Güncelleme (06.12.2026, Anıl)", "Güncelleme (20.12.2026, Anıl)" -->

## 4.5. Yayına Hazırlık

Canlıya çıkış kontrol listesinde 52 madde bulunmakta, altısı ekip kararlarıyla iptal edilmiştir (felaket kurtarma tatbikatı, hata takip servisi, mağaza yayını ve nöbet çizelgesi). Kalan 46 madde 24 Kasım 2026'da üretim ortamına karşı bir kez yürütülmüş ve 12 Aralık 2026'ya kadar güncellenmiştir: 23 madde uygun, 17 madde kısmen uygun, üç madde uygun değil, üç madde ölçülemedi veya zamanı gelmedi. Uygun olmayan iki kritik madde, analiz işçisinin o tarihte üretimde bulunmamasından kaynaklanıyordu; işçi ve özgeçmiş Redis'i daha sonra üretim Compose dosyasına eklenmiştir.
<!-- kaynak: docs/go-live.md "Kuru çalıştırma (24.11.2026, Ataberk, T-091)" özet satırı; CHANGELOG.md #231 -->

Bu tarihten sonraki değişikliklerle hata bildirme kanalı uygun hâle gelmiş, e-posta doğrulama maddesi kabul edilen risk olarak kayda geçmiş (karar #51), yetkinlik çıkarımı hedefi sağlanmış, öneri puanı ise ölçülmemiştir. Web arayüzünün içerik güvenlik politikası başlığı, analiz sonucuna bir işaret ekleyen veri tabanı geçişi ve üretimin güncel ana dala çekilmesi açık işler olarak durmaktadır. Canlıya çıkış kararı toplantısı yapılmamış, v1.0.0 sürüm etiketi atılmamıştır: [DOLDURULACAK: üretimdeki sürüm, v1.0.0 etiketi ve canlıya çıkış tarihi; go-live listesinin son durumu].
<!-- kaynak: docs/go-live.md "Güncelleme (20.12.2026, Anıl)", #26; issue #335; docs/gorevler/anil.md T-092, T-093 -->

## 4.6. Ekip İçi Kabul Testi

Katılımcılı beta yapılmadığı için sürüm, üç ekip üyesinin üretim ortamında yaptığı kabul testiyle denenmiştir. Test 23–24 Aralık 2026 tarihlerine planlanmıştır; senaryolar Bölüm 3.8'de verilmiştir. Sonuçlar: [DOLDURULACAK: denenen platformlar (web, Windows, macOS), kişi başı ve toplam analiz sayısı, analiz başarı oranı (backend/scripts/beta_olcum.py --analiz), açılan "beta" etiketli kayıt sayısı ve önceliklere göre dağılımı, açık kritik hata sayısı, bulunan başlıca hatalar ve düzeltmeleri, çıkış ölçütünün sağlanıp sağlanmadığı].
<!-- kaynak: origin/anil/beta-ekip-ici:docs/kararlar.md #52; issue #336; docs/uat/beta-raporu.md -->

# 5. PROJE YÖNETİMİ

## 5.1. Planlanan ve Gerçekleşen Takvim

Proje, iki haftalık ve pazartesi başlayan yedi sprint olarak planlanmıştır; son sprint canlıya çıkış ve yakın izleme için üç haftalıktır. Başlangıç planında 101 görev ve 842 saatlik iş öngörülmüş, görev durumlarının tek kaynağı olarak her ekip üyesinin depodaki görev dosyası kullanılmıştır. Kararlar numaralandırılarak gerekçeleriyle depoda tutulmuştur; 21 Aralık 2026'daki son karar #52'dir. Depodaki karar tablosunda bu raporda anılan kararların bir kısmı (#30, #45, #47, #48, #51, #52) hâlâ öneri durumunda görünmektedir; rapor, bu kararların uygulandığını gösteren kayıtlara (kod, görev dosyaları ve teslim planı) dayanmaktadır. Sprintlerin planlanan hedefleri ve gerçekleşenler Tablo 9'da verilmiştir.
<!-- kaynak: docs/sprint/sprint-ozetleri.md; docs/ara-rapor/ara-sinav-raporu.md §4.6; docs/kararlar.md #7; origin/anil/beta-ekip-ici:docs/kararlar.md -->

**Tablo 9. Sprintlerin planlanan hedefleri ve gerçekleşenler**

| Sprint ve tarih | Planlanan hedef | Gerçekleşen |
|---|---|---|
| 0: 19 Ekim – 1 Kasım | Depo, ortamlar, şema, model testi, kongre posteri | 21 görevden 20'si; poster hazırlandı; 43 birleşen değişiklik |
| 1: 2–15 Kasım | Kongre, çekirdek hat (PDF'ten yetkinliğe), TÜBİTAK başvurusu | 17 görevin tamamı; kongre sunumu yapıldı; TÜBİTAK dosyası hazırlandı, askıya alındı; 32 değişiklik |
| 2: 16–29 Kasım | Eşleştirme, öneri, sonuç ekranı; uçtan uca demo | 13 görevin tamamı; uçtan uca akışın görevleri bitti; 86 değişiklik |
| 3: 30 Kasım – 13 Aralık | İstemciler, güvenlik, izleme, yedekleme | 15 görevden 13'ü; masaüstü, yasal metinler, izleme ve yedekleme bitti; 61 değişiklik |
| 4: 14–27 Aralık | Test, güvenlik, üretim ortamı; Google Play kapalı testi | 20 Aralık'a kadar 13 görevden 9'u, biri iptal; üretim ortamı, uçtan uca, yük ve sızma testleri bitti; 45 değişiklik |
| 5: 28 Aralık – 10 Ocak | Beta ve kabul testi, hata düzeltme | Katılımcılı beta kaldırıldı; ekip içi kabul testi 23–24 Aralık'a çekildi |
| 6: 11–31 Ocak | Canlıya çıkış (18 Ocak 2027), yakın izleme, final teslimi | Final teslimi 28 Aralık 2026'ya çekildi; sunum yapılmayacak |

<!-- kaynak: docs/sprint/sprint-ozetleri.md; issue #336; origin/anil/beta-ekip-ici:docs/kararlar.md #52; docs/gorevler/ataberk.md T-028 -->

21 Aralık 2026 itibarıyla iptal edilen dört görev (mobil mağaza yayınına bağlı görevler) dışarıda bırakıldığında 97 görevin 76'sı (%78) ve planlanan 819 saatlik işin 642 saati tamamlanmıştır; ara rapor tarihinde bu oran 101 görevde 30 idi. Süren görevler değerlendirme setinin son kontrolü, model değerlendirme raporu, çıkarım performansı, mobil emülatör denemesi, kabul testi ve hata düzeltmeleridir; kod dondurma, canlıya çıkış ve yakın izleme görevleri henüz başlamamıştır.
<!-- kaynak: docs/gorevler/ataberk.md, burak.md, anil.md (Durum ve Efor satırlarının sayımı, 21.12.2026); docs/ara-rapor/ara-sinav-raporu.md Tablo 2 -->

Plandan başlıca sapmalar ve nedenleri şunlardır. Sunucu kiralamak yerine sistemin ekip bilgisayarında çalıştırılmasına karar verilmiştir (karar #30). TÜBİTAK 2209-A başvuru dosyası hazırlanmış, ancak danışman görüşü beklendiği için 5 Kasım 2026'da askıya alınmış ve görev 27 Kasım 2026'da kapatılmıştır; başvurunun sisteme yüklenip yüklenmediği [DOLDURULACAK: başvurunun durumu (Ataberk)]. Ara raporda ertelenen OCR akışı 29 Kasım 2026'da tamamlanmıştır. Elle etiketleme takvime sığmadığı için etiketleme yöntemi değiştirilmiştir (karar #43). Mobil uygulamanın mağazalara çıkmamasına karar verilmiş, Google Play kapalı testi kilometre taşı düşmüştür (karar #46). Yasal metinler hukukçu kontrolü olmadan kesinleşmiş (karar #45), alan adında e-posta kurulmamış ve v1.0'da e-posta gönderilmemesine karar verilmiştir (karar #48, #51). Etik kurul başvurusu yapılmamış (karar #47), katılımcılı beta yerine ekip içi kabul testi yapılmasına karar verilmiştir (karar #52).
<!-- kaynak: docs/kararlar.md #30, #43, #44, #45, #46, #47, #48, #51; origin/anil/beta-ekip-ici:docs/kararlar.md #52; docs/gorevler/ataberk.md T-028 -->

En büyük takvim değişikliği teslim tarihindedir. Plan, canlıya çıkışın 18 Ocak 2027'de yapılmasını ve final raporu ile sunumun Ocak sonunda tamamlanmasını öngörüyordu. Danışmanın duyurusuyla final raporu ve kod teslimi 28 Aralık 2026'ya çekilmiş, sunum kaldırılmıştır. Bunun üzerine bir haftalık bir plan önerilmiştir: onay bekleyen değişikliklerin birleştirilmesi, üretimin güncel ana dala çekilmesi, ekip içi kabul testinin 23–24 Aralık'a alınması, rapor taslağının her üyenin kendi modülünü kontrol etmesiyle tamamlanması ve kodun sırsız bir teslim kopyasının hazırlanması. Kod dondurma, sürüm etiketi ve canlıya çıkış tarihleri [DOLDURULACAK: 28 Aralık sonrası canlıya çıkış ve v1.0.0 kararı].
<!-- kaynak: issue #336; docs/kararlar.md #16; docs/gorevler/burak.md T-098; docs/gorevler/anil.md T-099 -->

## 5.2. Risk Yönetimi

Riskler proje başında olasılık ve etki puanlarıyla bir risk kaydına yazılmış, her biri için önlem, B planı ve erken uyarı göstergesi tanımlanmıştır; kayıtta 18 risk bulunmaktadır. Proje süresince gerçekleşen riskler ve alınan önlemler Tablo 10'da verilmiştir. Bunlardan ikisi (sürekli entegrasyon kotası ve e-posta servisi) başlangıçtaki kayıtta yer almıyordu.
<!-- kaynak: docs/riskler.md -->

**Tablo 10. Gerçekleşen riskler ve alınan önlemler**

| Risk | Gerçekleşen durum | Önlem ve sonuç |
|---|---|---|
| Dil modelinin yavaş çalışması (R-01) | Provada analiz ~160 sn, çıkarım çağrısı zaman aşımına düştü | Akışlı yanıt, 110 sn bütçe, yedek yol; üretimde yeniden ölçüm bekleniyor |
| Sürekli entegrasyon kotası (kayıtta yoktu) | 17 Kasım 2026'da kota doldu, otomatik denetimler durdu | Değişiklik isteğinde yalnızca değişen modüllerin işleri çalıştırıldı; depo 15 Aralık'tan beri herkese açık, denetimler çalışıyor |
| Google Play kapalı test şartı (R-08) | Takvime ve hesap gereksinimine sığmadı | Mobil uygulama mağazaya çıkmıyor (karar #46) |
| Bilgisayarın tek hata noktası olması (R-10) | Yeniden başlatmada gece toplaması kaçtı ve aynı gece iki kez çalıştı; bir dağıtım toplamayı yarıda kesti | Açılışta telafi ve kilit düzeltildi; şifreli yedek ve kurtarma prosedürü; başka bilgisayarda tatbikat yapılmadı (karar #37) |
| Türkçe ilan verisinin yetersizliği (R-11) | Türk iş siteleri izinsiz kullanılamadı, havuz İngilizce | Düşük güven uyarısı; sınırlılık olarak raporlandı |
| Bağımlılık açıkları (R-12) | Yedek imajında 5 kritik, 98 yüksek açık | İmaj yükseltildi; haftalık otomatik tarama |
| Özgeçmişe gömülü talimat (R-13) | Gerçek model talimata kısmen uyup 7 uydurma yetkinlik önerdi | Doğrulama kuralı hepsini attı |
| Elle etiketleme süresi | 26–36 kişi-saatlik iş takvime sığmadı | Claude etiketi ve ekip kontrolü (karar #43) |
| E-posta servisi (kayıtta yoktu) | Ekip yeni hesap açmak istemedi | Doğrulamasız kayıt, şifre sıfırlama kapalı; kabul edilen risk (karar #51) |
| Katılımcı ve etik kurul (TÜBİTAK R7) | Etik kurul başvurusu yapılmadı, katılımcı oturumuna zaman kalmadı | Ekip içi kabul testi (karar #47, #52) |
| Takvim sıkışması (R-07) | Teslim 28 Aralık 2026'ya çekildi | Bir haftalık plan, kabul testi öne alındı (issue #336) |

<!-- kaynak: docs/riskler.md R-01, R-07, R-08, R-10, R-11, R-12, R-13; infra/ci.md "Hangi iş ne zaman"; docs/kararlar.md #37, #43, #46, #47, #48, #51; docs/gorevler/ataberk.md T-075 notları; docs/guvenlik-raporu.md G-1; docs/gorevler/burak.md T-074; gh run list (21.12.2026); issue #336 -->

Kişisel veri sızıntısı (R-05) ve uydurma bağlantı (R-03) riskleri gerçekleşmemiştir; ilki saklamama kuralı, maskeleme ve log maskelemesiyle, ikincisi bağlantıların yalnızca veri tabanından gelmesiyle tasarım aşamasında ele alınmıştır. Bazı riskler ise ekip kararıyla kabul edilmiştir: üretim bilgisayarı kapandığında kimseye otomatik bildirim gitmemekte (karar #32), yakın izleme dönemindeki günlük kontrol tek kişiye bağlı kalmaktadır (karar #41).
<!-- kaynak: docs/riskler.md R-03, R-05; docs/kararlar.md #32, #41 -->

## 5.3. İş Bölümü

İş bölümü proje başında modül sahipliğine göre yapılmıştır: Ataberk Çakır veri toplama, veri tabanı ve altyapıdan, Burak Doğan yapay zekâ modülleri ve mobil uygulamadan, Anıl Akyıl arka uç, web ve masaüstü arayüzü ile proje yönetiminden sorumludur. Herkes kendi klasöründe çalışmış, her değişiklik ayrı bir dalda geliştirilip en az bir ekip üyesinin onayıyla ana dala birleştirilmiş, modüller arası veri biçimleri üç kişinin onayıyla değişebilen ortak sözleşmelere bağlanmıştır. Üyelerin ilerlemesi ve katkıları Tablo 11'de verilmiştir.
<!-- kaynak: docs/kararlar.md #4, #5, #6; README.md "Klasörler" -->

**Tablo 11. Sorumluluk alanları ve katkılar (21 Aralık 2026)**

| Üye | Sorumluluk | Biten görev | Biten iş (saat) | Birleşen değişiklik | Commit |
|---|---|---|---|---|---|
| Ataberk Çakır | Veri toplama, veri tabanı, altyapı | 33 / 36 | 259 / 279 | 94 | 180 |
| Burak Doğan | Yapay zekâ modülleri, mobil | 18 / 27 | 159 / 254 | 67 | 151 |
| Anıl Akyıl | Arka uç, web ve masaüstü, proje yönetimi | 25 / 34 | 224 / 286 | 93 | 170 |
| Dependabot | Bağımlılık güncellemeleri | — | — | 27 | 27 |
| Toplam | | 76 / 97 | 642 / 819 | 281 | 528 |

<!-- kaynak: docs/gorevler/*.md (iptal edilenler hariç, 21.12.2026); gh pr list --state merged (base main, 21.12.2026); git shortlog -sn --no-merges origin/main (ddbca86) -->

Tablodaki birleşen değişiklik sayıları ana dala birleşen değişiklik isteklerini, commit sayıları ana daldaki birleştirme dışı commit'leri göstermektedir. Ortak işler de üyelere dağıtılmıştır: güvenlik incelemesi Ataberk Çakır'ın sorumluluğunda üç üyeyle, KVKK metinleri Burak Doğan ve Anıl Akyıl tarafından, kongre posteri ve sunumu ile TÜBİTAK başvurusu ekipçe hazırlanmıştır.
<!-- kaynak: docs/mimari.md "Sorumluluk matrisi (RACI)" -->

## 5.4. Kullanılan Olanaklar

Üretim ortamı bir ekip üyesinin bilgisayarında (i7-9750H, 6 çekirdek, 32 GB bellek, GTX 1650 4 GB, Windows 10 Pro) çalışmıştır. Geliştirme ve değerlendirme ekip üyelerinin kendi bilgisayarlarında yapılmış, yapay zekâ ölçümleri RTX 4060 8 GB grafik işlemcili bir dizüstü bilgisayarda alınmıştır. Yazılımların tamamı açık kaynaktır; dil modeli, isim varlığı tanıma ve vektör modelleri yerel olarak çalışmaktadır. Ücretsiz katmanlarla Cloudflare (alan adı yönetimi, tünel, statik sayfa barındırma, yönetim paneli erişim denetimi), GitHub (sürüm kontrolü, sürekli entegrasyon, imaj deposu, bağımlılık uyarıları), Backblaze B2 (şifreli yedek) ve YouTube Data API (eğitim kaynakları) kullanılmıştır. Geliştirmede Claude yapay zekâ aracından yararlanılmıştır (Bölüm 3.9). Proje boyunca danışman görüşmelerinden yararlanılmış, poster üniversite aracılığıyla basılmıştır.
<!-- kaynak: docs/mimari.md "Teknoloji kararları"; ai/eval/report.md "Kurulum"; docs/riskler.md "Bütçe"; docs/kararlar.md #30, #33; docs/gorevler/anil.md T-025, T-026 -->

# 6. YAYGIN ETKİ

TÜBİTAK 2209-A başvuru taslağındaki yaygın etki hedefleri, proje dönemini sistemin ilk sürümünden sonraki 12 aya yerleştiren bir planla yazılmıştı; bu nedenle hedeflerin bir kısmı bitirme projesinin süresini aşmaktadır. Hedefler ve 21 Aralık 2026 itibarıyla durumları Tablo 12'de verilmiştir.
<!-- kaynak: docs/tubitak/2209a-basvuru-taslagi.md §4, A2; docs/kararlar.md #22 -->

**Tablo 12. Yaygın etki hedefleri ve durumu**

| Kategori | Hedef | Durum |
|---|---|---|
| Bilimsel | En az bir ulusal hakemli bildiri | Yapılmadı; proje 20. Bilişim Kongresi'nde poster ve sunumla tanıtıldı |
| Veri ve yöntem | Taksonomi, etiketleme kılavuzu ve sentetik setin açık lisansla paylaşılması | Depo herkese açık; 395 yetkinlik, kılavuz ve 50 sentetik özgeçmiş depoda; lisans dosyası eklenmedi |
| Toplumsal | Öğrencilerin ücretsiz kullanabileceği web, masaüstü ve mobil uygulama | Web ve Windows masaüstü yayında; mobil mağazada değil |
| Eğitim ve kurum | Kariyer merkezi için pozisyon bazlı talep raporu | Yapılmadı; veri ve istatistik altyapısı hazır |
| Teknolojik | Kişisel veriyi dışarı göndermeyen yerel model mimarisi; dış yapay zekâ maliyeti 0 TL | Sağlandı; işlemcide süre hedefi üretimde ölçülmedi |
| Ekonomik | Ücretli danışmanlığa ücretsiz alternatif; düşük işletme maliyeti | Sunucu kirası yok; yıllık gider alan adı (560 TL) |
| Yeni proje | Sonuçlara dayanan yeni sürüm ve proje önerisi | v1.1 aday listesi hazırlandı |

<!-- kaynak: docs/tubitak/2209a-basvuru-taslagi.md §4; docs/gorevler/anil.md T-025, T-027; docs/kararlar.md #36 ("Repoda lisans ... yok"), #46, #48; git ls-files (lisans dosyası yok, ddbca86); docs/riskler.md "Bütçe"; docs/surum/v1.1-adaylari.md -->

Projenin en somut yaygın etkisi, kişisel veri içeren belgelerin dış servislere gönderilmeden, öğrenci bütçesine uygun bir donanımda yerel dil modeliyle işlenebildiğini çalışan bir sistemle göstermesidir. İki dilli taksonomi, etiketleme kılavuzu, sentetik değerlendirme seti ve ölçüm betikleri herkese açık depoda bulunmakta; bir lisans eklendiğinde başka çalışmalarda yeniden kullanılabilecek durumdadır. Sistem bir eleme aracı değil, öğrencinin kendi gelişimini planlamasına yardım eden bir araç olarak tasarlanmıştır; sonuç ekranındaki sorumluluk reddi, puanın işe alınma olasılığını göstermediğini açıkça belirtmektedir.
<!-- kaynak: docs/model-card.md "Ne yapar, ne yapmaz", "Kullanıcıya gösterilecek sorumluluk reddi"; docs/kararlar.md #48 -->

# 7. BÜTÇE

Bütçe üç belgede planlanmıştır: fizibilite raporundaki prototip bütçesi, TÜBİTAK 2209-A başvuru taslağındaki 12 aylık bütçe ve sunucu kiralanmama kararından sonra güncellenen proje bütçesi. Planlanan ve gerçekleşen tutarlar Tablo 13'te verilmiştir.
<!-- kaynak: docs/fizibilite-raporu.md §7.1; docs/tubitak/2209a-basvuru-taslagi.md §7; docs/riskler.md "Bütçe" -->

**Tablo 13. Planlanan ve gerçekleşen bütçe (TL)**

| Kalem | Fizibilite | TÜBİTAK taslağı | Güncel plan | Gerçekleşen |
|---|---|---|---|---|
| Sanal sunucu | 4.200 | 8.400 | 0 | 0 |
| Mobil mağaza lisansları | 4.500 | — | 4.500 | 0 |
| Alan adı ve SSL | 800 | 800 | 560 | 560 |
| Şifreli yedek depolama | — | 1.200 | 0 | [DOLDURULACAK: B2 faturası] |
| Saatlik grafik işlemcili sunucu | — | 1.500 | — | 0 |
| Dış yapay zekâ API'si | 0 | — | 0 | 0 |
| Toplam | 9.500 | 11.900 | 5.060 | 560 |

<!-- kaynak: docs/fizibilite-raporu.md Tablo "Maliyet"; docs/tubitak/2209a-basvuru-taslagi.md §7; docs/riskler.md "Bütçe"; docs/kararlar.md #1, #30, #46 -->

Gerçekleşen tek harcama, 6 Kasım 2026'da Cloudflare Registrar'dan 560 TL'ye alınan cvnebakalim.com alan adıdır; fizibilite raporunda bu kalem için 800 TL ayrılmıştı. Sunucu kiralanmadığı için 4.200 TL harcanmamış, mobil uygulama mağazalara çıkmadığı için güncel plandaki 4.500 TL'lik mağaza kalemi de kullanılmamıştır (güncel plan tablosu bu karardan sonra güncellenmemiştir). SSL sertifikası, tünel, statik sayfa barındırma, sürekli entegrasyon ve izleme ücretsiz katmanlarla karşılanmıştır. Yedeklerin Backblaze B2'nin ücretsiz katmanına sığacağı varsayılmıştır; aşılırsa aylık yaklaşık 100 TL öngörülmüştür [DOLDURULACAK: B2 için ödeme yapılıp yapılmadığı]. Üretim bilgisayarının elektrik ve internet gideri ekip tarafından karşılanmış ve bütçeye yazılmamıştır. Kod imzalama sertifikası ve Apple geliştirici hesabı bütçeye alınmamıştır. TÜBİTAK başvurusu askıya alındığı için o bütçeden destek kullanılmamıştır.
<!-- kaynak: docs/riskler.md "Bütçe"; docs/gorevler/ataberk.md T-010; docs/gorevler/anil.md T-059; docs/kararlar.md #3, #30, #46; docs/gorevler/ataberk.md T-028 -->

# 8. SONUÇ, SINIRLILIKLAR VE ÖNERİLER

Bu çalışmanın amacı, öğrencinin özgeçmişini güncel iş ilanlarıyla karşılaştırarak eksik yetkinlikleri gösteren ve doğrulanmış kaynaklara yönlendiren, kişisel veriyi koruyan bir sistem geliştirmektir. Bu amaçla kullanım koşullarına uygun altı kaynaktan her gece ilan toplayan bir veri hattı, 395 yetkinlikli iki dilli bir taksonomi, pozisyon bazlı talep istatistikleri, metin çıkarma, optik karakter tanıma, kişisel veri maskeleme, yetkinlik çıkarımı, eşleştirme ve kaynak önerisinden oluşan bir analiz hattı, kuyruklu bir arka uç ile web, masaüstü ve mobil istemciler geliştirilmiş; sistem ekip bilgisayarında, port açmadan, izleme ve şifreli yedeklemeyle birlikte yayına alınmıştır. Proje sonunda ana dalda, testler ve yapılandırma dosyaları dahil yaklaşık 49 bin satır kod bulunmaktadır (Ek A).
<!-- kaynak: Bölüm 3; Ek A (git ls-files, ddbca86) -->

Değerlendirme sonuçları, yerel olarak çalışan 8 milyar parametreli bir dil modelinin sözlük tabanlı çıkarım ve taksonomi doğrulamasıyla birleştirildiğinde 50 sentetik özgeçmişte F1 0,93 ile hedefin (0,80) üzerinde yetkinlik çıkarımı yapabildiğini, Türkçe ve İngilizce özgeçmişler arasında belirgin fark olmadığını göstermektedir. Kişisel veriler dil modeline gitmeden maskelenmiş, değerlendirme setinde maskelemeden sonra açıkta kalan ad ve iletişim bilgisi bulunmamış, öneri bağlantıları yalnızca doğrulanmış kaynak havuzundan alındığı için uydurma bağlantı üretilmemiştir. Böylece kişisel veriyi dışarı göndermeden ve dış bir yapay zekâ servisine bağlı kalmadan özgeçmiş analizi yapılabildiği gösterilmiştir. Seviye tahmininin dil modelinden alınması yetersiz kalmış (%36), süre ve yer kodla hesaplandığında %89'a çıkmıştır; bu bulgu, küçük dil modellerinin metinden çıkarımda güçlü, sayısal kurallarda zayıf olduğunu ve böyle adımların kodla yapılmasının daha güvenilir olduğunu göstermektedir. Ara rapordaki ön bulgulara göre en önemli fark, doğruluk iddiasının artık etiketli bir setle ölçülmüş olmasıdır; Zhang vd. (2022) ve Khaouja vd. (2021) ilan tarafına odaklanırken bu çalışma çıktıyı öğrencinin gelişimine yönelik bir öneriye dönüştürmüş ve Türkçe özgeçmişleri kapsamıştır.
<!-- kaynak: Bölüm 4.1; ai/eval/report.md -->

Çalışmanın başlıca sınırlılıkları şunlardır:

• Değerlendirme seti sentetiktir; özgeçmiş metinleri ve gold etiketlerin büyük kısmı aynı yapay zekâ aracıyla üretilmiş, 50 özgeçmişin yalnızca sekizi insan kontrolünden geçmiştir. Taksonomi ve kurallar aynı setteki hatalara bakılarak iyileştirildiği için ölçülen F1 iyimserdir; gerçek özgeçmişlerle ölçüm yapılmamıştır.

• Öneri alakalılığı, üretim bilgisayarındaki analiz süresi ve analiz başarı oranı ölçülmemiştir. Üretim donanımında dil modeli yanıtının bir kısmı süre sınırına takılabilmekte, bu durumda sonuç kısmen sözlükle üretilmektedir.

• Kullanılabilirlik dış kullanıcılarla ölçülmemiş, SUS çalışması yapılmamıştır; sistemi yalnızca ekip denemiştir.

• İlanlar uzaktan çalışma sitelerinden ve İngilizcedir; Türkiye'deki iş piyasasının talebini eksik temsil edebilir. Bazı pozisyonlarda ilan sayısı düşük güven eşiğinin altındadır.

• v1.0'da e-posta gönderilmemektedir: e-posta adresinin sahipliği doğrulanmamakta, şifresini unutan kullanıcı hesabına erişememektedir.

• Sistem bir ekip bilgisayarında çalıştığı için 7/24 erişilebilir değildir; analizler sırayla yürütüldüğünden eşzamanlı kullanımda bekleme uzamaktadır.

• Masaüstü kurulum dosyaları imzasızdır ve işletim sistemleri uyarı göstermektedir; macOS'ta kurulum ve otomatik güncelleme denenmemiştir. Mobil uygulama mağazalarda yayımlanmamıştır.

• Yasal metinler hukukçu kontrolünden geçmemiştir.

<!-- kaynak: docs/model-card.md "Bilinen sınırlılıklar", "Yanlılık riskleri"; docs/surum/v1.0.0.md (origin/anil/surum-notu-2112) "Bilinen sınırlamalar"; docs/kararlar.md #30, #43, #45, #46, #51; origin/anil/beta-ekip-ici:docs/kararlar.md #52 -->

Bu sınırlılıklara göre öneriler şunlardır: gerçek özgeçmişlerle, kullanıcının açık izni ve etik kurul onayıyla değerlendirme ve SUS çalışması yapılması; öneri alakalılığının üç değerlendiriciyle ölçülmesi; Türk iş ilanı kaynaklarından yazılı izin alınması; dil modelinin tamamının grafik belleğine sığacağı bir donanıma veya daha küçük bir modele geçilmesi; e-posta servisinin bağlanması (arka uç desteği hazırdır). Sonraki sürüm için ekip bir aday listesi hazırlamıştır: iOS sürümü, LinkedIn PDF dışa aktarımının özgeçmiş olarak içe aktarılması, mülakat hazırlığı, öğrenme ilerleme takibi, akademik transkript analizi, kullanıcının çıkarılan yetkinlikleri elle düzeltebildiği ekran, mobil uygulamanın mağaza sürümü ve masaüstü uygulamasının kod imzalaması. Listenin kapsamı retrospektif toplantısında ekipçe seçilecektir.
<!-- kaynak: docs/surum/v1.1-adaylari.md; docs/kararlar.md #51; ai/eval/report.md "Eksikler"; docs/ara-rapor/ara-sinav-raporu.md §7 -->

# KAYNAKLAR

<!-- Ara rapor kaynakları ve yapay zekâ kaynakları (origin/burak/final-rapor, künyeler 15.12.2026'da yayıncı kayıtlarından teyit edilmiş) birleştirildi; APA 7, alfabetik, kılavuz md. 2.13 gereği "&". -->

Akdeniz, T. (2023). *bert-base-turkish-cased-ner* [Model]. Hugging Face. Erişim adresi: https://doi.org/10.57967/hf/0949.

Avrupa Komisyonu. (t.y.). *ESCO: European skills, competences, qualifications and occupations* (v1.2.1). Erişim adresi: https://esco.ec.europa.eu. Erişim tarihi: 26 Ekim 2026.

Broder, A. Z. (1997). On the resemblance and containment of documents. *Proceedings. Compression and Complexity of SEQUENCES 1997* içinde (ss. 21-29). Los Alamitos, CA: IEEE Computer Society. Erişim adresi: https://doi.org/10.1109/SEQUEN.1997.666900.

Grattafiori, A., Dubey, A., Jauhri, A., Pandey, A., Kadian, A., Al-Dahle, A. vd. (2024). The Llama 3 herd of models (arXiv:2407.21783). *arXiv*. Erişim adresi: https://doi.org/10.48550/arXiv.2407.21783.

Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A. & Fung, P. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys*, 55(12), 1-38. Erişim adresi: https://doi.org/10.1145/3571730.

Khaouja, I., Kassou, I. & Ghogho, M. (2021). A survey on skill identification from online job ads. *IEEE Access*, 9, 118134-118153. Erişim adresi: https://doi.org/10.1109/ACCESS.2021.3106120.

Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S. & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in Neural Information Processing Systems*, 33, 9459-9474. Erişim adresi: https://doi.org/10.48550/arXiv.2005.11401.

Malkov, Y. A. & Yashunin, D. A. (2020). Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824-836. Erişim adresi: https://doi.org/10.1109/TPAMI.2018.2889473.

Reimers, N. & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)* içinde (ss. 3982-3992). Erişim adresi: https://doi.org/10.18653/v1/D19-1410.

Reimers, N. & Gurevych, I. (2020). Making monolingual sentence embeddings multilingual using knowledge distillation. *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)* içinde (ss. 4512-4525). Erişim adresi: https://doi.org/10.18653/v1/2020.emnlp-main.365.

Schweter, S. (2020). *BERTurk - BERT models for Turkish* (Sürüm 1.0.0) [Yazılım]. Zenodo. Erişim adresi: https://doi.org/10.5281/zenodo.3770924.

Smith, R. (2007). An overview of the Tesseract OCR engine. *Ninth International Conference on Document Analysis and Recognition (ICDAR 2007)* içinde (Cilt 2, ss. 629-633). IEEE. Erişim adresi: https://doi.org/10.1109/ICDAR.2007.4376991.

Vidros, S., Kolias, C., Kambourakis, G. & Akoglu, L. (2017). Automatic detection of online recruitment frauds: Characteristics, methods, and a public dataset. *Future Internet*, 9(1), 6. Erişim adresi: https://doi.org/10.3390/fi9010006.

Wang, L., Yang, N., Huang, X., Yang, L., Majumder, R. & Wei, F. (2024). Multilingual E5 text embeddings: A technical report (arXiv:2402.05672). *arXiv*. Erişim adresi: https://doi.org/10.48550/arXiv.2402.05672.

Zhang, M., Jensen, K. N., Sonniks, S. D. & Plank, B. (2022). SkillSpan: Hard and soft skill extraction from English job postings. *Proceedings of the 2022 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies* içinde (ss. 4962-4984). Erişim adresi: https://doi.org/10.18653/v1/2022.naacl-main.366.

# EKLER

## Ek A. Kaynak Kodu

Projenin bütün kaynak kodu, belgeleri, değerlendirme seti ve testleri tek bir Git deposunda tutulmaktadır (github.com/AtaberkCakir2/Cv-ne-bakal-m-, 15 Aralık 2026'dan beri herkese açık). Bu ekteki sayılar 21 Aralık 2026 tarihli ana dal commit'ine (ddbca86) aittir; depoda 828 dosya izlenmektedir. Kodun tamamı teslim kopyası olarak CD veya USB bellekte verilmiştir: [DOLDURULACAK: teslim kopyasının commit kimliği, klasör adı ve ortam]. Teslim kopyasında parola ve anahtar içeren .env dosyaları bulunmamaktadır; bunların şablonları .env.example dosyalarındadır.
<!-- kaynak: docs/kararlar.md #48; git ls-files (ddbca86); issue #336 ("sırsız" teslim kopyası) -->

Depo klasörleri ve kod satırı sayıları Tablo 14'te verilmiştir. Sayımda git ls-files çıktısındaki kod ve yapılandırma dosyalarının satırları (boş satır ve yorumlar dahil) sayılmış; Markdown belgeleri, JSON ve CSV veri dosyaları, paket kilit dosyaları, 50 sentetik özgeçmiş PDF'i ve görseller sayılmamıştır. Test dizinlerindeki ve adı test ile başlayan dosyalar test kodu olarak ayrılmıştır.

**Tablo 14. Depo klasörleri ve kod satırı sayıları**

| Klasör | İçerik | Sahibi | Uygulama | Test | Başlıca diller |
|---|---|---|---|---|---|
| ai | Analiz hattı, değerlendirme seti ve betikleri | Burak Doğan | 7.945 | 6.039 | Python |
| backend | API, veri tabanı modelleri, yönetim paneli | Anıl Akyıl (modeller ve panel: Ataberk Çakır) | 7.405 | 4.672 | Python |
| web | Web arayüzü, Electron uygulaması, yasal sayfalar | Anıl Akyıl | 6.944 | 51 | TypeScript, JavaScript, CSS |
| mobile | React Native uygulaması | Burak Doğan | 4.775 | 333 | TypeScript |
| scraper | İlan toplama, normalizasyon, taksonomi | Ataberk Çakır | 3.323 | 2.392 | Python |
| infra | Üretim ortamı, izleme, yedekleme, tanıtım sayfası | Ataberk Çakır | 2.138 | — | YAML, Shell, HTML |
| docs | Rapor ve başvuru üretim betikleri | Ortak | 1.349 | — | Python, HTML |
| .github | Sürekli entegrasyon ve dağıtım iş akışları | Ataberk Çakır | 762 | — | YAML |
| tests | Uçtan uca ve yük testleri | Ataberk Çakır | — | 611 | TypeScript, JavaScript, Shell |
| Kök | Docker Compose ve Makefile | Ataberk Çakır | 314 | — | YAML, Makefile |
| contracts | Modüller arası veri sözleşmeleri | Ortak | — | — | JSON (sayılmadı) |
| Toplam | | | 34.955 | 14.098 | |

<!-- kaynak: git ls-files + satır sayımı (ddbca86, 21.12.2026); README.md "Klasörler"; CLAUDE.md klasör sahipliği -->

Dillere göre dağılım Python 32.060, TypeScript 10.587, YAML 1.626, HTML 1.284, JavaScript 1.073, Shell 778, CSS 759 ve diğerleri (Dockerfile, TOML, Makefile, SQL ve yapılandırma dosyaları) 886 satırdır; toplam 49.053 satırdır. Ana dala birleşen 281 değişiklik isteğinin 254'ü ekip üyelerine, 27'si bağımlılık güncellemelerine aittir. Değişiklik günlüğünde, bağımlılık güncellemeleri dışarıda bırakılarak 103 yeni özellik, 51 hata düzeltmesi, 10 test, altı sürekli entegrasyon ve altyapı, 20 bakım ve 63 belge değişikliği listelenmiştir.
<!-- kaynak: satır sayımı (ddbca86); gh pr list --state merged (21.12.2026); CHANGELOG.md (origin/anil/changelog-2112) -->

Modüllerin ana dosyaları ve görevleri Tablo 15'te verilmiştir.

**Tablo 15. Modüllerin ana dosyaları ve görevleri**

| Dosya veya klasör | Görevi |
|---|---|
| backend/app/main.py | Uygulamanın kurulumu: ara katmanlar, hata işleyiciler, yönlendiriciler |
| backend/app/api/routers/ | Kimlik doğrulama, kullanıcı, analiz, katalog ve sağlık uçları |
| backend/app/services/ | Analiz oluşturma, kuyruk, özgeçmişin bellekte geçici tutulması, sonuç önbelleği, yapay zekâ hattına bağlantı, kimlik doğrulama ve kullanıcı işlemleri |
| backend/app/core/ | Ayarlar, belirteç ve parola özeti, istek ve yükleme sınırları, JSON log, RFC 7807 hataları |
| backend/app/worker/ | Celery analiz işçisi |
| backend/app/db/ | 17 tablonun modelleri, dört Alembic geçişi, varlık ilişki diyagramı |
| backend/app/admin/ | SQLAdmin yönetim paneli |
| backend/scripts/ | Saklama süresi dolan verilerin silinmesi, kabul testi ölçümü, canlı doğrulama, OpenAPI dışa aktarımı, test kullanıcısı |
| ai/pipeline/analyze.py | Analiz zinciri, süre bütçesi ve yedek yollar |
| ai/parsing/, ai/ocr/ | PDF metin çıkarma, çok sütun düzeni, Tesseract OCR |
| ai/pii/ | Kişisel veri maskeleme: kurallar, ad sözlüğü, BERTurk NER |
| ai/extraction/ | Sözlük eşleyicisi, dil modeli çıkarımı, seviye kuralı, gömülü talimat koruması |
| ai/matching/, ai/embedding/ | Uyum puanı, eksik yetkinlikler, vektör gösterimleri |
| ai/recommendation/, ai/prompts/ | Kaynak önerisi, sürümlü istemler |
| ai/eval/ | Sentetik set, gold etiketler, ölçüm betikleri, değerlendirme raporları |
| ai/Dockerfile | Analiz işçisi imajı; modeller imaja gömülü, işçi ağdan model indirmez |
| scraper/collector/sources/ | Sekiz ilan kaynağının bağdaştırıcıları |
| scraper/collector/nightly.py, tasks.py | Gece toplama zinciri, zamanlayıcı, açılışta telafi |
| scraper/etl/ | Pozisyon atama, yetkinlik etiketleme, benzer ilan ayıklama, talep istatistiği |
| scraper/taxonomy/ | Yetkinlik ve pozisyon listeleri |
| web/src/pages/, web/src/analysis/ | Web ekranları ve sonuç panosu |
| web/src/auth/, web/src/api/ | Oturum, belirteç yenileme, tipli API istemcisi |
| web/src/ui/ | Tasarım sistemi: renkler, tipografi, bileşenler, temalar |
| web/desktop/main.cjs | Electron ana süreci |
| web/yasal-site/ | Yasal sayfaların statik derlenmesi |
| mobile/src/ | Mobil ekranlar, oturum ve API istemcisi |
| infra/pc/ | Üretim Compose dosyası, dağıtım betiği, veri tabanı rolleri |
| infra/monitoring/, infra/backup/, infra/landing/ | İzleme, yedekleme, tanıtım sayfası |
| tests/e2e/, tests/yuk/ | Playwright kritik akış testi, k6 yük testi |
| .github/workflows/ | Sürekli entegrasyon, güvenlik taraması, uçtan uca test, dağıtım ve masaüstü derleme |
| contracts/ | Analiz sonucu ve ilan şemaları, API sözleşmesi |

<!-- kaynak: git ls-files (ddbca86); backend/README.md "Yapı"; ai/README.md "Modüller"; scraper/README.md; web/README.md; mobile/README.md; infra/ci.md -->

Yerel kurulum için Git, Docker Desktop, Python 3.12, Node.js ve make gerekmektedir. Depo klonlandıktan sonra .env.example dosyası .env olarak kopyalanıp veri tabanı parolası belirlenir; make up komutu PostgreSQL, Redis ve Ollama'yı başlatır, make model dil modelini indirir (yaklaşık 5 GB, bir kez). Arka uç backend klasöründe bağımlılıklar kurulduktan sonra uvicorn ile, web arayüzü web klasöründe npm ci ve npm run dev ile, mobil uygulama mobile klasöründe npm start ile çalıştırılır. Her modülün testleri kendi klasöründe pytest veya npm test ile çalışır; uçtan uca test ortamı tests/e2e/ortam.sh betiğiyle kurulup kaldırılır. Üretim dağıtımı sürüm etiketiyle infra/pc/deploy.sh betiği kullanılarak yapılır. Ayrıntılı yönergeler kök README.md, modül README dosyaları, infra/pc/deploy.md ve docs/runbook/operasyon.md belgelerindedir.
<!-- kaynak: README.md "Kurulum"; backend/README.md; web/README.md; mobile/README.md; tests/e2e/README.md; docs/gorevler/ataberk.md T-036 -->

## Ek B. API Uç Noktaları

API'nin bütün yolları /api/v1 önekiyle başlamaktadır. Kimlik gerektiren uçlara erişim belirteci "Authorization: Bearer" başlığıyla gönderilir. Hatalar RFC 7807 biçimindedir; sağlık ucu dışındaki her uç istek sınırı aşıldığında 429 ve bekleme süresi döndürür. Tam tanım depodaki docs/api/openapi.json dosyasındadır. Uç noktalar Tablo 16'da listelenmiştir.
<!-- kaynak: docs/api/openapi.json; docs/api/README.md -->

**Tablo 16. API uç noktaları**

| Metot | Yol | Açıklama | Kimlik |
|---|---|---|---|
| GET | /health | Canlılık | Hayır |
| GET | /health/ready | Hazırlık: veri tabanı, Redis, Ollama | Hayır |
| POST | /auth/register | Kayıt ve KVKK onayları | Hayır |
| POST | /auth/login | Giriş; erişim ve yenileme belirteci | Hayır |
| POST | /auth/refresh | Belirteç yenileme (her kullanımda değişir) | Hayır |
| POST | /auth/logout | Çıkış, yenileme belirtecinin iptali | Hayır |
| POST | /auth/verify-email | E-posta doğrulama | Hayır |
| POST | /auth/forgot-password | Şifre sıfırlama e-postası (v1.0'da 503) | Hayır |
| POST | /auth/reset-password | Yeni şifre belirleme | Hayır |
| GET | /users/me | Profil | Evet |
| PATCH | /users/me | Profil ve hedef pozisyon güncelleme | Evet |
| DELETE | /users/me | Hesabın anında ve kalıcı silinmesi | Evet |
| GET | /users/me/consents | Sürümlü onay kayıtları | Evet |
| POST | /users/me/consents | Metnin yeni sürümünü onaylama | Evet |
| DELETE | /users/me/consents/{consent_type} | Açık rızayı geri alma | Evet |
| GET | /users/me/export | Verilerin JSON olarak indirilmesi | Evet |
| GET | /analyses | Geçmiş analizler | Evet |
| POST | /analyses | Özgeçmiş yükleme ve analiz başlatma | Evet |
| GET | /analyses/{analysis_id} | Analiz durumu ve sonucu | Evet |
| DELETE | /analyses/{analysis_id} | Analizin silinmesi | Evet |
| POST | /analyses/{analysis_id}/feedback | 1–5 yıldız ve yorum | Evet |
| GET | /roles | Hedef pozisyonlar | Hayır |
| GET | /roles/{slug}/skills | Pozisyonun en çok istenen yetkinlikleri | Hayır |
| GET | /skills/{slug}/resources | Yetkinlik için eğitim kaynakları | Hayır |

<!-- kaynak: docs/api/openapi.json (paths, summary, security); docs/kararlar.md #49, #51 -->

Bunlara ek olarak /admin yolunda, yalnızca yönetici rolüne açık ve Cloudflare Access ile korunan SQLAdmin yönetim paneli bulunmaktadır. Sözleşmede yer alıp uygulanmayan iki uç (ilerleme için SSE ve yetkinlik arama) sonraki sürümün aday listesine alınmıştır.
<!-- kaynak: docs/kararlar.md #33; docs/surum/v1.1-adaylari.md §3 -->

## Ek C. Ekran Listesi

Sistemin ekranları Tablo 17'de listelenmiştir. Ekran görüntüleri sentetik bir özgeçmiş ve test hesabıyla, açık temada alınacaktır; gerçek kişi verisi kullanılmayacaktır.
<!-- kaynak: web/src/routes.tsx; mobile/src/screens/; web/yasal-site/build.mjs; infra/landing/; docs/kararlar.md #33 -->

<!-- Ara rapordaki giriş ekranı görüntüsü (docs/ara-rapor/img/sekil5.png) arayüz değişmediyse yeniden kullanılabilir; değiştiyse yenisi alınmalı. -->

**Tablo 17. Ekranlar**

| İstemci | Ekran | Yol | Görsel |
|---|---|---|---|
| Web | Ana sayfa | / | [GÖRSEL: web-ana-sayfa.png] |
| Web | Giriş | /giris | [GÖRSEL: web-giris.png] |
| Web | Kayıt ve KVKK onayları | /kayit | [GÖRSEL: web-kayit.png] |
| Web | Özgeçmiş yükleme ve pozisyon seçimi | /yukle | [GÖRSEL: web-yukle.png] |
| Web | Analiz bekleme | /analiz/:id | [GÖRSEL: web-bekleme.png] |
| Web | Sonuç panosu | /analiz/:id | [GÖRSEL: web-sonuc.png] |
| Web | Kaynak ayrıntısı penceresi | /analiz/:id | [GÖRSEL: web-kaynak.png] |
| Web | Geçmiş analizler | /gecmis | [GÖRSEL: web-gecmis.png] |
| Web | Profil: veriler, onaylar, hesap silme | /profil | [GÖRSEL: web-profil.png] |
| Web | Şifremi unuttum (v1.0'da kullanılamıyor) | /sifremi-unuttum | [GÖRSEL: web-sifre.png] |
| Web | Bulunamadı | diğer yollar | [GÖRSEL: web-404.png] |
| Masaüstü | Windows kurulum sihirbazı | — | [GÖRSEL: masaustu-kurulum.png] |
| Masaüstü | Uygulama penceresi (web ekranlarıyla aynı) | app://careerai | [GÖRSEL: masaustu-pencere.png] |
| Mobil | Giriş | LoginScreen | [GÖRSEL: mobil-giris.png] |
| Mobil | Kayıt | RegisterScreen | [GÖRSEL: mobil-kayit.png] |
| Mobil | Özgeçmiş yükleme | UploadScreen | [GÖRSEL: mobil-yukle.png] |
| Mobil | Analiz bekleme ve sonuç | AnalysisScreen | [GÖRSEL: mobil-sonuc.png] |
| Mobil | Kaynak ayrıntısı | ResourceScreen | [GÖRSEL: mobil-kaynak.png] |
| Mobil | Geçmiş | HistoryScreen | [GÖRSEL: mobil-gecmis.png] |
| Mobil | Profil ve hesap silme | ProfileScreen | [GÖRSEL: mobil-profil.png] |
| Statik site | Tanıtım sayfası | cvnebakalim.com | [GÖRSEL: site-tanitim.png] |
| Statik site | Aydınlatma metni, gizlilik, kullanım koşulları, hesap silme | /aydinlatma/ ve diğerleri | [GÖRSEL: site-yasal.png] |
| Statik site | Masaüstü kurulum rehberi | /kurulum/ | [GÖRSEL: site-kurulum.png] |
| Yönetim | Yönetim paneli | /admin | [GÖRSEL: yonetim-paneli.png] |
| Yönetim | İzleme panosu (Grafana, yalnızca yerel) | 127.0.0.1:3000 | [GÖRSEL: grafana.png] |

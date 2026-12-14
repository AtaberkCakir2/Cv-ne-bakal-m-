"""Yapısı belli kişisel veriler için düzenli ifadeler: e-posta, telefon, TCKN, IBAN, bağlantı, doğum tarihi, adres.

Kural: **kaçırmaktansa fazla maskele.** Bir CV'de 11 haneli her sayı TCKN gibi, her tam tarih (gün.ay.yıl, yıl
1950–2012) doğum tarihi gibi maskelenir; yetkinlik çıkarımı bu bilgilere ihtiyaç duymaz.

Teknoloji adları bağlantı sanılmaz: alan adı uzantıları küçük harfle ve sınırlı bir listeyle aranır, böylece
"Node.js", "ASP.NET", "Vue.js" dokunulmadan kalır.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from pii.kinds import Kind


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    kind: Kind


EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]+[ \t]?[@＠][ \t]?[\w-]+(?:\.[\w-]+)+")
# Noktasının çevresi açılmış adres (harf aralıklı yazı, OCR): "elif . kaya @ example . com", "elif@example. com".
# Cümle sonu nokta adrese karışmasın diye bilinen bir uzantıyla bitmeli; ad tarafında nokta iki yandan açık olmalı.
EMAIL_SPACED = re.compile(
    r"(?<![\w.+-])[\w+-]+(?:(?:\.|[ \t]\.[ \t])[\w+-]+)*[ \t]?[@＠][ \t]?[\w-]+(?:[ \t]?\.[ \t]?[\w-]+)*?"
    r"[ \t]?\.[ \t]?(?:com|net|org|edu|gov|io)(?:[ \t]?\.[ \t]?tr)?(?![\w-])",
    re.IGNORECASE,
)
# Bot'lardan saklanmış e-posta: "ad [at] gmail [dot] com", "ad(at)gmail(dot)com", "ad at gmail dot com". Ayraçsız
# "at" sadece ardından "dot" da gelirse sayılır ("Intern at Acme" e-posta değildir).
_AT_WRAPPED = r"[ \t]*[\[({<][ \t]*(?:at|@)[ \t]*[\])}>][ \t]*"
_DOT_WRAPPED = r"[ \t]*[\[({<][ \t]*(?:dot|nokta)[ \t]*[\])}>][ \t]*"
EMAIL_OBFUSCATED = re.compile(
    rf"(?<![\w.+-])[\w.+-]+(?:{_AT_WRAPPED}[\w-]+(?:(?:{_DOT_WRAPPED}|\.)[\w-]+)+"
    r"|[ \t]+at[ \t]+[\w-]+(?:[ \t]+(?:dot|nokta)[ \t]+[\w-]+)+)(?![\w-])",
    re.IGNORECASE,
)

# Türkiye: +90 / 0090 / 0 ön ekli 10 hane (cep 5xx, sabit 2xx-4xx); parantez, boşluk, nokta, tire serbest.
# Yurt dışı: + veya 00 ile başlayan, en az 9 haneli numara.
PHONE = re.compile(
    r"(?<![\w+])(?:"
    r"(?:\+90|0090|0)?[\s.-]*\(?[2-5]\d{2}\)?[\s.-]*\d{3}[\s.-]*\d{2}[\s.-]*\d{2}"
    r"|(?:\+|00[ \t]?)(?!90)\d{1,3}(?:[\s.-]*\(?\d{1,4}\)?){2,5}"
    r")(?![\w])"
)
_PHONE_MIN_DIGITS = 9
# Etiketli numara biçimi ne olursa olsun telefondur ("Tel: 07700 900123", "Mobile: 415.555.0132").
PHONE_LABELED = re.compile(
    r"(?<![\w])(?:tel(?:efon)?|phone|mobile|mob|cell|cep(?:\s+tel(?:efonu)?)?|gsm|whatsapp)\.?"
    r"[ \t]*(?:no\.?)?[ \t]*[:：]?[ \t]*(\+?[\d(][\d ().-]{5,22}\d)",
    re.IGNORECASE,
)
_PHONE_LABELED_MIN_DIGITS = 7
# "Mobile (2019-2021)" bir deneyim satırıdır, numara değil.
_YEAR_RANGE = re.compile(r"\(?(?:19|20)\d{2}[ \t]*[-.][ \t]*(?:(?:19|20)\d{2}|\d{2})\)?")

# Hash veya kod içindeki 11 hane TCKN değildir: alt çizgiye bitişikse ("id_12345678901") veya bütün kelime küçük harf
# hex ve en az 14 karakterse, en az 3'ü rakam dışıysa ("a3f91234567890b2c", `_is_hash`) atlanır. Diğer harflere bitişik
# olan maskelenir ("TC12345678901", "kimlikde12345678901", "de12345678901"). Önündeki nokta/virgül sadece rakamdan sonra
# geliyorsa ondalıktır ("3.12345678901").
TCKN = re.compile(r"(?<![\d_])(?<!\d[.,])[1-9]\d{10}(?![.,]\d|[\d_])")
_HEX_WORD = re.compile(r"[0-9a-f]+")
_HASH_MIN_LEN = 14
_HASH_MIN_NON_DIGITS = 3

# Etiketli kimlik numarası boşluklu da yazılabilir ("TC Kimlik No: 123 456 789 01"); 11 hane varsa TCKN'dir.
TCKN_LABELED = re.compile(
    r"(?<![\w])(?:t\.?\s?c\.?(?:\s*kimlik)?(?:\s*(?:no|numarası))?|tckn|kimlik\s*(?:no|numarası)|national\s+id(?:\s+no)?)"
    r"\.?[ \t]*[:：]?[ \t]*([1-9][\d \t.-]{10,16}\d)",
    re.IGNORECASE,
)
# Pasaport, ehliyet vb. numaralar etiketle tanınır.
ID_LABELED = re.compile(
    r"(?<![\w])(?:passport|pasaport|driver'?s?\s+licen[cs]e|ehliyet|id\s+card)(?:\s*(?:no|number|numarası))?\.?"
    r"[ \t]*[:：]?[ \t]*([A-Z0-9][A-Z0-9 -]{4,14}[A-Z0-9])(?![\w])",
    re.IGNORECASE,
)

# Öğrenci, sicil, sigorta ve vergi numarası: "Öğrenci No: 190401023", "SGK No: …", "SSN: 123-45-6789".
ID_LABELED_OTHER = re.compile(
    r"(?<![\w])(?:(?:öğrenci|okul|sicil|vergi(?:\s+kimlik)?|sgk|ssk|sigorta|student|tax|employee|social\s+security)"
    r"\s*(?:no|numarası|numaram|id|number)|ssn)\.?[ \t]*[:：]?[ \t]*([A-Z0-9][A-Z0-9 ./-]{3,18}[A-Z0-9])(?![\w])",
    re.IGNORECASE,
)
_ID_OTHER_MIN_DIGITS = 5

IBAN = re.compile(r"\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", re.IGNORECASE)
# Yurt dışı IBAN: iki büyük harf ülke kodu, iki kontrol hanesi, dörder karakterlik gruplar (en az 12 hane).
IBAN_FOREIGN = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){2,7}(?:[ ]?[A-Z0-9]{1,3})?\b")
_IBAN_MIN_DIGITS = 12

# Profil adresi yerine etiketle yazılmış kullanıcı adı: "GitHub: @ad", "LinkedIn: in/ad". Değer tek parçadır; ardından
# satır sonu veya alan ayracı gelir ("GitHub: Actions, Copilot" gibi bir yetenek listesi kullanıcı adı sayılmaz).
HANDLE_LABELED = re.compile(
    r"(?<![\w])(?:linkedin|github|gitlab|bitbucket|kaggle|medium|twitter|instagram|telegram|behance|dribbble"
    r"|leetcode|hackerrank|stack\s*overflow|youtube)[ \t]*[:：][ \t]*(@?(?:in/)?[\w][\w.-]{1,38}/?)"
    r"(?=[ \t]*(?:$|[·•|;\t]|[ \t]{3}))",
    re.IGNORECASE | re.MULTILINE,
)

# Sohbet hesabı; değerinde ":" ve "#" olabilir: "Skype: live:ad.soyad_1", "Discord: ad#1234".
CHAT_HANDLE = re.compile(
    r"(?<![\w])(?:skype|discord|signal|facebook|steam)[ \t]*[:：][ \t]*(@?[\w][\w.:#-]{2,40})(?=[ \t]*(?:$|[·•|;,\t]))",
    re.IGNORECASE | re.MULTILINE,
)

_TLDS = (
    "com|org|net|io|dev|me|app|co|info|biz|tr|edu|gov|ai|tech|site|xyz|online|page|eu|de|uk|us"
    "|ca|nl|fr|es|ch|se|pl|ru|jp|au|nz|blog|link|space|digital|design|studio|codes|cloud|live|art|one"
)
URL = re.compile(
    r"(?:https?://|www\.)\S+"
    rf"|(?<![\w@./-])(?:[a-z0-9-]+\.)+(?:{_TLDS})(?:\.(?:tr|uk))?(?:/[^\s,;)]*)?(?![\w.])"
)

_WHATSAPP = re.compile(r"(?:wa\.me|whatsapp\.com)/(?:send\?phone=)?\+?(\d{9,15})", re.IGNORECASE)
# Bağlantı içinde de kişisel veri sayılan sayılar: Türkiye ön ekiyle yazılmış telefon (05…, +90…, 0090…) ve adı telefon
# veya kimlik olan parametrelerin değeri ("?phone=…", "&tckn=…"). Diğer sayılar (ilan no) bağlantının parçası kalır.
_URL_PHONE_PREFIX = re.compile(r"^(?:\+90|0090|0)")
_URL_PHONE_PARAM = re.compile(
    r"[?&](?:phone|tel|mobile|gsm|telefon|cep|contact|whatsapp|number|numara)=((?:%2B|\+)?\d{9,15})(?!\d)",
    re.IGNORECASE,
)
_URL_TCKN_PARAM = re.compile(
    r"[?&](?:tc|tckn|tc_?no|kimlik|kimlik_?no|national_?id)=([1-9]\d{10})(?!\d)", re.IGNORECASE
)

# Alan adı gibi görünen teknoloji adları (küçük harfle yazılınca da bağlantı sayılmasın).
TECH_NAMES = {"socket.io", "asp.net", "ado.net", "vb.net"}

_DATE = r"\d{1,2}[./-]\d{1,2}[./-](?:19[5-9]\d|200\d|201[0-2])"
_DATE_WORDS = (
    r"\d{1,2}\s+(?:Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
    r"|January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:19[5-9]\d|20[01]\d)"
)
BIRTH_LABELED = re.compile(
    r"\b(?:doğum\s*(?:yeri\s*(?:ve|/)\s*)?tarihi|d\.\s*t\.|date\s+of\s+birth|birth\s*date|d\.o\.b\.?|dob|born(?:\s+on)?)"
    r"(?![\w])\s*[:\-–]?\s*[^\n·|•;]*",
    re.IGNORECASE,
)
# Doğum yılı ve yeri; kısa yazılmış tarih ("Doğum: 12/03/01") da etiketle tanınır.
BIRTH_FIELD = re.compile(
    r"(?<![\w])(?:doğum(?:[ \t]+(?:yılı|günü|yeri))?|year\s+of\s+birth|birth\s+year|birthday"
    r"|place\s+of\s+birth|birth\s*place)[ \t]*[:：][ \t]*[^\n·|•;]+",
    re.IGNORECASE,
)
# İşle ilgisi olmayan özel bilgiler (KVKK md. 6: din, sağlık; ayrıca medeni hal, cinsiyet, askerlik, uyruk, yaş).
# Etiket kalır, değer maskelenir.
PERSONAL_LABELED = re.compile(
    r"(?<![\w])(?:medeni\s+(?:hali?|durumu?)|uyruğ?[uk]u?|cinsiyeti?|askerlik(?:\s+(?:durumu|hizmeti))?|kan\s+grubu|dini?"
    r"|yaşı?|engel(?:lilik)?\s+durumu|marital\s+status|nationality|citizenship|gender|sex|religion|blood\s+(?:type|group)"
    r"|military\s+(?:service|status)|age|disability)[ \t]*[:：][ \t]*([^\n·|•;,\t]{1,40})",
    re.IGNORECASE,
)
AGE = re.compile(r"(?<![\w-])[1-6]\d[ \t]+(?:yaşında(?:yım)?|years?[ \t]+old)(?![\w])", re.IGNORECASE)
FULL_DATE = re.compile(rf"(?<!\d)(?:{_DATE}|{_DATE_WORDS})(?!\d)", re.IGNORECASE)

ADDRESS_LABELED = re.compile(r"(?:^|(?<=\s))(?:adres|ev adresi|address)\s*:\s*[^\n]+", re.IGNORECASE | re.MULTILINE)
# Adres parçası işaretleri: mahalle, sokak, cadde, bulvar, kapı/daire no, apartman, posta kodu + il/ilçe.
ADDRESS_HINT = re.compile(
    r"\b(?:Mah\.|Mh\.|Sok\.|Sk\.|Cad\.|Cd\.|Blv\.|Apt\.|St\.|Ave\.|Rd\.)"
    r"|\b(?:Mahallesi|Sokağı|Sokak|Caddesi|Bulvarı|Apartmanı|Street|Avenue|Road)\b"
    r"|\b(?:St|Rd|Ave|Blvd|Ln|Pkwy|Parkway|Boulevard|Lane|Flat)\b|[a-zäöü](?:straße|strasse)\b",
    re.IGNORECASE,
)
# Türkçe mahalle/sokak/cadde adı CV'de adres dışında pek geçmez: bu ipuçları sayı veya il adı olmadan da yeter.
ADDRESS_HINT_STRONG = re.compile(
    r"\b(?:Mah\.|Mh\.|Sok\.|Cad\.|Cd\.)|\b(?:Mahallesi|Sokağı|Sokak|Caddesi|Bulvarı|Apartmanı)\b", re.IGNORECASE
)
# "No: 4", "Kat: 2", "D: 5" bilerek ipucu değil: tek başına adres değildir ("No: 1 öncelik"); mahalle/sokak gibi
# güçlü bir ipucuyla aynı alandaysa alan zaten bütünüyle maskelenir.
POSTAL_CODE = re.compile(r"(?<!\d)\d{5}(?!\d)\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]+")
# Şehirden sonra gelen posta kodu: ABD eyalet + ZIP ("CA 94043"), Birleşik Krallık ("M1 1AA", "NW1 6XE").
# İl adı + 5 hane ("İzmir 35040") aşağıda il listesiyle kurulur.
_US_STATES = (
    "AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR"
    "|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC"
)
POSTAL_CODE_AFTER = re.compile(
    rf"\b(?:{_US_STATES})[ \t]+\d{{5}}(?:-\d{{4}})?(?!\d)"
    # İçteki iki harf C, I, K, M, O, V olamaz; "M2 8GB", "S3 1TB" gibi donanım/kapasite yazımı posta kodu değildir.
    r"|\b[A-Z]{1,2}\d[A-Z\d]?[ \t]\d(?![GTMP]B\b)[ABD-HJLNP-UW-Z]{2}\b"
)
# İpucu tek başına yetmez ("Worked at Acme Street Labs"): aynı satırda bir sayı, il adı veya "ilçe/il" de olmalı.
_PROVINCES = (
    "Adana Adıyaman Afyonkarahisar Ağrı Aksaray Amasya Ankara Antalya Ardahan Artvin Aydın Balıkesir Bartın Batman "
    "Bayburt Bilecik Bingöl Bitlis Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Düzce Edirne Elazığ "
    "Erzincan Erzurum Eskişehir Gaziantep Giresun Gümüşhane Hakkari Hatay Iğdır Isparta İstanbul İzmir Kahramanmaraş "
    "Karabük Karaman Kars Kastamonu Kayseri Kilis Kırıkkale Kırklareli Kırşehir Kocaeli Konya Kütahya Malatya Manisa "
    "Mardin Mersin Muğla Muş Nevşehir Niğde Ordu Osmaniye Rize Sakarya Samsun Şanlıurfa Siirt Sinop Sivas Şırnak "
    "Tekirdağ Tokat Trabzon Tunceli Uşak Van Yalova Yozgat Zonguldak"
).split()
POSTAL_CODE_PROVINCE = re.compile(r"\b(?:" + "|".join(_PROVINCES) + r"),?[ \t]+\d{5}(?!\d)")
ADDRESS_ANCHOR = re.compile(r"\d|[A-ZÇĞİÖŞÜa-zçğıöşü]\s*/\s*[A-ZÇĞİÖŞÜ]|\b(?:" + "|".join(_PROVINCES) + r")\b")
# Adres alanı kısadır; ipucu içeren uzun düz yazı satırı adres sayılmaz.
_ADDRESS_MAX_LEN = 80

# Bir satırı alanlara bölen ayraçlar (iletişim satırı: "ad@x.com · 0532 ... · İzmir").
FIELD_SEPARATORS = re.compile(r"\s*(?:·|•|\||;|\t| {3,})\s*")


def find_structured(text: str) -> list[Span]:
    """Yapısı belli verilerin yerleri. Çakışanlar `pii.mask` içinde birleştirilir."""
    spans: list[Span] = []
    spans += [Span(m.start(), m.end(), Kind.EMAIL) for m in EMAIL.finditer(text)]
    spans += [Span(m.start(), m.end(), Kind.EMAIL) for m in EMAIL_SPACED.finditer(text)]
    spans += [Span(m.start(), m.end(), Kind.EMAIL) for m in EMAIL_OBFUSCATED.finditer(text)]
    spans += [Span(m.start(), m.end(), Kind.IBAN) for m in IBAN.finditer(text)]
    spans += [
        Span(m.start(), m.end(), Kind.IBAN)
        for m in IBAN_FOREIGN.finditer(text)
        if sum(c.isdigit() for c in m.group()) >= _IBAN_MIN_DIGITS
    ]
    spans += [Span(m.start(1), m.end(1), Kind.URL) for m in HANDLE_LABELED.finditer(text)]
    urls = [m for m in URL.finditer(text) if m.group().lower() not in TECH_NAMES]
    spans += [Span(m.start(), m.end(), Kind.URL) for m in urls]
    # Bağlantı içindeki sayı (ilan no: linkedin.com/jobs/view/4438695357) telefon/TCKN değildir; ilan maskelemesi
    # bağlantıyı bıraktığı için bu sayı ayrıca maskelenmesin. WhatsApp, 05… ve telefon/kimlik parametreleri kişiseldir.
    in_url = [(m.start(), m.end()) for m in urls if not _WHATSAPP.search(m.group())]
    for m in urls:
        for pattern, kind in ((_WHATSAPP, Kind.PHONE), (_URL_PHONE_PARAM, Kind.PHONE), (_URL_TCKN_PARAM, Kind.TCKN)):
            spans += [Span(m.start() + v.start(1), m.start() + v.end(1), kind) for v in pattern.finditer(m.group())]

    def outside_url(m: re.Match[str]) -> bool:
        return not any(s <= m.start() and m.end() <= e for s, e in in_url)

    for m in PHONE.finditer(text):
        if sum(c.isdigit() for c in m.group()) >= _PHONE_MIN_DIGITS and (
            outside_url(m) or _URL_PHONE_PREFIX.match(m.group())
        ):
            spans.append(Span(m.start(), m.end(), Kind.PHONE))
    spans += [
        Span(m.start(), m.end(), Kind.TCKN) for m in TCKN.finditer(text) if outside_url(m) and not _is_hash(text, m)
    ]
    spans += [
        Span(m.start(1), m.end(1), Kind.PHONE)
        for m in PHONE_LABELED.finditer(text)
        if sum(c.isdigit() for c in m.group(1)) >= _PHONE_LABELED_MIN_DIGITS and not _YEAR_RANGE.fullmatch(m.group(1))
    ]
    spans += [
        Span(m.start(1), m.end(1), Kind.TCKN)
        for m in TCKN_LABELED.finditer(text)
        if sum(c.isdigit() for c in m.group(1)) == 11
    ]
    spans += [
        Span(m.start(1), m.end(1), Kind.ID_NUMBER)
        for m in ID_LABELED.finditer(text)
        if any(c.isdigit() for c in m.group(1))
    ]
    spans += [
        Span(m.start(), m.start() + len(m.group().rstrip()), Kind.BIRTH_DATE) for m in BIRTH_LABELED.finditer(text)
    ]
    spans += [Span(m.start(), m.end(), Kind.BIRTH_DATE) for m in FULL_DATE.finditer(text)]
    spans += [Span(m.start(), m.start() + len(m.group().rstrip()), Kind.BIRTH_DATE) for m in BIRTH_FIELD.finditer(text)]
    spans += [
        Span(m.start(1), m.start(1) + len(m.group(1).rstrip()), Kind.PERSONAL) for m in PERSONAL_LABELED.finditer(text)
    ]
    spans += [Span(m.start(), m.end(), Kind.PERSONAL) for m in AGE.finditer(text)]
    spans += [
        Span(m.start(1), m.end(1), Kind.ID_NUMBER)
        for m in ID_LABELED_OTHER.finditer(text)
        if sum(c.isdigit() for c in m.group(1)) >= _ID_OTHER_MIN_DIGITS
    ]
    spans += [Span(m.start(1), m.end(1), Kind.URL) for m in CHAT_HANDLE.finditer(text)]
    spans += [Span(m.start(), m.end(), Kind.ADDRESS) for m in ADDRESS_LABELED.finditer(text)]
    spans += _address_fields(text)
    return spans


def _is_hash(text: str, m: re.Match[str]) -> bool:
    start, end = m.start(), m.end()
    while start > 0 and text[start - 1].isalnum():
        start -= 1
    while end < len(text) and text[end].isalnum():
        end += 1
    word = text[start:end]
    return (
        len(word) >= _HASH_MIN_LEN
        and sum(not c.isdigit() for c in word) >= _HASH_MIN_NON_DIGITS
        and _HEX_WORD.fullmatch(word) is not None
    )


def _address_fields(text: str) -> list[Span]:
    """Adres işareti içeren kısa alanlar (satırın ayraçlarla bölünmüş parçası) tümüyle adres sayılır."""
    spans: list[Span] = []
    offset = 0
    for line in text.splitlines(keepends=True):
        anchored = ADDRESS_ANCHOR.search(line) is not None
        pos = 0
        for part in FIELD_SEPARATORS.split(line.rstrip("\n")):
            start = line.find(part, pos)
            if start < 0 or not part.strip():
                continue
            pos = start + len(part)
            short = len(part.strip()) <= _ADDRESS_MAX_LEN
            hinted = short and (ADDRESS_HINT_STRONG.search(part) or (ADDRESS_HINT.search(part) and anchored))
            postal = POSTAL_CODE.search(part) or POSTAL_CODE_AFTER.search(part) or POSTAL_CODE_PROVINCE.search(part)
            if hinted or postal:
                spans.append(Span(offset + start, offset + start + len(part), Kind.ADDRESS))
        offset += len(line)
    return spans

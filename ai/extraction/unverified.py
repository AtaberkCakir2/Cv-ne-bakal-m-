"""Taksonomide olmayan LLM önerilerinin süzgeci (`extraction.llm.merge`).

LLM'in yazdığı ad metinde geçiyor diye yetkinlik değildir: model şehir, tarih, firma, unvan, bölüm başlığı ve yarım
cümle de döndürüyor ("İstanbul", "Ocak 2023", "Yazılım Geliştirici", "servis geliştirdim"). Bunlar kullanıcıya
"doğrulanmamış yetkinlik" olarak gösterilmemeli. Taksonomideki yetkinlikler buradan geçmez.

    looks_like_skill("Airbyte")                  # True
    claimed("ileride Nim öğreneceğim", "nim")    # False: sadece istek cümlesinde geçiyor
"""

from __future__ import annotations

import re

from extraction.extract import _GOAL, _LACKS, _clauses, _lines
from extraction.headings import heading_kind
from extraction.taxonomy import fold
from pii.patterns import _PROVINCES

MAX_WORDS = 5
_PLACES = frozenset(fold(p, "tr") for p in _PROVINCES) | {"türkiye", "turkey", "türkçe", "istanbul", "izmir"}
_STOP = frozenset({"ve", "ile", "veya", "için", "bir", "and", "or", "with", "for", "the", "of", "in"})
_MONTH = (
    r"ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık|january|february|march|april|may|june"
    r"|july|august|september|october|november|december|halen|present"
)
# Harfi olmayan ad ("2023", "-"), tarih ("Ocak 2023 - Mart 2024") ve tek başına dil seviyesi ("B2").
_DATE = re.compile(rf"^(?:{_MONTH}|[\W\d_])+$")
_CEFR = re.compile(r"^[abc][12]$")
_ORGANIZATION = re.compile(
    r"(?<!\w)(?:a\.?\s?ş|ltd|şti|inc|llc|gmbh|corp|holding|üniversite(?:si)?|university|fakülte(?:si)?|faculty|lise(?:si)?"
    r"|yüksekokulu|enstitüsü|institute|college)\.?(?!\w)"
)
# Unvan veya derece: "Yazılım Geliştirici", "Backend Developer", "Bilgisayar Mühendisliği". "Prompt engineering" gibi
# İngilizce alan adları yetkinlik olabilir, kalır.
_TITLE = re.compile(
    r"(?<!\w)(?:geliştirici(?:si)?|mühendis(?:i|liği)?|stajyer(?:i)?|uzman(?:ı)?|analist(?:i)?|yönetici(?:si)?|öğrenci(?:si)?"
    r"|asistan(?:ı)?|müdür(?:ü)?|developer|engineer|intern|analyst|manager|student|specialist|consultant|lead"
    r"|(?:computer|software|electrical|industrial|mechanical)\s+engineering|lisans|bachelor(?:'s)?|master(?:'s)?|diploma(?:sı)?"
    r"|ehliyet(?:i)?)$"
)
# Sertifika: kılavuza göre sertifika adı yetkinlik değildir; yetkinliği açıkça veriyorsa ("AWS Certified Cloud
# Practitioner" → AWS) `llm._to_taxonomy` taksonomi adına çevirir. Çevrilemeyen sertifika adı ("ISTQB Foundation Level",
# "OSCP") doğrulanmamış yetkinlik olarak gösterilmez.
CREDENTIAL = re.compile(
    r"(?<!\w)(?:certified|certification|certificate|sertifika(?:sı)?|specialty|practitioner|foundation\s+level"
    r"|associate|professional|fundamentals|comptia|istqb|oscp|osce|oswe|ceh|cissp|cism|cisa|pmp|csm|psm|ccna|ccnp|security\+)(?!\w)"
)
# Birinci kişi çekimli eylemle biten yarım cümle: "servis geliştirdim", "çalıştım", "kullanıyorum". "Eğitim", "dağıtım"
# (ünlüden sonra "t"), "yardım" ve "robotik" ad olduğu için dışarıda.
_VERB = re.compile(r"\w(?:(?<!yar)d[ıiuü]m|(?<=[fstkçşhp])t[ıiuü]m|[ıiuü]yor(?:um|uz)?)$")


def looks_like_skill(name: str) -> bool:
    text = fold(name, "tr").replace("\u0307", "").strip(" .,;:·•-")
    words = text.split()
    if not words or len(words) > MAX_WORDS or len(text) < 2 or text in _STOP or text in _PLACES:
        return False
    if _DATE.match(text) or _CEFR.match(text) or heading_kind(name) is not None:
        return False
    return not (_ORGANIZATION.search(text) or _TITLE.search(text) or _VERB.search(text) or CREDENTIAL.search(text))


def claimed(text: str, folded_name: str) -> bool:
    """Ad, CV sahibinin bildiğini söylediği bir yerde geçiyor mu. Sadece istek ("öğrenmek istiyorum"), yokluk
    ("bilmiyorum") cümlesinde veya ders listesinde geçiyorsa False; v1'in taksonomi yetkinliklerine uyguladığı kural."""
    skipped = [(s, e) for s, e in _clauses(text) if _GOAL.search(text, s, e) or _LACKS.search(text, s, e)]
    skipped += [(ln.start, ln.end) for ln in _lines(text) if ln.section == "courses"]
    pattern = re.compile(rf"(?<![\w#+.]){re.escape(folded_name)}(?![\w#+]|\.\w)")
    return any(not any(s <= m.start() < e for s, e in skipped) for m in pattern.finditer(fold(text, "tr")))

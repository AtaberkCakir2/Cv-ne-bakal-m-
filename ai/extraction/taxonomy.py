"""Yetkinlik taksonomisi (scraper/taxonomy/skills.csv) ve metinde geçen yetkinliklerin bulunması.

İlan ETL'i de (scraper/etl/skills.py, Ataberk) eşlemeyi bu modülün `Matcher`'ıyla yapar: CV ve ilan aynı kuralla
etiketlenmezse eşleştirmede yapay eksikler çıkar. Kural değişikliği iki tarafı birlikte etkiler (Burak + Ataberk onayı).
Kurallar:
- kelime sınırı: "Java" "JavaScript" içinde bulunmaz; "C++", ".NET", "Node.js" gibi noktalama içeren adlar çalışır;
- `case_sensitive` yetkinliğin adı sadece yazıldığı gibi eşleşir ("Go", "SOLID"); eş anlamlıları harf duyarsızdır.
  Büyük harf içeren bir eş anlamlı ise yazıldığı gibi eşleşir: Express.js'in "Express" eş anlamlısı "Node.js
  (Express)"te bulunur, "express delivery" fiilinde bulunmaz (küçük harfli eş anlamlılar eskisi gibi harf duyarsız);
- Türkçe metin iki katlamayla denenir ("İ" → "i"; "I" hem "ı" hem "i"), çünkü teknoloji adları Latin I ile yazılır;
- çakışan geçişlerde en uzun eşleşme kalır ("Objective-C" C değil, "Ruby on Rails" Ruby değil);
- çok kelimeli adın kelimeleri arasındaki boşluk bir satır sonu da olabilir (PDF'te satır kayması: "performans⏎
  optimizasyonu");
- İngiliz yazımı Amerikan yazımıyla aynı sayılır ("optimisation" = "optimization", "visualisation");
- Türkçe metinde ad, ardından gelen yaygın bir çekim ekiyle de bulunur ("liderliği", "kod incelemesi",
  "Kotlin'de" zaten bulunuyordu, "Kotlinde" de bulunur). Sadece en az 4 harfli, harfle biten adlara uygulanır;
  "Git" + "ti" gibi kısa adlar ve sayı/simgeyle bitenler ("C++", "Vue 3") eksiz eşleşir. Son ses yumuşaması (k → ğ,
  p → b, t → d, ç → c) ek ünlüyle başlıyorsa kabul edilir ("liderlik" → "liderliği").
"""

from __future__ import annotations

import csv
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Literal

Lang = Literal["tr", "en"]

TAXONOMY_ENV = "CAREERAI_TAXONOMY"
DEFAULT_TAXONOMY = Path(__file__).resolve().parents[2] / "scraper" / "taxonomy" / "skills.csv"

# Önce/sonra gelen karakter adın devamı olmamalı. Sondaki nokta cümle sonu olabilir ("...Python."), ama ardından
# harf geliyorsa ad devam ediyordur ("Node.js").
_BEFORE = r"(?<![\w.#+@])"
_AFTER = r"(?![\w#+]|\.\w)"
# Kelimeler arası boşluk: aynı satırda boşluklar veya tek bir satır sonu (iki satır sonu paragraf/öğe ayırır).
_GAP = r"(?:[ \t]+|[ \t]*\n[ \t]*)"
# Türkçe çekim ekleri (ünlü uyumunun iki/dört biçimi). Sıra önemli değil: alternation en uzunu önce dener.
_TR_SUFFIXES = (
    "ı i u ü yı yi yu yü nı ni nu nü sı si su sü "
    "a e ya ye na ne "
    "da de ta te nda nde "
    "dan den tan ten ndan nden "
    "la le yla yle "
    "ın in un ün nın nin nun nün "
    "ki daki deki taki teki ndaki ndeki "
    "lar ler ları leri ların lerin larda lerde lardan lerden larla lerle "
    "ına ine una üne sına sine ında inde unda ünde sında sinde "
    "ından inden undan ünden sından sinden ıyla iyle uyla üyle "
    "ımız imiz umuz ümüz ım im um üm"
).split()
_TR_SUFFIX = "(?:" + "|".join(sorted(set(_TR_SUFFIXES), key=lambda s: (-len(s), s))) + ")"
_SOFTEN = {"k": "ğ", "p": "b", "t": "d", "ç": "c"}
_VOWELS = "aeıioöuü"
_MIN_INFLECTED = 4
# Ekli biçimi çoğunlukla başka anlamda geçen adlar: "servisler arası iletişimde" bir beceri değil; "kalite" Kali + "te"
# değil (17.12.2026, eş anlamlı hatası raporu). Kesme işaretli yazım ("Kali'de") eksiz desenle yine bulunur.
_NO_INFLECT = frozenset({"iletişim", "kali"})
# Uzunluğu değiştirmeyen İngiliz → Amerikan yazımı ("optimisation" → "optimization").
_BRITISH = re.compile(r"(?<=[a-z])is(ations?|ed|ing)\b")


@dataclass(frozen=True)
class Skill:
    canonical_name: str  # contracts/analysis_result.schema.json: present_skills[].skill
    slug: str
    category: str
    synonyms: tuple[str, ...]
    case_sensitive: bool = False


@dataclass(frozen=True)
class Mention:
    skill: Skill
    start: int
    end: int


def load_skills(path: Path | None = None) -> list[Skill]:
    path = path or Path(os.environ.get(TAXONOMY_ENV, DEFAULT_TAXONOMY))
    with path.open(encoding="utf-8", newline="") as f:
        return [
            Skill(
                canonical_name=row["canonical_name"].strip(),
                slug=row["slug"].strip(),
                category=row["category"].strip(),
                synonyms=tuple(s.strip() for s in row["synonyms"].split("|") if s.strip()),
                case_sensitive=row.get("case_sensitive", "").strip() == "1",
            )
            for row in csv.DictReader(f)
        ]


def fold(text: str, lang: Lang = "en") -> str:
    """Türkçe kurallı küçük harf; uzunluğu değiştirmez (konumlar metindekiyle aynı kalır)."""
    text = text.replace("İ", "i")
    if lang == "tr":
        text = text.replace("I", "ı")
    return _BRITISH.sub(r"iz\1", text.lower())


def _term_pattern(term: str) -> str:
    return _GAP.join(re.escape(w) for w in term.split(" "))


def _alternation(terms: Iterable[str]) -> str:
    # Uzun terim önce: "spring boot" "spring"den, "react native" "react"tan önce denensin.
    return "|".join(_term_pattern(t) for t in sorted(set(terms), key=lambda t: (-len(t), t)))


def _inflectable(term: str) -> bool:
    last = term.rsplit(" ", 1)[-1]
    return len(last) >= _MIN_INFLECTED and last[-1].isalpha() and term not in _NO_INFLECT


class Matcher:
    def __init__(self, skills: Iterable[Skill]) -> None:
        self._by_term: dict[str, Skill] = {}
        self._by_exact: dict[str, Skill] = {}
        for s in skills:
            if s.case_sensitive:
                self._by_exact.setdefault(s.canonical_name, s)
            else:
                self._by_term.setdefault(fold(s.canonical_name), s)
            for syn in s.synonyms:
                if syn != syn.lower():  # büyük harfli eş anlamlı: yazıldığı gibi ("Express")
                    self._by_exact.setdefault(syn, s)
                else:
                    self._by_term.setdefault(fold(syn), s)
        self._folded = re.compile(f"{_BEFORE}({_alternation(self._by_term)}){_AFTER}")
        self._exact = re.compile(f"{_BEFORE}({_alternation(self._by_exact)}){_AFTER}") if self._by_exact else None
        # Türkçe ekli biçim: ad (yumuşamış son sesle de) + ek. Yumuşamış kök ("liderliğ") sadece ünlüyle başlayan
        # ekle geçerli; eksiz eşleşme yukarıdaki desende.
        inflectable = [t for t in self._by_term if _inflectable(t)]
        self._softened = {t[:-1] + _SOFTEN[t[-1]]: t for t in inflectable if t[-1] in _SOFTEN}
        stems = _alternation(inflectable)
        soft = _alternation(self._softened)
        self._inflected = re.compile(
            f"{_BEFORE}(?:({stems}){_TR_SUFFIX}|({soft})(?=[{_VOWELS}]){_TR_SUFFIX}){_AFTER}"
            if soft
            else f"{_BEFORE}({stems}){_TR_SUFFIX}{_AFTER}"
        )

    def _skill(self, matched: str, softened: bool = False) -> Skill:
        key = " ".join(matched.split())
        return self._by_term[self._softened[key] if softened else key]

    def mentions(self, text: str, lang: Lang = "tr") -> list[Mention]:
        """Metindeki tüm geçişler, konum sırasıyla. Çakışan geçişlerde uzun olan kalır ("Spring Boot" > "Spring")."""
        variants = [fold(text, "tr"), fold(text, "en")] if lang == "tr" else [fold(text, lang)]
        found = [
            Mention(self._skill(m.group(1)), m.start(), m.end()) for v in variants for m in self._folded.finditer(v)
        ]
        if lang == "tr":
            found += [
                Mention(self._skill(m.group(1)) if m.group(1) else self._skill(m.group(2), True), m.start(), m.end())
                for m in self._inflected.finditer(variants[0])
            ]
        if self._exact:
            found += [
                Mention(self._by_exact[" ".join(m.group(1).split())], m.start(), m.end())
                for m in self._exact.finditer(text)
            ]
        found.sort(key=lambda m: (m.start, -(m.end - m.start)))
        result: list[Mention] = []
        for m in found:
            if result and m.start < result[-1].end:
                continue
            result.append(m)
        return result


@cache
def default_matcher() -> Matcher:
    return Matcher(load_skills())

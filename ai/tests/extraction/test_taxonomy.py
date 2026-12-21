"""Eşleştirici kuralları (`extraction.taxonomy.Matcher`): satır kayması, İngiliz yazımı, Türkçe ekler.

Küçük, elle yazılmış bir taksonomiyle; gerçek taksonomiye bağlı değil. İlan ETL'i (scraper) aynı eşleştiriciyi kullanır.
"""

from __future__ import annotations

import pytest

from extraction.taxonomy import Lang, Matcher, Skill


def skill(name: str, *synonyms: str, case_sensitive: bool = False) -> Skill:
    return Skill(name, name.lower().replace(" ", "-"), "test", synonyms, case_sensitive)


MATCHER = Matcher(
    [
        skill("Performans Optimizasyonu", "performance optimization"),
        skill("Liderlik", "leadership"),
        skill("Kod İnceleme", "code review"),
        skill("Kotlin"),
        skill("Git"),
        skill("Java"),
        skill("İletişim", "communication"),
        skill("Vue 3"),
        skill("Go", case_sensitive=True),
        skill("Docker"),
        skill("Docker Compose"),
    ]
)


def found(text: str, lang: Lang = "tr") -> list[tuple[str, str]]:
    return [(m.skill.canonical_name, text[m.start : m.end]) for m in MATCHER.mentions(text, lang)]


def test_multiword_name_split_by_line_break() -> None:
    assert found("performans\noptimizasyonu üzerine") == [("Performans Optimizasyonu", "performans\noptimizasyonu")]


def test_paragraph_break_does_not_join_words() -> None:
    assert found("Docker\n\nCompose") == [("Docker", "Docker")]


def test_british_spelling() -> None:
    assert found("Strong in performance optimisation", "en") == [
        ("Performans Optimizasyonu", "performance optimisation")
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ekip liderliği", ("Liderlik", "liderliği")),  # k → ğ
        ("kod incelemesine önem veririm", ("Kod İnceleme", "kod incelemesine")),
        ("Kotlinde yazdım", ("Kotlin", "Kotlinde")),
        ("Kotlin'de yazdım", ("Kotlin", "Kotlin")),
    ],
)
def test_turkish_inflection(text: str, expected: tuple[str, str]) -> None:
    assert found(text) == [expected]


@pytest.mark.parametrize("text", ["gitti", "Javadoc", "liderliğ", "Vue 3'te", "Gonca"])
def test_no_false_inflection(text: str) -> None:
    # Kısa ad (Git) ve sayı/simgeyle biten ad (Vue 3) ek almaz; ek listesinde olmayan devam ("doc") eşleşmez;
    # yumuşamış kök ünlü olmadan geçmez; harf duyarlı ad (Go) eklenmez.
    assert [name for name, _ in found(text)] in ([], ["Vue 3"])


def test_service_communication_is_not_a_soft_skill() -> None:
    assert found("servisler arası iletişimde RabbitMQ") == []


def test_quality_is_not_kali_linux() -> None:
    """ "kalite" = Kali + "te" değil (eş anlamlı hatası raporu, 17.12.2026); "Kali'de" ve "Kali Linux" bulunur."""
    kali = Matcher([skill("Kali Linux", "kali")])

    def names(text: str) -> list[str]:
        return [m.skill.canonical_name for m in kali.mentions(text, "tr")]

    assert names("Yazılım kalitesine meraklıyım, kalite güvence ekibinde çalıştım.") == []
    assert names("Kali'de pratik yaptım") == ["Kali Linux"]
    assert names("Kali Linux ile zafiyet taraması") == ["Kali Linux"]


def test_capitalised_synonym_is_case_sensitive() -> None:
    """Büyük harfli eş anlamlı yazıldığı gibi eşleşir; küçük harfliler eskisi gibi harf duyarsız."""
    express = Matcher(
        [Skill("Express.js", "express", "framework", ("expressjs", "Express"), True), skill("Node.js", "nodejs")]
    )

    def names(text: str, lang: Lang = "en") -> list[str]:
        return [m.skill.canonical_name for m in express.mentions(text, lang)]

    assert names("Node.js (Express) ile REST API", "tr") == ["Node.js", "Express.js"]
    assert names("Express'te middleware yazdım", "tr") == ["Express.js"]
    assert names("We express interest; EXPRESS delivery.") == []
    assert names("ExpressJS and Express.js") == ["Express.js", "Express.js"]


def test_multiword_capitalised_synonym_across_line_break() -> None:
    m = Matcher([Skill("Amazon Web Services", "aws", "bulut", ("Amazon Web",), False)])
    found = [(x.skill.slug, x.start) for x in m.mentions("Amazon\nWeb hizmetleri", "tr")]
    assert found == [("aws", 0)]


def test_inflection_only_in_turkish_text() -> None:
    assert found("Kotlinde", "en") == []

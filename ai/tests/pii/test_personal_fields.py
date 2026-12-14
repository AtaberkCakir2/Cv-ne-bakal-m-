"""İşle ilgisi olmayan özel bilgiler, doğum ve numara alanları; başlıkların ad sanılmaması. Değerler sentetiktir."""

from __future__ import annotations

import pytest

from pii import mask, mask_text
from pii.kinds import Kind
from pii.mask import mask_posting


@pytest.mark.parametrize(
    ("line", "value", "kind"),
    [
        ("Medeni Hali: Bekar", "Bekar", Kind.PERSONAL),
        ("Medeni Durumu : Evli", "Evli", Kind.PERSONAL),
        ("Cinsiyet: Kadın", "Kadın", Kind.PERSONAL),
        ("Askerlik Durumu: Tecilli", "Tecilli", Kind.PERSONAL),
        ("Uyruk: T.C.", "T.C.", Kind.PERSONAL),
        ("Yaş: 24", "24", Kind.PERSONAL),
        ("Din: İslam", "İslam", Kind.PERSONAL),
        ("Kan Grubu: A Rh+", "Rh", Kind.PERSONAL),
        ("Marital Status: Single", "Single", Kind.PERSONAL),
        ("Nationality: Turkish", "Turkish", Kind.PERSONAL),
        ("24 yaşındayım", "24", Kind.PERSONAL),
        ("24 years old", "24", Kind.PERSONAL),
        ("Doğum Yılı: 2001", "2001", Kind.BIRTH_DATE),
        ("Doğum Yeri: Bornova", "Bornova", Kind.BIRTH_DATE),
        ("Doğum: 12/03/01", "12/03/01", Kind.BIRTH_DATE),
        ("Place of Birth: Bornova", "Bornova", Kind.BIRTH_DATE),
        ("Öğrenci No: 190401023", "190401023", Kind.ID_NUMBER),
        ("SGK No: 1234567890123", "1234567890123", Kind.ID_NUMBER),
        ("Vergi No: 1234567890", "1234567890", Kind.ID_NUMBER),
        ("SSN: 123-45-6789", "6789", Kind.ID_NUMBER),
        ("Skype: live:ornek.hesap_1", "ornek", Kind.URL),
        ("Discord: ornek#1234", "ornek", Kind.URL),
    ],
)
def test_field_is_masked(line: str, value: str, kind: Kind) -> None:
    result = mask(f"Yetenekler\n{line}\nPython", "tr")
    assert value not in result.text and result.counts == {kind: 1}
    assert mask(result.text, "tr").text == result.text  # tekrar maskeleme değiştirmez


def test_fields_on_one_line_are_masked_separately() -> None:
    text = mask_text("Medeni Hali: Bekar, Askerlik: Muaf | Python", "tr")
    assert text == "Medeni Hali: [KİŞİSEL BİLGİ], Askerlik: [KİŞİSEL BİLGİ] | Python"


@pytest.mark.parametrize(
    "line",
    [
        "Öğrenci bilgi sistemi geliştirdim",
        "Student ID card tasarımı",
        "Cinsiyet tahmini yapan model",
        "18 yaş üstü kullanıcılar için uygulama",
        "Homepage: React ile yazıldı",
        "Discord: bot geliştirme, Python",
        "Vergi hesaplama modülü 2023",
        "Image: Docker",
    ],
)
def test_similar_text_is_kept(line: str) -> None:
    assert mask_text(f"Yetenekler\n{line}", "tr") == f"Yetenekler\n{line}"


def test_posting_keeps_job_conditions() -> None:
    """İlandaki "Askerlik: Muaf" iş şartıdır; ilan maskelemesi değişmez."""
    assert mask_posting("Yazılım Uzmanı\nAskerlik: Muaf", "tr") == "Yazılım Uzmanı\nAskerlik: Muaf"


def test_heading_is_not_a_name() -> None:
    """NER büyük harfli başlığı ad sanarsa başlık kalır, üst satırdaki ad yine maskelenir."""
    text = "Baba Adı: Kemal\nYETENEKLER\nPython"
    start = text.index("Kemal")
    result = mask(text, "tr", detector=lambda *_: [(start, text.index("\nPython"))]).text
    assert result == "Baba Adı: [AD SOYAD]\nYETENEKLER\nPython"

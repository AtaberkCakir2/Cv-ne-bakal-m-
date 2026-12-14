"""İletişim ve kimlik bilgisinin yaygın yazım biçimleri maskelenir; benzer görünen teknik metin dokunulmadan kalır.

Değerler sentetiktir (555-01xx ABD kurgu numaraları, Ofcom'un kurgu aralığı 07700 900xxx, örnek IBAN'lar).
"""

from __future__ import annotations

import pytest

from pii.mask import mask_text

TAIL = "\nYetenekler: Python, Docker, Node.js, ASP.NET, Vue.js, socket.io, C#, CI/CD\n"


def _masked_line(line: str) -> str:
    out = mask_text("Deniz Aksoy\n" + line + TAIL, "en")
    assert "Python, Docker, Node.js, ASP.NET, Vue.js, socket.io, C#, CI/CD" in out
    return out.splitlines()[1]


@pytest.mark.parametrize(
    ("line", "secret"),
    [
        # bot'lardan saklanmış e-posta
        ("aliveli [at] gmail [dot] com", "aliveli"),
        ("aliveli(at)gmail(dot)com", "aliveli"),
        ("aliveli at gmail dot com", "aliveli"),
        ("E-mail: aliveli @ gmail.com", "aliveli"),
        ("aliveli＠gmail.com", "aliveli"),
        # yerel biçimde yabancı telefon, 00 ön eki
        ("Tel: 07700 900123", "900123"),
        ("Mobile: 415.555.0132", "555.0132"),
        ("00 44 20 7946 0958", "7946 0958"),
        # etiketli kullanıcı adı
        ("LinkedIn: in/aliveli", "aliveli"),
        ("GitHub: @aliveli", "aliveli"),
        ("GitHub: aliveli · Kaggle: aliveli", "aliveli"),
        # yeni alan adı uzantıları
        ("aliveli.ca", "aliveli"),
        ("aliveli.blog", "aliveli"),
        # adres
        ("1600 Amphitheatre Parkway, Mountain View, CA 94043", "Amphitheatre"),
        ("Flat 3, 12 High St, Manchester M1 1AA", "High St"),
        ("Location: 45 Elm Rd, Leeds LS1 4AB", "Elm"),
        ("Bornova, İzmir 35040", "35040"),
        ("Moda Mahallesi, Kadıköy", "Moda"),
        # kimlik ve banka
        ("TC Kimlik No: 123 456 789 01", "789"),
        ("TCKN: 1234567890 1", "1234567890"),
        ("IBAN: DE89 3704 0044 0532 0130 00", "0532 0130"),
        ("Passport No: U12345678", "U12345678"),
    ],
)
def test_contact_format_is_masked(line: str, secret: str) -> None:
    assert secret not in _masked_line(line)


@pytest.mark.parametrize(
    "line",
    [
        "Software Intern at Acme · 2022 – 2023",
        "GitHub: Actions, Copilot, Pages",
        "Mobile (2019-2021): Flutter, Kotlin",
        "MacBook Pro M2 8GB, AWS S3 1TB",
        "ISO 27001, PostgreSQL 16, Python 3.12",
        "Worked at Acme Street Labs on payments",
        "Cep telefonu uygulaması (Flutter)",
        "Docs: nextjs.org, react.dev, socket.io",
    ],
)
def test_lookalike_text_is_kept(line: str) -> None:
    masked = _masked_line(line)
    kept = [w for w in line.replace(",", " ").split() if "." not in w or w == "socket.io"]
    assert all(w in masked for w in kept), masked


@pytest.mark.parametrize(
    "text",
    [
        "elif . kaya @ example . com",
        "elif.kaya@example. com",
        "elif.kaya @ example .com.tr",
        "elif.kaya@mail . example . edu . tr",
    ],
)
def test_email_with_spaces_around_dots(text: str) -> None:
    masked = mask_text(f"E-posta: {text}\nPython", "tr")
    assert "kaya" not in masked and "example" not in masked and "Python" in masked


@pytest.mark.parametrize("text", ["Engineer @ Google. Python, Docker", "Python. Docker @ Acme . Kubernetes"])
def test_at_sign_in_a_sentence_is_not_an_email(text: str) -> None:
    assert mask_text(text, "en") == text

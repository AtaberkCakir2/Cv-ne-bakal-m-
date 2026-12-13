"""Sözlükte olmayan adlar ve farklı başlık biçimleri, sadece kurallarla (NER kapalıyken de güvence). Adlar uydurmadır.

10.12.2026 ölçümü (400 rastgele sentetik başlık): kurallarla 121'inde ad açıkta kalıyordu (ayraçlı ad satırı,
"O'Neill", "McAllister", "Fernández", "KARACA-USLU"); düzeltmeden sonra 1 (2 harfli ad gövdeye yayılmaz, aşağıda).
NER açıkken 4 → 0.
"""

from __future__ import annotations

import itertools
import re

import pytest

from pii import mask
from pii.names import FIRST_NAMES, tr_lower

RARE_FIRST = ["Oğuzhan", "Berfin", "Alperen", "Ilgaz", "Rüzgar", "Asude", "Göktuğ", "Kayra", "Poyraz", "Mateo"]
RARE_LAST = ["Kılıçaslan", "Dumlupınar", "Karaca-Uslu", "O'Neill", "McAllister", "Fernández", "Şahinbaş", "Okafor"]
TITLE = "Backend Geliştirici"
BODY = (
    "Yetenekler: Python, Docker, Git, PostgreSQL\n"
    "Deneyim\nAcme Yazılım — Backend Geliştirici (2022 – halen)\nFastAPI ile REST servisleri geliştirdim.\n"
)
FORMATS = {
    "satir": "{f} {l}\n{t}\n" + BODY,
    "buyuk": "{F} {L}\n{t}\n" + BODY,
    "uc-kelime": "{f} {f2} {l}\n{t}\n" + BODY,
    "ozgecmis": "ÖZGEÇMİŞ\n{f} {l}\n{t}\n" + BODY,
    "nokta": "{f} {l} · {t}\n" + BODY,
    "dikey-cizgi": "{f} {l} | {t} | İstanbul\n" + BODY,
    "tire": "{f} {l} – {t}\n" + BODY,
    "govde": "{f} {l}\n" + BODY + "Projelerde {f}'nin ekibinde çalıştım.\n",
}


def test_rare_names_are_not_in_the_first_name_list() -> None:
    assert not set(RARE_FIRST) & FIRST_NAMES


def _leaks(masked: str, words: list[str]) -> list[str]:
    low = tr_lower(masked)
    return [w for w in words if re.search(rf"(?<!\w){re.escape(tr_lower(w))}(?!\w)", low)]


@pytest.mark.parametrize("fmt", FORMATS)
def test_rare_names_are_masked_by_rules(fmt: str) -> None:
    for (f, f2), last in itertools.product(zip(RARE_FIRST, RARE_FIRST[1:] + RARE_FIRST[:1], strict=True), RARE_LAST):
        text = FORMATS[fmt].format(f=f, f2=f2, l=last, F=f.upper(), L=last.upper(), t=TITLE)
        masked = mask(text, "tr").text
        words = [f, f2, last] if fmt == "uc-kelime" else [f, last]
        assert not _leaks(masked, words), (fmt, f, last, masked.splitlines()[:2])
        assert all(skill in masked for skill in ("Python", "Docker", "PostgreSQL", "FastAPI")), masked
        assert "Backend Geliştirici" in masked


def test_separator_split_does_not_mask_a_title_line() -> None:
    text = "Kıdemli Yazılım Mühendisi · Python | İstanbul\n" + BODY
    assert mask(text, "tr").text == text


def test_two_letter_name_is_masked_in_header_but_not_propagated() -> None:
    # Bilinen sınır: 2 harfli ad ("Su", "Ay") gövdeye yayılmaz; yoksa "su", "ay" kelimeleri her yerde silinirdi.
    masked = mask("Su Fernández\n" + BODY + "Projelerde Su'nun ekibinde çalıştım.\n", "tr").text
    assert not masked.startswith("Su") and "Fernández" not in masked
    assert "Su'nun" in masked

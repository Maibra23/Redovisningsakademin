"""Ordlista: every term in content/ordlista.yaml with its definition and the English term,
in Swedish alphabetical order, with a search field and a letter index that jumps to each
letter.

In English mode the Swedish term stays and the definition is in English.
Layout and widgets only; the terms come from services.reference.
"""

from html import escape

import streamlit as st

from ra.services import reference
from ra.services.reference import LetterView
from ra.ui.components.reference_entry import anchor, index_html
from ra.ui.i18n import get_lang, t
from ra.ui.theme import notice, page_header

ANCHOR = "bokstav"


def _letter(number: int, letter: LetterView) -> str:
    terms = "".join(f"<dt>{escape(term.term)} "
                    f'<span class="ra-term-en">{escape(term.english)}</span></dt>'
                    f"<dd>{escape(term.definition)}</dd>" for term in letter.terms)
    return (f'<h2 id="{anchor(ANCHOR, number)}" class="ra-letter">{escape(letter.letter)}</h2>'
            f'<dl class="ra-fields ra-glossary">{terms}</dl>')


def render() -> None:
    lang = get_lang()
    page_header(t("Praktik"), t("Ordlista"),
                t("Begreppen som lektionerna och övningarna använder, med en kort förklaring "
                  "och den engelska termen."))
    query = st.text_input(t("Sök"), key="ordlista_sok",
                          placeholder=t("Till exempel moms eller periodisering"))
    letters = reference.glossary(lang, query)
    st.caption(t("{0} begrepp", sum(len(letter.terms) for letter in letters)))
    if not letters:
        notice("info", t("Inget begrepp matchar sökningen."))
        return
    st.html(index_html(ANCHOR, [letter.letter for letter in letters], t("Bokstäver")))
    st.html("".join(_letter(n, letter) for n, letter in enumerate(letters)))

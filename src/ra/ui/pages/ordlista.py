"""Ordlista: every term in content/ordlista.yaml with its definition and the English term,
in Swedish alphabetical order with a search field.

In English mode the Swedish term stays and the definition is in English.
Layout and widgets only; the terms come from services.reference.
"""

from html import escape

import streamlit as st

from ra.services import reference
from ra.services.reference import TermView
from ra.ui.i18n import get_lang, t
from ra.ui.theme import info_box, page_title


def _term(term: TermView) -> str:
    return (f'<div class="ra-feedback-part"><div class="ra-feedback-label">'
            f"{escape(term.term)} ({escape(term.english)})</div>"
            f"<p>{escape(term.definition)}</p></div>")


def render() -> None:
    lang = get_lang()
    page_title(t("Praktik"), t("Ordlista"),
               t("Begreppen som lektionerna och övningarna använder, med en kort förklaring "
                 "och den engelska termen."))
    query = st.text_input(t("Sök"), key="ordlista_sok",
                          placeholder=t("Till exempel moms eller periodisering"))
    letters = reference.glossary(lang, query)
    count = sum(len(letter.terms) for letter in letters)
    st.caption(t("{0} begrepp", count))
    if not letters:
        info_box(t("Inget begrepp matchar sökningen."))
    for letter in letters:
        st.subheader(letter.letter, anchor=False)
        st.html("".join(_term(term) for term in letter.terms))

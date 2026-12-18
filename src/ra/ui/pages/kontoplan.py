"""Kontoplan: the accounts the app uses in one compact table with a row per kontoklass,
what each account is used for, a search field and a filter by kontoklass, and a clear
credit to BAS as the source.

Layout and widgets only; the accounts come from services.reference.
"""

from html import escape

import streamlit as st

from ra.services import reference
from ra.services.reference import AccountClassView
from ra.ui.i18n import get_lang, t
from ra.ui.theme import notice, page_header

BAS_URL = "https://www.bas.se/kontoplaner/"
CLASS_NAMES = {
    1: "Tillgångar",
    2: "Eget kapital och skulder",
    3: "Rörelsens inkomster",
    4: "Kostnader för varor och material",
    5: "Övriga externa kostnader",
    6: "Övriga externa kostnader",
    7: "Kostnader för personal och avskrivningar",
    8: "Finansiella poster och skatt",
}
KIND_NAMES = {"tillgang": "Tillgång", "eget_kapital": "Eget kapital", "skuld": "Skuld",
              "intakt": "Intäkt", "kostnad": "Kostnad",
              "obeskattad_reserv": "Obeskattad reserv"}
SIDE_NAMES = {"debet": "Debet", "kredit": "Kredit"}


def _credit() -> None:
    source = reference.chart_source(get_lang())
    text = t("Kontonummer och kontonamn kommer från {0}, utgiven av BAS. Upphovsrätten till "
             "kontoplanen tillhör BAS. Appen visar bara de konton som lektionerna och "
             "övningarna använder. Kontrollerad mot källan {1}.",
             source.publication, source.checked_on)
    link = (f'<a href="{escape(BAS_URL, quote=True)}" target="_blank" '
            f'rel="noopener noreferrer">{escape(t("BAS-kontoplanen hos BAS"))}</a>')
    st.html(f'<div class="ra-notice">{escape(text)} {link}</div>')


def _class_name(number: int) -> str:
    return t("Kontoklass {0}: {1}", number, t(CLASS_NAMES[number]))


def _table(groups: tuple[AccountClassView, ...]) -> None:
    """One table: a section row per kontoklass, then its accounts."""
    head = (f"<tr><th>{escape(t('Konto'))}</th><th>{escape(t('Kontonamn'))}</th>"
            f"<th>{escape(t('Används för'))}</th>"
            f"<th>{escape(t('Typ'))}</th>"
            f'<th class="ra-nowrap">{escape(t("Ökar i"))}</th></tr>')
    rows = ""
    for group in groups:
        rows += (f'<tr class="ra-row-section"><td colspan="5">'
                 f"{escape(_class_name(group.account_class))}</td></tr>")
        rows += "".join(
            f'<tr><td class="ra-account">{a.number}</td><td>{escape(a.name)}</td>'
            f'<td class="ra-account-use">{escape(a.use)}</td>'
            f"<td>{escape(t(KIND_NAMES[a.kind]))}</td>"
            f"<td>{escape(t(SIDE_NAMES[a.normal_side]))}</td></tr>"
            for a in group.accounts)
    st.html(f'<table class="ra-table ra-report">{head}{rows}</table>')


def render() -> None:
    lang = get_lang()
    page_header(t("Praktik"), t("Kontoplan"),
                t("Kontona i BAS-kontoplanen som appen använder, ordnade efter kontoklass."))
    _credit()
    search_col, filter_col = st.columns([3, 2])
    with search_col:
        query = st.text_input(
            t("Sök konto"), key="konto_sok",
            placeholder=t("Kontonummer eller kontonamn, till exempel 1930 eller moms"))
    with filter_col:
        classes = st.pills(t("Kontoklass"), sorted(CLASS_NAMES), selection_mode="multi",
                           key="konto_klass", format_func=str,
                           help=t("Välj en eller flera kontoklasser. Utan val visas alla."))
    shown = tuple(g for g in reference.accounts(query, lang)
                  if not classes or g.account_class in classes)
    st.caption(t("{0} konton", sum(len(g.accounts) for g in shown)))
    if not shown:
        notice("info", t("Inget konto matchar sökningen."))
    else:
        _table(shown)
    st.caption(t("Typ, sidan där kontot ökar och vad kontot används för är appens egen "
                 "beskrivning och ingår inte i BAS publikation."))

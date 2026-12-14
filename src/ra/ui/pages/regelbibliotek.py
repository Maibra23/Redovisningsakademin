"""Regelbibliotek: the rule entries with search, a filter by type of norm and each entry
in full: the gold rule reference, the source, the type of norm and the date it was last
checked in one line, then the explanation, an example and what it means in practice.

A lesson links to an entry with ?regel=<id>; that entry opens expanded.
Layout and widgets only; the entries come from services.reference.
"""

import streamlit as st

from ra.services import reference
from ra.services.reference import RuleView
from ra.ui.components.reference_entry import fields_html, meta_html
from ra.ui.components.rule_ref import rule_reference_html
from ra.ui.i18n import get_lang, t
from ra.ui.theme import notice, page_header

RULE_PARAM = "regel"
NORM_NAMES = {
    "lag": "Lag",
    "förordning": "Förordning",
    "allmänt råd": "Allmänt råd",
    "vägledning": "Vägledning",
    "myndighetsinformation": "Myndighetsinformation",
}
NOTICE = ("Materialet är till för utbildning och är inte juridisk eller skattemässig "
          "rådgivning. Läs alltid den aktuella texten hos källan.")


def _entry(rule: RuleView) -> None:
    st.html(
        rule_reference_html(rule.reference, rule.title, rule.source_url)
        + meta_html(((t("Källa"), rule.name), (t("Lagrum"), rule.section),
                     (t("Normtyp"), t(NORM_NAMES.get(rule.norm_type, rule.norm_type))),
                     (t("Senast kontrollerad"), rule.checked_on)))
        + fields_html(((t("Förklaring"), rule.explanation), (t("Exempel"), rule.example),
                       (t("I praktiken"), rule.in_practice))))


def render() -> None:
    lang = get_lang()
    page_header(t("Praktik"), t("Regelbibliotek"),
                t("Reglerna som lektionerna och övningarna hänvisar till, med källa och datum "
                  "för den senaste kontrollen."))
    notice("info", t(NOTICE))
    selected = st.query_params.get(RULE_PARAM)
    search_col, filter_col = st.columns([3, 2])
    with search_col:
        query = st.text_input(t("Sök"), key="regel_sok",
                              placeholder=t("Till exempel verifikation eller moms"))
    with filter_col:
        types = st.pills(t("Normtyp"), reference.norm_types(lang), selection_mode="multi",
                         key="regel_normtyp",
                         format_func=lambda n: t(NORM_NAMES.get(n, n)))
    found = reference.rules(lang, query, types or ())
    st.caption(t("{0} regler", len(found)))
    if not found:
        notice("info", t("Ingen regel matchar sökningen."))
    for rule in found:
        with st.expander(f"{rule.reference}: {rule.title}", expanded=rule.rule_id == selected):
            _entry(rule)

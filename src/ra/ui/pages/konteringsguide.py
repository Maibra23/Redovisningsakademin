"""Konteringsguide: common transactions by group, each with a short text, an example
verifikation in the shared component, and links to its lesson and its rule.

Layout and widgets only; the entries and their verifikationer come from
services.reference, which runs each example through its recipe.
"""

import streamlit as st

from ra.services import reference
from ra.services.reference import GuideEntryView
from ra.ui.components.voucher import voucher_table
from ra.ui.i18n import get_lang, t
from ra.ui.pages.lektioner import RULE_PARAM
from ra.ui.pages.lektioner import SELECTED_KEY as LESSON_KEY
from ra.ui.theme import info_box, page_title


def _entry(entry: GuideEntryView, lessons_page: st.Page, rules_page: st.Page) -> None:
    st.write(entry.text)
    st.caption(t("Exempel daterat {0}. Beloppen räknas fram av appens bokföringsmotor.",
                 entry.on))
    voucher_table(entry.voucher, with_balance=True)
    st.page_link(rules_page, label=entry.rule_label, icon=":material/gavel:",
                 query_params={RULE_PARAM: entry.rule_id})
    if st.button(t("Lektion: {0}", entry.lesson_title), key=f"guide_{entry.entry_id}",
                 icon=":material/school:"):
        st.session_state[LESSON_KEY] = entry.lesson_id
        st.switch_page(lessons_page)


def render(lessons_page: st.Page, rules_page: st.Page) -> None:
    lang = get_lang()
    page_title(t("Praktik"), t("Konteringsguide"),
               t("Vanliga affärshändelser och hur de bokförs, med ett exempel på varje "
                 "verifikation."))
    query = st.text_input(t("Sök"), key="guide_sok",
                          placeholder=t("Till exempel lön eller kundfaktura"))
    groups = reference.guide(lang, query)
    if not groups:
        info_box(t("Ingen affärshändelse matchar sökningen."))
    for group in groups:
        st.subheader(group.name, anchor=False)
        for entry in group.entries:
            with st.expander(entry.title):
                _entry(entry, lessons_page, rules_page)

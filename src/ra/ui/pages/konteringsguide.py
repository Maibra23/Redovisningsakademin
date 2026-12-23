"""Konteringsguide: common transactions by group, each laid out as a worked example: the
affärshändelse, the verifikation the engine computes for it, and the rule and the lesson
it belongs to.

Layout and widgets only; the entries and their verifikationer come from
services.reference, which runs each example through its recipe.
"""

from html import escape

import streamlit as st

from ra.services import reference
from ra.services.reference import GuideEntryView
from ra.ui.components.rule_ref import RULE_PARAM
from ra.ui.components.voucher import voucher_table
from ra.ui.i18n import get_lang, t
from ra.ui.pages.lektioner import SELECTED_KEY as LESSON_KEY
from ra.ui.theme import notice, page_header, region_label, section_heading


def _entry(entry: GuideEntryView, lessons_page: st.Page, rules_page: st.Page) -> None:
    region_label(t("Affärshändelse"))
    st.html(f'<p class="ra-lesson-text">{escape(entry.text)}</p>')
    region_label(t("Verifikation"))
    st.caption(t("Exempel daterat {0}. Beloppen räknas fram av appens bokföringsmotor.",
                 entry.on))
    voucher_table(entry.voucher, with_balance=True)
    region_label(t("Regel och lektion"))
    rule_col, lesson_col = st.columns(2)
    with rule_col:
        st.page_link(rules_page, label=entry.rule_label, icon=":material/gavel:",
                     query_params={RULE_PARAM: entry.rule_id})
    if lesson_col.button(t("Lektion: {0}", entry.lesson_title), key=f"guide_{entry.entry_id}",
                         icon=":material/school:", type="tertiary"):
        st.session_state[LESSON_KEY] = entry.lesson_id
        st.switch_page(lessons_page)


def render(lessons_page: st.Page, rules_page: st.Page) -> None:
    lang = get_lang()
    page_header(t("Praktik"), t("Konteringsguide"),
                t("Vanliga affärshändelser och hur de bokförs, med ett exempel på varje "
                  "verifikation."))
    query = st.text_input(t("Sök"), key="guide_sok",
                          placeholder=t("Till exempel lön eller kundfaktura"))
    groups = reference.guide(lang, query)
    st.caption(t("{0} affärshändelser", sum(len(g.entries) for g in groups)))
    if not groups:
        notice("info", t("Ingen affärshändelse matchar sökningen."))
    for group in groups:
        section_heading(group.name, t("{0} st", len(group.entries)))
        for entry in group.entries:
            with st.expander(entry.title):
                _entry(entry, lessons_page, rules_page)

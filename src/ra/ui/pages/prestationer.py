"""Prestationer: the nivå with the XP left to the next one, the seven märken as a quiet list
with what each one asks for, and the table of nivåer.

Layout only; the märken are derived by services.profile each time the page loads.
"""

from html import escape

import streamlit as st

from ra.services import learner, profile
from ra.services.views import AchievementsView
from ra.ui.components.progress import progress_bar
from ra.ui.i18n import get_lang, t
from ra.ui.theme import kpi_row, page_header, section_heading, status_mark_html


def _levels(view: AchievementsView) -> None:
    level = view.level
    left = (t("{0} XP", level.xp_to_next) if level.xp_to_next is not None
            else t("Högsta nivån"))
    kpi_row(((t("Nivå"), t(level.name), "default"), (t("XP"), str(level.xp), "default"),
             (t("Kvar till nästa nivå"), left, "default")), columns=3)
    if level.next_name and level.xp_to_next is not None:
        next_row = next(r for r in view.levels if r.name == level.next_name)
        progress_bar(min(level.xp, next_row.min_xp), next_row.min_xp,
                     t("Mot nivån {0}", t(level.next_name)),
                     t("{0} av {1} XP", level.xp, next_row.min_xp))
    if level.next_needs_role:
        st.caption(t("Nästa nivå, {0}, kräver också att alla färdigheter för {1} är Kompetent.",
                     t(level.next_name), level.next_needs_role))


def _badges(view: AchievementsView) -> None:
    earned = sum(b.earned for b in view.badges)
    section_heading(t("Märken"), t("{0} av {1} märken", earned, len(view.badges)))
    items = []
    for badge in view.badges:
        mark = (status_mark_html("done", t("Uppnått")) if badge.earned
                else status_mark_html("open", t("Inte uppnått ännu")))
        items.append(f'<li class="ra-badge{" earned" if badge.earned else ""}">'
                     f'<div class="ra-badge-head"><strong>{escape(badge.name)}</strong>{mark}'
                     f'</div><p class="ra-muted">{escape(badge.description)}</p></li>')
    st.html(f'<ul class="ra-badges">{"".join(items)}</ul>')
    st.caption(t("Märkena räknas fram ur dina svar varje gång sidan laddas, så de har inget "
                 "datum."))


def _level_table(view: AchievementsView) -> None:
    section_heading(t("Nivåer"))
    head = (f"<tr><th>{escape(t('Nivå'))}</th>"
            f'<th class="ra-amount">{escape(t("XP från"))}</th>'
            f"<th>{escape(t('Kräver Kompetent i'))}</th><th>{escape(t('Status'))}</th></tr>")
    rows = "".join(
        f"<tr><td>{escape(t(row.name))}</td><td class=\"ra-amount\">{row.min_xp}</td>"
        f"<td>{escape(row.role or '')}</td>"
        f"<td>{status_mark_html('done', t('Uppnådd')) if row.reached else ''}</td></tr>"
        for row in view.levels)
    st.html(f'<table class="ra-table">{head}{rows}</table>')
    st.caption(t("Du får XP för rätta svar: full XP utan tips på första försöket, halv XP med "
                 "tips. Ett fel svar och ett nytt försök på samma uppgift ger ingen XP."))
    st.caption(t("Nivåer, rollmål och Kompetent är appens egen bedömning av vad du har övat. "
                 "De är ingen examen, certifiering eller behörighet."))


def render() -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    page_header(t("Min utveckling"), t("Prestationer"),
                t("Märken och nivåer visar vad du har visat att du kan."))
    view = profile.achievements(learner_id, lang)
    _levels(view)
    _badges(view)
    _level_table(view)

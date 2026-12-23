"""Kompetensprofil: progress toward the role targets first, then every skill in one expander
per module with a summary in the label: its state as a shape and a word, its share right as
a bar, its attempts, the day it was last practised and the next repetition, and the passed
exams.

Layout only; every figure comes from services.profile.
"""

from collections.abc import Sequence
from html import escape

import streamlit as st

from ra.services import learner, profile
from ra.services.views import ProfileSkillView, ProfileView
from ra.ui.components.progress import progress_bar_html
from ra.ui.components.states import empty_state
from ra.ui.i18n import get_lang, t
from ra.ui.labels import STATE_MARKS, STATE_NAMES
from ra.ui.theme import page_header, section_heading, status_mark_html

HELP = (
    "Nivån för en färdighet ändras bara genom rättade svar. Att läsa en lektion räknas inte.",
    "Kompetent kräver minst 5 försök och minst 80 % rätt utan tips bland de 8 senaste, varav "
    "en kontering.",
    "Befäst kräver två lyckade repetitioner på senare dagar. Repetitionen kommer tillbaka "
    "efter en, tre och sju dagar.",
    "Rollmålen visar hur många av rollens färdigheter som är Kompetent eller Befäst.",
)


def _roles(view: ProfileView) -> None:
    """Each role target as a panel: the share of its skills done, and the skills left."""
    section_heading(t("Mot rollmålen"))
    names = {s.skill_id: s.name for s in view.skills}
    cells = []
    for role in view.roles:
        bar = progress_bar_html(role.done, role.total, t("Mot {0}", role.name),
                                t("{0} av {1} färdigheter", role.done, role.total))
        if role.missing:
            left = ", ".join(f"{skill} {names.get(skill, '')}".strip() for skill in role.missing)
            note = escape(t("Kvar till Kompetent: {0}", left))
        else:
            note = escape(t("Alla färdigheter för rollen är Kompetent eller Befäst."))
        cells.append(f'<div class="ra-role"><h3>{escape(role.name)}</h3>{bar}'
                     f'<p class="ra-muted">{note}</p></div>')
    st.html(f'<div class="ra-roles">{"".join(cells)}</div>')
    st.caption(t("Nivåer, rollmål och Kompetent är appens egen bedömning av vad du har övat. "
                 "De är ingen examen, certifiering eller behörighet."))


def _accuracy(skill: ProfileSkillView) -> str:
    """Share right among the latest attempts as a small bar with the figure beside it."""
    if skill.recent_percent is None:
        return f'<span class="ra-muted">{escape(t("Inga försök ännu"))}</span>'
    return (f'<span class="ra-minibar" aria-hidden="true"><span style="width: '
            f'{skill.recent_percent}%"></span></span>'
            f'<span class="ra-minibar-value">{skill.recent_percent} %</span>')


def _repetition(skill: ProfileSkillView) -> str:
    if skill.due_on is None:
        return ""
    count = (t("1 lyckad repetition") if skill.repetitions_ok == 1
             else t("{0} lyckade repetitioner", skill.repetitions_ok))
    return f'{escape(skill.due_on)}<br><span class="ra-muted">{escape(count)}</span>'


def _matrix(skills: Sequence[ProfileSkillView]) -> str:
    head = "".join(f"<th>{escape(t(label))}</th>" for label in (
        "Färdighet", "Nivå", "Rätt bland de senaste", "Försök", "Senast övad",
        "Nästa repetition"))
    rows = "".join(
        f"<tr><td><strong>{escape(s.skill_id)}</strong> {escape(s.name)}</td>"
        f"<td>{status_mark_html(STATE_MARKS[s.state.value], t(STATE_NAMES[s.state.value]))}</td>"
        f'<td class="ra-matrix-bar">{_accuracy(s)}</td>'
        f'<td class="ra-amount">{s.total}</td><td>{escape(s.last_on or "")}</td>'
        f"<td>{_repetition(s)}</td></tr>"
        for s in skills)
    return f'<table class="ra-table ra-matrix"><tr>{head}</tr>{rows}</table>'


def _summary(title: str, skills: Sequence[ProfileSkillView]) -> str:
    done = sum(skill.state in profile.COMPETENT for skill in skills)
    return f"**{title}** · " + t("{0} av {1} Kompetent eller Befäst", done, len(skills))


def _skills(view: ProfileView) -> None:
    """The skills grouped by module, in the order of the course. The first module with a
    practised skill still below Kompetent is open."""
    section_heading(t("Färdigheter"))
    modules: dict[str, list[ProfileSkillView]] = {}
    for skill in view.skills:
        modules.setdefault(skill.module_title, []).append(skill)
    current = next((s.module_title for s in view.skills
                    if s.total and s.state not in profile.COMPETENT), None)
    for title, skills in modules.items():
        with st.expander(_summary(title, skills), expanded=title == current):
            st.html(_matrix(skills))


def _exams(view: ProfileView) -> None:
    section_heading(t("Godkända prov"))
    if not view.exams:
        st.caption(t("Inga godkända prov ännu. Proven finns under Prov."))
        return
    items = []
    for exam in view.exams:
        result = t("{0} av {1} rätt ({2} %), godkänt {3}.", exam.correct, exam.total,
                   exam.percent, exam.on)
        items.append(f"<li>{status_mark_html('done', exam.title)} "
                     f'<span class="ra-muted">{escape(result)}</span></li>')
    st.html(f'<ul class="ra-list">{"".join(items)}</ul>')


def render() -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    page_header(t("Min utveckling"), t("Kompetensprofil"),
                t("Här ser du hur säker du är på varje färdighet och hur nära du är rollmålen."),
                [t(point) for point in HELP])
    view = profile.competence_profile(learner_id, lang)
    if not view.has_history:
        empty_state(t("Profilen fylls i när du svarar"),
                    t("Din profil fylls i när du svarar på övningar. Varje rättat svar räknas, "
                      "och nivån för en färdighet ändras bara genom svar."))
    _roles(view)
    _skills(view)
    _exams(view)

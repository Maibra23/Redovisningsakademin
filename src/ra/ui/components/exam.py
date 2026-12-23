"""Shared parts of Prov and Placeringstest: the items with a question navigator while the
learner answers, and the result per skill and per item after submission.

Every item stays drawn on the same run, because Streamlit forgets the state of a widget
that is not drawn and answers would be lost; the navigator links jump to each item.
"""

from collections.abc import Sequence
from html import escape

import streamlit as st

from ra.services.views import ExamItemResultView, ExerciseView
from ra.ui.components.exercise import exercise_question
from ra.ui.components.feedback_panel import feedback_panel
from ra.ui.components.progress import progress_bar
from ra.ui.i18n import t
from ra.ui.labels import PROBLEM_TEXTS
from ra.ui.theme import panel, section_heading

ANCHOR = "uppgift-{0}"


def _navigator(count: int) -> None:
    links = "".join(f'<a href="#{ANCHOR.format(n)}">{n}</a>' for n in range(1, count + 1))
    st.html(f'<nav class="ra-qnav" aria-label="{escape(t("Gå till uppgift"))}">'
            f'<span class="ra-qnav-label">{escape(t("Gå till uppgift"))}</span>{links}</nav>')


def exam_items(items: Sequence[ExerciseView]) -> list[object]:
    """Every item in its own panel, with a navigator above; returns the answers as typed."""
    _navigator(len(items))
    answers = []
    for number, item in enumerate(items, start=1):
        with panel(f"ra-panel-item-{number}"):
            st.html(f'<div id="{ANCHOR.format(number)}" class="ra-qitem">'
                    f'{escape(t("Uppgift {0} av {1}", number, len(items)))}</div>')
            answers.append(exercise_question(item))
    return answers


def result_by_skill(items: Sequence[ExamItemResultView]) -> None:
    """Right and wrong per skill, in the order the skills first appear."""
    skills: dict[str, list] = {}
    for item in items:
        if item.skill_id:
            entry = skills.setdefault(item.skill_id, [item.skill_name, 0, 0])
            entry[1] += item.correct
            entry[2] += 1
    if not skills:
        return
    section_heading(t("Resultat per färdighet"))
    for skill_id, (name, right, total) in skills.items():
        progress_bar(right, total, f"{skill_id} {name}", t("{0} av {1} rätt", right, total))


def _answer_html(lines: tuple[str, ...]) -> str:
    body = "<br>".join(escape(line) for line in lines) or escape(t("Inget svar."))
    return f'<p class="ra-muted"><strong>{escape(t("Ditt svar"))}:</strong><br>{body}</p>'


def item_results(items: Sequence[ExamItemResultView], show_answers: bool) -> None:
    """Each item with its feedback; the wrong ones are open, the right ones closed."""
    section_heading(t("Dina svar"))
    for item in items:
        verdict = t("✓ Rätt") if item.correct else t("✗ Fel")
        label = " · ".join(part for part in (t("Uppgift {0}", item.number), verdict,
                                             item.skill_name) if part)
        with st.expander(label, expanded=not item.correct):
            if show_answers:
                st.html(_answer_html(item.answer))
            for problem in item.problems:
                st.warning(t(PROBLEM_TEXTS[problem]), icon=":material/edit:")
            feedback_panel(item.feedback)

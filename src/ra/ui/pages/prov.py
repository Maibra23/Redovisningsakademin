"""Prov: the list of exams, a start screen with the exam's facts, the exam in progress
and the result.

Layout and widgets only; drawing, grading and storing are in services.exams.
During an exam there are no tips, no AI controls and no feedback; the page
keeps only the exam id and its seed. After submission the result is kept in
session state until the learner goes back to the list. Earlier attempts are
listed on the start screen and can be opened again, also after a reload,
because their answers are stored.
"""

from html import escape

import streamlit as st

from ra.services import exams, learner
from ra.services.views import ExamAttemptView, ExamResultView, ExamSummaryView, ExamView
from ra.ui.components.exam import exam_items, item_results, result_by_skill
from ra.ui.components.states import confirm_dialog
from ra.ui.i18n import get_lang, t
from ra.ui.theme import (
    info_box,
    kpi_row,
    page_header,
    panel,
    section_heading,
    stat_strip,
    status_mark_html,
)

ACTIVE_KEY = "prov_aktivt"
RESULT_KEY = "prov_resultat"
REVIEW_KEY = "prov_granska"
CHOSEN_KEY = "prov_valt"


def _choose(exam_id: str | None) -> None:
    st.session_state[CHOSEN_KEY] = exam_id


def _start(exam_id: str, lang: str) -> None:
    view = exams.start(lang, exam_id)
    st.session_state[ACTIVE_KEY] = {"exam_id": view.exam_id, "seed": view.seed}


def _leave() -> None:
    for key in (ACTIVE_KEY, RESULT_KEY, REVIEW_KEY, CHOSEN_KEY):
        st.session_state.pop(key, None)


def _open_attempt(result_id: int) -> None:
    st.session_state[REVIEW_KEY] = result_id


def _status(view: ExamSummaryView) -> str:
    if view.best_correct is None:
        return status_mark_html("open", t("Inte gjort ännu."))
    if view.passed:
        return status_mark_html("done", t("Godkänt"))
    return status_mark_html("active", t("Inte godkänt ännu"))


def _row(view: ExamSummaryView) -> None:
    """One exam in the list: title, size and state, and a button to its start screen."""
    facts = escape(t("{0} uppgifter. Godkänt från {1} %.", view.items, view.pass_percent))
    with panel(f"ra-panel-{view.exam_id}"):
        text_col, action_col = st.columns([4, 1], vertical_alignment="center")
        with text_col:
            st.markdown(f"**{view.title}**")
            st.html(f'<p class="ra-muted">{facts} &nbsp; {_status(view)}</p>')
        action_col.button(t("Öppna"), key=f"oppna_prov_{view.exam_id}", width="stretch",
                          on_click=_choose, args=(view.exam_id,))


def _attempt_row(attempt: ExamAttemptView) -> None:
    text, action = st.columns([3, 1], vertical_alignment="center")
    status = t("Godkänt") if attempt.passed else t("Inte godkänt")
    text.write(t("{0}: {1} av {2} rätt ({3} %). {4}.", attempt.taken_on, attempt.correct,
                 attempt.total, attempt.percent, status))
    if attempt.reviewable:
        action.button(t("Granska"), key=f"granska_{attempt.result_id}", width="stretch",
                      on_click=_open_attempt, args=(attempt.result_id,))
    else:
        action.caption(t("Svaren sparades inte."))


def _start_screen(view: ExamSummaryView, lang: str) -> None:
    """The exam's facts and rules, with Starta provet as the one primary action."""
    section_heading(view.title)
    best = (t("{0} av {1} rätt ({2} %)", view.best_correct, view.items, view.best_percent)
            if view.best_correct is not None else t("Inte gjort ännu."))
    stat_strip(((t("Uppgifter"), str(view.items)),
                (t("Godkänt från"), f"{view.pass_percent} %"),
                (t("Bästa resultat"), best),
                (t("Antal försök"), str(view.attempts))))
    info_box(t("Under provet finns inga tips, ingen AI-hjälp och ingen återkoppling. Du ser "
               "resultatet när du lämnar in. Godkänt från {0} %.", view.pass_percent))
    st.caption(t("Svaren finns bara i webbläsaren tills du lämnar in. Om du laddar om sidan "
                 "börjar provet om med tomma svar."))
    start_col, back_col = st.columns(2)
    start_col.button(t("Starta provet"), key=f"starta_{view.exam_id}", width="stretch",
                     type="primary", on_click=_start, args=(view.exam_id, lang))
    back_col.button(t("Tillbaka till proven"), width="stretch", on_click=_choose, args=(None,))
    if view.attempts:
        section_heading(t("Tidigare försök"))
        for attempt in exams.attempts(learner.get_or_create(), lang, view.exam_id):
            _attempt_row(attempt)


def _exam(view: ExamView, lang: str) -> None:
    learner_id = learner.get_or_create()
    section_heading(view.title, t("Godkänt från {0} %", view.pass_percent))
    st.caption(t("Inga tips och ingen återkoppling förrän du lämnar in."))
    answers = exam_items(view.items)
    submit, cancel = st.columns(2)
    if submit.button(t("Lämna in provet"), type="primary", width="stretch"):
        st.session_state[RESULT_KEY] = exams.submit(learner_id, lang, view.exam_id, view.seed,
                                                    answers)
        st.session_state.pop(ACTIVE_KEY, None)
        st.rerun()
    if cancel.button(t("Avbryt provet"), width="stretch"):
        confirm_dialog(t("Avbryt provet?"),
                       t("Dina svar sparas inte och provet räknas inte som ett försök."),
                       t("Avbryt provet"), _leave, "avbryt_prov")


def _result(result: ExamResultView) -> None:
    section_heading(result.title)
    if result.taken_on:
        st.caption(t("Försöket gjordes {0}.", result.taken_on))
    kpi_row(((t("Resultat"),
              t("{0} av {1} rätt ({2} %)", result.correct, result.total, result.percent),
              "default"),
             (t("Godkänt från {0} %", result.pass_percent),
              t("✓ Godkänt") if result.passed else t("✗ Inte godkänt"),
              "success" if result.passed else "danger")))
    if result.badge:
        st.success(t("Märke: {0}. Du har klarat slutprovet.", result.badge),
                   icon=":material/workspace_premium:")
    if not result.taken_on:
        st.caption(t("Provet är godkänt och räknas in i din nivå för varje färdighet.")
                   if result.passed else
                   t("Resultatet är sparat. Ett prov räknas in i din nivå först när det är "
                     "godkänt."))
    st.button(t("Tillbaka till proven"), type="primary", on_click=_leave, key="tillbaka_overst")
    result_by_skill(result.items)
    item_results(result.items, show_answers=True)


def render() -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    page_header(t("Lär"), t("Prov"),
                t("Proven visar vad du kan utan ledtrådar. Varje prov har nya siffror."))
    result = st.session_state.get(RESULT_KEY)
    if result is not None:
        _result(result)
        return
    review = st.session_state.get(REVIEW_KEY)
    if review is not None:
        _result(exams.review(learner_id, lang, review))
        return
    active = st.session_state.get(ACTIVE_KEY)
    if active is not None:
        _exam(exams.exam_view(lang, active["exam_id"], active["seed"]), lang)
        return
    summaries = exams.exam_list(learner_id, lang)
    if not summaries:
        info_box(t("Det finns inga publicerade prov ännu."))
        return
    chosen = next((s for s in summaries if s.exam_id == st.session_state.get(CHOSEN_KEY)), None)
    if chosen is not None:
        _start_screen(chosen, lang)
        return
    for view in summaries:
        _row(view)

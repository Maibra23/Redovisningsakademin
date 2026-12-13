"""Lektioner: the module list with progress, and one lesson in four steps.

The list shows each module with a progress bar and its lessons as one compact row
each. A lesson shows one step at a time, chosen in a step control that marks the done
steps: Förklara (the four fields and the rules), Visa (worked example with underlag,
verifikation, reasons, T-konton, the accounting equation and the effect on the
reports), Gör (exercises with new numbers and tips) and Kontroll (a short check
without tips). Exercises answered right are marked, and a finished lesson leads on to
the next lesson and to Övningar. Layout and widgets only; the content and the progress
come from services.lessons.
"""

import uuid
from functools import partial
from html import escape

import streamlit as st

from ra.services import learner, lessons, practice
from ra.services.lessons import LessonView, ModuleView
from ra.ui.components.document_viewer import document_viewer
from ra.ui.components.exercise import exercise_body, forget_instance, stored_result
from ra.ui.components.progress import progress_bar
from ra.ui.components.report_effect import effect_table
from ra.ui.components.stepper import DONE_ICON, step_buttons, step_control
from ra.ui.components.t_account import t_accounts
from ra.ui.components.voucher import voucher_table
from ra.ui.i18n import get_lang, t
from ra.ui.pages.ovningar import SKILL_KEY
from ra.ui.theme import info_box, page_title, section_heading

SELECTED_KEY = "lektion_vald"
SLOT_PREFIX = "lektion_instans_"
RULE_PARAM = "regel"
FIELDS = (("vad", "Vad"), ("varfor", "Varför"), ("hur", "Hur"), ("nar", "När"))
SIDE_NAMES = {"debet": "debet", "kredit": "kredit"}
STEP_PREFIX = "steg_"
VISITED_PREFIX = "lektion_besokt_"
STEPS = ("1 Förklara", "2 Visa", "3 Gör", "4 Kontroll")
EXPLAIN, SHOW, PRACTISE, CHECK = range(4)


def _paragraph(text: str) -> None:
    st.html(f'<p class="ra-lesson-text">{escape(text)}</p>')


def _open(lesson_id: str | None) -> None:
    if lesson_id is None:
        st.session_state.pop(SELECTED_KEY, None)
    else:
        st.session_state[SELECTED_KEY] = lesson_id


def _module(view: ModuleView) -> None:
    """A module with its progress and one row per lesson: the whole row opens the lesson,
    so it stays one row on a phone too."""
    section_heading(f"{view.module_id.upper()} {view.title}")
    st.html(f'<p class="ra-lead">{escape(view.description)}</p>')
    total = len(view.lessons)
    progress_bar(view.done_count, total, t("Lektioner klara"),
                 t("{0} av {1} lektioner klara", view.done_count, total))
    with st.container(key=f"ra-lessonlist-{view.module_id}"):
        for summary in view.lessons:
            state = t("Klar") if summary.done else t("Inte klar")
            st.button(f"{summary.title} · {state}", key=f"oppna_{summary.lesson_id}",
                      type="tertiary", width="stretch", on_click=_open,
                      args=(summary.lesson_id,),
                      icon=DONE_ICON if summary.done else ":material/radio_button_unchecked:")


def _overview(learner_id: uuid.UUID, lang: str) -> None:
    page_title(t("Lär"), t("Lektioner"),
               t("Varje lektion förklarar, visar ett exempel, låter dig öva och avslutas "
                 "med en kontroll."))
    modules = lessons.modules(learner_id, lang)
    if not modules:
        info_box(t("Det finns inga publicerade lektioner ännu."))
        return
    for view in modules:
        _module(view)


def _simplification(view: LessonView) -> None:
    if view.simplification:
        info_box(t("Förenklat exempel: {0}", view.simplification))


def _explain(view: LessonView, rules_page: st.Page) -> None:
    for field, label in FIELDS:
        section_heading(t(label))
        _paragraph(getattr(view, field))
    _simplification(view)
    if view.rules:
        section_heading(t("Regler"))
        for rule in view.rules:
            st.page_link(rules_page, label=f"{rule.reference}: {rule.title}",
                         icon=":material/gavel:", query_params={RULE_PARAM: rule.rule_id})


def _equation(view: LessonView) -> None:
    """Tillgångar = Eget kapital och skulder, with both totals after the example."""
    example = view.example
    label = escape(t("Bokföringsekvationen"))
    st.html(
        f'<div class="ra-equation" role="group" aria-label="{label}">'
        f'<div class="ra-equation-side"><span class="ra-equation-label">'
        f'{escape(t("Tillgångar"))}</span>'
        f'<span class="ra-amount">{escape(example.total_assets)}</span></div>'
        f'<span class="ra-equation-sign" aria-hidden="true">=</span>'
        f'<div class="ra-equation-side"><span class="ra-equation-label">'
        f'{escape(t("Eget kapital och skulder"))}</span>'
        f'<span class="ra-amount">{escape(example.total_equity_liabilities)}</span></div></div>')
    st.caption(t("Tillgångarna är alltid lika stora som eget kapital och skulder tillsammans, "
                 "efter varje verifikation."))


def _show(view: LessonView) -> None:
    """The worked example in reading order: story, underlag, verifikation, reasons,
    T-konton, the accounting equation and the effect on the reports."""
    example = view.example
    _paragraph(example.text)
    _simplification(view)
    document_viewer(example.document)
    section_heading(t("Verifikation"))
    voucher_table(example.voucher, with_balance=True)
    if example.reasons:
        section_heading(t("Varför varje rad"))
        st.html('<ul class="ra-reasons">' + "".join(
            f"<li><strong>{reason.account} {escape(reason.name)}, "
            f"{escape(t(SIDE_NAMES[reason.side]))}:</strong> {escape(reason.text)}</li>"
            for reason in example.reasons) + "</ul>")
    section_heading(t("Som T-konton"))
    st.caption(t("Varje konto som en T: debet till vänster och kredit till höger."))
    t_accounts(example.voucher)
    section_heading(t("Effekt på rapporterna"))
    _equation(view)
    income_col, balance_col = st.columns(2)
    with income_col:
        effect_table(t("Resultaträkning"), example.income_lines)
    with balance_col:
        effect_table(t("Tillgångar"), example.balance_assets,
                     (t("Summa tillgångar"), example.total_assets))
        effect_table(t("Eget kapital och skulder"), example.balance_equity_liabilities,
                     (t("Summa eget kapital och skulder"), example.total_equity_liabilities))


def _replace(slot: str, exercise_id: str, seed: int) -> None:
    """Click callback of "Ny uppgift": the next run starts a new instance in the slot."""
    st.session_state.pop(slot, None)
    forget_instance(exercise_id, seed)


@st.fragment
def _slot(learner_id: uuid.UUID, lang: str, exercise_id: str, hints: bool, context: str,
          known_correct: bool) -> None:
    """One exercise. Its first right answer reruns the whole page, so the marks in the
    picker and the end of the lesson show at once."""
    slot = SLOT_PREFIX + exercise_id
    view = practice.start_exercise(lang, exercise_id, st.session_state.get(slot))
    st.session_state[slot] = view.seed
    before = stored_result(view)
    exercise_body(learner_id, view, lang, hints=hints, context=context,
                  on_new=partial(_replace, slot, view.exercise_id, view.seed))
    result = stored_result(view)
    just_right = result is not None and result.feedback.correct and result is not before
    if just_right and not known_correct:
        st.rerun()
    if context == lessons.KONTROLL and result is not None and result.feedback.correct:
        st.success(t("Rätt på kontrollen."), icon=":material/check_circle:")


def _mark(text: str, right: bool) -> str:
    return t("{0} (✓ rätt)", text) if right else text


def _practise(learner_id: uuid.UUID, lang: str, view: LessonView) -> None:
    ids = view.exercise_ids
    chosen = st.radio(t("Övning"), list(range(len(ids))), horizontal=True,
                      key=f"gor_{view.lesson_id}",
                      format_func=lambda i: _mark(t("Övning {0}", i + 1),
                                                  ids[i] in view.correct_ids))
    exercise_id = ids[chosen]
    _slot(learner_id, lang, exercise_id, True, practice.CONTEXT,
          exercise_id in view.correct_ids)


def _next_steps(view: LessonView, practice_page: st.Page) -> None:
    with st.container(border=True):
        st.subheader(t("Lektionen är klar"), anchor=False)
        if view.next_lesson is not None:
            st.write(t("Nästa lektion är {0}.", view.next_lesson.title))
        else:
            st.write(t("Det här var den sista lektionen. Öva vidare med nya siffror."))
        next_col, practise_col = st.columns(2)
        if view.next_lesson is not None:
            next_col.button(t("Nästa lektion"), type="primary", width="stretch",
                            icon=":material/arrow_forward:", on_click=_open,
                            args=(view.next_lesson.lesson_id,))
        if view.practice_skill is not None and practise_col.button(
                t("Öva på färdigheten"), width="stretch", icon=":material/fitness_center:"):
            st.session_state[SKILL_KEY] = view.practice_skill
            st.switch_page(practice_page)


def _check(learner_id: uuid.UUID, lang: str, view: LessonView, practice_page: st.Page) -> None:
    info_box(t("Kontrollen har inga tips. Lektionen är klar när du har svarat rätt på "
               "varje fråga i kontrollen."))
    for number, exercise_id in enumerate(view.check_ids, start=1):
        right = exercise_id in view.correct_ids
        if len(view.check_ids) > 1:
            st.subheader(_mark(t("Fråga {0}", number), right), anchor=False)
        _slot(learner_id, lang, exercise_id, False, lessons.KONTROLL, right)
    if view.key_points:
        with st.container(border=True):
            st.subheader(t("Det viktigaste i lektionen"), anchor=False)
            st.html('<ul class="ra-reasons">'
                    + "".join(f"<li>{escape(point)}</li>" for point in view.key_points)
                    + "</ul>")
    if view.done:
        _next_steps(view, practice_page)


def _lesson(learner_id: uuid.UUID, lang: str, lesson_id: str, rules_page: st.Page,
            practice_page: st.Page) -> None:
    try:
        view = lessons.lesson(learner_id, lang, lesson_id)
    except lessons.LessonError:
        _open(None)
        st.rerun()
    st.button(t("Till alla lektioner"), icon=":material/arrow_back:", on_click=_open,
              args=(None,))
    page_title(f"{view.module_id.upper()} {view.module_title}", view.title)
    st.caption(t("Materialet är till för utbildning och är inte juridisk eller skattemässig "
                 "rådgivning."))
    if view.done:
        st.success(t("Du har klarat kontrollen i den här lektionen."),
                   icon=":material/check_circle:")
    key = STEP_PREFIX + view.lesson_id
    visited: set[int] = st.session_state.setdefault(VISITED_PREFIX + view.lesson_id, set())
    shown = st.session_state.get(key, EXPLAIN)  # the step about to be drawn
    if shown in (EXPLAIN, SHOW):
        visited.add(shown)
    done = (EXPLAIN in visited, SHOW in visited,
            any(e in view.correct_ids for e in view.exercise_ids), view.done)
    step = step_control(key, [t(label) for label in STEPS], done)
    if step in (PRACTISE, CHECK):
        st.caption(t("Ett svar som du inte har rättat sparas inte när du byter steg."))
    if step == EXPLAIN:
        _explain(view, rules_page)
    elif step == SHOW:
        _show(view)
    elif step == PRACTISE:
        _practise(learner_id, lang, view)
    else:
        _check(learner_id, lang, view, practice_page)
    step_buttons(key, step, len(STEPS), primary_next=step in (EXPLAIN, SHOW))


def render(rules_page: st.Page, practice_page: st.Page) -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    selected = st.session_state.get(SELECTED_KEY)
    if selected:
        _lesson(learner_id, lang, selected, rules_page, practice_page)
    else:
        _overview(learner_id, lang)

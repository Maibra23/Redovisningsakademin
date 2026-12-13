"""Placeringstest: ten items across the course and the lesson to start with.

Layout and widgets only; drawing, grading and saving the starting point are in
services.placement. Like a prov, the test has no tips, no AI controls and no
feedback until it is handed in. The page keeps only the seed; the result is kept
in session state until the learner leaves it.
"""

import streamlit as st

from ra.services import learner, placement
from ra.services.views import PlacementResultView, PlacementView
from ra.ui.components.exam import exam_items, item_results, result_by_skill
from ra.ui.components.states import confirm_dialog
from ra.ui.i18n import get_lang, t
from ra.ui.pages.lektioner import SELECTED_KEY as LESSON_KEY
from ra.ui.theme import info_box, kpi_row, page_header, stat_strip

ACTIVE_KEY = "placering_aktiv"
RESULT_KEY = "placering_resultat"


def _start(lang: str) -> None:
    st.session_state[ACTIVE_KEY] = placement.start(lang).seed


def _leave() -> None:
    st.session_state.pop(ACTIVE_KEY, None)
    st.session_state.pop(RESULT_KEY, None)


def _intro(lang: str, lessons_page: st.Page) -> None:
    """The test's facts and Starta testet; a saved starting point can be opened instead."""
    stat_strip(((t("Uppgifter"), "10"), (t("Återkoppling"), t("Efter inlämningen")),
                (t("Påverkar din nivå"), t("Nej"))))
    info_box(t("Testet har tio uppgifter från hela kursen, från grunderna till rapporterna. Svara "
               "så gott du kan och hoppa över det du inte kan. Resultatet föreslår vilken lektion "
               "du ska börja med. Det ändrar inte din nivå för någon färdighet."))
    start = placement.start_lesson(learner.get_or_create(), lang)
    if start is not None:
        st.write(t("Din startpunkt från förra testet: {0}.", start[1]))
        _open_button(start[0], lessons_page, "placering_oppna_sparad", primary=False)
    st.button(t("Starta testet"), type="primary", on_click=_start, args=(lang,))


def _test(view: PlacementView, lang: str) -> None:
    answers = exam_items(view.items)
    submit, cancel = st.columns(2)
    if submit.button(t("Lämna in testet"), type="primary", width="stretch"):
        st.session_state[RESULT_KEY] = placement.submit(learner.get_or_create(), lang,
                                                        view.seed, answers)
        st.session_state.pop(ACTIVE_KEY, None)
        st.rerun()
    if cancel.button(t("Avbryt testet"), width="stretch"):
        confirm_dialog(t("Avbryt testet?"), t("Dina svar sparas inte."), t("Avbryt testet"),
                       _leave, "avbryt_placering")


def _open_button(lesson_id: str, lessons_page: st.Page, key: str, primary: bool = True) -> None:
    if st.button(t("Öppna lektionen"), key=key, type="primary" if primary else "secondary",
                 icon=":material/school:"):
        st.session_state[LESSON_KEY] = lesson_id
        st.session_state.pop(RESULT_KEY, None)
        st.switch_page(lessons_page)


def _result(result: PlacementResultView, lessons_page: st.Page) -> None:
    kpi_row(((t("Resultat"), t("{0} av {1} rätt", result.correct, result.total), "default"),
             (t("Börja med"), result.lesson_title, "default")))
    st.write(t("Du klarade alla uppgifter. Gå igenom den sista lektionen och pröva sedan "
               "Bokföringssimulatorn eller slutprovet.") if result.all_right else
             t("Börja med lektionen {0}. De lektioner som kommer före den visade du att du "
               "redan kan.", result.lesson_title))
    st.caption(t("Startpunkten är sparad och används för ditt nästa steg på Översikt. Testet "
                 "räknas inte in i din nivå."))
    _open_button(result.lesson_id, lessons_page, "placering_oppna")
    result_by_skill(result.items)
    item_results(result.items, show_answers=False)
    st.button(t("Gör testet igen"), on_click=_leave)


def render(lessons_page: st.Page) -> None:
    lang = get_lang()
    page_header(t("Lär"), t("Placeringstest"),
               t("Tio uppgifter som visar var i kursen du kan börja."))
    if not placement.available(lang):
        info_box(t("Placeringstestet finns inte ännu."))
        return
    result = st.session_state.get(RESULT_KEY)
    if result is not None:
        _result(result, lessons_page)
        return
    seed = st.session_state.get(ACTIVE_KEY)
    if seed is not None:
        _test(placement.test_view(lang, seed), lang)
        return
    _intro(lang, lessons_page)

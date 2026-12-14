"""Inställningar in three sections: the language, saving and coming back with the sparkod
(with a copy button) and what is stored, and a separate "Börja om" zone where Återställ
simulatorn and Radera min progression each ask for confirmation in a dialog
(methodology section 3.6).

Layout and widgets only; the actions are services.simulator.reset and
services.learner.delete_all. Återställ starts a new simulator run; the old
run's verifikationer stay stored, so nothing booked is changed or lost.
"""

import uuid
from urllib.parse import urlencode, urlsplit

import streamlit as st

from ra.services import learner, simulator
from ra.ui.components.states import confirm_dialog
from ra.ui.i18n import LANG_KEY, LANGUAGES, get_lang, t
from ra.ui.theme import notice, page_header, panel, section_heading

LANGUAGE_CHOICE_KEY = "installning_sprak"
MESSAGE_KEY = "installning_meddelande"
RESET_DONE = "Simulatorn har börjat om med nya belopp."
DELETE_DONE = "Din progression är raderad. Du har fått en ny sparkod."


def _choose_language() -> None:
    st.session_state[LANG_KEY] = st.session_state[LANGUAGE_CHOICE_KEY]


def _link(code: str) -> str:
    """The app's address with the sparkod, from the address the browser used."""
    try:
        parts = urlsplit(st.context.url or "")
    except (AttributeError, ValueError):
        return f"?{urlencode({learner.CODE_PARAM: code})}"
    base = f"{parts.scheme}://{parts.netloc}/" if parts.netloc else ""
    return f"{base}?{urlencode({learner.CODE_PARAM: code})}"


def _language() -> None:
    section_heading(t("Språk"))
    st.session_state[LANGUAGE_CHOICE_KEY] = get_lang()
    st.radio(t("Språk"), list(LANGUAGES), format_func=LANGUAGES.__getitem__,
             key=LANGUAGE_CHOICE_KEY, horizontal=True, on_change=_choose_language,
             label_visibility="collapsed")


def _code() -> None:
    section_heading(t("Spara och fortsätt"))
    st.write(t("Länken nedan ger tillgång till din progression. Spara den som bokmärke, eller "
               "öppna den på en annan enhet för att fortsätta där. Den som får länken kan se "
               "och ändra din progression, så dela den inte."))
    code = learner.current_code()
    if code:
        st.code(_link(code), language=None)
        st.caption(t("Kopiera länken med knappen till höger i rutan."))
    notice("info", t("Appen sparar inga personuppgifter. Det som sparas är dina svar och din "
                     "progression, kopplade till sparkoden."))


def _reset(learner_id: uuid.UUID) -> None:
    simulator.reset(learner_id)
    st.session_state[MESSAGE_KEY] = RESET_DONE


def _delete(learner_id: uuid.UUID) -> None:
    learner.delete_all(learner_id)
    st.session_state[MESSAGE_KEY] = DELETE_DONE


def _start_over(learner_id: uuid.UUID) -> None:
    """The actions that cannot be undone, apart from the rest and behind a confirmation."""
    section_heading(t("Börja om"))
    with panel("ra-danger"):
        text_col, action_col = st.columns([3, 2], vertical_alignment="center")
        with text_col:
            st.markdown(f"**{t('Återställ simulatorn')}**")
            st.caption(t("Simulatorn börjar om med samma företag och nya belopp. Din övriga "
                         "progression påverkas inte."))
        if action_col.button(t("Återställ simulatorn"), key="aterstall_simulatorn",
                             width="stretch"):
            confirm_dialog(t("Återställ simulatorn?"),
                           t("Simulatorn börjar om med nya belopp. Det du har bokfört sparas "
                             "men visas inte längre."),
                           t("Återställ simulatorn"), lambda: _reset(learner_id),
                           "aterstall_dialog")
        text_col, action_col = st.columns([3, 2], vertical_alignment="center")
        with text_col:
            st.markdown(f"**{t('Radera min progression')}**")
            st.caption(t("Allt du har gjort raderas: svar, nivåer, XP, prov och simulatorn. "
                         "Sparkoden slutar att fungera och du får en ny."))
        if action_col.button(t("Radera min progression"), key="radera_progression",
                             width="stretch"):
            confirm_dialog(t("Radera din progression?"),
                           t("Allt du har gjort raderas och går inte att få tillbaka. "
                             "Sparkoden slutar att fungera."),
                           t("Radera min progression"), lambda: _delete(learner_id),
                           "radera_dialog")


def render() -> None:
    learner_id = learner.get_or_create()
    page_header(t("Min utveckling"), t("Inställningar"),
                t("Språk, din sparkod och att börja om."))
    message = st.session_state.pop(MESSAGE_KEY, None)
    if message:
        notice("success", t(message))
    _language()
    _code()
    _start_over(learner_id)

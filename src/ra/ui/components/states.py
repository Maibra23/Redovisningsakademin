"""Shared states: nothing to show yet, an error the learner should see, and a confirmation
before an action that cannot be undone. Every text is escaped; callers pass translated text.
"""

from collections.abc import Callable
from html import escape

import streamlit as st

from ra.ui.i18n import t
from ra.ui.theme import notice


def empty_state(title: str, text: str, target: st.Page | None = None,
                link_label: str = "") -> None:
    """A list or view with no data yet: what is missing, and where to go to fill it."""
    st.html(f'<div class="ra-empty"><h3>{escape(title)}</h3><p>{escape(text)}</p></div>')
    if target is not None:
        st.page_link(target, label=link_label, icon=":material/arrow_forward:")


def error_state(text: str) -> None:
    """A service error explained to the learner, in the error colour and with words."""
    notice("error", text)


def confirm_dialog(title: str, text: str, confirm_label: str,
                   on_confirm: Callable[[], None], key: str) -> None:
    """Open a dialog that runs ``on_confirm`` only after the learner confirms.

    Call it from a button click; the dialog closes with a rerun either way.
    """

    @st.dialog(title)
    def _dialog() -> None:
        st.write(text)
        confirm_col, cancel_col = st.columns(2)
        if confirm_col.button(confirm_label, type="primary", key=f"{key}_bekrafta",
                              width="stretch"):
            on_confirm()
            st.rerun()
        if cancel_col.button(t("Avbryt"), key=f"{key}_avbryt", width="stretch"):
            st.rerun()

    _dialog()

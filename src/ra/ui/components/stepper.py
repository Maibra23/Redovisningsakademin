"""Steps shown one at a time: a step control with the done steps marked, and Föregående
steg and Nästa steg at the end of a step.

Only the chosen step is drawn, so an answer typed but not yet graded in a step is not
kept when the learner moves to another step (decision D9, methodology section 7.3); graded
results are kept in session state and stay.
"""

from collections.abc import Sequence

import streamlit as st

from ra.ui.i18n import t

DONE_ICON = ":material/check_circle:"


def step_control(key: str, labels: Sequence[str], done: Sequence[bool]) -> int:
    """The steps as one control; returns the index of the chosen step. A done step has a
    check mark before its label, and the label always carries the step's name."""
    options = list(range(len(labels)))
    if st.session_state.get(key) not in options:
        st.session_state[key] = 0
    choice = st.segmented_control(
        t("Steg"), options, key=key, required=True, label_visibility="collapsed",
        format_func=lambda i: f"{DONE_ICON} {labels[i]}" if done[i] else labels[i])
    finished = [label for label, is_done in zip(labels, done, strict=True) if is_done]
    if finished:  # the icon is hidden from screen readers, so the words say it too
        st.caption(t("Klara steg: {0}.", ", ".join(finished)))
    return choice


def _go(key: str, index: int) -> None:
    st.session_state[key] = index


def step_buttons(key: str, index: int, count: int, primary_next: bool = True) -> None:
    """Föregående steg and Nästa steg. Make Nästa steg secondary on a step that already
    has its own primary action, so a view never has two."""
    back_col, next_col = st.columns(2)
    if index > 0:
        back_col.button(t("Föregående steg"), key=f"{key}_bakat_{index}", width="stretch",
                        icon=":material/arrow_back:", on_click=_go, args=(key, index - 1))
    if index + 1 < count:
        next_col.button(t("Nästa steg"), key=f"{key}_framat_{index}", width="stretch",
                        type="primary" if primary_next else "secondary",
                        icon=":material/arrow_forward:", on_click=_go, args=(key, index + 1))

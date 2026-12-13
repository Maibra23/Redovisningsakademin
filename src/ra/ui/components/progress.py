"""Progress bar drawn in HTML: a label, the count in words and a bar with
role="progressbar", so the state reads the same with or without colour."""

from html import escape

import streamlit as st

from ra.ui.i18n import t


def progress_bar_html(value: int, total: int, label: str, text: str = "") -> str:
    """The bar as HTML. ``text`` replaces the default count, "3 av 5"."""
    count = text or t("{0} av {1}", value, total)
    width = 0 if total <= 0 else max(0, min(100, round(100 * value / total)))
    return (
        f'<div class="ra-progress"><div class="ra-progress-head">'
        f'<span class="ra-progress-label">{escape(label)}</span>'
        f'<span class="ra-progress-count">{escape(count)}</span></div>'
        f'<div class="ra-progress-track" role="progressbar" aria-label="{escape(label)}" '
        f'aria-valuemin="0" aria-valuemax="{max(total, 0)}" aria-valuenow="{value}" '
        f'aria-valuetext="{escape(count)}">'
        f'<div class="ra-progress-fill" style="width: {width}%"></div></div></div>'
    )


def progress_bar(value: int, total: int, label: str, text: str = "") -> None:
    """A labelled progress bar on its own."""
    st.html(progress_bar_html(value, total, label, text))

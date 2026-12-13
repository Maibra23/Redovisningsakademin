"""Activity over the last 30 days as a calendar grid: one column per week, Monday at the
top, a darker cell for more graded answers and a red dot on days with more wrong than
right answers. A sentence and a legend say the same in words, so nothing depends on
colour, and the grid is one image for screen readers with that sentence as its name.
"""

from collections.abc import Sequence
from html import escape

import streamlit as st

from ra.services.views import ActivityDayView
from ra.ui.i18n import t

# Graded answers on a day from which a cell takes the next shade.
SHADE_FROM = (1, 5, 15)


def _shade(answers: int) -> int:
    return sum(answers >= limit for limit in SHADE_FROM)


def _cell(day: ActivityDayView) -> str:
    answers = day.correct + day.wrong
    classes = f"ra-heat-cell l{_shade(answers)}"
    if day.wrong > day.correct:
        classes += " wrong"
    title = t("{0}: {1} rätt och {2} fel", day.label, day.correct, day.wrong)
    return f'<div class="{classes}" title="{escape(title)}"></div>'


def activity_heatmap(days: Sequence[ActivityDayView]) -> None:
    """The grid, a summary sentence and the legend for the days given, oldest first."""
    if not days:
        return
    active = sum(1 for day in days if day.correct + day.wrong)
    right = sum(day.correct for day in days)
    wrong = sum(day.wrong for day in days)
    summary = (t("{0} aktiv dag av {1}. {2} rätt och {3} fel.", active, len(days), right, wrong)
               if active == 1 else
               t("{0} aktiva dagar av {1}. {2} rätt och {3} fel.", active, len(days), right,
                 wrong))
    padding = '<div class="ra-heat-cell pad"></div>' * days[0].on.weekday()
    cells = padding + "".join(_cell(day) for day in days)
    legend_cells = "".join(f'<span class="ra-heat-cell l{level}"></span>' for level in range(4))
    st.html(
        f'<div class="ra-heat">'
        f'<p class="ra-heat-summary">{escape(summary)}</p>'
        f'<div class="ra-heat-grid" role="img" aria-label="{escape(summary)}">{cells}</div>'
        f'<div class="ra-heat-legend" aria-hidden="true">'
        f'<span>{escape(t("Färre svar"))}</span>{legend_cells}'
        f'<span>{escape(t("Fler svar"))}</span><span class="ra-heat-gap"></span>'
        f'<span class="ra-heat-cell wrong"></span><span>{escape(t("Fler fel än rätt"))}</span>'
        f"</div></div>"
    )

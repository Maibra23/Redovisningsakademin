"""Charts drawn in HTML and CSS, so they follow the theme, print and read without colour.

Every figure comes from a service, computed by the engine; a chart only places the
bars. Each row names its post and states its amount in words and figures, so the bars
add a picture and never carry information on their own (methodology section 2.8).
"""

from collections.abc import Sequence
from dataclasses import dataclass
from html import escape

import streamlit as st

from ra.services.views import IncomeStatementView, ReportChangeView, VatReportView
from ra.ui.i18n import t

UP, DOWN, TOTAL = "up", "down", "total"
MINUS = "−"


def signed(amount: str) -> str:
    """An amount with a real minus sign, so a negative figure is easy to see."""
    return MINUS + amount[1:] if amount.startswith("-") else amount


@dataclass(frozen=True)
class _Step:
    label: str
    amount: str
    start: int  # öre, where the bar starts
    end: int  # öre, where the bar ends
    kind: str


def _bars(steps: Sequence[_Step], caption: str, legend: Sequence[tuple[str, str]]) -> str:
    """One row per step: the label, a bar on a common scale and the amount."""
    low = min([0, *(min(s.start, s.end) for s in steps)])
    high = max([0, *(max(s.start, s.end) for s in steps)])
    span = (high - low) or 1
    zero = 100 * (0 - low) / span
    rows = []
    for step in steps:
        left = 100 * (min(step.start, step.end) - low) / span
        width = 100 * abs(step.end - step.start) / span
        rows.append(
            f'<div class="ra-bar-row {step.kind}">'
            f'<span class="ra-bar-label">{escape(step.label)}</span>'
            f'<span class="ra-bar-track" aria-hidden="true">'
            f'<span class="ra-bar-zero" style="left: {zero:.2f}%"></span>'
            f'<span class="ra-bar" style="left: {left:.2f}%; width: {width:.2f}%"></span></span>'
            f'<span class="ra-bar-amount ra-amount">{escape(signed(step.amount))}</span></div>')
    keys = "".join(f'<span class="ra-bar-key {kind}"><span aria-hidden="true"></span>'
                   f"{escape(text)}</span>" for kind, text in legend)
    return (f'<figure class="ra-chart" aria-label="{escape(caption)}">'
            f'<figcaption>{escape(caption)}</figcaption>{"".join(rows)}'
            f'<div class="ra-bar-legend">{keys}</div></figure>')


def result_bridge(view: IncomeStatementView) -> None:
    """Resultaträkning as a bridge: each intäkt lifts the result, each kostnad lowers it,
    and the subtotals stand on the zero line. Posts that are zero are left out."""
    steps: list[_Step] = []
    running = 0
    for line in view.operating:
        if line.ore:
            steps.append(_Step(line.label, line.amount, running, running + line.ore,
                               UP if line.ore > 0 else DOWN))
            running += line.ore
    steps.append(_Step(t("Rörelseresultat"), view.operating_result, 0,
                       view.operating_result_ore, TOTAL))
    later = [line for line in (*view.financial, *view.tax) if line.ore]
    if later:
        running = view.operating_result_ore
        for line in view.financial:
            if line.ore:
                steps.append(_Step(line.label, line.amount, running, running + line.ore,
                                   UP if line.ore > 0 else DOWN))
                running += line.ore
        steps.append(_Step(t("Resultat efter finansiella poster"), view.result_after_financial,
                           0, view.result_after_financial_ore, TOTAL))
        running = view.result_after_financial_ore
        for line in view.tax:
            if line.ore:
                steps.append(_Step(line.label, line.amount, running, running + line.ore,
                                   UP if line.ore > 0 else DOWN))
                running += line.ore
    steps.append(_Step(t("Periodens resultat"), view.net_result, 0, view.net_result_ore, TOTAL))
    st.html(_bars(steps, t("Från intäkter till periodens resultat"),
                  ((UP, t("Ökar resultatet")), (DOWN, t("Minskar resultatet")),
                   (TOTAL, t("Delsumma")))))


def change_table_html(rows: Sequence[ReportChangeView], headings: Sequence[str],
                      paired: bool = True) -> str:
    """A table with the two versions of each line, their difference and a bar cell.

    ``paired`` draws both amounts as two bars on one scale, as the start and the end of
    the month (adapted from the bar tables of the owner's ekonomistyrning app); otherwise
    the bar shows the difference, to the right when it is positive and to the left when
    it is negative. Every amount is also in its own column, so the bars only add a picture.
    """
    if paired:
        scale = max((abs(v) for r in rows for v in (r.first_ore, r.second_ore)), default=0)
    else:
        scale = max((abs(r.difference_ore) for r in rows), default=0)
    scale = scale or 1
    head = "".join(f'<th class="{"ra-amount" if i else ""}">{escape(text)}</th>'
                   for i, text in enumerate(headings))
    body = []
    for row in rows:
        if paired:
            bars = "".join(f'<span class="ra-pair-bar {kind}" style="width: '
                           f'{100 * abs(value) / scale:.1f}%"></span>'
                           for kind, value in (("first", row.first_ore),
                                               ("second", row.second_ore)))
        else:
            width = 50 * abs(row.difference_ore) / scale
            side = "right" if row.difference_ore > 0 else "left"
            bars = (f'<span class="ra-diff-axis"></span><span class="ra-diff-bar {side}" '
                    f'style="width: {width:.1f}%"></span>' if row.difference_ore else "")
        body.append(f"<tr><td>{escape(row.label)}</td>"
                    f'<td class="ra-amount">{escape(signed(row.first))}</td>'
                    f'<td class="ra-amount">{escape(signed(row.second))}</td>'
                    f'<td class="ra-amount">{escape(signed(row.difference))}</td>'
                    f'<td class="ra-barcell" aria-hidden="true">{bars}</td></tr>')
    return (f'<table class="ra-table ra-change"><tr>{head}<th class="ra-barcell"></th></tr>'
            f'{"".join(body)}</table>')


def vat_balance(view: VatReportView) -> None:
    """Utgående moms against ingående moms, and the difference to pay or get back."""
    steps = (
        _Step(t("Utgående moms"), view.output_vat, 0, view.output_ore, UP),
        _Step(t("Ingående moms"), view.input_vat, 0, view.input_ore, DOWN),
        _Step(t("Moms att betala") if view.to_pay else t("Moms att få tillbaka"), view.net,
              0, abs(view.net_ore), TOTAL),
    )
    st.html(_bars(steps, t("Utgående moms minus ingående moms"),
                  ((UP, t("Moms på försäljning och EU-inköp")),
                   (DOWN, t("Moms att dra av")), (TOTAL, t("Skillnad")))))

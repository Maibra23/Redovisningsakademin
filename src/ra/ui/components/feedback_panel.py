"""Feedback panel: the five parts in fixed order.

1 Vad som blev fel, 2 Varför, 3 Rätt hantering, 4 Regel med källa, 5 Tips.
What went wrong weighs most, the treatment sits in its own box, the rule is the
gold rule reference and the tip is quiet. A right answer shows a short
confirmation, any note on accepted alternative accounts, the rule and the tip.
All text is escaped.
"""

from html import escape

import streamlit as st

from ra.services.views import FeedbackView
from ra.ui.components.rule_ref import rule_reference_html
from ra.ui.components.t_account import t_accounts_html
from ra.ui.components.voucher import voucher_table_html
from ra.ui.i18n import t


def _part(label: str, body_html: str, kind: str = "") -> str:
    css = f"ra-feedback-part {kind}".strip()
    return (f'<div class="{css}"><div class="ra-feedback-label">{escape(label)}</div>'
            f"{body_html}</div>")


def _paragraph(text: str) -> str:
    return f"<p>{escape(text)}</p>"


def _treatment(view: FeedbackView) -> str:
    voucher = ""
    if view.treatment_voucher:
        voucher = (voucher_table_html(view.treatment_voucher)
                   + _paragraph(t("Samma verifikation som T-konton:"))
                   + t_accounts_html(view.treatment_voucher))
    steps = "".join(_paragraph(title) + voucher_table_html(step)
                    for title, step in view.treatment_steps)
    notes = "".join(_paragraph(note) for note in view.notes)
    return _paragraph(view.treatment) + voucher + steps + notes


def _rule(view: FeedbackView) -> str:
    return rule_reference_html(view.rule_reference, view.rule_title, view.rule_url)


def feedback_panel(view: FeedbackView) -> None:
    if view.correct:
        parts = [_paragraph(note) for note in view.notes]
        parts += [_part(t("Regel"), _rule(view)), _part(t("Tips"), _paragraph(view.tip), "tip")]
        heading = f"✓ {view.heading}"
        css = "correct"
    else:
        parts = [
            _part(t("Vad som blev fel"), _paragraph(view.what), "lead"),
            _part(t("Varför"), _paragraph(view.why)),
            _part(t("Rätt hantering"), _treatment(view), "treatment"),
            _part(t("Regel"), _rule(view)),
            _part(t("Tips"), _paragraph(view.tip), "tip"),
        ]
        heading = f"✗ {view.heading}"
        css = "wrong"
    st.html(f'<div class="ra-feedback {css}"><div class="ra-feedback-heading">'
            f'{escape(heading)}</div>{"".join(parts)}</div>')

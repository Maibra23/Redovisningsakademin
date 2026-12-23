"""Feedback panel: the rättelselapp, a slip with five parts in fixed order.

1 Vad som blev fel, 2 Varför, 3 Rätt hantering, 4 Regel med källa, 5 Tips.
The labels stand in a column of their own and what went wrong weighs most. The rule links
to the official source and to its entry in the regelbibliotek. A right answer shows a
short confirmation, any note on accepted alternative accounts, the rule and the tip.
All text is escaped.
"""

from html import escape

import streamlit as st

from ra.services.views import FeedbackView
from ra.ui.components.calc_chain import chain_html
from ra.ui.components.rule_ref import rule_page_link, rule_reference_html
from ra.ui.components.t_account import t_accounts_html
from ra.ui.components.voucher import voucher_table_html
from ra.ui.i18n import t


def _part(label: str, body_html: str, kind: str = "") -> str:
    css = f"ra-feedback-part {kind}".strip()
    return (f'<div class="{css}"><div class="ra-feedback-label">{escape(label)}</div>'
            f'<div class="ra-feedback-body">{body_html}</div></div>')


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
    return _paragraph(view.treatment) + voucher + steps + _notes(view)


def _notes(view: FeedbackView) -> str:
    """The notes, or for a beräkning the calculation as a chain, which says the same as
    the notes in boxes."""
    if view.calc_steps:
        return chain_html(view.calc_steps)
    return "".join(_paragraph(note) for note in view.notes)


def _what(view: FeedbackView) -> str:
    """What was wrong, and for a mixed up account which one was chosen, which one fits
    and what each is used for."""
    mixes = []
    for mix in view.account_mix:
        uses = "".join(f"<li><strong>{escape(account)}:</strong> {escape(use)}</li>"
                       for account, use in ((mix.chosen, mix.chosen_use),
                                            (mix.right, mix.right_use)) if use)
        sentence = t("Du valde {0}. Här passar {1}.", mix.chosen, mix.right)
        mixes.append(f'<div class="ra-mix"><p>{escape(sentence)}</p><ul>{uses}</ul></div>')
    return _paragraph(view.what) + "".join(mixes)


def _rule(view: FeedbackView) -> str:
    return rule_reference_html(view.rule_reference, view.rule_title, view.rule_url,
                               view.rule_checked)


def feedback_panel(view: FeedbackView, attempt: int = 0) -> None:
    """The feedback on one answer; ``attempt`` numbers the slip where attempts are counted."""
    slip = ""
    if view.correct:
        parts = [_notes(view)]
        parts += [_part(t("Regel"), _rule(view)), _part(t("Tips"), _paragraph(view.tip), "tip")]
        heading = f"✓ {view.heading}"
        css = "correct"
    else:
        parts = [
            _part(t("Vad som blev fel"), _what(view), "lead"),
            _part(t("Varför"), _paragraph(view.why)),
            _part(t("Rätt hantering"), _treatment(view), "treatment"),
            _part(t("Regel"), _rule(view)),
            _part(t("Tips"), _paragraph(view.tip), "tip"),
        ]
        heading = f"✗ {view.heading}"
        css = "wrong"
        name = t("Rättelselapp · försök {0}", attempt) if attempt else t("Rättelselapp")
        slip = f'<div class="ra-feedback-slip">{escape(name)}</div>'
    with st.container():
        st.html(f'<div class="ra-feedback {css}">{slip}<div class="ra-feedback-heading">'
                f'{escape(heading)}</div>{"".join(parts)}</div>')
        rule_page_link(view.rule_id)

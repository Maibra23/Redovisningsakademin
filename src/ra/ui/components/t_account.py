"""T-konton: each account of a verifikation drawn as a T, debet on the left and kredit on
the right, with the sum of a side that has more than one amount. Figures come from the
VoucherView the services built from the engine's lines. All text is escaped."""

from html import escape

import streamlit as st

from ra.services.views import TAccountView, VoucherView
from ra.ui.i18n import t


def _side(amounts: tuple[str, ...], side_sum: str) -> str:
    cells = "".join(f'<div class="ra-t-amount">{escape(a)}</div>' for a in amounts)
    if side_sum:
        cells += f'<div class="ra-t-amount ra-t-sum">{escape(t("Summa"))} {escape(side_sum)}</div>'
    return cells


def _t_account(view: TAccountView) -> str:
    return (f'<div class="ra-t"><div class="ra-t-title">{view.account} {escape(view.name)}'
            f'</div><div class="ra-t-body">'
            f'<div class="ra-t-side"><div class="ra-t-label">{escape(t("Debet"))}</div>'
            f"{_side(view.debet, view.sum_debet)}</div>"
            f'<div class="ra-t-side ra-t-right"><div class="ra-t-label">{escape(t("Kredit"))}'
            f"</div>{_side(view.kredit, view.sum_kredit)}</div></div></div>")


def t_accounts_html(view: VoucherView) -> str:
    return f'<div class="ra-t-grid">{"".join(_t_account(a) for a in view.t_accounts)}</div>'


def t_accounts(view: VoucherView) -> None:
    st.html(t_accounts_html(view))

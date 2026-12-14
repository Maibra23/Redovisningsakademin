"""The accounting equation as a strip: Tillgångar = Eget kapital och skulder, with both
totals. Used by the lesson's Visa step and the simulator's balansräkning."""

from html import escape

from ra.ui.i18n import t


def equation_html(total_assets: str, total_equity_liabilities: str) -> str:
    """Both totals as formatted by the service, on either side of the equals sign."""
    label = escape(t("Bokföringsekvationen"))
    return (
        f'<div class="ra-equation" role="group" aria-label="{label}">'
        f'<div class="ra-equation-side"><span class="ra-equation-label">'
        f'{escape(t("Tillgångar"))}</span>'
        f'<span class="ra-amount">{escape(total_assets)}</span></div>'
        f'<span class="ra-equation-sign" aria-hidden="true">=</span>'
        f'<div class="ra-equation-side"><span class="ra-equation-label">'
        f'{escape(t("Eget kapital och skulder"))}</span>'
        f'<span class="ra-amount">{escape(total_equity_liabilities)}</span></div></div>')

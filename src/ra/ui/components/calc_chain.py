"""A beräkning's calculation as a chain of boxes: the figures it starts from, the operation
and the result, one row per step. Adapted from the formula chains of the owner's
ekonomistyrning app; every value comes from the recipe through the service, and the
boxes carry their names in text, so the chain reads the same without colour."""

from collections.abc import Sequence
from html import escape

from ra.services.views import CalcStepView
from ra.ui.i18n import t

SYMBOLS = {"procent": "×", "moms_i_brutto": "×", "manader": "÷", "minus": "−", "plus": "+",
           "ganger": "×", "tiotal": "↓", "dagar": "×"}


def _box(label: str, value: str, kind: str = "input") -> str:
    return (f'<span class="ra-chain-box {kind}"><span class="ra-chain-label">{escape(label)}'
            f'</span><span class="ra-chain-value">{escape(value)}</span></span>')


def _op(symbol: str) -> str:
    return f'<span class="ra-chain-op" aria-hidden="true">{escape(symbol)}</span>'


def _right(step: CalcStepView) -> tuple[str, str]:
    """The second box: a rate, a rate over 100 plus the rate, a number of months or an
    amount, with a name for the box."""
    if step.operation == "procent":
        return step.right_name or t("Sats"), f"{step.right} %"
    if step.operation == "moms_i_brutto":
        return step.right_name or t("Momssats"), f"{step.right} / {step.base}"
    if step.operation == "manader":
        return step.right_name or t("Antal månader"), t("{0} månader", step.right)
    if step.operation == "ganger":
        return step.right_name or t("Antal"), step.right
    if step.operation == "tiotal":
        return t("Avrundning"), t("Nedåt till hela tiotal kronor")
    if step.operation == "dagar":
        return step.right_name or t("Antal dagar"), t("{0} av 365 dagar", step.right)
    return step.right_name or t("Belopp"), step.right


def _capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def chain_html(steps: Sequence[CalcStepView]) -> str:
    """Every step as one row: left box, operation, right box, equals, the result."""
    rows = []
    for number, step in enumerate(steps, start=1):
        label, value = _right(step)
        note = t("Avrundat nedåt till hela ören. Resten tas med i den sista månaden.")
        rounded = f'<span class="ra-chain-note">{escape(note)}</span>' if step.rounded else ""
        items = (_box(_capital(step.left_name or t("Belopp")), step.left)
                 + _op(SYMBOLS.get(step.operation, "?")) + _box(_capital(label), value)
                 + _op("=") + _box(_capital(step.name), step.result, "total"))
        rows.append(f'<div class="ra-chain-row"><div class="ra-chain-title">'
                    f"{number}. {escape(_capital(step.name))}</div>"
                    f'<div class="ra-chain-items">{items}</div>{rounded}</div>')
    caption = escape(t("Så räknas beloppet"))
    return (f'<figure class="ra-chain" aria-label="{caption}"><figcaption>{caption}'
            f'</figcaption>{"".join(rows)}</figure>')

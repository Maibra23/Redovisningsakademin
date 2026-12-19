"""Reskontra: open invoices per customer or supplier, and the avstämning against the
huvudbok.

A kundreskontra or leverantörsreskontra lists every invoice with its due date and what
has been paid or credited on it. Its open total should equal the balance on the
huvudbok's account, 1510 Kundfordringar or 2440 Leverantörsskulder; a difference shows a
booking that does not follow the documents. Amounts are positive: an invoice is what the
customer owes or what the company owes the supplier, and a payment or a credit note
reduces it.
"""

import datetime as dt
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from ra.core.money import Money, total


class SubledgerError(ValueError):
    """A movement on an invoice that the reskontra does not hold."""


@dataclass(frozen=True)
class Item:
    """One invoice in the reskontra."""

    reference: str
    party: str
    invoice_date: dt.date
    due_date: dt.date
    amount: Money


@dataclass(frozen=True)
class Movement:
    """A payment or credit note on an invoice, as a positive amount that reduces it."""

    reference: str
    on_date: dt.date
    amount: Money
    kind: str  # "betalning" or "kreditfaktura"


@dataclass(frozen=True)
class ItemStatus:
    item: Item
    settled: Money
    remaining: Money
    days_overdue: int

    @property
    def state(self) -> str:
        """betald, delvis_betald, forfallen or ej_forfallen."""
        if self.remaining.ore <= 0:
            return "betald"
        if self.days_overdue > 0:
            return "forfallen"
        return "delvis_betald" if self.settled.ore else "ej_forfallen"


def statuses(items: Sequence[Item], movements: Iterable[Movement],
             as_of: dt.date) -> tuple[ItemStatus, ...]:
    """Every invoice with what is settled, what remains and how many days it is overdue
    on ``as_of``, in due date order."""
    settled: dict[str, list[Money]] = {item.reference: [] for item in items}
    for movement in movements:
        if movement.reference not in settled:
            raise SubledgerError(f"No invoice {movement.reference} in the reskontra")
        if movement.on_date <= as_of:
            settled[movement.reference].append(movement.amount)
    result = []
    for item in sorted(items, key=lambda i: (i.due_date, i.reference)):
        paid = total(settled[item.reference])
        remaining = item.amount - paid
        overdue = (as_of - item.due_date).days if remaining.ore > 0 else 0
        result.append(ItemStatus(item, paid, remaining, max(overdue, 0)))
    return tuple(result)


def open_total(rows: Iterable[ItemStatus]) -> Money:
    """The reskontra's total: what remains on every invoice."""
    return total([row.remaining for row in rows])


def difference(rows: Iterable[ItemStatus], ledger_balance: Money) -> Money:
    """The huvudbok's balance minus the reskontra's total; zero when they agree."""
    return ledger_balance - open_total(rows)

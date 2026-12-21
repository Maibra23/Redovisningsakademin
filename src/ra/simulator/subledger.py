"""Kundreskontra and leverantörsreskontra for a simulator month, from the documents.

The reskontra holds what the documents say: the open invoices the month starts with
(the ingående balanser of January, the invoices carried from the month before, or for
December, which opens from the råbalans, one item each for the open balance), the
month's invoices and credit notes, and the payments that name an invoice, both the
documents in the Inkorg and the planted kontoutdrag rows once the bankavstämning is
booked. A document enters the reskontra when the learner has booked it, as a system
registers an invoice when it is bokförd. The huvudbok holds what the learner booked,
so the avstämning against 1510 or 2440 shows a booking that does not follow the
document.
"""

import datetime as dt
from collections.abc import Set
from dataclasses import dataclass
from typing import Literal

from ra.core.money import Money
from ra.core.subledger import Item, Movement
from ra.simulator.scenario import Month, Scenario, carried_amount

Kind = Literal["kund", "leverantor"]
ACCOUNTS: dict[str, int] = {"kund": 1510, "leverantor": 2440}
INVOICES: dict[str, frozenset[str]] = {
    "kund": frozenset({"forsaljning_faktura", "eu_forsaljning_varor", "eu_forsaljning_tjanst"}),
    "leverantor": frozenset({"leverantorsfaktura_kostnad", "leverantorsfaktura_varor",
                             "eu_inkop_varor", "eu_inkop_tjanst", "inkop_inventarie",
                             "inkop_forbrukningsinventarie"}),
}
CREDIT_NOTES: dict[str, frozenset[str]] = {"kund": frozenset({"kreditfaktura"}),
                                           "leverantor": frozenset()}
PAYMENTS: dict[str, frozenset[str]] = {"kund": frozenset({"inbetalning_kund"}),
                                       "leverantor": frozenset({"utbetalning_leverantor"})}


@dataclass(frozen=True)
class Ledger:
    kind: Kind
    account: int
    items: tuple[Item, ...]
    movements: tuple[Movement, ...]
    party_names: dict[str, str]


def _amount(figures: dict) -> Money:
    """What the invoice is for in total: brutto, or netto when it carries no moms."""
    value = figures.get("brutto") or figures.get("netto") or figures.get("belopp")
    return value if isinstance(value, Money) else Money(0)


def _scenario_of(scenario: Scenario, event_id: str) -> Scenario:
    """The month that holds ``event_id``: this one or an earlier one."""
    current: Scenario | None = scenario
    while current is not None:
        if current.event(event_id) is not None:
            return current
        current = current.previous
    raise KeyError(event_id)


def _due(scenario: Scenario, party_id: str | None, invoice_date: dt.date) -> dt.date:
    party = scenario.party(party_id) if party_id else None
    return invoice_date + dt.timedelta(days=party.betalningsvillkor_dagar if party else 0)


def build(scenario: Scenario, month: Month, booked: Set[str], kind: Kind) -> Ledger:
    """The reskontra of ``kind`` for the month; ``booked`` holds the document ids the
    learner has booked, the bankavstämning's id included."""
    items: list[Item] = []
    movements: list[Movement] = []
    references: dict[str, str] = {}  # event id or invoice number -> reference
    names = {p.id: p.namn for p in scenario.parties.kunder + scenario.parties.leverantorer}
    if scenario.previous is None and scenario.opening is not None:
        opening = (scenario.opening.kundfakturor if kind == "kund"
                   else scenario.opening.leverantorsfakturor)
        for invoice in opening:
            items.append(Item(invoice.fakturanummer, invoice.part, invoice.datum,
                              invoice.forfallodag, Money(invoice.belopp_ore)))
            references[invoice.fakturanummer] = invoice.fakturanummer
    elif scenario.year_end_start is not None:
        start = scenario.year_end_start
        number = start.kundfaktura if kind == "kund" else start.leverantorsfaktura
        balance = month.journal.opening.get(ACCOUNTS[kind], Money(0))
        amount = balance if kind == "kund" else Money(-balance.ore)
        before = scenario.month_start - dt.timedelta(days=1)
        items.append(Item(number, "", before, before, amount))
        references[number] = number
    elif scenario.carry is not None:
        carried = scenario.carry.kundfakturor if kind == "kund" else \
            scenario.carry.leverantorsfakturor
        for invoice in carried:
            source = _scenario_of(scenario, invoice.handelse)
            event = source.event(invoice.handelse)
            reference = event.fakturanummer or event.id
            items.append(Item(reference, event.motpart or "", event.datum,
                              _due(source, event.motpart, event.datum),
                              carried_amount(invoice, month.figures)))
            references[event.id] = reference
    for realised in month.events:
        event = realised.event
        if event.id not in booked:
            continue
        figures = dict(realised.result.figures)
        if event.recept in INVOICES[kind]:
            reference = event.fakturanummer or event.id
            items.append(Item(reference, event.motpart or "", event.datum,
                              _due(scenario, event.motpart, event.datum), _amount(figures)))
            references[event.id] = reference
        elif event.recept in CREDIT_NOTES[kind] and event.avser in references:
            movements.append(Movement(references[event.avser], event.datum, _amount(figures),
                                      "kreditfaktura"))
        elif event.recept in PAYMENTS[kind] and event.avser in references:
            movements.append(Movement(references[event.avser], event.datum, _amount(figures),
                                      "betalning"))
    if scenario.reconciliation_id in booked:
        for row, source in zip(month.statement, _planted_sources(scenario, month), strict=True):
            if source is not None and row.planted is not None and source in references \
                    and _is_payment(row.planted.voucher, kind):
                paid = Money(abs(row.amount.ore))
                movements.append(Movement(references[source], row.on_date, paid, "betalning"))
    return Ledger(kind, ACCOUNTS[kind], tuple(items), tuple(movements), names)


def _planted_sources(scenario: Scenario, month: Month) -> list[str | None]:
    """For each kontoutdrag row in the month's order, the invoice a planted payment names."""
    rows = sorted(scenario.statement.rader, key=lambda r: r.datum or dt.date.min)
    named = {(r.datum, r.text): r.avser for r in rows if r.planterad}
    return [named.get((row.on_date, row.text)) for row in month.statement]


def _is_payment(voucher, kind: Kind) -> bool:
    account = ACCOUNTS[kind]
    return any(line.account == account for line in voucher.lines)

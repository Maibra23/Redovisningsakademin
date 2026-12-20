"""Tests for the reskontra (version 2.0, phase 2): open items, payments, credit notes, due
dates and the avstämning against the huvudbok. Expected figures are calculated by hand."""

import datetime as dt
from pathlib import Path

import pytest

from ra.core import subledger
from ra.core.ledger import ledger, open_journal, post
from ra.core.money import Money
from ra.core.voucher import Voucher, VoucherLine
from ra.learning import recipes
from ra.simulator import subledger as sim_subledger
from ra.simulator.scenario import load_months, realise

CONTENT = Path(__file__).resolve().parents[1] / "content"
MONTH_END = dt.date(2026, 1, 31)


def test_late_interest_follows_the_referensranta_per_half_year() -> None:
    params = recipes.load_context(CONTENT).params
    # 36 500 kr due 20 June 2025, paid 10 July 2025: 10 days in June at 3,00 + 8 = 11 % and
    # 10 days in July at 2,00 + 8 = 10 %: 36 500 x (0,11 x 10 + 0,10 x 10) / 365 = 210 kr.
    interest = subledger.late_interest(Money(3_650_000), dt.date(2025, 6, 20),
                                       dt.date(2025, 7, 10), params)
    assert interest == Money(21_000)
    # Paid on the due date: no interest.
    assert subledger.late_interest(Money(3_650_000), dt.date(2025, 6, 20),
                                   dt.date(2025, 6, 20), params) == Money.zero()


def test_partial_payment_credit_note_and_overdue_days() -> None:
    items = [
        subledger.Item("1046", "k1", dt.date(2026, 1, 7), dt.date(2026, 2, 6), Money(2_000_000)),
        subledger.Item("1047", "k2", dt.date(2026, 1, 7), dt.date(2026, 1, 17), Money(500_000)),
    ]
    movements = [
        subledger.Movement("1046", dt.date(2026, 1, 14), Money(250_000), "kreditfaktura"),
        subledger.Movement("1047", dt.date(2026, 1, 20), Money(200_000), "betalning"),
    ]
    rows = {r.item.reference: r for r in subledger.statuses(items, movements, MONTH_END)}
    # 1046: 20 000 - 2 500 credited = 17 500 left, due 6 February, not overdue on 31 January.
    assert (rows["1046"].remaining, rows["1046"].state) == (Money(1_750_000), "delvis_betald")
    # 1047: 5 000 - 2 000 paid = 3 000 left, due 17 January: 14 days overdue on 31 January.
    assert (rows["1047"].remaining, rows["1047"].days_overdue, rows["1047"].state) == (
        Money(300_000), 14, "forfallen")
    # Open total 17 500 + 3 000 = 20 500; a huvudbok with 21 000 differs by 500.
    assert subledger.open_total(rows.values()) == Money(2_050_000)
    assert subledger.difference(rows.values(), Money(2_100_000)) == Money(50_000)
    with pytest.raises(subledger.SubledgerError):
        subledger.statuses(items, [subledger.Movement("9999", MONTH_END, Money(1), "betalning")],
                           MONTH_END)


def test_simulator_reskontra_agrees_with_the_books_and_finds_a_wrong_booking() -> None:
    ctx = recipes.load_context(CONTENT)
    january = load_months(CONTENT / "scenario_nordvik", ctx)[0]
    month = realise(january, ctx, 3)
    booked = {r.event.id for r in month.events} | {january.reconciliation_id}
    book = sim_subledger.build(january, month, booked, "kund")
    rows = subledger.statuses(book.items, book.movements, january.month_end)

    def receivables(wrong_payment: bool) -> Money:
        journal = open_journal(ctx.chart, january.opening_balances())
        for realised in month.events:
            lines = realised.result.voucher.lines
            if wrong_payment and realised.event.id == "e13":
                lines = tuple(VoucherLine(3001 if ln.account == 1510 else ln.account, ln.side,
                                          ln.amount) for ln in lines)
            journal = post(journal, Voucher("A", realised.event.datum, realised.event.titel,
                                            lines))
        for row in month.statement:
            if row.planted is not None:
                journal = post(journal, row.planted.voucher)
        return ledger(journal)[1510].closing

    # Run 3: 278 875 - 7 312,50 credited + 94 300 = 365 862,50, as in methodology 4.4.
    assert subledger.open_total(rows) == Money(36_586_250)
    assert subledger.difference(rows, receivables(False)) == Money(0)
    # e13, Gransjö's payment of 43 000 kronor, booked against 3001 instead of 1510: the
    # huvudbok shows 43 000 kronor more than the reskontra.
    assert subledger.difference(rows, receivables(True)) == Money(4_300_000)


def test_december_reskontra_meets_the_raabalans() -> None:
    ctx = recipes.load_context(CONTENT)
    december = load_months(CONTENT / "scenario_nordvik", ctx)[-1]
    month = realise(december, ctx, 3)
    booked = {r.event.id for r in month.events} | {december.reconciliation_id}
    journal = month.journal
    for row in month.statement:
        if row.planted is not None:
            journal = post(journal, row.planted.voucher)
    balances = ledger(journal)
    # The råbalans holds 312 500 kr on 1510 and 142 000 kr on 2440; December's opening items
    # 1188 and SM-21240 plus its invoices less its payments come to the same.
    for kind, account, expected in (("kund", 1510, 31_250_000), ("leverantor", 2440, 14_200_000)):
        book = sim_subledger.build(december, month, booked, kind)
        rows = subledger.statuses(book.items, book.movements, december.month_end)
        assert subledger.open_total(rows) == Money(expected)
        closing = balances[account].closing
        assert subledger.difference(rows, closing if kind == "kund" else -closing) == Money(0)

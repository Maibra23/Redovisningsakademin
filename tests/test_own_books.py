"""Tests for the bokslut from the learner's own books (version 2.0, phase 2): January and
February from the simulator, March to December supplied, then the bokslut."""

import datetime as dt
from pathlib import Path

import pytest

from ra.core.ledger import post
from ra.core.money import Money
from ra.core.voucher import Side, Voucher, VoucherLine
from ra.learning import recipes
from ra.simulator import evaluate, own_books
from ra.simulator import year_end as ye
from ra.simulator.scenario import load_months, realise

CONTENT = Path(__file__).resolve().parents[1] / "content"
SEED = 3


@pytest.fixture(scope="module")
def setup() -> tuple:
    ctx = recipes.load_context(CONTENT)
    january, february = load_months(CONTENT / "scenario_nordvik", ctx)
    months = [(january, realise(january, ctx, SEED)), (february, realise(february, ctx, SEED))]
    return ctx, months, ye.load(CONTENT)


def _move(debet: int, kredit: int, ore: int, on_date: dt.date) -> Voucher:
    return Voucher("A", on_date, "Fel konto", (VoucherLine(debet, Side.DEBET, Money(ore)),
                                               VoucherLine(kredit, Side.KREDIT, Money(ore))))


def _pairs(months: list, extra: dict) -> list[tuple[own_books.Balances, own_books.Balances]]:
    """(learner, reference) closing balances per month; the learner books every document
    and the bankavstämning right, plus the ``extra`` verifikation for a month."""
    pairs = []
    for scenario, month in months:
        journal = post(month.journal, evaluate.reconciliation_key(scenario, month).voucher)
        if scenario.key in extra:
            journal = post(journal, extra[scenario.key])
        pairs.append((own_books.balances(journal), own_books.reference_closing(scenario,
                                                                                month)))
    return pairs


def test_right_books_give_the_scenario_raabalans(setup: tuple) -> None:
    _, months, scenario = setup
    pairs = _pairs(months, {})
    last = months[-1]
    start = own_books.year_start(ye.raabalans(scenario),
                                 own_books.reference_closing(*last),
                                 own_books.own_closing(pairs))
    assert start.raabalans == ye.raabalans(scenario)


def test_mistakes_in_both_months_carry_into_the_bokslut(setup: tuple) -> None:
    ctx, months, scenario = setup
    # January: 1 000 kr booked on 6110 instead of 6540. February: 250,50 kr on 5460
    # instead of 6110. The råbalans moves by exactly these amounts and nothing else:
    # 6110 + 1 000 - 250,50 = + 749,50; 6540 - 1 000; 5460 + 250,50.
    extra = {"2026-01": _move(6110, 6540, 100_000, dt.date(2026, 1, 31)),
             "2026-02": _move(5460, 6110, 25_050, dt.date(2026, 2, 28))}
    start = own_books.year_start(ye.raabalans(scenario),
                                 own_books.reference_closing(*months[-1]),
                                 own_books.own_closing(_pairs(months, extra)))
    expected = ye.raabalans(scenario)
    for account, change in ((6110, 74_950), (6540, -100_000), (5460, 25_050)):
        expected[account] = expected.get(account, Money.zero()) + Money(change)
    assert start.raabalans == {n: m for n, m in sorted(expected.items()) if m.ore}
    # The rest of the year does not depend on the learner's books.
    right = own_books.year_start(ye.raabalans(scenario),
                                 own_books.reference_closing(*months[-1]),
                                 own_books.own_closing(_pairs(months, {})))
    assert start.rest_of_year == right.rest_of_year
    # The bokslut opens from it and the balansräkning still balances.
    journal = ye.open_year(scenario, ctx.chart, start.raabalans)
    report = ye.annual_report(scenario, ctx.chart, journal)
    assert report.total_assets == report.total_equity_and_liabilities

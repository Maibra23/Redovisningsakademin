"""Tests for the bokslut from the learner's own books (version 2.0, phase 2): January,
February and December from the simulator, March to November given, then the bokslut."""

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
    months = [(sc, realise(sc, ctx, SEED))
              for sc in load_months(CONTENT / "scenario_nordvik", ctx)]
    return ctx, months, ye.load(CONTENT)


def _move(debet: int, kredit: int, ore: int, on_date: dt.date) -> Voucher:
    return Voucher("A", on_date, "Fel konto", (VoucherLine(debet, Side.DEBET, Money(ore)),
                                               VoucherLine(kredit, Side.KREDIT, Money(ore))))


def _books(months: list, extra: dict) -> list[own_books.MonthBooks]:
    """Each month booked right with its bankavstämning, plus the ``extra`` verifikation."""
    books = []
    for scenario, month in months:
        journal = post(month.journal, evaluate.reconciliation_key(scenario, month).voucher)
        if scenario.key in extra:
            journal = post(journal, extra[scenario.key])
        books.append(own_books.MonthBooks(dict(month.journal.opening),
                                          own_books.balances(journal),
                                          own_books.reference_closing(scenario, month)))
    return books


def test_december_ends_on_the_raabalans(setup: tuple) -> None:
    _, months, scenario = setup
    december, month = months[-1]
    assert december.key == "2026-12"
    # December opens from the råbalans minus its own bookings, so its reference books are
    # the råbalans; the moms accounts start at zero, as after November's momsomföring.
    assert own_books.reference_closing(december, month) == ye.raabalans(scenario)
    assert 2611 not in month.journal.opening and 2641 not in month.journal.opening


def test_right_books_give_the_scenario_raabalans(setup: tuple) -> None:
    _, months, scenario = setup
    start = own_books.year_start(ye.raabalans(scenario), _books(months, {}))
    assert start.raabalans == ye.raabalans(scenario)


def test_mistakes_in_each_month_carry_into_the_bokslut(setup: tuple) -> None:
    ctx, months, scenario = setup
    # January: 1 000 kr on 6110 instead of 6540. February: 250,50 kr on 5460 instead of
    # 6110. December: 400 kr on 6570 instead of 6110. The råbalans moves by exactly these:
    # 6110 + 1 000 - 250,50 - 400 = + 349,50; 6540 - 1 000; 5460 + 250,50; 6570 + 400.
    extra = {"2026-01": _move(6110, 6540, 100_000, dt.date(2026, 1, 31)),
             "2026-02": _move(5460, 6110, 25_050, dt.date(2026, 2, 28)),
             "2026-12": _move(6570, 6110, 40_000, dt.date(2026, 12, 31))}
    start = own_books.year_start(ye.raabalans(scenario), _books(months, extra))
    expected = ye.raabalans(scenario)
    for account, change in ((6110, 34_950), (6540, -100_000), (5460, 25_050), (6570, 40_000)):
        expected[account] = expected.get(account, Money.zero()) + Money(change)
    assert start.raabalans == {n: m for n, m in sorted(expected.items()) if m.ore}
    # The given part does not depend on the learner's books, and own plus given is the start.
    right = own_books.year_start(ye.raabalans(scenario), _books(months, {}))
    assert start.given == right.given
    for account in set(start.own) | set(start.given):
        total = start.own.get(account, Money.zero()) + start.given.get(account, Money.zero())
        assert total == start.raabalans.get(account, Money.zero())
    # The bokslut opens from it and the balansräkning still balances.
    journal = ye.open_year(scenario, ctx.chart, start.raabalans)
    report = ye.annual_report(scenario, ctx.chart, journal)
    assert report.total_assets == report.total_equity_and_liabilities


def test_december_agrees_with_the_hand_calculation(setup: tuple) -> None:
    # Methodology section 4.6, run seed 3: 1930 on 30 November 656 510 - (-140 662) =
    # 797 172; 1510 57 500; 2440 -97 000; 2710 -33 860 and 2731 -34 562 (November's).
    _, months, _ = setup
    december, month = months[-1]
    opening = month.journal.opening
    assert (opening[1930], opening[1510], opening[2440], opening[2710], opening[2731]) == (
        Money(79_717_200), Money(5_750_000), Money(-9_700_000), Money(-3_386_000),
        Money(-3_456_200))
    assert month.statement_opening == Money(79_717_200)
    # December's result: 245 000 - 48 000 - 5 600 - 20 000 - 110 000 - 34 562 - 350 = 26 488.
    closing = own_books.reference_closing(december, month)
    result = -sum((closing.get(n, Money.zero()) - opening.get(n, Money.zero())).ore
                  for n in set(closing) | set(opening) if n >= 3000)
    assert result == 2_648_800

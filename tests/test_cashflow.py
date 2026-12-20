"""Tests for the kassaflödesanalys and the nyckeltal (version 2.0, phase 3), on the
reference bokslut for Nordvik 2026. Expected figures are calculated by hand from the
balances in the comments."""

from fractions import Fraction
from pathlib import Path

import pytest

from ra.core import cashflow, reports
from ra.core.ledger import ledger
from ra.core.money import Money
from ra.learning.recipes import load_context
from ra.simulator import year_end as ye
from ra.simulator.scenario import load_scenario

CONTENT = Path(__file__).resolve().parents[1] / "content"


@pytest.fixture(scope="module")
def books() -> tuple:
    ctx = load_context(CONTENT)
    scenario = ye.load(CONTENT)
    journal = ye.reference_journal(scenario, ctx)
    opening = load_scenario(CONTENT / "scenario_nordvik", ctx).opening_balances()
    closing = {n: a.closing for n, a in ledger(journal).items() if a.closing.ore}
    result = reports.income_statement(ctx.chart, journal, year_to_date=True).net_result
    return opening, closing, result


def test_cash_flow_reconciles_with_kassa_och_bank(books: tuple) -> None:
    opening, closing, result = books
    flow = cashflow.cash_flow(opening, closing, result)
    # Årets resultat 241 145; avskrivningar: 1229 from -24 000 to -40 000 = 16 000;
    # periodiseringsfond 104 500 moves no cash. Before rörelsekapital: 361 645.
    assert flow.before_working_capital == Money(36_164_500)
    # Varulager 85 000 -> 92 400: -7 400. Kundfordringar 46 250 -> 312 500: -266 250.
    # 1630 0 -> 1 138: -1 138. Leverantörsskulder 37 500 -> 142 000: +104 500. Other
    # skulder 0 -> 64 581 + 86 650 + 33 860 + 34 562 + 9 500 - 24 000 = +205 153.
    assert flow.working_capital == Money(3_486_500)
    assert flow.operating == Money(39_651_000)
    # Inventarier 120 000 -> 100 000: the sold utställningsmöbler, +20 000.
    assert flow.investing == Money(2_000_000)
    assert flow.financing == Money(0)
    # 396 510 + 20 000 = 416 510 = 656 510 - 240 000 on 1930.
    assert flow.net == Money(41_651_000) == flow.cash_closing - flow.cash_opening


def test_cash_flow_refuses_books_that_do_not_balance(books: tuple) -> None:
    opening, closing, result = books
    with pytest.raises(cashflow.CashFlowError):
        cashflow.cash_flow(opening, closing, result + Money(100))


def test_key_figures_follow_scb(books: tuple) -> None:
    _, closing, _ = books
    figures = cashflow.key_figures(closing, Fraction("20.6"))
    # Soliditet: eget kapital 25 000 + 423 250 + 241 145 = 689 395, plus the
    # periodiseringsfond 104 500 x (1 - 0,206) = 82 973: 772 368 of 1 141 048 = 67,69 %.
    assert round(figures.soliditet, 2) == Fraction("67.69")
    # Kassalikviditet: 312 500 + 1 138 + 18 500 + 656 510 = 988 648 over kortfristiga
    # skulder 142 000 + 64 581 + 86 650 + 33 860 + 34 562 + 9 500 - 24 000 = 347 153.
    assert figures.kassalikviditet == Fraction(98_864_800 * 100, 34_715_300)
    # Skuldsättningsgrad: 347 153 + deferred tax 104 500 x 0,206 = 21 527, so 368 680,
    # over 772 368.
    assert figures.skuldsattningsgrad == Fraction(36_868_000 * 100, 77_236_800)


def test_operating_cash_flow_recipe() -> None:
    import datetime as dt

    from ra.learning import recipes
    ctx = recipes.load_context(CONTENT)
    result = recipes.run(ctx, "kassaflode_lopande", dt.date(2026, 12, 31), {
        "resultat_ore": 20_000_000, "avskrivning_ore": 2_000_000,
        "kundfordringar_okning_ore": 3_000_000, "leverantorsskulder_okning_ore": 1_000_000})
    # 200 000 + 20 000 = 220 000 before rörelsekapital; - 30 000 + 10 000 = 200 000.
    assert result.figures["fore_rorelsekapital"] == Money(22_000_000)
    assert result.figures["lopande"] == Money(20_000_000)


def test_last_years_key_figures(books: tuple) -> None:
    opening, closing, _ = books
    # 2025: nettoomsättning 3 620 000; rörelseresultat 3 620 000 - 1 392 000 - 512 300
    # - 1 542 200 - 24 000 = 149 500; no finansiella poster.
    last = cashflow.YearResult(Money(362_000_000), Money(14_950_000), Money(0), Money(0))
    figures = cashflow.key_figures(opening, Fraction("20.6"), last)
    # Balansomslutning 96 000 + 85 000 + 46 250 + 18 500 + 240 000 = 485 750; eget kapital
    # 25 000 + 423 250 = 448 250, soliditet 92,28 %, as the flerårsöversikt's 92.
    assert figures.soliditet == Fraction(44_825_000 * 100, 48_575_000)
    # Kassalikviditet (46 250 + 18 500 + 240 000) / 37 500 = 812,67 %.
    assert figures.kassalikviditet == Fraction(30_475_000 * 100, 3_750_000)
    assert figures.rorelsemarginal == Fraction(14_950_000 * 100, 362_000_000)
    assert figures.rantetackningsgrad is None
    # This year has finansiella kostnader (48 kronor on 8423), so the ratio exists.
    assert cashflow.key_figures(closing, Fraction("20.6")).rantetackningsgrad is not None

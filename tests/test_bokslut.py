"""Tests for the bokslut engine: closing the year, carrying balances forward, bolagsskatt
and the INK2 fields. Every expected figure is calculated by hand in the comments."""

import datetime as dt
from fractions import Fraction
from pathlib import Path

import pytest

from ra.core import closing, ink2, tax
from ra.core.chart import Chart, load_chart
from ra.core.ledger import open_journal, post, trial_balance
from ra.core.money import Money
from ra.core.reports import balance_sheet, income_statement, result_to_date
from ra.core.voucher import Side, Voucher, VoucherLine

CONTENT = Path(__file__).resolve().parents[1] / "content"
D, K = Side.DEBET, Side.KREDIT
YEAR_END = dt.date(2026, 12, 31)


@pytest.fixture(scope="module")
def chart() -> Chart:
    return load_chart(CONTENT / "kontoplan.yaml")


def _v(*lines: tuple[int, Side, int]) -> Voucher:
    return Voucher("A", YEAR_END, "Test",
                   tuple(VoucherLine(a, s, Money(o * 100)) for a, s, o in lines))


def _year(chart: Chart):
    """Aktiekapital 100 000 in the bank; a sale of 50 000 on invoice (no moms, for the
    arithmetic) and rent of 20 000 from the bank. Result: 50 000 - 20 000 = 30 000."""
    journal = open_journal(chart, {1930: Money(10_000_000), 2081: Money(-10_000_000)})
    journal = post(journal, _v((1510, D, 50_000), (3001, K, 50_000)))
    return post(journal, _v((5010, D, 20_000), (1930, K, 20_000)))


def test_result_is_booked_and_the_year_carried_forward(chart: Chart) -> None:
    journal = _year(chart)
    entry = closing.result_voucher(chart, journal, YEAR_END, "A")
    assert {(ln.account, ln.side, ln.amount.ore) for ln in entry.lines} == {
        (8999, D, 3_000_000), (2099, K, 3_000_000)}
    with pytest.raises(closing.ClosingError):
        closing.carry_forward(chart, journal)
    closed = post(journal, entry)
    # The resultaträkning still shows 30 000; the result accounts now sum to zero.
    assert income_statement(chart, closed).net_result == Money(3_000_000)
    assert result_to_date(chart, closed) == Money(0)
    sheet = balance_sheet(chart, closed)
    assert sheet.total_assets == sheet.total_equity_and_liabilities == Money(13_000_000)
    # Next year's ingående balanser: bank 100 000 - 20 000 = 80 000, kundfordringar
    # 50 000, aktiekapital 100 000 and årets resultat 30 000 in kredit; they sum to zero.
    opening = closing.carry_forward(chart, closed)
    assert opening == {1930: Money(8_000_000), 1510: Money(5_000_000),
                       2081: Money(-10_000_000), 2099: Money(-3_000_000)}
    next_year = open_journal(chart, opening)
    assert trial_balance(next_year).balances
    assert income_statement(chart, next_year).net_result == Money(0)


def test_a_loss_is_booked_the_other_way(chart: Chart) -> None:
    journal = open_journal(chart, {1930: Money(1_000_000), 2081: Money(-1_000_000)})
    journal = post(journal, _v((5010, D, 4_000), (1930, K, 4_000)))
    entry = closing.result_voucher(chart, journal, YEAR_END, "A")
    assert {(ln.account, ln.side, ln.amount.ore) for ln in entry.lines} == {
        (2099, D, 400_000), (8999, K, 400_000)}


def test_disposition_with_utdelning() -> None:
    # Vinst 30 000, utdelning 10 000: 2099 emptied, 2898 10 000, 2091 30 000 - 10 000.
    entry = closing.disposition_voucher(dt.date(2027, 5, 20), "A", Money(3_000_000),
                                        Money(1_000_000))
    assert {(ln.account, ln.side, ln.amount.ore) for ln in entry.lines} == {
        (2099, D, 3_000_000), (2898, K, 1_000_000), (2091, K, 2_000_000)}


def test_bolagsskatt_with_periodiseringsfond() -> None:
    # Result before avsättning and skatt 412 345,00; ej avdragsgilla kostnader 7 960
    # (representation 7 800 and kostnadsränta 160); skattefri ränta 186.
    # Överskott before the avsättning: 412 345 + 7 960 - 186 = 420 119.
    # Largest avsättning, 25 procent: 105 029,75, whole kronor rounded down 105 029.
    # Överskott: 420 119 - 105 029 = 315 090; beskattningsbar inkomst rounded down to
    # tiotal kronor 315 090; skatt 20,6 procent: 63 018 + 1 890,54 = 64 908,54.
    adjustments = tax.TaxAdjustments(non_deductible=Money(796_000), non_taxable=Money(18_600))
    before = Money(41_234_500)
    assert tax.max_allocation(tax.surplus(before, adjustments), Fraction(25)) == Money(10_502_900)
    result = tax.compute(before, adjustments, Money(10_502_900), Fraction("20.6"))
    assert result.surplus == Money(31_509_000)
    assert result.taxable_income == Money(31_509_000)
    assert result.tax == Money(6_490_854)
    # Årets resultat: 412 345 - 105 029 - 64 908,54 = 242 407,46.
    assert result.net_result == Money(24_240_746)


def test_taxable_income_rounds_down_to_tiotal_kronor() -> None:
    assert tax.taxable_income(Money(1_234_599)) == Money(1_234_000)  # 12 345,99 -> 12 340
    assert tax.taxable_income(Money(-500_000)) == Money(0)
    # 12 340 x 20,6 procent = 2 542,04
    assert tax.corporate_tax(Money(1_234_000), Fraction("20.6")) == Money(254_204)


def test_schablonintakt_uses_the_floor() -> None:
    # 100 000 x 2,55 procent = 2 550; at 0,3 procent the floor 0,5 procent gives 500.
    assert tax.standard_income(Money(10_000_000), Fraction("2.55"), Fraction("0.5")) \
        == Money(255_000)
    assert tax.standard_income(Money(10_000_000), Fraction("0.3"), Fraction("0.5")) \
        == Money(50_000)


def test_ink2_fields_from_the_books(chart: Chart) -> None:
    form = ink2.load_ink2(CONTENT / "ink2.yaml")
    journal = _year(chart)
    # Skatt on 30 000 (no justeringar): 30 000 x 20,6 procent = 6 180.
    journal = post(journal, _v((8910, D, 6_180), (2512, K, 6_180)))
    journal = post(journal, closing.result_voucher(chart, journal, YEAR_END, "A"))
    income, sheet = income_statement(chart, journal), balance_sheet(chart, journal)
    fields = {v.field.number: v.kronor for v in ink2.statement_fields(form, income, sheet)}
    # Årets resultat 30 000 - 6 180 = 23 820; fritt eget kapital is årets resultat.
    assert fields == {"2.19": 50_000, "2.26": 80_000, "2.27": 100_000, "2.28": 23_820,
                      "2.49": 6_180, "3.1": 50_000, "3.7": 20_000, "3.25": 6_180,
                      "3.26": 23_820}
    adjustments = {v.field.number: v.kronor for v in ink2.adjustment_fields(
        form, income.net_result, Money(618_000), tax.TaxAdjustments())}
    # 4.1 23 820 + 4.3 a 6 180 = 30 000, which moves to 1.1.
    assert adjustments == {"4.1": 23_820, "4.3a": 6_180, "4.15": 30_000, "1.1": 30_000}


# --- The bokslut scenario for Nordvik 2026 (content/bokslut_nordvik) ----------------------

@pytest.fixture(scope="module")
def year_end():
    from ra.learning import recipes
    from ra.simulator import year_end as ye
    ctx = recipes.load_context(CONTENT)
    return ye, ctx, ye.load(CONTENT)


def test_reference_bokslut_gives_the_hand_calculated_figures(year_end) -> None:
    ye, ctx, scenario = year_end
    assert ye.check(scenario, ctx.chart, ctx) == []
    report = ye.annual_report(scenario, ctx.chart, ye.reference_journal(scenario, ctx))
    # Rörelseresultat 4 191 373 - 1 467 600 - 559 400 - 1 728 173 - 24 000 - 2 000 = 410 200;
    # + 186 - 160 = 410 226; - avsättning 104 500 = 305 726; - skatt 64 581 = 241 145.
    assert (report.operating_result, report.result_after_financial, report.result_before_tax,
            report.net_result) == (410_200, 410_226, 305_726, 241_145)
    # Summa tillgångar 60 000 + 92 400 + 312 500 + 1 138 + 18 500 + 656 510 = 1 141 048.
    assert report.total_assets == report.total_equity_and_liabilities == 1_141_048
    # Soliditet (689 395 + 0,794 x 104 500) / 1 141 048 = 67,7 procent, 68 rounded.
    assert report.multi_year[0].soliditet == 68
    # Fritt eget kapital 304 547 + 118 703 + 241 145 = 664 395.
    assert report.free_equity == 664_395
    assert (report.equipment.cost_end, report.equipment.depreciation_end,
            report.equipment.carrying) == (100_000, 40_000, 60_000)


def test_ink2s_from_the_reference_books(year_end) -> None:
    ye, ctx, scenario = year_end
    journal = ye.reference_journal(scenario, ctx)
    # 241 145 + 64 581 + 7 960 - 186 = 313 500, the överskott the skatt was computed on.
    assert ye.ink2s_expected(scenario, ctx.chart, journal) == {
        "4.1": 241_145, "4.3a": 64_581, "4.3c": 7_960, "4.5c": 186, "4.15": 313_500}


def test_a_missing_bokslutspost_and_wrong_inputs_fail_the_checks(year_end) -> None:
    ye, ctx, scenario = year_end
    journal = ye.reference_journal(scenario, ctx)
    every = {t.id for t in scenario.uppgifter}
    model = ye.model_inputs(scenario, ctx.chart, journal)
    assert all(c.passed for c in ye.report_checks(scenario, ctx.chart, journal, every, model))
    wrong = ye.Inputs(average_employees=2, signers=frozenset({"Elin Sandberg"}),
                      carried_forward=664_395, ink2s=model.ink2s)
    failed = {c.id for c in ye.report_checks(scenario, ctx.chart, journal, every - {"b03"},
                                             wrong) if not c.passed}
    assert failed == {"bokslutsposter", "upplysningar", "underskrifter", "resultatdisposition"}


def test_a_mistake_in_the_learners_books_flows_into_the_later_keys(year_end) -> None:
    ye, ctx, scenario = year_end
    from ra.core.ledger import post as post_voucher
    journal = ye.open_year(scenario, ctx.chart)
    tasks = {t.id: t for t in scenario.uppgifter}
    for task_id in ("b01", "b02", "b04", "b05", "b06", "b07"):  # the lagerförändring is missed
        voucher = ye.task_key(scenario, ctx, tasks[task_id], journal).voucher
        journal = post_voucher(journal, voucher)
    allocation = ye.task_key(scenario, ctx, tasks["b08"], journal).voucher
    # Without the 7 400 kr: överskott 418 000 - 7 400 = 410 600; 25 % = 102 650.
    assert {(ln.account, ln.amount.ore) for ln in allocation.lines} == {
        (8811, 10_265_000), (2126, 10_265_000)}


def test_next_year_opens_with_the_closing_balances(year_end) -> None:
    ye, ctx, scenario = year_end
    opening = ye.next_year_opening(ctx.chart, ye.reference_journal(scenario, ctx))
    assert opening[2099] == Money(-24_114_500) and opening[2126] == Money(-10_450_000)
    assert all(n < 3000 for n in opening) and sum(m.ore for m in opening.values()) == 0

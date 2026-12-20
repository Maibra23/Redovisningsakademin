"""Tests for payroll beyond the monthly salary (version 2.0, phase 2): arbetsgivaravgifter
by age, semesterlön, sjuklön, särskild löneskatt and kostförmån. Every expected figure is
calculated by hand in the comments."""

import datetime as dt
from fractions import Fraction
from pathlib import Path

import pytest

from ra.core import payroll_rules as rules
from ra.core.money import Money
from ra.core.parameters import ParameterTable, load_parameters

CONTENT = Path(__file__).resolve().parents[1] / "content"
JUNE = dt.date(2026, 6, 25)


@pytest.fixture(scope="module")
def params() -> ParameterTable:
    return load_parameters(CONTENT / "parametrar.yaml")


def test_employer_fee_by_age(params: ParameterTable) -> None:
    gross = Money(3_000_000)
    # Full: 30 000 x 31,42 % = 9 426.
    assert rules.employer_fee(gross, 1985, JUNE, params) == Money(942_600)
    # Born 2005, paid in June 2026: 25 000 x 20,81 % = 5 202,50, plus 5 000 x 31,42 %
    # = 1 571 above the ceiling: 6 773,50.
    assert rules.employer_fee(gross, 2005, JUNE, params) == Money(677_350)
    # The same person paid in March 2026, before the reduction starts: full avgift.
    assert rules.employer_fee(gross, 2005, dt.date(2026, 3, 25), params) == Money(942_600)
    # Born 1958 has turned 67 at the start of 2026: 30 000 x 10,21 % = 3 063.
    assert rules.employer_fee(gross, 1958, JUNE, params) == Money(306_300)
    # Born 1959 turns 67 during 2026: full avgift.
    assert rules.employer_fee(gross, 1959, JUNE, params) == Money(942_600)
    # Lag (2026:100): turned 18 but not 23 at the start of the year. In 2027 that is born
    # 2004 to 2008: born 2008 gets the reduced avgift, born 2003 (turned 23 in 2026) the full.
    january_2027 = dt.date(2027, 1, 25)
    assert rules.employer_fee(gross, 2008, january_2027, params) == Money(677_350)
    assert rules.employer_fee(gross, 2003, january_2027, params) == Money(942_600)
    # After 30 September 2027 the law has ended: full avgift.
    assert rules.employer_fee(gross, 2008, dt.date(2027, 10, 25), params) == Money(942_600)
    # Born 1937 or earlier: no avgift in 2026.
    assert rules.employer_fee(gross, 1937, JUNE, params) == Money(0)
    assert rules.employer_fee(gross, 1938, JUNE, params) == Money(306_300)


def test_youth_rate_follows_the_law(params: ParameterTable) -> None:
    # Lag (2026:100) 2 §: the whole ålderspensionsavgift and half of the other avgifter,
    # cut to two decimals: 10,21 + (31,42 - 10,21) / 2 = 20,815, so 20,81.
    full = params.value_for(rules.FULL_FEE, JUNE)
    pension = params.value_for(rules.PENSION_FEE, JUNE)
    exact = pension + (full - pension) / 2
    assert int(exact * 100) / Fraction(100) == params.value_for(rules.YOUTH_FEE, JUNE)


def test_semesterlon(params: ParameterTable) -> None:
    # Procentregeln: 400 000 x 12 % = 48 000.
    assert rules.holiday_pay_percent(Money(40_000_000), JUNE, params) == Money(4_800_000)
    # Semestertillägg: 35 000 x 0,43 % x 5 days = 752,50.
    assert rules.holiday_supplement(Money(3_500_000), 5, JUNE, params) == Money(75_250)


def test_sjuklon_with_karensavdrag(params: ParameterTable) -> None:
    # Månadslön 35 000: weekly 35 000 x 12 / 52 = 8 076,923; three days lost
    # 8 076,923 / 5 x 3 = 4 846,15; sjuklön 80 % = 3 876,92; karensavdrag
    # 20 % x 80 % x 8 076,923 = 1 292,31; paid 3 876,92 - 1 292,31 = 2 584,61.
    week = rules.sick_pay(Money(3_500_000), 3, JUNE, params)
    assert (week.lost, week.sick_pay, week.qualifying_deduction, week.paid) == (
        Money(484_615), Money(387_692), Money(129_231), Money(258_461))
    # One day: the karensavdrag takes the whole sjuklön for that day.
    assert rules.sick_pay(Money(3_500_000), 1, JUNE, params).paid == Money(0)


def test_pension_tax_and_meal_benefit(params: ParameterTable) -> None:
    # Särskild löneskatt: 2 000 x 24,26 % = 485,20.
    assert rules.pension_tax(Money(200_000), JUNE, params) == Money(48_520)
    # Fri lunch ten days in 2026: 10 x 124 = 1 240.
    assert rules.meal_benefit(10, "lunch", JUNE, params) == Money(124_000)

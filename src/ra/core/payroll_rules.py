"""Payroll beyond the monthly salary: arbetsgivaravgifter by age, semesterlön, sjuklön,
särskild löneskatt on pension premiums and kostförmån.

Every rate and amount is a dated parameter in content/parametrar.yaml with its source
(docs/METHODOLOGY.md section 5); the functions only combine them. Amounts are rounded
half up to whole öre at the end of each calculation. ``core.payroll`` keeps the
monthly salary and the full avgift unchanged; this module is used by the recipes for
the lessons on semester, sjuklön, förmåner and pension.

Simplification, stated in the lessons: sjuklön for a monthly salaried employee is
worked out from a weekly salary of månadslön × 12 / 52 and five working days a week.
The law gives the percentages; how a lost day is valued follows the employment
contract or the collective agreement, which the app does not model.
"""

import datetime as dt
from dataclasses import dataclass
from fractions import Fraction

from ra.core.money import Money
from ra.core.parameters import ParameterTable

FULL_FEE = "arbetsgivaravgift_full"
YOUTH_FEE = "arbetsgivaravgift_ungdom"
YOUTH_CEILING = "arbetsgivaravgift_ungdom_tak"
# Lag (2026:100): turned the first age but not the second at the start of the year.
YOUTH_AGE_FROM, YOUTH_AGE_TO = "ungdom_alder_fran", "ungdom_alder_till"
NO_FEE_BORN_TO = "ingen_avgift_fodd_till"
PENSION_FEE = "alderspensionsavgift"
PENSION_AGE = "alderspensionsavgift_alder"
HOLIDAY_PERCENT = "semesterlon_procentregel"
HOLIDAY_SUPPLEMENT = "semestertillagg_manadslon"
SICK_PAY = "sjuklon_procent"
QUALIFYING_DEDUCTION = "karensavdrag_procent"
PENSION_TAX = "sarskild_loneskatt_pension"
MEAL_KEYS = {"frukost": "kostforman_frukost", "lunch": "kostforman_lunch",
             "helt_fri": "kostforman_helt_fri"}
WEEKS_PER_YEAR, MONTHS_PER_YEAR, WORKDAYS_PER_WEEK = 52, 12, 5


class PayrollRuleError(ValueError):
    """An input the payroll rules cannot use."""


def _round(exact: Fraction) -> Money:
    """Half up to whole öre."""
    whole, rest = divmod(abs(exact.numerator), exact.denominator)
    rounded = whole + (1 if 2 * rest >= exact.denominator else 0)
    return Money(rounded if exact >= 0 else -rounded)


def _active(params: ParameterTable, key: str, on_date: dt.date) -> Fraction | None:
    try:
        return params.value_for(key, on_date)
    except ValueError:
        return None


def _turned_by_new_year(birth_year: int, age: Fraction, year: int) -> bool:
    """Has turned ``age`` at the start of ``year``: the birthday fell in an earlier year."""
    return birth_year + age < year


def fee_group(birth_year: int, paid_on: dt.date, params: ParameterTable) -> str:
    """Which arbetsgivaravgift applies: ingen, ungdom, alderspension or full."""
    year = paid_on.year
    no_fee_to = _active(params, NO_FEE_BORN_TO, paid_on)
    if no_fee_to is not None and birth_year <= no_fee_to:
        return "ingen"
    youth_from = _active(params, YOUTH_AGE_FROM, paid_on)
    youth_to = _active(params, YOUTH_AGE_TO, paid_on)
    if (youth_from is not None and youth_to is not None
            and _turned_by_new_year(birth_year, youth_from, year)
            and not _turned_by_new_year(birth_year, youth_to, year)):
        return "ungdom"
    age = _active(params, PENSION_AGE, paid_on)
    if age is not None and _turned_by_new_year(birth_year, age, year):
        return "alderspension"
    return "full"


def employer_fee(gross: Money, birth_year: int, paid_on: dt.date,
                 params: ParameterTable) -> Money:
    """Arbetsgivaravgifter on one month's ersättning. For an employee in the youth group
    the reduced rate applies up to the monthly ceiling and the full rate above it; for an
    employee who has turned the pension age only the ålderspensionsavgift applies, and for
    the oldest no avgift at all."""
    if gross.ore < 0:
        raise PayrollRuleError("Ersättning cannot be negative")
    full = params.value_for(FULL_FEE, paid_on)
    group = fee_group(birth_year, paid_on, params)
    if group == "ingen":
        return Money(0)
    if group == "alderspension":
        return _round(Fraction(gross.ore) * params.value_for(PENSION_FEE, paid_on) / 100)
    if group == "ungdom":
        ceiling = int(params.value_for(YOUTH_CEILING, paid_on) * 100)
        reduced = min(gross.ore, ceiling)
        exact = (Fraction(reduced) * params.value_for(YOUTH_FEE, paid_on)
                 + Fraction(gross.ore - reduced) * full) / 100
        return _round(exact)
    return _round(Fraction(gross.ore) * full / 100)


def holiday_pay_percent(earned: Money, on_date: dt.date, params: ParameterTable) -> Money:
    """Semesterlön enligt procentregeln: a share of the lön earned in the intjänandeår."""
    return _round(Fraction(earned.ore) * params.value_for(HOLIDAY_PERCENT, on_date) / 100)


def holiday_supplement(monthly: Money, days: int, on_date: dt.date,
                       params: ParameterTable) -> Money:
    """Semestertillägg enligt sammalöneregeln for a månadsavlönad: a share of the månadslön
    for each betald semesterdag."""
    if days < 0:
        raise PayrollRuleError("Days cannot be negative")
    rate = params.value_for(HOLIDAY_SUPPLEMENT, on_date)
    return _round(Fraction(monthly.ore) * rate * days / 100)


@dataclass(frozen=True)
class SickPay:
    """One sick week: the lön lost, the sjuklön on it, the karensavdrag and what is paid."""

    lost: Money
    sick_pay: Money
    qualifying_deduction: Money

    @property
    def paid(self) -> Money:
        return self.sick_pay - self.qualifying_deduction


def sick_pay(monthly: Money, sick_days: int, on_date: dt.date,
             params: ParameterTable) -> SickPay:
    """Sjuklön for ``sick_days`` working days in one sjuklöneperiod: 80 procent of the lön
    lost, minus a karensavdrag of 20 procent of the sjuklön for an average week."""
    if not 1 <= sick_days <= WORKDAYS_PER_WEEK:
        raise PayrollRuleError("Use one to five sick days within the first week")
    weekly = Fraction(monthly.ore) * MONTHS_PER_YEAR / WEEKS_PER_YEAR
    rate = params.value_for(SICK_PAY, on_date) / 100
    lost = weekly / WORKDAYS_PER_WEEK * sick_days
    deduction = params.value_for(QUALIFYING_DEDUCTION, on_date) / 100 * rate * weekly
    return SickPay(_round(lost), _round(lost * rate), _round(deduction))


def pension_tax(premium: Money, on_date: dt.date, params: ParameterTable) -> Money:
    """Särskild löneskatt on the cost of a pension premium."""
    return _round(Fraction(premium.ore) * params.value_for(PENSION_TAX, on_date) / 100)


def meal_benefit(days: int, meal: str, on_date: dt.date, params: ParameterTable) -> Money:
    """Kostförmån: Skatteverket's value per day for the meal times the days."""
    if meal not in MEAL_KEYS:
        raise PayrollRuleError(f"Unknown meal {meal}")
    per_day = params.value_for(MEAL_KEYS[meal], on_date)
    return _round(per_day * 100 * days)

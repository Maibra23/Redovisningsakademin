"""Inkomstdeklaration 2 (INK2): the fields filled in from the books and the tax calculation.

The field numbers, field codes and texts are data in ``content/ink2.yaml``, copied
from Skatteverket's field list for blankett SKV 2002. INK2R (räkenskapsschema)
takes the resultaträkning and balansräkning line by line; INK2S (skattemässiga
justeringar) starts from årets resultat and ends in the överskott or underskott,
which moves to field 1.1 or 1.2 of the main form. Every amount is whole kronor
(Skatteverket, SKV 294: "Samtliga belopp i räkenskapsschemats balans- och
resultaträkning ska anges i hela kronor"); amounts in öre round half up.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from ra.core.money import Money
from ra.core.reports import BalanceSheet, IncomeStatement
from ra.core.tax import TaxAdjustments

# The INK2S and main form fields the app computes, by their number on the blankett.
RESULT_PROFIT, RESULT_LOSS = "4.1", "4.2"
BOOKED_TAX, OTHER_COSTS = "4.3a", "4.3c"
OTHER_INCOME, STANDARD_INCOME = "4.5c", "4.6a"
OTHER_PLUS, OTHER_MINUS = "4.13+", "4.13-"
SURPLUS, DEFICIT = "4.15", "4.16"
MAIN_SURPLUS, MAIN_DEFICIT = "1.1", "1.2"
STATEMENT_PROFIT, STATEMENT_LOSS = "3.26", "3.27"


class Ink2Error(ValueError):
    """The INK2 field file is inconsistent."""


@dataclass(frozen=True)
class Field:
    """One field of the blankett: its number, Skatteverket's field code, the text and,
    for INK2R, the report lines whose amounts it holds and whether it is entered as an
    amount to add (+) or to subtract (-) or as it stands (*)."""

    number: str
    code: int
    text: str
    sign: str = "*"
    lines: tuple[str, ...] = ()


@dataclass(frozen=True)
class FieldValue:
    field: Field
    kronor: int


@dataclass(frozen=True)
class Ink2Form:
    """The fields of the version of SKV 2002 the app uses."""

    version: str
    source: str
    checked_on: str
    main: tuple[Field, ...]
    balance: tuple[Field, ...]
    income: tuple[Field, ...]
    adjustments: tuple[Field, ...]

    def field(self, number: str) -> Field:
        for field in self.main + self.balance + self.income + self.adjustments:
            if field.number == number:
                return field
        raise Ink2Error(f"No field {number} in {self.version}")


def kronor(amount: Money) -> int:
    """Whole kronor, half up away from zero."""
    whole, rest = divmod(abs(amount.ore), 100)
    rounded = whole + (1 if rest >= 50 else 0)
    return rounded if amount.ore >= 0 else -rounded


def _field(raw: dict[str, Any]) -> Field:
    try:
        return Field(str(raw["falt"]), int(raw["kod"]), str(raw["text"]),
                     str(raw.get("tecken", "*")), tuple(raw.get("rader", ())))
    except (KeyError, ValueError, TypeError) as error:
        raise Ink2Error(f"Invalid INK2 field {raw!r}: {error}") from error


def load_ink2(path: Path) -> Ink2Form:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    try:
        source = data["kalla"]
        form = Ink2Form(
            version=str(source["blankett"]), source=str(source["url"]),
            checked_on=str(source["kontrollerad"]),
            main=tuple(_field(f) for f in data["huvudblankett"]),
            balance=tuple(_field(f) for f in data["ink2r_balansrakning"]),
            income=tuple(_field(f) for f in data["ink2r_resultatrakning"]),
            adjustments=tuple(_field(f) for f in data["ink2s"]),
        )
    except (KeyError, TypeError) as error:
        raise Ink2Error(f"{path}: missing {error}") from error
    numbers = [f.number for f in form.main + form.balance + form.income + form.adjustments]
    duplicates = sorted({n for n in numbers if numbers.count(n) > 1})
    if duplicates:
        raise Ink2Error(f"{path}: duplicate fields {duplicates}")
    return form


def _line_amounts(income: IncomeStatement, balance: BalanceSheet) -> dict[str, Money]:
    lines = (*income.operating, *income.financial, *income.appropriations, *income.tax,
             *balance.assets, *balance.equity_and_liabilities)
    return {line.code: line.amount for line in lines}


def statement_fields(form: Ink2Form, income: IncomeStatement, balance: BalanceSheet
                     ) -> tuple[FieldValue, ...]:
    """INK2R from the reports: every field with an amount. Resultaträkning amounts are
    entered as positive figures, the field's sign saying whether it adds or subtracts."""
    amounts = _line_amounts(income, balance)
    values: list[FieldValue] = []
    for field in form.balance:
        amount = sum((amounts.get(code, Money(0)) for code in field.lines), Money(0))
        if amount.ore:
            values.append(FieldValue(field, kronor(amount)))
    for field in form.income:
        amount = sum((amounts.get(code, Money(0)) for code in field.lines), Money(0))
        if amount.ore:
            values.append(FieldValue(field, abs(kronor(amount))))
    result = income.net_result
    if result.ore:
        number = STATEMENT_PROFIT if result.ore > 0 else STATEMENT_LOSS
        values.append(FieldValue(form.field(number), abs(kronor(result))))
    return tuple(values)


def adjustment_fields(form: Ink2Form, net_result: Money, booked_tax: Money,
                      adjustments: TaxAdjustments) -> tuple[FieldValue, ...]:
    """INK2S from årets resultat, the booked skatt and the justeringar, ending in the
    överskott (4.15) or underskott (4.16), and the main form's field 1.1 or 1.2."""
    entries = [
        (RESULT_PROFIT if net_result.ore >= 0 else RESULT_LOSS, abs(kronor(net_result)), 1),
        (BOOKED_TAX, kronor(booked_tax), 1),
        (OTHER_COSTS, kronor(adjustments.non_deductible), 1),
        (OTHER_INCOME, kronor(adjustments.non_taxable), -1),
        (STANDARD_INCOME, kronor(adjustments.standard_income), 1),
        (OTHER_PLUS, kronor(adjustments.other_plus), 1),
        (OTHER_MINUS, kronor(adjustments.other_minus), -1),
    ]
    values = [FieldValue(form.field(number), amount) for number, amount, _ in entries if amount]
    signed = sum(amount * sign * (-1 if number == RESULT_LOSS else 1)
                 for number, amount, sign in entries)
    if signed >= 0:
        values += [FieldValue(form.field(SURPLUS), signed),
                   FieldValue(form.field(MAIN_SURPLUS), signed)]
    else:
        values += [FieldValue(form.field(DEFICIT), -signed),
                   FieldValue(form.field(MAIN_DEFICIT), -signed)]
    return tuple(values)

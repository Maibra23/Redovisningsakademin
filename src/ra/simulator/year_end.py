"""Bokslutet: from the preliminary råbalans to the årsredovisning and Inkomstdeklaration 2.

The scenario (content/bokslut_nordvik/bokslut.yaml) gives a råbalans on the last day of
the räkenskapsår, last year's årsredovisning and the bokslutsposter as uppgifter. A
journal opens with the råbalans as ingående balanser, and the learner books the
uppgifter into it. Each uppgift has a key: a recipe with fixed parameters, or for the
momsomföring, the periodiseringsfond, the skatt and årets resultat, a key the engine
computes from the learner's own books, so an earlier mistake is not counted twice.

The årsredovisning, the checks on it and the INK2 fields are computed here from any
journal: the learner's, or the reference journal with every key booked. Nothing is typed
by hand except the scenario's own facts.
"""

import datetime as dt
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from types import MappingProxyType
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ra.core import closing, reports, tax
from ra.core.chart import Chart
from ra.core.ledger import Journal, ledger, open_journal, post
from ra.core.money import Money, total
from ra.core.voucher import Voucher
from ra.learning import recipes
from ra.learning.recipes import RecipeContext, RecipeResult
from ra.learning.schemas import Exercise, Status

YEAR_END_DIR = "bokslut_nordvik"
YEAR_END_FILE = "bokslut.yaml"
ITEM_PREFIX = "bokslut."
DIFFICULTY = "medel"
KRONA = 100
EQUIPMENT, ACCUMULATED, SALE_DEPRECIATION = 1220, 1229, 7832
OUTPUT_VAT, INPUT_VAT = 2611, 2641
ALLOCATION, TAX_COST, RESULT = 8811, 8910, 8999
DERIVED = Literal["momsomforing", "periodiseringsfond", "skatt", "arets_resultat"]
# Equity ratio: untaxed reserves count at their share after tax (K2 punkt 5.5, example 5 a).
EQUITY_LINES = ("br.aktiekapital", "br.balanserat_resultat", "br.arets_resultat")
RESERVE_LINE = "br.periodiseringsfonder"


class YearEndError(ValueError):
    """The bokslut scenario is inconsistent."""


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Period(_Model):
    fran: dt.date
    till: dt.date


class BoardMember(_Model):
    namn: str
    roll: str
    ska_skriva_under: bool


class Adjustments(_Model):
    ej_avdragsgilla_konton: tuple[int, ...]
    skattefria_konton: tuple[int, ...]


class Outside(_Model):
    konto: int
    text: str
    belopp: int


class Comparatives(_Model):
    resultatrakning: dict[str, int]
    balansrakning: dict[str, int]


class YearFigures(_Model):
    ar: int
    nettoomsattning: int
    resultat_efter_finansiella_poster: int
    soliditet: int


class EquipmentStart(_Model):
    anskaffningsvarde: int
    ackumulerade_avskrivningar: int


class Task(_Model):
    id: str
    titel: str
    datum: dt.date
    kompetens: str
    regel: str
    text: str
    tips: str
    recept: str | None = None
    parametrar: dict[str, int | str] = Field(default_factory=dict)
    fran_bokforingen: DERIVED | None = None


class YearEndFile(_Model):
    status: Status
    rakenskapsar: Period
    serie: str
    styrelse: tuple[BoardMember, ...]
    underskriftsdatum: dt.date
    medelantal_anstallda: int
    avskrivning_inventarier_ar: int
    styrelsens_forslag_utdelning: int
    vasentliga_handelser: str
    redovisningsprinciper: str
    skattemassiga_justeringar: Adjustments
    raabalans: dict[int, int]
    externa_underlag: tuple[Outside, ...]
    jamforelsetal: Comparatives
    flerarsoversikt: tuple[YearFigures, ...]
    inventarier_ingaende: EquipmentStart
    uppgifter: tuple[Task, ...]


def kr(kronor: int) -> Money:
    return Money(kronor * KRONA)


def load(root: Path) -> YearEndFile:
    path = root / YEAR_END_DIR / YEAR_END_FILE
    try:
        return YearEndFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except ValidationError as error:
        raise YearEndError(f"{path}: {error}") from error


def check(scenario: YearEndFile, chart: Chart, ctx: RecipeContext) -> list[str]:
    """Problems in the scenario: unknown accounts, a råbalans that does not balance, tasks
    without a key, and a reference solution whose årsredovisning does not hold together."""
    errors = [f"råbalans: account {n} is not in the kontoplan"
              for n in scenario.raabalans if n not in chart]
    if sum(scenario.raabalans.values()) != 0:
        errors.append("råbalans: debet and kredit differ")
    for task in scenario.uppgifter:
        if (task.recept is None) == (task.fran_bokforingen is None):
            errors.append(f"uppgift {task.id}: give either a recipe or fran_bokforingen")
    if errors:
        return errors
    journal = reference_journal(scenario, ctx)
    report = annual_report(scenario, chart, journal)
    every_task = {task.id for task in scenario.uppgifter}
    errors += [f"reference solution: check {c.id} fails" for c in
               report_checks(scenario, chart, journal, every_task,
                             model_inputs(scenario, chart, journal)) if not c.passed]
    last = scenario.jamforelsetal.balansrakning
    equity_last = sum(last.get(code, 0) for code in EQUITY_LINES)
    opening_equity = -(scenario.raabalans.get(2081, 0) + scenario.raabalans.get(2091, 0))
    if equity_last != opening_equity:
        errors.append("jämförelsetal: eget kapital 2025 differs from the råbalans")
    if report.total_assets != report.total_equity_and_liabilities:
        errors.append("reference solution: the balansräkning does not balance")
    return errors


def raabalans(scenario: YearEndFile) -> dict[int, Money]:
    """The scenario's råbalans in öre."""
    return {n: kr(v) for n, v in scenario.raabalans.items() if v}


def open_year(scenario: YearEndFile, chart: Chart,
              start: Mapping[int, Money] | None = None) -> Journal:
    """The journal the learner books in: the råbalans as ingående balanser, or ``start``
    when the bokslut continues from the learner's own books (simulator.own_books)."""
    return open_journal(chart, dict(start) if start is not None else raabalans(scenario))


def as_exercise(task: Task) -> Exercise:
    return Exercise(id=f"{ITEM_PREFIX}{task.id}", typ="kontering", kompetens=task.kompetens,
                    niva=DIFFICULTY, regel=task.regel, tips=task.tips,
                    recept=task.recept or "bokslut")


def _closing(journal: Journal, account: int) -> Money:
    entry = ledger(journal).get(account)
    return entry.closing if entry else Money(0)


def adjustments(scenario: YearEndFile, journal: Journal) -> tax.TaxAdjustments:
    """Ej avdragsgilla kostnader and skattefria intäkter from the accounts named in the
    scenario, as the year's balances on them."""
    rules = scenario.skattemassiga_justeringar
    return tax.TaxAdjustments(
        non_deductible=total([_closing(journal, n) for n in rules.ej_avdragsgilla_konton]),
        non_taxable=-total([_closing(journal, n) for n in rules.skattefria_konton]))


def _result_without(chart: Chart, journal: Journal, accounts: set[int]) -> Money:
    """The year's result so far, leaving out the movements on ``accounts``."""
    return reports.result_to_date(chart, journal) + total(
        [_closing(journal, n) for n in accounts])


def task_key(scenario: YearEndFile, ctx: RecipeContext, task: Task,
             journal: Journal) -> RecipeResult:
    """The accepted verifikation for ``task``; ``journal`` holds the learner's bookings."""
    if task.recept is not None:
        return recipes.run(ctx, task.recept, task.datum, task.parametrar)
    chart = ctx.chart
    adjust = adjustments(scenario, journal)
    if task.fran_bokforingen == "momsomforing":
        return recipes.run(ctx, "momsomforing_belopp", task.datum, {
            "utgaende_ore": -_closing(journal, OUTPUT_VAT).ore,
            "ingaende_ore": _closing(journal, INPUT_VAT).ore})
    if task.fran_bokforingen == "periodiseringsfond":
        before = _result_without(chart, journal, {ALLOCATION, TAX_COST, RESULT})
        return recipes.run(ctx, "avsattning_periodiseringsfond", task.datum, {
            "resultat_ore": before.ore, "ej_avdragsgilla_ore": adjust.non_deductible.ore,
            "skattefria_ore": adjust.non_taxable.ore})
    if task.fran_bokforingen == "skatt":
        before = _result_without(chart, journal, {TAX_COST, RESULT})
        return recipes.run(ctx, "beraknad_skatt", task.datum, {
            "resultat_ore": before.ore, "ej_avdragsgilla_ore": adjust.non_deductible.ore,
            "skattefria_ore": adjust.non_taxable.ore})
    voucher = closing.result_voucher(chart, journal, task.datum, scenario.serie)
    result = reports.result_to_date(chart, journal)
    return RecipeResult(MappingProxyType({"arets_resultat": Money(abs(result.ore)),
                                          "utfall": "vinst" if result.ore > 0 else "förlust"}),
                        voucher)


def reference_journal(scenario: YearEndFile, ctx: RecipeContext) -> Journal:
    """Every uppgift booked with its key, in order: the facit."""
    journal = open_year(scenario, ctx.chart)
    for task in scenario.uppgifter:
        voucher = task_key(scenario, ctx, task, journal).voucher
        journal = post(journal, Voucher(scenario.serie, task.datum, task.titel, voucher.lines))
    return journal


# --- The årsredovisning ----------------------------------------------------------------

@dataclass(frozen=True)
class Line:
    code: str
    label: str
    this_year: int
    last_year: int


@dataclass(frozen=True)
class EquipmentNote:
    """Noten om inventarier (ÅRL 5 kap. 8 §, K2 punkt 18.10), every amount positive."""

    cost_start: int
    additions: int
    disposals: int
    cost_end: int
    depreciation_start: int
    depreciation_disposed: int
    depreciation_year: int
    depreciation_end: int
    carrying: int


@dataclass(frozen=True)
class EquityChange:
    label: str
    share_capital: int
    retained: int
    year_result: int


@dataclass(frozen=True)
class AnnualReport:
    income: tuple[Line, ...]
    operating_result: int
    result_after_financial: int
    result_before_tax: int
    net_result: int
    assets: tuple[Line, ...]
    equity_and_liabilities: tuple[Line, ...]
    total_assets: int
    total_equity_and_liabilities: int
    last_total_assets: int
    multi_year: tuple[YearFigures, ...]
    equity_changes: tuple[EquityChange, ...]
    free_equity: int
    equipment: EquipmentNote


def kronor(amount: Money) -> int:
    """Whole kronor, half up. The scenario's books are whole kronor already; a learner's
    own books from the simulator may have öre."""
    whole, rest = divmod(abs(amount.ore), KRONA)
    value = whole + (1 if rest * 2 >= KRONA else 0)
    return value if amount.ore >= 0 else -value


def _lines(lines: Sequence[reports.ReportLine], last: Mapping[str, int]) -> tuple[Line, ...]:
    """Every line that has an amount this year or last year (ÅRL 3 kap. 5 §, K2 3.10)."""
    return tuple(Line(ln.code, ln.label, kronor(ln.amount), last.get(ln.code, 0))
                 for ln in lines if ln.amount.ore or last.get(ln.code, 0))


def equity_ratio(equity: int, reserves: int, total_assets: int, rate: Fraction) -> int:
    """Soliditet in whole percent: (eget kapital + reserves x (1 - skattesats)) / summa
    tillgångar, rounded half up."""
    adjusted = Fraction(equity) + Fraction(reserves) * (1 - rate / 100)
    exact = adjusted * 100 / total_assets
    return int(exact + Fraction(1, 2))


def annual_report(scenario: YearEndFile, chart: Chart, journal: Journal,
                  tax_rate: Fraction = Fraction("20.6")) -> AnnualReport:
    income = reports.income_statement(chart, journal, all_lines=True, year_to_date=True)
    sheet = reports.balance_sheet(chart, journal, all_lines=True)
    last_rr, last_br = scenario.jamforelsetal.resultatrakning, scenario.jamforelsetal.balansrakning
    rr_lines = (*income.operating, *income.financial, *income.appropriations, *income.tax)
    assets = _lines(sheet.assets, last_br)
    sources = _lines(sheet.equity_and_liabilities, last_br)
    by_code = {line.code: line.this_year for line in sources}
    equity = sum(by_code.get(code, 0) for code in EQUITY_LINES)
    total_assets = kronor(sheet.total_assets)
    this_year = YearFigures(
        ar=scenario.rakenskapsar.till.year,
        nettoomsattning=kronor(next(ln.amount for ln in income.operating
                                    if ln.code == "rr.nettoomsattning")),
        resultat_efter_finansiella_poster=kronor(income.result_after_financial_items),
        soliditet=equity_ratio(equity, by_code.get(RESERVE_LINE, 0), total_assets, tax_rate))
    last_retained = last_br.get("br.balanserat_resultat", 0)
    last_result = last_br.get("br.arets_resultat", 0)
    net = kronor(income.net_result)
    changes = (
        EquityChange("Belopp vid årets ingång", last_br.get("br.aktiekapital", 0),
                     last_retained, last_result),
        EquityChange("Disposition enligt årsstämman: balanseras i ny räkning", 0, last_result,
                     -last_result),
        EquityChange("Årets resultat", 0, 0, net),
        EquityChange("Belopp vid årets utgång", last_br.get("br.aktiekapital", 0),
                     last_retained + last_result, net),
    )
    return AnnualReport(
        income=_lines(rr_lines, last_rr),
        operating_result=kronor(income.operating_result),
        result_after_financial=kronor(income.result_after_financial_items),
        result_before_tax=kronor(income.result_before_tax),
        net_result=net,
        assets=assets, equity_and_liabilities=sources, total_assets=total_assets,
        total_equity_and_liabilities=kronor(sheet.total_equity_and_liabilities),
        last_total_assets=sum(line.last_year for line in assets),
        multi_year=(this_year, *scenario.flerarsoversikt[:3]),
        equity_changes=changes,
        free_equity=last_retained + last_result + net,
        equipment=equipment_note(scenario, journal),
    )


def equipment_note(scenario: YearEndFile, journal: Journal) -> EquipmentNote:
    """Noten om inventarier: the balances at the start of the year from the scenario, the
    disposals from the bokslut's movements on 1220 and 1229, and the year's additions and
    avskrivningar as what makes the utgående balanser agree."""
    start = scenario.inventarier_ingaende
    cost = ledger(journal).get(EQUIPMENT)
    acc = ledger(journal).get(ACCUMULATED)
    cost_end = kronor(cost.closing) if cost else 0
    disposals = kronor(cost.kredit) if cost else 0
    depreciation_end = -kronor(acc.closing) if acc else 0
    disposed = kronor(acc.debet) if acc else 0
    depreciation_start = -start.ackumulerade_avskrivningar
    return EquipmentNote(
        cost_start=start.anskaffningsvarde,
        additions=cost_end + disposals - start.anskaffningsvarde,
        disposals=disposals, cost_end=cost_end, depreciation_start=depreciation_start,
        depreciation_disposed=disposed,
        depreciation_year=depreciation_end + disposed - depreciation_start,
        depreciation_end=depreciation_end, carrying=cost_end - depreciation_end)


# --- Checks ----------------------------------------------------------------------------

@dataclass(frozen=True)
class Inputs:
    """What the learner fills in for the årsredovisning and the deklaration."""

    average_employees: int | None = None
    signers: frozenset[str] = frozenset()
    carried_forward: int | None = None
    ink2s: Mapping[str, int] = MappingProxyType({})


@dataclass(frozen=True)
class Check:
    id: str
    passed: bool


def ink2s_expected(scenario: YearEndFile, chart: Chart, journal: Journal
                   ) -> dict[str, int]:
    """The INK2S fields the books give: 4.1 or 4.2, 4.3 a, 4.3 c, 4.5 c and 4.15 or 4.16."""
    income = reports.income_statement(chart, journal, year_to_date=True)
    adjust = adjustments(scenario, journal)
    booked_tax = _closing(journal, TAX_COST)
    result = income.net_result
    surplus = kronor(result) + kronor(booked_tax) + kronor(adjust.non_deductible) - \
        kronor(adjust.non_taxable)
    return {"4.1" if result.ore >= 0 else "4.2": abs(kronor(result)),
            "4.3a": kronor(booked_tax), "4.3c": kronor(adjust.non_deductible),
            "4.5c": kronor(adjust.non_taxable),
            "4.15" if surplus >= 0 else "4.16": abs(surplus)}


def model_inputs(scenario: YearEndFile, chart: Chart, journal: Journal) -> Inputs:
    """The inputs a learner who gets everything right gives, for the reference checks."""
    report = annual_report(scenario, chart, journal)
    return Inputs(
        average_employees=scenario.medelantal_anstallda,
        signers=frozenset(m.namn for m in scenario.styrelse if m.ska_skriva_under),
        carried_forward=report.free_equity - scenario.styrelsens_forslag_utdelning,
        ink2s=MappingProxyType(ink2s_expected(scenario, chart, journal)))


def report_checks(scenario: YearEndFile, chart: Chart, journal: Journal, booked: set[str],
                  inputs: Inputs) -> tuple[Check, ...]:
    """The checks on the årsredovisning and the deklaration, in the order they are shown.
    ``booked`` holds the uppgifter that have a verifikation."""
    report = annual_report(scenario, chart, journal)
    sheet_result = next((ln.this_year for ln in report.equity_and_liabilities
                         if ln.code == reports.RESULT_LINE), 0)
    signers = frozenset(m.namn for m in scenario.styrelse if m.ska_skriva_under)
    last_br = scenario.jamforelsetal.balansrakning
    asset_codes = {code for code, _ in reports.ASSET_LINES}
    last_assets = sum(v for k, v in last_br.items() if k in asset_codes)
    last_sources = sum(v for k, v in last_br.items() if k not in asset_codes)
    expected_ink2s = ink2s_expected(scenario, chart, journal)
    return (
        Check("bokslutsposter", booked >= {t.id for t in scenario.uppgifter}),
        Check("balanserar", report.total_assets == report.total_equity_and_liabilities),
        Check("resultatkonton", reports.result_to_date(chart, journal).ore == 0),
        Check("arets_resultat", report.net_result == sheet_result),
        Check("jamforelsetal", last_assets == last_sources == report.last_total_assets),
        Check("not_inventarier", report.equipment.carrying == next(
            (ln.this_year for ln in report.assets if ln.code == "br.inventarier"), 0)),
        Check("upplysningar", inputs.average_employees == scenario.medelantal_anstallda),
        Check("underskrifter", inputs.signers == signers),
        Check("resultatdisposition", inputs.carried_forward is not None
              and inputs.carried_forward + scenario.styrelsens_forslag_utdelning
              == report.free_equity),
        Check("ink2s", dict(inputs.ink2s) == expected_ink2s),
    )


def next_year_opening(chart: Chart, journal: Journal) -> dict[int, Money]:
    """Next year's ingående balanser, once årets resultat is booked."""
    return closing.carry_forward(chart, journal)

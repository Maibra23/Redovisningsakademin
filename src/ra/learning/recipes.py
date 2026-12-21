"""Recipes: sampled parameters in, document figures and the answer key out.

A recipe takes parameters (amounts in öre, choices as text) and calls
``core`` to produce the figures shown on the document and the accepted
verifikation. The key therefore always agrees with the engine. Where practice
accepts more than one account for a row, ``alternatives`` maps the key's
account to the other accepted accounts. ``steps`` holds, per figure, the
calculation that produced it, with the same values, so the feedback on a
beräkning can show how the amount is reached.

Parameters are sampled from a seed, so the same exercise id and seed always
give the same numbers. Account numbers are BAS accounts from
content/kontoplan.yaml; the content validator runs every recipe and checks
each key against the kontoplan.
"""

import datetime as dt
import enum
import random
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from types import MappingProxyType
from typing import Any

from ra.core import (
    cashflow,
    closing,
    depreciation,
    payroll,
    payroll_rules,
    reports,
    subledger,
    tax,
)
from ra.core.chart import Chart, load_chart
from ra.core.ledger import Journal, open_journal, post
from ra.core.money import Money, total
from ra.core.parameters import ParameterTable, load_parameters
from ra.core.vat import (
    VatAmounts,
    VatTable,
    eu_purchase_lines,
    eu_sale_lines,
    load_vat_table,
    settlement,
)
from ra.core.voucher import Side, Voucher, VoucherLine
from ra.learning.schemas import ParamSpec, RangeSpec

D, K = Side.DEBET, Side.KREDIT
SERIES = "A"
# Exercise dates fall in this year; rates are looked up by the sampled date.
EXERCISE_YEAR = 2026
LAST_SAFE_DAY = 28
VAT_25 = "moms_25"

BANK = 1930  # Företagskonto
CUSTOMERS = 1510  # Kundfordringar
SHARE_CAPITAL = 2081  # Aktiekapital
SUPPLIERS = 2440  # Leverantörsskulder
INPUT_VAT = 2641  # Debiterad ingående moms
GOODS_PURCHASES = 4010  # Inköp av handelsvaror i Sverige
EQUIPMENT = 1220  # Inventarier, verktyg och installationer
TAX_ACCOUNT = 1630  # Avräkning för skatter och avgifter (skattekonto)
PREPAID_RENT = 1710  # Förutbetalda hyreskostnader
OTHER_PREPAID = 1790  # Övriga förutbetalda kostnader och upplupna intäkter
VAT_SETTLEMENT = 2650  # Redovisningskonto för moms
OTHER_SHORT_TERM_LIABILITIES = 2890  # Övriga kortfristiga skulder
EMPLOYEE_LIABILITIES = 2820  # Kortfristiga skulder till anställda
OTHER_ACCRUED = 2990  # Övriga upplupna kostnader och förutbetalda intäkter
PREMISES_RENT = 5010  # Lokalhyra
SMALL_EQUIPMENT = 5410  # Förbrukningsinventarier
OFFICE_SUPPLIES = 6110  # Kontorsmateriel
ACCOUNTING_SERVICES = 6530  # Redovisningstjänster
BANK_COSTS = 6570  # Bankkostnader
SALARIES_SALARIED = 7210  # Löner till tjänstemän
TAX_WITHHELD = 2710  # Personalskatt
EMPLOYER_FEES_DUE = 2731  # Avräkning lagstadgade sociala avgifter


class RecipeError(ValueError):
    """Unknown recipe or parameter, or a parameter value the recipe cannot use."""


@dataclass(frozen=True)
class RecipeContext:
    """Kontoplan, momssatser and dated parameters the recipes compute with."""

    chart: Chart
    vat: VatTable
    params: ParameterTable


class Operation(enum.Enum):
    """How one calculation step combines its two values."""

    PERCENT = "procent"  # left x right procent
    VAT_IN_GROSS = "moms_i_brutto"  # left x right / (100 + right)
    MONTHS = "manader"  # left / right months, rounded down to whole öre
    MINUS = "minus"
    PLUS = "plus"
    TIMES = "ganger"  # left x right, a whole number such as persons
    ROUND_TENS = "tiotal"  # left rounded down to whole tiotal kronor
    DAYS = "dagar"  # left x right / 365 days, rounded half up to whole öre


@dataclass(frozen=True)
class CalcStep:
    """One line of a calculation: ``left`` combined with ``right`` gives ``result``.

    ``name`` is the figure the line computes, ``left_name`` and ``right_name`` the
    figures it starts from (empty for a rate or a number of months). Every value
    is the one the recipe used for the key, so the line always agrees with the engine.
    """

    name: str
    left_name: str
    left: Money
    operation: Operation
    right: Money | Fraction | int
    result: Money
    right_name: str = ""


Steps = Mapping[str, tuple[CalcStep, ...]]
NO_STEPS: Steps = MappingProxyType({})


@dataclass(frozen=True)
class RecipeResult:
    """Document figures, the accepted verifikation, accepted alternative accounts and the
    calculation steps per figure."""

    figures: Mapping[str, Money | int | str]
    voucher: Voucher
    alternatives: Mapping[int, frozenset[int]] = field(
        default_factory=lambda: MappingProxyType({})
    )
    steps: Steps = NO_STEPS


Builder = Callable[[RecipeContext, dt.date, Mapping[str, Any]], RecipeResult]


@dataclass(frozen=True)
class Recipe:
    name: str
    defaults: Mapping[str, ParamSpec]
    build: Builder


@dataclass(frozen=True)
class Generated:
    """One generated exercise instance: date, parameters and the recipe result."""

    on_date: dt.date
    parameters: Mapping[str, int | str]
    result: RecipeResult


_REGISTRY: dict[str, Recipe] = {}


def recipe(name: str, **defaults: ParamSpec) -> Callable[[Builder], Builder]:
    """Register a recipe under ``name`` with its default parameter ranges."""

    def register(build: Builder) -> Builder:
        if name in _REGISTRY:
            raise RecipeError(f"Recipe {name} is registered twice")
        _REGISTRY[name] = Recipe(name, MappingProxyType(dict(defaults)), build)
        return build

    return register


def get_recipe(name: str) -> Recipe:
    try:
        return _REGISTRY[name]
    except KeyError:
        raise RecipeError(f"Unknown recipe {name}") from None


def recipe_names() -> tuple[str, ...]:
    return tuple(sorted(_REGISTRY))


def load_context(content_root: Path) -> RecipeContext:
    """Read the kontoplan, momssatser and parametrar from the content folder."""
    return RecipeContext(
        chart=load_chart(content_root / "kontoplan.yaml"),
        vat=load_vat_table(content_root / "momssatser.yaml"),
        params=load_parameters(content_root / "parametrar.yaml"),
    )


def sample_value(spec: ParamSpec, rng: random.Random) -> int | str:
    """One value from a range (min plus a whole number of steps) or a list of choices."""
    if isinstance(spec, RangeSpec):
        return spec.min + spec.steg * rng.randint(0, (spec.max - spec.min) // spec.steg)
    return rng.choice(spec)


def sample(
    name: str, seed: int, overrides: Mapping[str, ParamSpec] | None = None
) -> tuple[dt.date, dict[str, int | str]]:
    """Seeded date and parameters for a recipe; ``overrides`` narrow the default ranges."""
    entry = get_recipe(name)
    unknown = set(overrides or {}) - set(entry.defaults)
    if unknown:
        raise RecipeError(f"Recipe {name} has no parameters {sorted(unknown)}")
    specs = {**entry.defaults, **(overrides or {})}
    rng = random.Random(seed)
    on_date = dt.date(EXERCISE_YEAR, rng.randint(1, 12), rng.randint(1, LAST_SAFE_DAY))
    return on_date, {key: sample_value(specs[key], rng) for key in sorted(specs)}


def run(ctx: RecipeContext, name: str, on_date: dt.date,
        parameters: Mapping[str, int | str]) -> RecipeResult:
    """Run a recipe with fixed parameters (used for worked examples and by ``generate``)."""
    entry = get_recipe(name)
    missing = set(entry.defaults) - set(parameters)
    if missing:
        raise RecipeError(f"Recipe {name} is missing parameters {sorted(missing)}")
    return entry.build(ctx, on_date, parameters)


def generate(ctx: RecipeContext, name: str, seed: int,
             overrides: Mapping[str, ParamSpec] | None = None) -> Generated:
    """Sample parameters from ``seed`` and run the recipe."""
    on_date, parameters = sample(name, seed, overrides)
    return Generated(on_date, MappingProxyType(parameters),
                     run(ctx, name, on_date, parameters))


def _amount(parameters: Mapping[str, Any], key: str) -> Money:
    value = parameters[key]
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise RecipeError(f"{key} must be a positive whole number of öre, got {value!r}")
    return Money(value)


def _choice(parameters: Mapping[str, Any], key: str, options: Mapping[str, Any]) -> Any:
    value = parameters[key]
    if value not in options:
        raise RecipeError(f"{key} must be one of {sorted(options)}, got {value!r}")
    return options[value]


def _voucher(on_date: dt.date, text: str, *lines: tuple[int, Side, Money]) -> Voucher:
    return Voucher(SERIES, on_date, text, tuple(VoucherLine(a, s, m) for a, s, m in lines))


def _alternatives(pairs: Mapping[int, set[int]]) -> Mapping[int, frozenset[int]]:
    return MappingProxyType({k: frozenset(v) for k, v in pairs.items()})


def _steps(*chains: tuple[CalcStep, ...]) -> Steps:
    """Steps per figure: each chain is filed under the name of its last step."""
    return MappingProxyType({chain[-1].name: chain for chain in chains})


def _vat_step(amounts: VatAmounts, rate: Fraction, name: str = "moms") -> CalcStep:
    """Moms on the net amount, as VatTable.add computes it."""
    return CalcStep(name, "netto", amounts.net, Operation.PERCENT, rate, amounts.vat)


@dataclass(frozen=True)
class CostType:
    """A cost account a recipe can choose, with what the document calls it."""

    account: int
    description: str
    alternatives: frozenset[int] = frozenset()


# Purchases of services and goods for the company's own use. Kontorsmateriel
# is also commonly booked on 5460 Förbrukningsmaterial, so both are accepted.
COST_TYPES: Mapping[str, CostType] = MappingProxyType({
    "kontorsmateriel": CostType(6110, "Kontorsmateriel", frozenset({5460})),
    "it_tjanster": CostType(6540, "IT-tjänster, support och drift"),
    "redovisning": CostType(6530, "Redovisningstjänster"),
    "annonsering": CostType(5910, "Annonsering"),
})
SUPPLIER_INVOICE_AMOUNT = RangeSpec(min=50_000, max=2_500_000, steg=10_000)


@dataclass(frozen=True)
class Purchase:
    """A purchase on invoice at 25 procent: document figures, voucher and the moms step."""

    figures: Mapping[str, Money | int | str]
    voucher: Voucher
    steps: Steps


def _purchase_on_invoice(ctx: RecipeContext, on_date: dt.date, net: Money, account: int,
                         description: str) -> Purchase:
    amounts = ctx.vat.add(net, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate), "beskrivning": description,
    }
    voucher = _voucher(on_date, "Leverantörsfaktura",
                       (account, D, amounts.net), (INPUT_VAT, D, amounts.vat),
                       (SUPPLIERS, K, amounts.gross))
    return Purchase(MappingProxyType(figures), voucher, _steps((_vat_step(amounts, rate),)))


@recipe("leverantorsfaktura_kostnad", netto_ore=SUPPLIER_INVOICE_AMOUNT,
        kostnad=tuple(COST_TYPES))
def supplier_invoice_cost(ctx: RecipeContext, on_date: dt.date,
                          p: Mapping[str, Any]) -> RecipeResult:
    """Inköp mot faktura: debet kostnad (netto) and ingående moms, kredit leverantörsskulder."""
    cost: CostType = _choice(p, "kostnad", COST_TYPES)
    purchase = _purchase_on_invoice(ctx, on_date, _amount(p, "netto_ore"), cost.account,
                                    cost.description)
    return RecipeResult(purchase.figures, purchase.voucher,
                        _alternatives({cost.account: set(cost.alternatives)}
                                      if cost.alternatives else {}), purchase.steps)


@recipe("leverantorsfaktura_varor", netto_ore=SUPPLIER_INVOICE_AMOUNT)
def supplier_invoice_goods(ctx: RecipeContext, on_date: dt.date,
                           p: Mapping[str, Any]) -> RecipeResult:
    """Inköp av handelsvaror mot faktura: debet 4010 (netto) and ingående moms, kredit 2440."""
    purchase = _purchase_on_invoice(ctx, on_date, _amount(p, "netto_ore"), GOODS_PURCHASES,
                                    "Handelsvaror för vidareförsäljning")
    return RecipeResult(purchase.figures, purchase.voucher, steps=purchase.steps)


@recipe("utbetalning_leverantor", belopp_ore=SUPPLIER_INVOICE_AMOUNT)
def supplier_payment(ctx: RecipeContext, on_date: dt.date,
                     p: Mapping[str, Any]) -> RecipeResult:
    """Utbetalning till leverantör: debet leverantörsskulder, kredit företagskonto."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Betalning av leverantörsfaktura",
                       (SUPPLIERS, D, amount), (BANK, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


# Descriptions by moms code. "livsmedel" has a dated rate (12 procent, 6 procent from
# 1 April 2026 to 31 December 2027), so its accounts follow the rate on the sale date.
SALE_DESCRIPTIONS: Mapping[str, str] = MappingProxyType({
    "moms_25": "Skrivbord och kontorsstolar",
    "moms_12": "Catering till kundens konferens",
    "moms_6": "Facklitteratur om arbetsmiljö",
    "livsmedel": "Livsmedel till kundens personalrestaurang",
})
SALE_AMOUNT = RangeSpec(min=200_000, max=5_000_000, steg=10_000)
SALE_VAT_CODES = tuple(SALE_DESCRIPTIONS)


@dataclass(frozen=True)
class Sale:
    """A sale in Sverige: amounts, document figures and the two accounts it credits."""

    amounts: VatAmounts
    figures: Mapping[str, Money | int | str]
    revenue: int
    output_vat: int
    rate: Fraction


def _sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> Sale:
    """Amounts and accounts for a sale in Sverige at the rate of ``momskod``."""
    code = _choice(p, "momskod", {c: c for c in SALE_VAT_CODES})
    rate = ctx.vat.rate_for(code, on_date)
    revenue = ctx.chart.by_moms_role(f"forsaljning_{rate}")
    output_vat = ctx.chart.by_moms_role(f"utgaende_{rate}")
    if rate.denominator != 1 or not revenue or not output_vat:
        raise RecipeError(f"No sales accounts for a rate of {rate} procent")
    amounts = ctx.vat.add(_amount(p, "netto_ore"), code, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate), "beskrivning": SALE_DESCRIPTIONS[code],
    }
    return Sale(amounts, MappingProxyType(figures), revenue[0].number, output_vat[0].number,
                rate)


def _sale_voucher(on_date: dt.date, sale: Sale) -> Voucher:
    return _voucher(on_date, "Kundfaktura", (CUSTOMERS, D, sale.amounts.gross),
                    (sale.revenue, K, sale.amounts.net), (sale.output_vat, K, sale.amounts.vat))


@recipe("forsaljning_faktura", netto_ore=SALE_AMOUNT, momskod=SALE_VAT_CODES)
def sale_on_invoice(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Försäljning mot faktura: debet 1510, kredit försäljning (netto) and utgående moms."""
    sale = _sale(ctx, on_date, p)
    return RecipeResult(sale.figures, _sale_voucher(on_date, sale),
                        steps=_steps((_vat_step(sale.amounts, sale.rate),)))


@recipe("kreditfaktura", netto_ore=RangeSpec(min=50_000, max=1_000_000, steg=5_000),
        momskod=SALE_VAT_CODES)
def credit_note(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Kreditfaktura to a customer: the sale reversed, debet försäljning and moms, kredit 1510."""
    sale = _sale(ctx, on_date, p)
    voucher = _voucher(on_date, "Kreditfaktura", (sale.revenue, D, sale.amounts.net),
                       (sale.output_vat, D, sale.amounts.vat), (CUSTOMERS, K, sale.amounts.gross))
    return RecipeResult(sale.figures, voucher,
                        steps=_steps((_vat_step(sale.amounts, sale.rate),)))


@recipe("inbetalning_kund", belopp_ore=SALE_AMOUNT)
def customer_payment(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Inbetalning från kund: debet företagskonto, kredit kundfordringar."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Inbetalning från kund", (BANK, D, amount), (CUSTOMERS, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


def _receipt(ctx: RecipeContext, on_date: dt.date, gross: Money, text: str,
             credit_account: int, credit_alternatives: frozenset[int] = frozenset()
             ) -> RecipeResult:
    """Kontorsmateriel paid in full with moms 25 procent inside the gross amount."""
    cost = COST_TYPES["kontorsmateriel"]
    amounts = ctx.vat.split(gross, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate), "beskrivning": cost.description,
    }
    vat_step = CalcStep("moms", "brutto", amounts.gross, Operation.VAT_IN_GROSS, rate,
                        amounts.vat)
    net_step = CalcStep("netto", "brutto", amounts.gross, Operation.MINUS, amounts.vat,
                        amounts.net, "moms")
    voucher = _voucher(on_date, text, (cost.account, D, amounts.net),
                       (INPUT_VAT, D, amounts.vat), (credit_account, K, amounts.gross))
    alternatives = {cost.account: set(cost.alternatives)}
    if credit_alternatives:
        alternatives[credit_account] = set(credit_alternatives)
    return RecipeResult(MappingProxyType(figures), voucher, _alternatives(alternatives),
                        _steps((vat_step,), (vat_step, net_step)))


RECEIPT_AMOUNT = RangeSpec(min=5_000, max=300_000, steg=100)


@recipe("kortkop_kvitto", brutto_ore=RECEIPT_AMOUNT)
def card_purchase(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Kortköp med kvitto, betalkort mot företagskontot: kredit 1930 with the gross amount."""
    return _receipt(ctx, on_date, _amount(p, "brutto_ore"), "Kortköp", BANK)


@recipe("utlagg", brutto_ore=RECEIPT_AMOUNT)
def employee_outlay(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Utlägg: an employee paid privately; the company owes the gross amount.

    Kredit 2890 Övriga kortfristiga skulder, as the common vendor guides do; 2820
    Kortfristiga skulder till anställda is accepted as well.
    """
    return _receipt(ctx, on_date, _amount(p, "brutto_ore"), "Utlägg anställd",
                    OTHER_SHORT_TERM_LIABILITIES, frozenset({EMPLOYEE_LIABILITIES}))


@recipe("bankavgift", belopp_ore=RangeSpec(min=2_500, max=25_000, steg=500))
def bank_fee(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Bankavgift, without moms: debet bankkostnader, kredit företagskonto."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Bankavgift", (BANK_COSTS, D, amount), (BANK, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


RENT_AMOUNT = RangeSpec(min=800_000, max=4_000_000, steg=50_000)


@recipe("hyra", belopp_ore=RENT_AMOUNT)
def rent(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Lokalhyra for the month without moms, paid from the bank: debet 5010, kredit 1930."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Lokalhyra", (PREMISES_RENT, D, amount), (BANK, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


@recipe("inkop_inventarie", netto_ore=RangeSpec(min=3_000_000, max=15_000_000, steg=50_000))
def equipment_purchase(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """Inköp av inventarie mot faktura: debet 1220 (netto) and ingående moms, kredit 2440."""
    purchase = _purchase_on_invoice(ctx, on_date, _amount(p, "netto_ore"), EQUIPMENT,
                                    "Kontorsmöbler till företagets egna lokaler")
    return RecipeResult(purchase.figures, purchase.voucher, steps=purchase.steps)


@recipe("inkop_forbrukningsinventarie",
        netto_ore=RangeSpec(min=100_000, max=1_200_000, steg=10_000))
def small_equipment_purchase(ctx: RecipeContext, on_date: dt.date,
                             p: Mapping[str, Any]) -> RecipeResult:
    """Förbrukningsinventarier mot faktura: debet 5410 (netto) and ingående moms, kredit 2440."""
    purchase = _purchase_on_invoice(ctx, on_date, _amount(p, "netto_ore"), SMALL_EQUIPMENT,
                                    "Skrivbordslampor och hyllor")
    return RecipeResult(purchase.figures, purchase.voucher, steps=purchase.steps)


@recipe("manadsavskrivning", anskaffning_ore=RangeSpec(min=3_000_000, max=15_000_000,
                                                       steg=60_000), ar=(3, 5))
def monthly_depreciation(ctx: RecipeContext, on_date: dt.date,
                         p: Mapping[str, Any]) -> RecipeResult:
    """Månadsavskrivning, linjär plan: debet 7832, kredit 1229 with the first month's amount."""
    years = _choice(p, "ar", {3: 3, 5: 5})
    cost = _amount(p, "anskaffning_ore")
    amount = depreciation.monthly(cost, years * 12)[0]
    figures = {"anskaffningsvarde": cost, "avskrivning": amount, "nyttjandeperiod": years}
    step = CalcStep("avskrivning", "anskaffningsvarde", cost, Operation.MONTHS, years * 12,
                    amount)
    return RecipeResult(MappingProxyType(figures), depreciation.voucher(amount, on_date, SERIES),
                        steps=_steps((step,)))


SALARY_AMOUNT = RangeSpec(min=2_500_000, max=5_500_000, steg=10_000)
TAX_PERCENTS = (28, 30, 32)


def tax_withheld(gross: Money, percent: int) -> Money:
    """Skatteavdrag as a share of the bruttolön, rounded down to whole kronor as a
    skattetabell gives it; tax tables are not modelled."""
    return Money(gross.percent(percent).ore // 100 * 100)


def _pay_run(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]
             ) -> tuple[payroll.PayrollVouchers, dict[str, Money | str], Steps]:
    """One tjänsteman's pay run, with the skatteavdrag from ``tax_withheld``."""
    gross = _amount(p, "bruttolon_ore")
    percent = _choice(p, "skatt_procent", {v: v for v in TAX_PERCENTS})
    tax = tax_withheld(gross, percent)
    slip = payroll.calculate(gross, tax, on_date, ctx.params)
    runs = payroll.vouchers([(gross, tax)], on_date, on_date, ctx.params,
                            payroll.PayrollAccounts(salary=SALARIES_SALARIED), SERIES)
    rate = ctx.params.value_for(payroll.EMPLOYER_FEE_KEY, on_date)
    figures: dict[str, Money | str] = {
        "bruttolon": slip.gross, "skatteavdrag": slip.tax_withheld, "nettolon": slip.net,
        "arbetsgivaravgifter": slip.employer_fee,
        "summa": slip.tax_withheld + slip.employer_fee, "avgiftssats": percent_text(rate),
    }
    fee = CalcStep("arbetsgivaravgifter", "bruttolon", slip.gross, Operation.PERCENT, rate,
                   slip.employer_fee)
    net = CalcStep("nettolon", "bruttolon", slip.gross, Operation.MINUS, slip.tax_withheld,
                   slip.net, "skatteavdrag")
    total = CalcStep("summa", "skatteavdrag", slip.tax_withheld, Operation.PLUS,
                     slip.employer_fee, slip.tax_withheld + slip.employer_fee,
                     "arbetsgivaravgifter")
    return runs, figures, _steps((fee,), (net,), (total,))


def percent_text(rate: Fraction) -> str:
    """A rate in Swedish notation, 31,42 rather than 31.42."""
    return str(Decimal(rate.numerator) / Decimal(rate.denominator)).replace(".", ",")


@recipe("loneverifikation", bruttolon_ore=SALARY_AMOUNT, skatt_procent=TAX_PERCENTS)
def salary(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Löneverifikation: debet 7210 bruttolön, kredit 2710 skatteavdrag and 1930 nettolön."""
    runs, figures, steps = _pay_run(ctx, on_date, p)
    return RecipeResult(MappingProxyType(figures), runs.salary, steps=steps)


@recipe("arbetsgivaravgifter", bruttolon_ore=SALARY_AMOUNT, skatt_procent=TAX_PERCENTS)
def employer_fees(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Arbetsgivaravgifter on the bruttolön: debet 7510, kredit 2731."""
    runs, figures, steps = _pay_run(ctx, on_date, p)
    return RecipeResult(MappingProxyType(figures), runs.employer_fee, steps=steps)


@recipe("betalning_skattekonto", bruttolon_ore=SALARY_AMOUNT, skatt_procent=TAX_PERCENTS)
def tax_account_payment(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """Skatteavdrag plus arbetsgivaravgifter paid to the skattekonto: debet 1630, kredit 1930."""
    runs, figures, steps = _pay_run(ctx, on_date, p)
    return RecipeResult(MappingProxyType(figures), runs.tax_payment, steps=steps)


@recipe("insattning_skattekonto", belopp_ore=RangeSpec(min=500_000, max=5_000_000, steg=100))
def tax_account_deposit(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """Insättning på skattekontot from the bank: debet 1630, kredit 1930.

    What Skatteverket then charges on the skattekonto is its own verifikation, as in
    the momsbetalning and dragning_arbetsgivardeklaration recipes.
    """
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Insättning på skattekontot", (TAX_ACCOUNT, D, amount),
                       (BANK, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


@recipe("dragning_arbetsgivardeklaration",
        skatteavdrag_ore=RangeSpec(min=500_000, max=3_000_000, steg=100),
        arbetsgivaravgifter_ore=RangeSpec(min=500_000, max=3_500_000, steg=1))
def employer_declaration_charge(ctx: RecipeContext, on_date: dt.date,
                                p: Mapping[str, Any]) -> RecipeResult:
    """Skatteverket charges the skattekonto with the skatteavdrag and arbetsgivaravgifter
    of the arbetsgivardeklaration: debet 2710 and 2731, kredit 1630."""
    tax, fees = _amount(p, "skatteavdrag_ore"), _amount(p, "arbetsgivaravgifter_ore")
    figures = {"skatteavdrag": tax, "arbetsgivaravgifter": fees, "summa": tax + fees}
    voucher = _voucher(on_date, "Skattekontot, arbetsgivardeklaration", (TAX_WITHHELD, D, tax),
                       (EMPLOYER_FEES_DUE, D, fees), (TAX_ACCOUNT, K, tax + fees))
    step = CalcStep("summa", "skatteavdrag", tax, Operation.PLUS, fees, tax + fees,
                    "arbetsgivaravgifter")
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


# A cost booked on the wrong cost account: (booked on, should be on), by cost type.
MISPLACED_COSTS: Mapping[str, tuple[str, str]] = MappingProxyType({
    "it_pa_kontorsmateriel": ("kontorsmateriel", "it_tjanster"),
    "redovisning_pa_it": ("it_tjanster", "redovisning"),
    "annonsering_pa_kontorsmateriel": ("kontorsmateriel", "annonsering"),
})


@recipe("rattelse_kostnadskonto", belopp_ore=SUPPLIER_INVOICE_AMOUNT,
        fel=tuple(MISPLACED_COSTS))
def cost_account_correction(ctx: RecipeContext, on_date: dt.date,
                            p: Mapping[str, Any]) -> RecipeResult:
    """Rättelse of a cost booked on the wrong cost account: debet the right account,
    kredit the wrong one, with the amount without moms. The moms was right and stays."""
    booked, right = (COST_TYPES[key] for key in _choice(p, "fel", MISPLACED_COSTS))
    amount = _amount(p, "belopp_ore")
    figures = {"belopp": amount, "beskrivning": right.description,
               "fel_konto": f"{booked.account} {ctx.chart[booked.account].name}"}
    voucher = _voucher(on_date, "Rättelse av kostnadskonto", (right.account, D, amount),
                       (booked.account, K, amount))
    return RecipeResult(MappingProxyType(figures), voucher)


@recipe("forutbetald_kostnad", belopp_ore=RENT_AMOUNT)
def prepaid_expense(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Förutbetald kostnad at month end: next month's rent, already expensed on 5010, is moved
    to the balansräkning: debet 1710, kredit 5010. 1790 is also accepted."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Förutbetald hyra", (PREPAID_RENT, D, amount),
                       (PREMISES_RENT, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher,
                        _alternatives({PREPAID_RENT: {OTHER_PREPAID}}))


@recipe("upplosning_forutbetald_hyra", belopp_ore=RENT_AMOUNT)
def prepaid_expense_release(ctx: RecipeContext, on_date: dt.date,
                            p: Mapping[str, Any]) -> RecipeResult:
    """Förutbetald kostnad released in the month the rent is for: the rent paid last month
    and held on 1710 becomes this month's cost: debet 5010, kredit 1710. 1790 is also accepted."""
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Förutbetald hyra blir kostnad", (PREMISES_RENT, D, amount),
                       (PREPAID_RENT, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher,
                        _alternatives({PREPAID_RENT: {OTHER_PREPAID}}))


@recipe("upplupen_kostnad",belopp_ore=RangeSpec(min=200_000, max=1_500_000, steg=10_000))
def accrued_expense(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Upplupen kostnad at month end, invoice not yet received: debet 6530, kredit 2990.
    Moms is booked when the invoice arrives, so the accrual is without moms."""
    amount = _amount(p, "belopp_ore")
    figures = {"belopp": amount, "beskrivning": "Redovisningstjänster för månaden"}
    voucher = _voucher(on_date, "Upplupen kostnad", (ACCOUNTING_SERVICES, D, amount),
                       (OTHER_ACCRUED, K, amount))
    return RecipeResult(MappingProxyType(figures), voucher)


@recipe("momsomforing", forsaljning_netto_ore=RangeSpec(min=5_000_000, max=20_000_000,
                                                        steg=10_000),
        inkop_netto_ore=RangeSpec(min=1_000_000, max=4_000_000, steg=10_000))
def vat_settlement(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Momsomföring after one sale and one purchase at 25 procent, computed by vat.settlement."""
    sale = _sale(ctx, on_date, {"momskod": VAT_25, "netto_ore": p["forsaljning_netto_ore"]})
    purchase_net = _amount(p, "inkop_netto_ore")
    purchase = _purchase_on_invoice(ctx, on_date, purchase_net, OFFICE_SUPPLIES,
                                    "Kontorsmateriel")
    journal = post(post(open_journal(ctx.chart), _sale_voucher(on_date, sale)), purchase.voucher)
    voucher = settlement(ctx.chart, journal, on_date, SERIES)
    bought = ctx.vat.add(purchase_net, VAT_25, on_date)
    deductible = bought.vat
    result_figures = {"utgaende_moms": sale.amounts.vat, "ingaende_moms": deductible,
                      "moms_att_betala": sale.amounts.vat - deductible}
    output_step = _vat_step(sale.amounts, sale.rate, "utgaende_moms")
    input_step = _vat_step(bought, ctx.vat.rate_for(VAT_25, on_date), "ingaende_moms")
    to_pay = CalcStep("moms_att_betala", "utgaende_moms", sale.amounts.vat, Operation.MINUS,
                      deductible, sale.amounts.vat - deductible, "ingaende_moms")
    return RecipeResult(MappingProxyType(result_figures), voucher,
                        steps=_steps((output_step,), (input_step,), (to_pay,)))


@recipe("momsbetalning", belopp_ore=RangeSpec(min=500_000, max=5_000_000, steg=100))
def vat_payment(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Momsbetalning: Skatteverket charges the skattekonto with the period's moms.

    Debet 2650, kredit 1630. The transfer from the bank to the skattekonto is its
    own verifikation (debet 1630, kredit 1930), as in the betalning_skattekonto recipe.
    """
    amount = _amount(p, "belopp_ore")
    voucher = _voucher(on_date, "Moms dragen från skattekontot", (VAT_SETTLEMENT, D, amount),
                       (TAX_ACCOUNT, K, amount))
    return RecipeResult(MappingProxyType({"belopp": amount}), voucher)


EU_AMOUNT = RangeSpec(min=500_000, max=8_000_000, steg=10_000)


def _eu_purchase(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any], goods: bool,
                 description: str) -> RecipeResult:
    net = _amount(p, "netto_ore")
    lines = eu_purchase_lines(ctx.chart, ctx.vat, net, VAT_25, on_date, goods=goods,
                              counter_account=SUPPLIERS)
    amounts = ctx.vat.add(net, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures = {"netto": net, "moms": amounts.vat, "momssats": int(rate),
               "beskrivning": description}
    voucher = Voucher(SERIES, on_date, "Inköp från annat EU-land", lines)
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((_vat_step(amounts, rate),)))


@recipe("eu_inkop_varor", netto_ore=EU_AMOUNT)
def eu_goods_purchase(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Köp av varor från annat EU-land: debet 4075 and 2645, kredit 2614 and 2440."""
    return _eu_purchase(ctx, on_date, p, True, "Kontorsstolar för vidareförsäljning")


@recipe("eu_inkop_tjanst", netto_ore=EU_AMOUNT)
def eu_service_purchase(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """Köp av tjänst från annat EU-land: debet 4535 and 2645, kredit 2614 and 2440."""
    return _eu_purchase(ctx, on_date, p, False, "Konsulttjänst, utveckling av webbutik")


def _eu_sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any], goods: bool,
             description: str) -> RecipeResult:
    net = _amount(p, "netto_ore")
    lines = eu_sale_lines(ctx.chart, net, goods=goods, counter_account=CUSTOMERS)
    voucher = Voucher(SERIES, on_date, "Försäljning till annat EU-land", lines)
    return RecipeResult(MappingProxyType({"netto": net, "beskrivning": description}), voucher)


@recipe("eu_forsaljning_varor", netto_ore=EU_AMOUNT)
def eu_goods_sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Försäljning av varor till företag i annat EU-land, no moms: debet 1510, kredit 3108."""
    return _eu_sale(ctx, on_date, p, True, "Skrivbord och kontorsstolar")


@recipe("eu_forsaljning_tjanst", netto_ore=EU_AMOUNT)
def eu_service_sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Försäljning av tjänst till företag i annat EU-land, no moms: debet 1510, kredit 3308."""
    return _eu_sale(ctx, on_date, p, False, "Ergonomikonsultation på kundens kontor")


def _journal(ctx: RecipeContext, vouchers: tuple[Voucher, ...],
             opening: Mapping[int, Money] | None = None) -> Journal:
    journal = open_journal(ctx.chart, opening)
    for voucher in vouchers:
        journal = post(journal, voucher)
    return journal


def _report_amount(lines: tuple[reports.ReportLine, ...], code: str) -> Money:
    return next(line.amount for line in lines if line.code == code)


@recipe("resultatrakning_manad",
        forsaljning_netto_ore=RangeSpec(min=20_000_000, max=50_000_000, steg=100_000),
        hyra_ore=RENT_AMOUNT, bruttolon_ore=SALARY_AMOUNT, skatt_procent=TAX_PERCENTS,
        anskaffning_ore=RangeSpec(min=3_000_000, max=15_000_000, steg=60_000), ar=(3, 5))
def income_statement_month(ctx: RecipeContext, on_date: dt.date,
                           p: Mapping[str, Any]) -> RecipeResult:
    """Resultaträkning for a month with one sale at 25 procent, the rent, one salary with
    its arbetsgivaravgifter and the avskrivning, posted and read by reports.income_statement.

    The figures are the report lines as the report shows them, kostnader negative. The
    learner reads the report to reach the rörelseresultat; the voucher is the month's last
    verifikation, the avskrivning.
    """
    sale = _sale(ctx, on_date, {"momskod": VAT_25, "netto_ore": p["forsaljning_netto_ore"]})
    runs, _, _ = _pay_run(ctx, on_date, p)
    last = monthly_depreciation(ctx, on_date, p).voucher
    journal = _journal(ctx, (_sale_voucher(on_date, sale),
                             rent(ctx, on_date, {"belopp_ore": p["hyra_ore"]}).voucher,
                             runs.salary, runs.employer_fee, last))
    lines = reports.income_statement(ctx.chart, journal).operating
    revenue = _report_amount(lines, "rr.nettoomsattning")
    external = -_report_amount(lines, "rr.ovriga_externa_kostnader")
    staff = -_report_amount(lines, "rr.personalkostnader")
    written_off = -_report_amount(lines, "rr.avskrivningar")
    figures = {"nettoomsattning": revenue, "ovriga_externa_kostnader": -external,
               "personalkostnader": -staff, "avskrivningar": -written_off,
               "rorelseresultat": total([line.amount for line in lines])}
    costs = CalcStep("rorelsekostnader", "ovriga_externa_kostnader", external, Operation.PLUS,
                     staff, external + staff, "personalkostnader")
    all_costs = CalcStep("rorelsekostnader", "rorelsekostnader", costs.result, Operation.PLUS,
                         written_off, costs.result + written_off, "avskrivningar")
    operating = CalcStep("rorelseresultat", "nettoomsattning", revenue, Operation.MINUS,
                         all_costs.result, revenue - all_costs.result, "rorelsekostnader")
    return RecipeResult(MappingProxyType(figures), last,
                        steps=_steps((costs, all_costs, operating)))


@recipe("balansrakning_manad",
        aktiekapital_ore=RangeSpec(min=5_000_000, max=15_000_000, steg=500_000),
        forsaljning_netto_ore=RangeSpec(min=20_000_000, max=50_000_000, steg=100_000),
        inkop_netto_ore=RangeSpec(min=1_000_000, max=5_000_000, steg=10_000),
        hyra_ore=RENT_AMOUNT)
def balance_sheet_month(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """Balansräkning at the end of a company's first month: aktiekapital paid into the bank,
    one sale and one purchase of redovisningstjänster on invoice at 25 procent and the rent,
    posted and read by reports.balance_sheet.

    Summa tillgångar equals summa eget kapital och skulder, so the learner reaches årets
    resultat by taking the skulder and the aktiekapital from summa tillgångar. The voucher
    is the month's last verifikation, the rent.
    """
    capital = _amount(p, "aktiekapital_ore")
    sale = _sale(ctx, on_date, {"momskod": VAT_25, "netto_ore": p["forsaljning_netto_ore"]})
    purchase = _purchase_on_invoice(ctx, on_date, _amount(p, "inkop_netto_ore"),
                                    ACCOUNTING_SERVICES, "Redovisningstjänster")
    last = rent(ctx, on_date, {"belopp_ore": p["hyra_ore"]}).voucher
    journal = _journal(ctx, (_sale_voucher(on_date, sale), purchase.voucher, last),
                       {BANK: capital, SHARE_CAPITAL: -capital})
    sheet = reports.balance_sheet(ctx.chart, journal)
    sources = sheet.equity_and_liabilities
    payables = _report_amount(sources, "br.leverantorsskulder")
    other = _report_amount(sources, "br.ovriga_kortfristiga_skulder")
    share_capital = _report_amount(sources, "br.aktiekapital")
    figures = {
        "kundfordringar": _report_amount(sheet.assets, "br.kundfordringar"),
        "kassa_bank": _report_amount(sheet.assets, "br.kassa_bank"),
        "summa_tillgangar": sheet.total_assets, "aktiekapital": share_capital,
        "arets_resultat": _report_amount(sources, reports.RESULT_LINE),
        "leverantorsskulder": payables, "ovriga_skulder": other,
    }
    debts = CalcStep("skulder", "leverantorsskulder", payables, Operation.PLUS, other,
                     payables + other, "ovriga_skulder")
    equity = CalcStep("eget_kapital", "summa_tillgangar", sheet.total_assets, Operation.MINUS,
                      debts.result, sheet.total_assets - debts.result, "skulder")
    result = CalcStep("arets_resultat", "eget_kapital", equity.result, Operation.MINUS,
                      share_capital, equity.result - share_capital, "aktiekapital")
    return RecipeResult(MappingProxyType(figures), last, steps=_steps((debts, equity, result)))

# --- Bokslut, bolagsskatt and resultatdisposition --------------------------------------

INVENTORY = 1460  # Lager av handelsvaror
INVENTORY_CHANGE = 4960  # Förändring av lager av handelsvaror
ACCUMULATED_DEPRECIATION = 1229  # Ackumulerade avskrivningar på inventarier
SALE_GAIN = 3973  # Vinst vid avyttring av maskiner och inventarier
SALE_LOSS = 7973  # Förlust vid avyttring av maskiner och inventarier
TAX_INTEREST_INCOME = 8314  # Skattefria ränteintäkter
TAX_INTEREST_COST = 8423  # Räntekostnader för skatter och avgifter
OUTPUT_VAT_25 = 2611  # Utgående moms på försäljning inom Sverige, 25 %
ALLOCATION = 8811  # Avsättning till periodiseringsfond
ALLOCATION_FUND = 2126  # Periodiseringsfond 2026
TAX_COST = 8910  # Skatt som belastar årets resultat
ESTIMATED_TAX = 2512  # Beräknad inkomstskatt
NON_DEDUCTIBLE_ENTERTAINMENT = 6072  # Representation, ej avdragsgill
CORPORATE_TAX_KEY = "bolagsskatt"
ALLOCATION_KEY = "periodiseringsfond_juridisk_person"
GOVERNMENT_RATE_KEY = "statslaneranta_schablonintakt"
GOVERNMENT_RATE_FLOOR_KEY = "statslaneranta_golv"
VAT_12 = "moms_12"
# Skatteverket: moms on måltider at representation is deductible on at most 300 kronor
# exklusive moms per person and tillfälle (docs/METHODOLOGY.md section 5).
ENTERTAINMENT_VAT_CAP_PER_PERSON = Money(30_000)
STOCK_DIRECTIONS = ("okning", "minskning")


@recipe("lagerforandring", bokfort_ore=RangeSpec(min=4_000_000, max=12_000_000, steg=10_000),
        skillnad_ore=RangeSpec(min=200_000, max=1_500_000, steg=10_000),
        riktning=STOCK_DIRECTIONS)
def stock_change(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Lagerförändring after the inventering: the counted value replaces the booked value on
    1460, against 4960. A larger stock is debet 1460, kredit 4960; a smaller the other way."""
    booked, difference = _amount(p, "bokfort_ore"), _amount(p, "skillnad_ore")
    larger = _choice(p, "riktning", {d: d == "okning" for d in STOCK_DIRECTIONS})
    counted = booked + difference if larger else booked - difference
    if counted.ore <= 0:
        raise RecipeError("The counted stock must be positive")
    figures = {"lager_bokfort": booked, "lager_inventerat": counted,
               "lagerforandring": difference}
    lines = ((INVENTORY, D, difference), (INVENTORY_CHANGE, K, difference)) if larger \
        else ((INVENTORY_CHANGE, D, difference), (INVENTORY, K, difference))
    step = (CalcStep("lagerforandring", "lager_inventerat", counted, Operation.MINUS, booked,
                     difference, "lager_bokfort") if larger
            else CalcStep("lagerforandring", "lager_bokfort", booked, Operation.MINUS, counted,
                          difference, "lager_inventerat"))
    return RecipeResult(MappingProxyType(figures), _voucher(on_date, "Lagerförändring", *lines),
                        steps=_steps((step,)))


PROCEEDS_ACCOUNTS: Mapping[str, int] = MappingProxyType({
    "kundfordran": CUSTOMERS, "bank": BANK, "oklar_inbetalning": OTHER_SHORT_TERM_LIABILITIES,
})
PROCEEDS_TEXTS: Mapping[str, str] = MappingProxyType({
    "kundfordran": "Köparen betalar mot faktura.",
    "bank": "Köparen har betalat till företagskontot.",
    "oklar_inbetalning": "Köparen har betalat. Inbetalningen är bokförd på 2890 Övriga "
                         "kortfristiga skulder i väntan på underlag.",
})


@recipe("avyttring_inventarie",
        anskaffning_ore=RangeSpec(min=1_000_000, max=8_000_000, steg=500_000),
        avskrivna_ar=(1, 2, 3, 4), pris_ore=RangeSpec(min=200_000, max=4_000_000, steg=50_000),
        motkonto=("kundfordran", "bank"))
def equipment_sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Avyttring av inventarie, linjär plan över fem år: the anskaffningsvärde leaves 1220,
    the avskrivningar so far leave 1229, the price with 25 procent moms is the fordran or
    the payment, and the difference to the bokfört värde is a vinst on 3973 or a förlust
    on 7973."""
    cost = _amount(p, "anskaffning_ore")
    years = _choice(p, "avskrivna_ar", {y: y for y in (1, 2, 3, 4)})
    written_off = Money(cost.ore * years // 5)
    price = _amount(p, "pris_ore")
    counter = _choice(p, "motkonto", PROCEEDS_ACCOUNTS)
    amounts = ctx.vat.add(price, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    book_value = cost - written_off
    outcome = price - book_value
    figures: dict[str, Money | int | str] = {
        "anskaffningsvarde": cost, "ackumulerade_avskrivningar": written_off,
        "bokfort_varde": book_value, "netto": price, "moms": amounts.vat,
        "brutto": amounts.gross, "momssats": int(rate),
        "resultat_avyttring": outcome if outcome.ore >= 0 else -outcome,
        "betalning": PROCEEDS_TEXTS[p["motkonto"]],
    }
    lines = [(counter, D, amounts.gross), (ACCUMULATED_DEPRECIATION, D, written_off),
             (EQUIPMENT, K, cost), (OUTPUT_VAT_25, K, amounts.vat)]
    if outcome.ore > 0:
        lines.append((SALE_GAIN, K, outcome))
    elif outcome.ore < 0:
        lines.append((SALE_LOSS, D, -outcome))
    value_step = CalcStep("bokfort_varde", "anskaffningsvarde", cost, Operation.MINUS,
                          written_off, book_value, "ackumulerade_avskrivningar")
    outcome_step = (CalcStep("resultat_avyttring", "netto", price, Operation.MINUS, book_value,
                             outcome, "bokfort_varde") if outcome.ore >= 0
                    else CalcStep("resultat_avyttring", "bokfort_varde", book_value,
                                  Operation.MINUS, price, -outcome, "netto"))
    return RecipeResult(MappingProxyType(figures),
                        _voucher(on_date, "Avyttring av inventarie", *lines),
                        steps=_steps((value_step,), (value_step, outcome_step),
                                     (_vat_step(amounts, rate),)))


TAX_ACCOUNT_INTEREST = ("kostnadsranta", "intaktsranta")


@recipe("ranta_skattekonto", belopp_ore=RangeSpec(min=1_000, max=60_000, steg=100),
        typ=TAX_ACCOUNT_INTEREST)
def tax_account_interest(ctx: RecipeContext, on_date: dt.date,
                         p: Mapping[str, Any]) -> RecipeResult:
    """Ränta on the skattekonto from Skatteverket's statement: kostnadsränta is debet 8423
    and kredit 1630, intäktsränta debet 1630 and kredit 8314."""
    amount = _amount(p, "belopp_ore")
    cost = _choice(p, "typ", {t: t == "kostnadsranta" for t in TAX_ACCOUNT_INTEREST})
    lines = ((TAX_INTEREST_COST, D, amount), (TAX_ACCOUNT, K, amount)) if cost \
        else ((TAX_ACCOUNT, D, amount), (TAX_INTEREST_INCOME, K, amount))
    figures = {"belopp": amount, "rantetyp": "Kostnadsränta" if cost else "Intäktsränta"}
    return RecipeResult(MappingProxyType(figures),
                        _voucher(on_date, "Ränta på skattekontot", *lines))


@recipe("momsomforing_belopp",
        utgaende_ore=RangeSpec(min=2_000_000, max=9_000_000, steg=100),
        ingaende_ore=RangeSpec(min=500_000, max=1_900_000, steg=100))
def vat_transfer_amounts(ctx: RecipeContext, on_date: dt.date,
                         p: Mapping[str, Any]) -> RecipeResult:
    """Momsomföring from the momsrapport's amounts at 25 procent: 2611 and 2641 emptied,
    the difference to 2650 Redovisningskonto för moms."""
    output, input_vat = _amount(p, "utgaende_ore"), _amount(p, "ingaende_ore")
    difference = output - input_vat
    lines = [(OUTPUT_VAT_25, D, output), (INPUT_VAT, K, input_vat)]
    if difference.ore > 0:
        lines.append((VAT_SETTLEMENT, K, difference))
    elif difference.ore < 0:
        lines.append((VAT_SETTLEMENT, D, -difference))
    figures = {"utgaende_moms": output, "ingaende_moms": input_vat,
               "moms_att_betala": difference}
    step = CalcStep("moms_att_betala", "utgaende_moms", output, Operation.MINUS, input_vat,
                    difference, "ingaende_moms")
    return RecipeResult(MappingProxyType(figures), _voucher(on_date, "Momsomföring", *lines),
                        steps=_steps((step,)))


TAX_RESULT = RangeSpec(min=20_000_000, max=90_000_000, steg=100_000)
NON_DEDUCTIBLE = RangeSpec(min=200_000, max=1_500_000, steg=10_000)
NON_TAXABLE = RangeSpec(min=5_000, max=60_000, steg=100)


def _adjustment_steps(result: Money, non_deductible: Money, non_taxable: Money,
                      result_name: str, surplus_name: str) -> tuple[CalcStep, CalcStep, Money]:
    """Result plus ej avdragsgilla kostnader, minus skattefria intäkter."""
    added = CalcStep("resultat_med_tillagg", result_name, result, Operation.PLUS,
                     non_deductible, result + non_deductible, "ej_avdragsgilla_kostnader")
    surplus = added.result - non_taxable
    taken = CalcStep(surplus_name, "resultat_med_tillagg", added.result, Operation.MINUS,
                     non_taxable, surplus, "skattefria_intakter")
    return added, taken, surplus


@recipe("avsattning_periodiseringsfond", resultat_ore=TAX_RESULT,
        ej_avdragsgilla_ore=NON_DEDUCTIBLE, skattefria_ore=NON_TAXABLE)
def allocation_to_fund(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """Största avsättning till periodiseringsfond: the result before bokslutsdispositioner and
    skatt with the skattemässiga justeringar gives the överskott before the avdrag, and the
    avsättning is at most 25 procent of it (inkomstskattelag 30 kap. 5 §), in whole kronor.
    Debet 8811, kredit 2126."""
    result = _amount(p, "resultat_ore")
    non_deductible, non_taxable = _amount(p, "ej_avdragsgilla_ore"), _amount(p, "skattefria_ore")
    added, taken, before = _adjustment_steps(result, non_deductible, non_taxable,
                                             "resultat_fore_bokslutsdispositioner",
                                             "overskott_fore_avsattning")
    share = ctx.params.value_for(ALLOCATION_KEY, on_date)
    allocation = tax.max_allocation(before, share)
    figures = {"resultat_fore_bokslutsdispositioner": result,
               "ej_avdragsgilla_kostnader": non_deductible, "skattefria_intakter": non_taxable,
               "overskott_fore_avsattning": before, "max_avsattning": allocation,
               "avsattningssats": percent_text(share)}
    share_step = CalcStep("max_avsattning", "overskott_fore_avsattning", before,
                          Operation.PERCENT, share, allocation)
    voucher = _voucher(on_date, "Avsättning till periodiseringsfond",
                       (ALLOCATION, D, allocation), (ALLOCATION_FUND, K, allocation))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((added, taken, share_step)))


def _tax_result(ctx: RecipeContext, on_date: dt.date, result: Money,
                adjustments: tax.TaxAdjustments) -> tuple[Money, Money, Money, Fraction]:
    rate = ctx.params.value_for(CORPORATE_TAX_KEY, on_date)
    surplus = tax.surplus(result, adjustments)
    taxable = tax.taxable_income(surplus)
    return surplus, taxable, tax.corporate_tax(taxable, rate), rate


@recipe("beraknad_skatt", resultat_ore=TAX_RESULT, ej_avdragsgilla_ore=NON_DEDUCTIBLE,
        skattefria_ore=NON_TAXABLE)
def estimated_tax(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Beräknad skatt på årets resultat: the result before skatt with the skattemässiga
    justeringar is the överskott, rounded down to whole tiotal kronor it is the
    beskattningsbar inkomst, and the skatt is 20,6 procent of it. Debet 8910, kredit 2512."""
    result = _amount(p, "resultat_ore")
    non_deductible, non_taxable = _amount(p, "ej_avdragsgilla_ore"), _amount(p, "skattefria_ore")
    added, taken, _ = _adjustment_steps(result, non_deductible, non_taxable,
                                        "resultat_fore_skatt", "overskott")
    surplus, taxable, tax_amount, rate = _tax_result(
        ctx, on_date, result, tax.TaxAdjustments(non_deductible, non_taxable))
    figures = {"resultat_fore_skatt": result, "ej_avdragsgilla_kostnader": non_deductible,
               "skattefria_intakter": non_taxable, "overskott": surplus,
               "beskattningsbar_inkomst": taxable, "skatt": tax_amount,
               "skattesats": percent_text(rate)}
    rounding = CalcStep("beskattningsbar_inkomst", "overskott", surplus, Operation.ROUND_TENS,
                        10, taxable)
    tax_step = CalcStep("skatt", "beskattningsbar_inkomst", taxable, Operation.PERCENT, rate,
                        tax_amount)
    voucher = _voucher(on_date, "Beräknad skatt", (TAX_COST, D, tax_amount),
                       (ESTIMATED_TAX, K, tax_amount))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((added, taken), (added, taken, rounding, tax_step)))


@recipe("skatt_med_schablonintakt", resultat_ore=TAX_RESULT,
        fond_ore=RangeSpec(min=2_000_000, max=15_000_000, steg=100_000))
def tax_with_standard_income(ctx: RecipeContext, on_date: dt.date,
                             p: Mapping[str, Any]) -> RecipeResult:
    """Skatt when the company holds periodiseringsfonder at the start of the year: the
    schablonintäkt, the fonder times the statslåneränta of 30 November the year before (at
    least 0,5 procent), is added to the result (inkomstskattelag 30 kap. 6 a §). It is not
    booked, only declared (INK2S 4.6 a). Debet 8910, kredit 2512 with the skatt."""
    result, funds = _amount(p, "resultat_ore"), _amount(p, "fond_ore")
    government = ctx.params.value_for(GOVERNMENT_RATE_KEY, on_date)
    floor = ctx.params.value_for(GOVERNMENT_RATE_FLOOR_KEY, on_date)
    standard = tax.standard_income(funds, government, floor)
    surplus, taxable, tax_amount, rate = _tax_result(
        ctx, on_date, result, tax.TaxAdjustments(standard_income=standard))
    figures = {"resultat_fore_skatt": result, "periodiseringsfonder": funds,
               "schablonintakt": standard, "overskott": surplus,
               "beskattningsbar_inkomst": taxable, "skatt": tax_amount,
               "statslaneranta": percent_text(max(government, floor))}
    standard_step = CalcStep("schablonintakt", "periodiseringsfonder", funds, Operation.PERCENT,
                             max(government, floor), standard)
    surplus_step = CalcStep("overskott", "resultat_fore_skatt", result, Operation.PLUS, standard,
                            surplus, "schablonintakt")
    rounding = CalcStep("beskattningsbar_inkomst", "overskott", surplus, Operation.ROUND_TENS,
                        10, taxable)
    tax_step = CalcStep("skatt", "beskattningsbar_inkomst", taxable, Operation.PERCENT, rate,
                        tax_amount)
    voucher = _voucher(on_date, "Beräknad skatt", (TAX_COST, D, tax_amount),
                       (ESTIMATED_TAX, K, tax_amount))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((standard_step,),
                                     (standard_step, surplus_step, rounding, tax_step)))


@recipe("arets_resultat", intakter_ore=RangeSpec(min=150_000_000, max=400_000_000, steg=100_000),
        kostnader_ore=RangeSpec(min=100_000_000, max=420_000_000, steg=100_000))
def year_result(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Årets resultat booked at the bokslut (core.closing): a vinst debet 8999 and kredit
    2099, a förlust the other way round."""
    revenue, costs = _amount(p, "intakter_ore"), _amount(p, "kostnader_ore")
    result = revenue - costs
    if result.ore == 0:
        raise RecipeError("The result must not be zero")
    journal = _journal(ctx, (_voucher(on_date, "Intäkter", (CUSTOMERS, D, revenue),
                                      (3001, K, revenue)),
                             _voucher(on_date, "Kostnader", (PREMISES_RENT, D, costs),
                                      (BANK, K, costs))))
    figures = {"intakter": revenue, "kostnader": costs,
               "arets_resultat": result if result.ore > 0 else -result,
               "utfall": "vinst" if result.ore > 0 else "förlust"}
    step = CalcStep("arets_resultat", "intakter", revenue, Operation.MINUS, costs, result,
                    "kostnader")
    return RecipeResult(MappingProxyType(figures),
                        closing.result_voucher(ctx.chart, journal, on_date, SERIES),
                        steps=_steps((step,)))


@recipe("resultatdisposition", vinst_ore=RangeSpec(min=10_000_000, max=60_000_000, steg=100_000),
        utdelning_ore=RangeSpec(min=1_000_000, max=9_000_000, steg=500_000))
def profit_disposition(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """Bolagsstämmans beslut: last year's vinst moves from 2099, the utdelning becomes a skuld
    on 2898 and the rest is balanserad on 2091 (core.closing)."""
    profit, dividend = _amount(p, "vinst_ore"), _amount(p, "utdelning_ore")
    if dividend > profit:
        raise RecipeError("The utdelning cannot exceed the vinst here")
    retained = profit - dividend
    figures = {"arets_resultat": profit, "utdelning": dividend, "balanseras": retained}
    step = CalcStep("balanseras", "arets_resultat", profit, Operation.MINUS, dividend, retained,
                    "utdelning")
    return RecipeResult(MappingProxyType(figures),
                        closing.disposition_voucher(on_date, SERIES, profit, dividend),
                        steps=_steps((step,)))


@recipe("representation_maltid", personer=(2, 3, 4, 5, 6),
        pris_per_person_ore=RangeSpec(min=32_000, max=60_000, steg=1_000))
def entertainment_meal(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """Måltid with customers at a restaurant, more than 300 kronor per person: the meal is
    not deductible in the inkomstdeklaration (inkomstskattelag 16 kap. 2 §), so the cost goes
    to 6072; the moms at 12 procent is deductible on at most 300 kronor per person, and the
    rest of the moms is part of the cost. Kredit 1930 with the total."""
    persons = _choice(p, "personer", {n: n for n in (2, 3, 4, 5, 6)})
    per_person = _amount(p, "pris_per_person_ore")
    if per_person <= ENTERTAINMENT_VAT_CAP_PER_PERSON:
        raise RecipeError("This recipe is for more than 300 kronor per person")
    net = Money(per_person.ore * persons)
    amounts = ctx.vat.add(net, VAT_12, on_date)
    rate = ctx.vat.rate_for(VAT_12, on_date)
    cap = Money(ENTERTAINMENT_VAT_CAP_PER_PERSON.ore * persons)
    deductible = cap.percent(rate)
    not_deductible = amounts.vat - deductible
    figures: dict[str, Money | int | str] = {
        "netto": net, "moms": amounts.vat, "brutto": amounts.gross, "momssats": int(rate),
        "personer": persons, "underlag_moms": cap, "avdragsgill_moms": deductible,
        "ej_avdragsgill_moms": not_deductible,
    }
    cap_step = CalcStep("underlag_moms", "tak_per_person", ENTERTAINMENT_VAT_CAP_PER_PERSON,
                        Operation.TIMES, persons, cap)
    deductible_step = CalcStep("avdragsgill_moms", "underlag_moms", cap, Operation.PERCENT, rate,
                               deductible)
    rest_step = CalcStep("ej_avdragsgill_moms", "moms", amounts.vat, Operation.MINUS, deductible,
                         not_deductible, "avdragsgill_moms")
    voucher = _voucher(on_date, "Representation, måltid",
                       (NON_DEDUCTIBLE_ENTERTAINMENT, D, net + not_deductible),
                       (INPUT_VAT, D, deductible), (BANK, K, amounts.gross))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((cap_step, deductible_step),
                                     (cap_step, deductible_step, rest_step),
                                     (_vat_step(amounts, rate),)))

@recipe("fritt_eget_kapital",
        balanserat_ore=RangeSpec(min=10_000_000, max=60_000_000, steg=50_000),
        vinst_ore=RangeSpec(min=5_000_000, max=40_000_000, steg=10_000))
def free_equity(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Fritt eget kapital that the resultatdisposition covers (K2 punkt 5.8): balanserat
    resultat plus årets resultat. With no utdelning the stämma balanserar the whole vinst:
    debet 2099, kredit 2091."""
    retained, profit = _amount(p, "balanserat_ore"), _amount(p, "vinst_ore")
    free = retained + profit
    figures = {"balanserat_resultat": retained, "arets_resultat": profit,
               "fritt_eget_kapital": free}
    step = CalcStep("fritt_eget_kapital", "balanserat_resultat", retained, Operation.PLUS,
                    profit, free, "arets_resultat")
    return RecipeResult(MappingProxyType(figures),
                        closing.disposition_voucher(on_date, SERIES, profit),
                        steps=_steps((step,)))

# --- Reskontra: partial payments, supplier credit notes and kundförluster -----------------

CONFIRMED_LOSS = 6351  # Konstaterade förluster på kundfordringar
DOUBTFUL_LOSS = 6352  # Befarade förluster på kundfordringar
RECEIVABLE_WRITE_DOWN = 1519  # Nedskrivning av kundfordringar
INVOICE_TOTAL = RangeSpec(min=1_000_000, max=8_000_000, steg=10_000)
PAID_SHARE = (25, 40, 50, 60, 75)


def _partial(p: Mapping[str, Any]) -> tuple[Money, Money]:
    """Invoice total and the part paid, a whole number of kronor below the total."""
    invoice = _amount(p, "faktura_ore")
    share = _choice(p, "andel", {s: s for s in PAID_SHARE})
    paid = Money(invoice.ore * share // 100 // 100 * 100)
    return invoice, paid


@recipe("delbetalning_kund", faktura_ore=INVOICE_TOTAL, andel=PAID_SHARE)
def customer_part_payment(ctx: RecipeContext, on_date: dt.date,
                          p: Mapping[str, Any]) -> RecipeResult:
    """Delbetalning från kund: debet 1930, kredit 1510 with what was paid; the rest stays
    open in the kundreskontra."""
    invoice, paid = _partial(p)
    figures = {"faktura": invoice, "betalt": paid, "kvar": invoice - paid}
    step = CalcStep("kvar", "faktura", invoice, Operation.MINUS, paid, invoice - paid, "betalt")
    voucher = _voucher(on_date, "Delbetalning från kund", (BANK, D, paid), (CUSTOMERS, K, paid))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("delbetalning_leverantor", faktura_ore=INVOICE_TOTAL, andel=PAID_SHARE)
def supplier_part_payment(ctx: RecipeContext, on_date: dt.date,
                          p: Mapping[str, Any]) -> RecipeResult:
    """Delbetalning till leverantör: debet 2440, kredit 1930 with what was paid."""
    invoice, paid = _partial(p)
    figures = {"faktura": invoice, "betalt": paid, "kvar": invoice - paid}
    step = CalcStep("kvar", "faktura", invoice, Operation.MINUS, paid, invoice - paid, "betalt")
    voucher = _voucher(on_date, "Delbetalning till leverantör", (SUPPLIERS, D, paid),
                       (BANK, K, paid))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


SUPPLIER_CREDITS: Mapping[str, tuple[int, str]] = MappingProxyType({
    "handelsvaror": (GOODS_PURCHASES, "Returnerade handelsvaror"),
    "kontorsmateriel": (OFFICE_SUPPLIES, "Felaktigt levererat kontorsmateriel"),
})


@recipe("kreditfaktura_leverantor", netto_ore=RangeSpec(min=100_000, max=1_500_000, steg=5_000),
        avser=tuple(SUPPLIER_CREDITS))
def supplier_credit_note(ctx: RecipeContext, on_date: dt.date,
                         p: Mapping[str, Any]) -> RecipeResult:
    """Kreditfaktura från leverantör: the purchase reversed, debet 2440 with the total, kredit
    the cost account with the netto and 2641 with the moms."""
    account, description = _choice(p, "avser", SUPPLIER_CREDITS)
    amounts = ctx.vat.add(_amount(p, "netto_ore"), VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate), "beskrivning": description}
    voucher = _voucher(on_date, "Kreditfaktura från leverantör", (SUPPLIERS, D, amounts.gross),
                       (account, K, amounts.net), (INPUT_VAT, K, amounts.vat))
    alternatives = _alternatives({OFFICE_SUPPLIES: {5460}}) if account == OFFICE_SUPPLIES \
        else MappingProxyType({})
    return RecipeResult(MappingProxyType(figures), voucher, alternatives,
                        _steps((_vat_step(amounts, rate),)))


@recipe("konstaterad_kundforlust", netto_ore=RangeSpec(min=200_000, max=3_000_000, steg=10_000))
def confirmed_bad_debt(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """Konstaterad kundförlust on an invoice at 25 procent moms: the receivable leaves 1510,
    the utgående moms is reduced (mervärdesskattelagen 7 kap. 43 § and 8 kap. 16 §) and the
    rest is the loss on 6351."""
    amounts = ctx.vat.add(_amount(p, "netto_ore"), VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate)}
    moms_step = CalcStep("moms", "brutto", amounts.gross, Operation.VAT_IN_GROSS, rate,
                         amounts.vat)
    net_step = CalcStep("netto", "brutto", amounts.gross, Operation.MINUS, amounts.vat,
                        amounts.net, "moms")
    voucher = _voucher(on_date, "Konstaterad kundförlust", (CONFIRMED_LOSS, D, amounts.net),
                       (OUTPUT_VAT_25, D, amounts.vat), (CUSTOMERS, K, amounts.gross))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((moms_step,), (moms_step, net_step)))


@recipe("befarad_kundforlust", netto_ore=RangeSpec(min=200_000, max=3_000_000, steg=10_000))
def doubtful_debt(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Befarad kundförlust at the bokslut: the receivable is written down on 1519 with the
    amount without moms, against 6352. The moms is not reduced until the loss is konstaterad,
    and then it comes back from Skatteverket, so what the company stands to lose is the
    netto (K2 punkt 13.4, mervärdesskattelagen 8 kap. 16 §)."""
    amounts = ctx.vat.add(_amount(p, "netto_ore"), VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    figures: dict[str, Money | int | str] = {
        "netto": amounts.net, "moms": amounts.vat, "brutto": amounts.gross,
        "momssats": int(rate)}
    moms_step = CalcStep("moms", "brutto", amounts.gross, Operation.VAT_IN_GROSS, rate,
                         amounts.vat)
    net_step = CalcStep("netto", "brutto", amounts.gross, Operation.MINUS, amounts.vat,
                        amounts.net, "moms")
    voucher = _voucher(on_date, "Befarad kundförlust", (DOUBTFUL_LOSS, D, amounts.net),
                       (RECEIVABLE_WRITE_DOWN, K, amounts.net))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((moms_step,), (moms_step, net_step)))

# --- Payroll beyond the monthly salary (core.payroll_rules) -------------------------------

HOLIDAY_DEBT_COST = 7290  # Förändring av semesterlöneskuld
HOLIDAY_DEBT_FEES = 7519  # Arbetsgivaravgifter för semester- och löneskulder
ACCRUED_HOLIDAY_PAY = 2920  # Upplupna semesterlöner
ACCRUED_FEES = 2940  # Upplupna lagstadgade sociala och andra avgifter
HOLIDAY_PAY = 7285  # Semesterlöner till tjänstemän
SICK_PAY = 7281  # Sjuklöner till tjänstemän
BENEFIT_FEES = 7512  # Arbetsgivaravgifter för förmånsvärden
PENSION_PREMIUM = 7412  # Premier för individuella pensionsförsäkringar
PENSION_TAX = 7533  # Särskild löneskatt för pensionskostnader
PENSION_TAX_DUE = 2514  # Beräknad särskild löneskatt på pensionskostnader
EMPLOYER_FEES = 7510  # Arbetsgivaravgifter 31,42 %
# Månadslön in steps of 65 kronor, so månadslön x 12 / 52 / 5 is whole öre (sjuklön).
SICK_MONTHLY = RangeSpec(min=2_600_000, max=4_550_000, steg=6_500)
BIRTH_YEARS = (2005, 1985, 1958)


@recipe("semesterloneskuld", intjanad_lon_ore=RangeSpec(min=20_000_000, max=60_000_000,
                                                        steg=100_000))
def holiday_pay_debt(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Semesterlöneskuld at the bokslut for semester earned but not taken, by the
    procentregel, with the arbetsgivaravgifter on it (K2 punkt 17.10): debet 7290 and 7519,
    kredit 2920 and 2940."""
    earned = _amount(p, "intjanad_lon_ore")
    debt = payroll_rules.holiday_pay_percent(earned, on_date, ctx.params)
    rate = ctx.params.value_for(payroll.EMPLOYER_FEE_KEY, on_date)
    fees = debt.percent(rate)
    holiday_rate = ctx.params.value_for(payroll_rules.HOLIDAY_PERCENT, on_date)
    figures = {"intjanad_lon": earned, "semesterloneskuld": debt, "avgifter_semester": fees,
               "avgiftssats": percent_text(rate)}
    debt_step = CalcStep("semesterloneskuld", "intjanad_lon", earned, Operation.PERCENT,
                         holiday_rate, debt)
    fee_step = CalcStep("avgifter_semester", "semesterloneskuld", debt, Operation.PERCENT, rate,
                        fees)
    voucher = _voucher(on_date, "Semesterlöneskuld", (HOLIDAY_DEBT_COST, D, debt),
                       (HOLIDAY_DEBT_FEES, D, fees), (ACCRUED_HOLIDAY_PAY, K, debt),
                       (ACCRUED_FEES, K, fees))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((debt_step,), (debt_step, fee_step)))


def _salary_lines(on_date: dt.date, text: str, cost_lines: list[tuple[int, Money]],
                  percent: int) -> tuple[Voucher, Money, Money, Money]:
    """A salary voucher: the cost lines in debet, skatteavdrag on their sum and the rest to
    the bank."""
    gross = total([amount for _, amount in cost_lines])
    tax = tax_withheld(gross, percent)
    lines = [(account, D, amount) for account, amount in cost_lines if amount.ore]
    lines += [(TAX_WITHHELD, K, tax), (BANK, K, gross - tax)]
    return _voucher(on_date, text, *lines), gross, tax, gross - tax


@recipe("semestertillagg_lon", manadslon_ore=RangeSpec(min=2_500_000, max=4_500_000,
                                                      steg=50_000),
        dagar=(5, 10, 15, 20), skatt_procent=TAX_PERCENTS)
def holiday_supplement_salary(ctx: RecipeContext, on_date: dt.date,
                              p: Mapping[str, Any]) -> RecipeResult:
    """Månadslön with semestertillägg enligt sammalöneregeln for the semesterdagar taken:
    debet 7210 with the månadslön and 7285 with the tillägg, kredit 2710 and 1930."""
    monthly = _amount(p, "manadslon_ore")
    days = _choice(p, "dagar", {d: d for d in (5, 10, 15, 20)})
    percent = _choice(p, "skatt_procent", {v: v for v in TAX_PERCENTS})
    rate = ctx.params.value_for(payroll_rules.HOLIDAY_SUPPLEMENT, on_date)
    supplement = payroll_rules.holiday_supplement(monthly, days, on_date, ctx.params)
    per_day = payroll_rules.holiday_supplement(monthly, 1, on_date, ctx.params)
    voucher, gross, tax, net = _salary_lines(on_date, "Lön med semestertillägg",
                                             [(SALARIES_SALARIED, monthly),
                                              (HOLIDAY_PAY, supplement)], percent)
    figures = {"manadslon": monthly, "semestertillagg": supplement, "bruttolon": gross,
               "skatteavdrag": tax, "nettolon": net, "dagar": days,
               "tillaggssats": percent_text(rate)}
    day_step = CalcStep("tillagg_per_dag", "manadslon", monthly, Operation.PERCENT, rate,
                        per_day)
    total_step = CalcStep("semestertillagg", "tillagg_per_dag", per_day, Operation.TIMES, days,
                          supplement)
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((day_step, total_step)))


@recipe("sjuklon_manad", manadslon_ore=SICK_MONTHLY, sjukdagar=(2, 3, 4, 5),
        skatt_procent=TAX_PERCENTS)
def sick_pay_salary(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """A month with a short sjukdom: the lön for the sick days is deducted, sjuklön of 80
    procent is paid on it and a karensavdrag of 20 procent of a week's sjuklön is made
    (lagen om sjuklön 6 §). Debet 7210 with the lön worked and 7281 with the sjuklön after
    the karensavdrag, kredit 2710 and 1930."""
    monthly = _amount(p, "manadslon_ore")
    days = _choice(p, "sjukdagar", {d: d for d in (2, 3, 4, 5)})
    percent = _choice(p, "skatt_procent", {v: v for v in TAX_PERCENTS})
    week = payroll_rules.sick_pay(monthly, days, on_date, ctx.params)
    rate = ctx.params.value_for(payroll_rules.SICK_PAY, on_date)
    worked = monthly - week.lost
    voucher, gross, tax, net = _salary_lines(on_date, "Lön med sjuklön",
                                             [(SALARIES_SALARIED, worked),
                                              (SICK_PAY, week.paid)], percent)
    figures = {"manadslon": monthly, "loneavdrag": week.lost, "sjuklon": week.sick_pay,
               "karensavdrag": week.qualifying_deduction, "utbetald_sjuklon": week.paid,
               "bruttolon": gross, "skatteavdrag": tax, "nettolon": net, "sjukdagar": days}
    sick_step = CalcStep("sjuklon", "loneavdrag", week.lost, Operation.PERCENT, rate,
                         week.sick_pay)
    paid_step = CalcStep("utbetald_sjuklon", "sjuklon", week.sick_pay, Operation.MINUS,
                         week.qualifying_deduction, week.paid, "karensavdrag")
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((sick_step,), (sick_step, paid_step)))


@recipe("arbetsgivaravgifter_alder", bruttolon_ore=RangeSpec(min=2_000_000, max=4_500_000,
                                                            steg=50_000),
        fodelsear=BIRTH_YEARS)
def employer_fees_by_age(ctx: RecipeContext, on_date: dt.date,
                         p: Mapping[str, Any]) -> RecipeResult:
    """Arbetsgivaravgifter for one employee, by the age rules (core.payroll_rules): debet
    7510, kredit 2731."""
    gross = _amount(p, "bruttolon_ore")
    born = _choice(p, "fodelsear", {y: y for y in BIRTH_YEARS})
    fee = payroll_rules.employer_fee(gross, born, on_date, ctx.params)
    group = payroll_rules.fee_group(born, on_date, ctx.params)
    names = {"ungdom": "tillfälligt nedsatt avgift för unga", "alderspension":
             "bara ålderspensionsavgift", "full": "full arbetsgivaravgift",
             "ingen": "ingen arbetsgivaravgift"}
    figures = {"bruttolon": gross, "fodelsear": born, "arbetsgivaravgifter": fee,
               "avgiftsgrupp": names[group]}
    voucher = _voucher(on_date, "Arbetsgivaravgifter", (EMPLOYER_FEES, D, fee),
                       (EMPLOYER_FEES_DUE, K, fee))
    return RecipeResult(MappingProxyType(figures), voucher)


@recipe("kostforman_lunch", dagar=(5, 8, 10, 12, 15, 20))
def meal_benefit_fees(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Fri lunch as kostförmån: the förmånsvärde is Skatteverket's value per day times the
    days, and arbetsgivaravgifter are paid on it: debet 7512, kredit 2731."""
    days = _choice(p, "dagar", {d: d for d in (5, 8, 10, 12, 15, 20)})
    value = payroll_rules.meal_benefit(days, "lunch", on_date, ctx.params)
    per_day = payroll_rules.meal_benefit(1, "lunch", on_date, ctx.params)
    rate = ctx.params.value_for(payroll.EMPLOYER_FEE_KEY, on_date)
    fees = value.percent(rate)
    figures = {"formansvarde": value, "arbetsgivaravgifter": fees, "dagar": days,
               "varde_per_dag": per_day}
    value_step = CalcStep("formansvarde", "varde_per_dag", per_day, Operation.TIMES, days,
                          value)
    fee_step = CalcStep("arbetsgivaravgifter", "formansvarde", value, Operation.PERCENT, rate,
                        fees)
    voucher = _voucher(on_date, "Arbetsgivaravgifter på kostförmån", (BENEFIT_FEES, D, fees),
                       (EMPLOYER_FEES_DUE, K, fees))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((value_step,), (value_step, fee_step)))


@recipe("pensionspremie", premie_ore=RangeSpec(min=100_000, max=500_000, steg=10_000))
def pension_premium(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """A pension premium paid for an employee, with särskild löneskatt on it: debet 7412 and
    7533, kredit 1930 with the premium and 2514 with the löneskatt."""
    premium = _amount(p, "premie_ore")
    tax_amount = payroll_rules.pension_tax(premium, on_date, ctx.params)
    rate = ctx.params.value_for(payroll_rules.PENSION_TAX, on_date)
    figures = {"premie": premium, "sarskild_loneskatt": tax_amount,
               "skattesats": percent_text(rate)}
    step = CalcStep("sarskild_loneskatt", "premie", premium, Operation.PERCENT, rate, tax_amount)
    voucher = _voucher(on_date, "Pensionspremie", (PENSION_PREMIUM, D, premium),
                       (PENSION_TAX, D, tax_amount), (BANK, K, premium),
                       (PENSION_TAX_DUE, K, tax_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


# --- Påminnelse and dröjsmålsränta (core.subledger) ---------------------------------------

LATE_INTEREST_INCOME = 8313  # Ränteintäkter från kortfristiga fordringar
OTHER_INVOICED_COSTS = 3590  # Övriga fakturerade kostnader
REMINDER_FEE = "paminnelseavgift_max"
LATE_COMPENSATION = "forseningsersattning"
LATE_INVOICE = RangeSpec(min=1_000_000, max=10_000_000, steg=100_000)
DAYS_LATE = (10, 15, 20, 30, 45, 60)


@recipe("paminnelseavgifter", antal=(2, 3, 4, 5, 6, 8))
def reminder_fees(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Påminnelseavgifter agreed with private customers, at the most the law allows,
    invoiced with the påminnelser: debet 1510, kredit 3590. No moms: Skatteverket counts the
    costs from a påminnelse onwards as outside the beskattningsunderlag. Between businesses
    the förseningsersättning replaces the fee (lag 1981:739 5 §)."""
    count = _choice(p, "antal", {n: n for n in (2, 3, 4, 5, 6, 8)})
    fee = Money(int(ctx.params.value_for(REMINDER_FEE, on_date) * 100))
    fees = Money(fee.ore * count)
    figures = {"avgift": fee, "antal": count, "avgifter": fees}
    step = CalcStep("avgifter", "avgift", fee, Operation.TIMES, count, fees)
    voucher = _voucher(on_date, "Påminnelseavgifter", (CUSTOMERS, D, fees),
                       (OTHER_INVOICED_COSTS, K, fees))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("drojsmalsranta", faktura_ore=LATE_INVOICE, dagar=DAYS_LATE)
def late_payment_interest(ctx: RecipeContext, on_date: dt.date,
                          p: Mapping[str, Any]) -> RecipeResult:
    """Dröjsmålsränta invoiced to a customer who paid ``dagar`` days late, when nothing else
    was agreed (räntelagen): debet 1510, kredit 8313. No moms on the ränta. The date is the
    payment date."""
    invoice = _amount(p, "faktura_ore")
    days = _choice(p, "dagar", {d: d for d in DAYS_LATE})
    due = on_date - dt.timedelta(days=days)
    interest = subledger.late_interest(invoice, due, on_date, ctx.params)
    rates = {subledger.late_interest_rate(due + dt.timedelta(days=n), ctx.params)
             for n in range(1, days + 1)}
    figures: dict[str, Money | str | int] = {
        "faktura": invoice, "dagar": days, "forfallodag": due.isoformat(), "ranta": interest}
    steps: Steps = MappingProxyType({})
    if len(rates) == 1:
        rate = rates.pop()
        yearly = invoice.percent(rate)
        figures |= {"rantesats": percent_text(rate), "arsranta": yearly}
        year_step = CalcStep("arsranta", "faktura", invoice, Operation.PERCENT, rate, yearly)
        day_step = CalcStep("ranta", "arsranta", yearly, Operation.DAYS, days, interest)
        steps = _steps((year_step, day_step))
    voucher = _voucher(on_date, "Dröjsmålsränta", (CUSTOMERS, D, interest),
                       (LATE_INTEREST_INCOME, K, interest))
    return RecipeResult(MappingProxyType(figures), voucher, steps=steps)


# --- Arbetsgivardeklaration per person (individuppgift) -----------------------------------

AGI_BIRTH_YEARS = (1985, 1972, 1958)
AGI_LUNCH_DAYS = (5, 8, 10, 12, 15, 20)


@recipe("agi_individuppgift", manadslon_ore=RangeSpec(min=2_500_000, max=4_500_000,
                                                      steg=50_000),
        lunchdagar=AGI_LUNCH_DAYS, fodelsear=AGI_BIRTH_YEARS)
def agi_individual(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """One employee's individuppgift: the månadslön in ruta 011, the kostförmån in ruta 012,
    and the arbetsgivaravgifter on their sum at the rate for the year of birth, as
    Skatteverket's e-tjänst computes them: debet 7510, kredit 2731."""
    monthly = _amount(p, "manadslon_ore")
    days = _choice(p, "lunchdagar", {d: d for d in AGI_LUNCH_DAYS})
    born = _choice(p, "fodelsear", {y: y for y in AGI_BIRTH_YEARS})
    benefit = payroll_rules.meal_benefit(days, "lunch", on_date, ctx.params)
    base = monthly + benefit
    fee = payroll_rules.employer_fee(base, born, on_date, ctx.params)
    group = payroll_rules.fee_group(born, on_date, ctx.params)
    rate = ctx.params.value_for(payroll_rules.PENSION_FEE if group == "alderspension"
                                else payroll_rules.FULL_FEE, on_date)
    figures = {"ruta_011": monthly, "ruta_012": benefit, "underlag": base,
               "arbetsgivaravgifter": fee, "lunchdagar": days, "fodelsear": born,
               "varde_per_dag": payroll_rules.meal_benefit(1, "lunch", on_date, ctx.params),
               "avgiftssats": percent_text(rate)}
    base_step = CalcStep("underlag", "ruta_011", monthly, Operation.PLUS, benefit, base,
                         "ruta_012")
    fee_step = CalcStep("arbetsgivaravgifter", "underlag", base, Operation.PERCENT, rate, fee)
    voucher = _voucher(on_date, "Arbetsgivaravgifter enligt arbetsgivardeklarationen",
                       (EMPLOYER_FEES, D, fee), (EMPLOYER_FEES_DUE, K, fee))
    return RecipeResult(MappingProxyType(figures), voucher,
                        steps=_steps((base_step,), (base_step, fee_step)))


# --- Kassaflödesanalys (core.cashflow) ----------------------------------------------------

@recipe("kassaflode_lopande",
        resultat_ore=RangeSpec(min=10_000_000, max=40_000_000, steg=100_000),
        avskrivning_ore=RangeSpec(min=1_000_000, max=4_000_000, steg=100_000),
        kundfordringar_okning_ore=RangeSpec(min=500_000, max=8_000_000, steg=50_000),
        leverantorsskulder_okning_ore=RangeSpec(min=500_000, max=6_000_000, steg=50_000))
def operating_cash_flow(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """Kassaflöde från den löpande verksamheten by the indirect method (K3 7.9): the year's
    result, the avskrivningar added back, the kundfordringar that grew taken off and the
    leverantörsskulder that grew added, computed by core.cashflow from two balance sheets.
    The voucher is the year's avskrivning, debet 7832, kredit 1229."""
    result = _amount(p, "resultat_ore")
    written_off = _amount(p, "avskrivning_ore")
    receivables = _amount(p, "kundfordringar_okning_ore")
    payables = _amount(p, "leverantorsskulder_okning_ore")
    equity = Money(-(10_000_000 + 5_000_000 + 2_000_000 - 1_000_000))
    opening = {EQUIPMENT: Money(10_000_000), ACCUMULATED_DEPRECIATION: Money(-1_000_000),
               CUSTOMERS: Money(5_000_000), BANK: Money(2_000_000), 2091: equity}
    closing = {EQUIPMENT: Money(10_000_000),
               ACCUMULATED_DEPRECIATION: Money(-1_000_000) - written_off,
               CUSTOMERS: Money(5_000_000) + receivables, SUPPLIERS: -payables,
               2091: equity, 2099: -result}
    closing[BANK] = -total(list(closing.values()))
    flow = cashflow.cash_flow(opening, closing, result)
    before = flow.before_working_capital
    after_receivables = before + flow.receivables
    figures = {"resultat": result, "avskrivningar": written_off,
               "okning_kundfordringar": receivables, "okning_leverantorsskulder": payables,
               "fore_rorelsekapital": before, "lopande": flow.operating}
    steps = (CalcStep("fore_rorelsekapital", "resultat", result, Operation.PLUS, written_off,
                      before, "avskrivningar"),
             CalcStep("efter_kundfordringar", "fore_rorelsekapital", before, Operation.MINUS,
                      receivables, after_receivables, "okning_kundfordringar"),
             CalcStep("lopande", "efter_kundfordringar", after_receivables, Operation.PLUS,
                      payables, flow.operating, "okning_leverantorsskulder"))
    voucher = _voucher(on_date, "Årets avskrivning", (depreciation.EXPENSE_ACCOUNT, D, written_off),
                       (ACCUMULATED_DEPRECIATION, K, written_off))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps(steps[:1], steps))


# --- Moms vid export, import och omvänd betalningsskyldighet i byggsektorn ----------------

EXPORT_GOODS = 3105  # Försäljning varor till land utanför EU
IMPORT_GOODS = 4085  # Import av handelsvaror, 25 % moms
IMPORT_OUTPUT_VAT = 2615  # Utgående moms import av varor, 25 %
CALCULATED_INPUT_VAT = 2645  # Beräknad ingående moms på förvärv från utlandet
REVERSE_SERVICES = 4425  # Inköp av tjänster i Sverige, omvänd betalningsskyldighet, 25 % moms
REVERSE_OUTPUT_VAT = 2614  # Utgående moms omvänd betalskyldighet, 25 %
REVERSE_INPUT_VAT = 2647  # Ingående moms omvänd betalningsskyldighet varor och tjänster i Sverige
CONSTRUCTION_SALES = 3231  # Försäljning inom byggsektorn, omvänd betalningsskyldighet moms
FOREIGN_AMOUNT = RangeSpec(min=1_000_000, max=15_000_000, steg=10_000)


def _self_assessed(ctx: RecipeContext, on_date: dt.date, net: Money) -> tuple[Money, Fraction,
                                                                              CalcStep]:
    amounts = ctx.vat.add(net, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    return amounts.vat, rate, _vat_step(amounts, rate)


@recipe("export_varor", netto_ore=FOREIGN_AMOUNT)
def export_goods(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Försäljning av varor till en köpare utanför EU, no moms (ML 10 kap. 64 §), fält 36:
    debet 1510, kredit 3105."""
    net = _amount(p, "netto_ore")
    voucher = _voucher(on_date, "Export av varor", (CUSTOMERS, D, net), (EXPORT_GOODS, K, net))
    return RecipeResult(MappingProxyType({"netto": net}), voucher)


@recipe("import_varor", netto_ore=FOREIGN_AMOUNT)
def import_goods(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """Import of goods from outside the EU by a momsregistrerat företag: the supplier's
    invoice without moms, and the import moms reported by the company itself (fält 50, 60
    and 48): debet 4085 and 2645, kredit 2615 and 2440."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _self_assessed(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "momssats": int(rate)}
    voucher = _voucher(on_date, "Import av varor", (IMPORT_GOODS, D, net),
                       (CALCULATED_INPUT_VAT, D, vat_amount),
                       (IMPORT_OUTPUT_VAT, K, vat_amount), (SUPPLIERS, K, net))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("byggtjanst_kop_omvand", netto_ore=FOREIGN_AMOUNT)
def construction_purchase(ctx: RecipeContext, on_date: dt.date,
                          p: Mapping[str, Any]) -> RecipeResult:
    """A byggföretag buys a byggtjänst from an underentreprenör: the buyer is
    betalningsskyldig (ML 16 kap. 13 §) and reports the moms itself (fält 24, 30 and 48):
    debet 4425 and 2647, kredit 2614 and 2440."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _self_assessed(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "momssats": int(rate)}
    voucher = _voucher(on_date, "Byggtjänst, omvänd betalningsskyldighet",
                       (REVERSE_SERVICES, D, net), (REVERSE_INPUT_VAT, D, vat_amount),
                       (REVERSE_OUTPUT_VAT, K, vat_amount), (SUPPLIERS, K, net))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("byggtjanst_forsaljning_omvand", netto_ore=FOREIGN_AMOUNT)
def construction_sale(ctx: RecipeContext, on_date: dt.date,
                      p: Mapping[str, Any]) -> RecipeResult:
    """An underentreprenör sells a byggtjänst to a byggföretag: no moms on the invoice, the
    buyer reports it (fält 41): debet 1510, kredit 3231."""
    net = _amount(p, "netto_ore")
    voucher = _voucher(on_date, "Byggtjänst, omvänd betalningsskyldighet",
                       (CUSTOMERS, D, net), (CONSTRUCTION_SALES, K, net))
    return RecipeResult(MappingProxyType({"netto": net}), voucher)


# --- K3: komponentavskrivning -------------------------------------------------------------

BUILDING_DEPRECIATION = 7821  # Avskrivningar på byggnader
BUILDING_ACCUMULATED = 1119  # Ackumulerade avskrivningar på byggnader
FRAME_YEARS, ROOF_YEARS = 50, 25


@recipe("komponentavskrivning",
        stomme_ore=RangeSpec(min=300_000_000, max=900_000_000, steg=600_000),
        tak_ore=RangeSpec(min=30_000_000, max=120_000_000, steg=300_000))
def component_depreciation(ctx: RecipeContext, on_date: dt.date,
                           p: Mapping[str, Any]) -> RecipeResult:
    """A year's avskrivning on a building split into components under K3 punkt 17.4: the
    stomme over 50 years and the tak over 25, linear; the mark is not written off. Debet
    7821, kredit 1119."""
    frame, roof = _amount(p, "stomme_ore"), _amount(p, "tak_ore")
    frame_month = Money(frame.ore // (FRAME_YEARS * 12))
    roof_month = Money(roof.ore // (ROOF_YEARS * 12))
    frame_year, roof_year = Money(frame_month.ore * 12), Money(roof_month.ore * 12)
    yearly = frame_year + roof_year
    figures = {"stomme": frame, "tak": roof, "avskrivning_stomme": frame_year,
               "avskrivning_tak": roof_year, "avskrivning": yearly,
               "ar_stomme": FRAME_YEARS, "ar_tak": ROOF_YEARS}
    roof_steps = (CalcStep("avskrivning_tak_manad", "tak", roof, Operation.MONTHS,
                           ROOF_YEARS * 12, roof_month),
                  CalcStep("avskrivning_tak", "avskrivning_tak_manad", roof_month,
                           Operation.TIMES, 12, roof_year))
    voucher = _voucher(on_date, "Årets avskrivning på byggnaden",
                       (BUILDING_DEPRECIATION, D, yearly), (BUILDING_ACCUMULATED, K, yearly))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps(roof_steps))


@recipe("forseningsersattning", antal=(1, 2, 3, 4))
def late_payment_compensation(ctx: RecipeContext, on_date: dt.date,
                              p: Mapping[str, Any]) -> RecipeResult:
    """Förseningsersättning from business customers who paid late (lag 1981:739 4 a §),
    invoiced to them: debet 1510, kredit 3590, the same account as a påminnelseavgift, as
    both compensate the costs of getting paid. No moms."""
    count = _choice(p, "antal", {n: n for n in (1, 2, 3, 4)})
    each = Money(int(ctx.params.value_for(LATE_COMPENSATION, on_date) * 100))
    amount = Money(each.ore * count)
    figures = {"ersattning": each, "antal": count, "forseningsersattning": amount}
    step = CalcStep("forseningsersattning", "ersattning", each, Operation.TIMES, count, amount)
    voucher = _voucher(on_date, "Förseningsersättning", (CUSTOMERS, D, amount),
                       (OTHER_INVOICED_COSTS, K, amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


# --- Periodisk sammanställning, OSS and valuta --------------------------------------------

EU_GOODS_SALES = 3108  # Försäljning varor till annat EU-land, momsfri
EU_GOODS_SALES_VAT = 3106  # Försäljning varor till annat EU-land, momspliktig
OSS_OUTPUT_VAT = 2670  # Utgående moms på försäljning inom EU, OSS
EXCHANGE_GAIN = 3960  # Valutakursvinster på fordringar och skulder av rörelsekaraktär
EXCHANGE_LOSS = 7960  # Valutakursförluster på fordringar och skulder av rörelsekaraktär
FINNISH_VAT = "moms_finland_standard"
INVOICE_RATES = ("11.10", "11.20", "11.30")
PAYMENT_RATES = ("11.05", "11.15", "11.25", "11.35")


@recipe("periodisk_sammanstallning",
        faktura1_ore=RangeSpec(min=3_000_000, max=9_000_000, steg=100_000),
        faktura2_ore=RangeSpec(min=1_000_000, max=6_000_000, steg=100_000),
        kredit_ore=RangeSpec(min=200_000, max=900_000, steg=100_000))
def ec_sales_list(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """The value for one buyer's VAT-nummer in the periodisk sammanställning: two momsfria
    sales of goods to the buyer in the month less a kreditfaktura to it, in whole kronor.
    The voucher is the kreditfaktura: debet 3108, kredit 1510."""
    first, second = _amount(p, "faktura1_ore"), _amount(p, "faktura2_ore")
    credit = _amount(p, "kredit_ore")
    both = first + second
    value = both - credit
    figures = {"faktura1": first, "faktura2": second, "kredit": credit, "fakturor": both,
               "ps_varde": value}
    steps = (CalcStep("fakturor", "faktura1", first, Operation.PLUS, second, both, "faktura2"),
             CalcStep("ps_varde", "fakturor", both, Operation.MINUS, credit, value, "kredit"))
    voucher = _voucher(on_date, "Kreditfaktura till kund i annat EU-land",
                       (EU_GOODS_SALES, D, credit), (CUSTOMERS, K, credit))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps(steps))


@recipe("oss_forsaljning", netto_ore=RangeSpec(min=100_000, max=2_000_000, steg=10_000))
def oss_sale(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """A distansförsäljning of goods to a consumer in Finland, above the EU threshold and
    reported in OSS: Finnish moms at Finland's rate, debet 1510, kredit 3106 and 2670. The
    moms is reported in the OSS declaration, not in the Swedish momsdeklaration."""
    net = _amount(p, "netto_ore")
    rate = ctx.params.value_for(FINNISH_VAT, on_date)
    vat_amount = net.percent(rate)
    figures = {"netto": net, "moms": vat_amount, "brutto": net + vat_amount,
               "momssats": percent_text(rate)}
    step = CalcStep("moms", "netto", net, Operation.PERCENT, rate, vat_amount)
    voucher = _voucher(on_date, "Distansförsäljning till Finland, OSS",
                       (CUSTOMERS, D, net + vat_amount), (EU_GOODS_SALES_VAT, K, net),
                       (OSS_OUTPUT_VAT, K, vat_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("valutakursdifferens", belopp_eur=RangeSpec(min=1_000, max=9_000, steg=10),
        kurs_faktura=INVOICE_RATES, kurs_betalning=PAYMENT_RATES)
def exchange_difference(ctx: RecipeContext, on_date: dt.date,
                        p: Mapping[str, Any]) -> RecipeResult:
    """A customer in another EU country pays an invoice in euro: the kundfordran was booked
    at the rate on the invoice day, the payment comes in at the day's rate, and the
    difference is a valutakursvinst (3960) or valutakursförlust (7960)."""
    euros = int(p["belopp_eur"])
    invoice_rate = Fraction(_choice(p, "kurs_faktura", {r: r for r in INVOICE_RATES}))
    payment_rate = Fraction(_choice(p, "kurs_betalning", {r: r for r in PAYMENT_RATES}))
    receivable = Money(int(euros * invoice_rate * 100))
    paid = Money(int(euros * payment_rate * 100))
    gain = paid.ore > receivable.ore
    difference = paid - receivable if gain else receivable - paid
    figures = {"belopp_eur": euros, "kurs_faktura": str(invoice_rate).replace(".", ","),
               "kurs_betalning": str(payment_rate).replace(".", ","),
               "fordran_sek": receivable, "betalt_sek": paid, "kursdifferens": difference}
    if gain:
        step = CalcStep("kursdifferens", "betalt_sek", paid, Operation.MINUS, receivable,
                        difference, "fordran_sek")
        lines = ((BANK, D, paid), (CUSTOMERS, K, receivable), (EXCHANGE_GAIN, K, difference))
    else:
        step = CalcStep("kursdifferens", "fordran_sek", receivable, Operation.MINUS, paid,
                        difference, "betalt_sek")
        lines = ((BANK, D, paid), (EXCHANGE_LOSS, D, difference), (CUSTOMERS, K, receivable))
    voucher = _voucher(on_date, "Inbetalning i euro", *lines)
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


# --- K3: uppdrag, uppskjuten skatt, utvecklingsutgifter -----------------------------------

ACCRUED_CONTRACT_INCOME = 1620  # Upparbetad men ej fakturerad intäkt
DEFERRED_TAX_ASSET = 1370  # Uppskjuten skattefordran
DEFERRED_TAX = 8940  # Uppskjuten skatt
DEVELOPMENT = 1010  # Utvecklingsutgifter
CAPITALISED_WORK = 3870  # Aktiverat arbete (personal)
DEVELOPMENT_FUND = 2089  # Fond för utvecklingsutgifter
RETAINED_EARNINGS = 2091  # Balanserad vinst eller förlust
COMPLETION = (25, 40, 50, 60, 75)
CONTRACT_SALES = 3001  # Försäljning inom Sverige, 25 % moms


@recipe("successiv_vinstavrakning",
        pris_ore=RangeSpec(min=80_000_000, max=200_000_000, steg=1_000_000),
        fardigstallandegrad=COMPLETION)
def percentage_of_completion(ctx: RecipeContext, on_date: dt.date,
                             p: Mapping[str, Any]) -> RecipeResult:
    """A fixed-price uppdrag at the balansdag under K3 punkt 23.18: the income is the agreed
    price times the färdigställandegrad, the share of the estimated total utgifter spent so
    far. Nothing is invoiced yet: debet 1620, kredit 3001."""
    price = _amount(p, "pris_ore")
    share = _choice(p, "fardigstallandegrad", {c: c for c in COMPLETION})
    total_costs = Money(price.ore * 8 // 10)
    spent = Money(total_costs.ore * share // 100)
    income = price.percent(share)
    figures = {"pris": price, "totala_utgifter": total_costs, "upparbetade_utgifter": spent,
               "fardigstallandegrad": share, "intakt": income}
    step = CalcStep("intakt", "pris", price, Operation.PERCENT, Fraction(share), income,
                    "fardigstallandegrad")
    voucher = _voucher(on_date, "Upparbetad intäkt på fastprisuppdrag",
                       (ACCRUED_CONTRACT_INCOME, D, income), (CONTRACT_SALES, K, income))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("uppskjuten_skattefordran",
        underskott_ore=RangeSpec(min=5_000_000, max=60_000_000, steg=100_000))
def deferred_tax_asset(ctx: RecipeContext, on_date: dt.date,
                       p: Mapping[str, Any]) -> RecipeResult:
    """An uppskjuten skattefordran on a skattemässigt underskott that will probably be used
    against future profits (K3 punkterna 29.12 and 29.29), at the bolagsskatt rate: debet
    1370, kredit 8940."""
    loss = _amount(p, "underskott_ore")
    rate = ctx.params.value_for(CORPORATE_TAX_KEY, on_date)
    asset = loss.percent(rate)
    figures = {"underskott": loss, "skattefordran": asset, "skattesats": percent_text(rate)}
    step = CalcStep("skattefordran", "underskott", loss, Operation.PERCENT, rate, asset)
    voucher = _voucher(on_date, "Uppskjuten skattefordran på underskott",
                       (DEFERRED_TAX_ASSET, D, asset), (DEFERRED_TAX, K, asset))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("aktivering_utvecklingsutgifter",
        utgifter_ore=RangeSpec(min=10_000_000, max=80_000_000, steg=100_000))
def capitalised_development(ctx: RecipeContext, on_date: dt.date,
                            p: Mapping[str, Any]) -> RecipeResult:
    """The year's salaries for an utvecklingsprojekt capitalised under the aktiveringsmodellen
    (K3 18.8 and 18.12), with the same amount moved from fritt eget kapital to the fond för
    utvecklingsutgifter (ÅRL 4 kap. 2 §): debet 1010 and 2091, kredit 3870 and 2089."""
    spent = _amount(p, "utgifter_ore")
    figures = {"utgifter": spent}
    voucher = _voucher(on_date, "Aktivering av utvecklingsutgifter",
                       (DEVELOPMENT, D, spent), (CAPITALISED_WORK, K, spent),
                       (RETAINED_EARNINGS, D, spent), (DEVELOPMENT_FUND, K, spent))
    return RecipeResult(MappingProxyType(figures), voucher)


# --- Bokslutsmetoden: Ljungdals Måleri, a second company ---------------------------------

PAINT_MATERIAL = 4310  # Inköp av råvaror och material i Sverige
CASH_AMOUNT = RangeSpec(min=500_000, max=6_000_000, steg=10_000)


def _cash_lines(ctx: RecipeContext, on_date: dt.date, net: Money) -> tuple[Money, Fraction,
                                                                          CalcStep]:
    amounts = ctx.vat.add(net, VAT_25, on_date)
    rate = ctx.vat.rate_for(VAT_25, on_date)
    return amounts.vat, rate, _vat_step(amounts, rate)


@recipe("bokslutsmetoden_kundbetalning", netto_ore=CASH_AMOUNT)
def cash_method_customer_payment(ctx: RecipeContext, on_date: dt.date,
                                 p: Mapping[str, Any]) -> RecipeResult:
    """With bokslutsmetoden a customer invoice is booked when it is paid, moms included
    (BFL 5 kap. 2 §, ML 7 kap. 16 §): debet 1930, kredit 3001 and 2611."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _cash_lines(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "brutto": net + vat_amount,
               "momssats": int(rate)}
    voucher = _voucher(on_date, "Kunden har betalat fakturan", (BANK, D, net + vat_amount),
                       (CONTRACT_SALES, K, net), (OUTPUT_VAT_25, K, vat_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("bokslutsmetoden_leverantorsbetalning", netto_ore=CASH_AMOUNT)
def cash_method_supplier_payment(ctx: RecipeContext, on_date: dt.date,
                                 p: Mapping[str, Any]) -> RecipeResult:
    """A supplier invoice booked when it is paid, with the ingående moms then (ML 7 kap.
    33 §): debet 4310 and 2641, kredit 1930."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _cash_lines(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "brutto": net + vat_amount,
               "momssats": int(rate)}
    voucher = _voucher(on_date, "Betald leverantörsfaktura", (PAINT_MATERIAL, D, net),
                       (INPUT_VAT, D, vat_amount), (BANK, K, net + vat_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("bokslutsmetoden_obetalda_kundfakturor", netto_ore=CASH_AMOUNT)
def cash_method_open_receivables(ctx: RecipeContext, on_date: dt.date,
                                 p: Mapping[str, Any]) -> RecipeResult:
    """At the year end every unpaid customer invoice is booked, and its utgående moms is
    reported for the last period: debet 1510, kredit 3001 and 2611."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _cash_lines(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "brutto": net + vat_amount,
               "momssats": int(rate)}
    voucher = _voucher(on_date, "Obetalda kundfakturor vid årets slut",
                       (CUSTOMERS, D, net + vat_amount), (CONTRACT_SALES, K, net),
                       (OUTPUT_VAT_25, K, vat_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


@recipe("bokslutsmetoden_obetalda_leverantorsfakturor", netto_ore=CASH_AMOUNT)
def cash_method_open_payables(ctx: RecipeContext, on_date: dt.date,
                              p: Mapping[str, Any]) -> RecipeResult:
    """At the year end every unpaid supplier invoice is booked, and its ingående moms is
    deducted for the last period: debet 4310 and 2641, kredit 2440."""
    net = _amount(p, "netto_ore")
    vat_amount, rate, step = _cash_lines(ctx, on_date, net)
    figures = {"netto": net, "moms": vat_amount, "brutto": net + vat_amount,
               "momssats": int(rate)}
    voucher = _voucher(on_date, "Obetalda leverantörsfakturor vid årets slut",
                       (PAINT_MATERIAL, D, net), (INPUT_VAT, D, vat_amount),
                       (SUPPLIERS, K, net + vat_amount))
    return RecipeResult(MappingProxyType(figures), voucher, steps=_steps((step,)))


OTHER_EXTERNAL_DEDUCTIBLE = 6991  # Övriga externa kostnader, avdragsgilla
SUPPLIER_FEES = {"paminnelseavgift": REMINDER_FEE, "forseningsersattning": LATE_COMPENSATION}


@recipe("avgift_till_leverantor", avgift=tuple(SUPPLIER_FEES))
def fee_to_supplier(ctx: RecipeContext, on_date: dt.date, p: Mapping[str, Any]) -> RecipeResult:
    """A supplier charges the company a påminnelseavgift or a förseningsersättning for a late
    payment: an avdragsgill external cost without moms, debet 6991, kredit 2440. BAS has no
    account of its own for these; 6991 (or 6990) is the practice the owner confirmed."""
    kind = _choice(p, "avgift", {k: k for k in SUPPLIER_FEES})
    fee = Money(int(ctx.params.value_for(SUPPLIER_FEES[kind], on_date) * 100))
    names = {"paminnelseavgift": "Påminnelseavgift", "forseningsersattning":
             "Förseningsersättning"}
    figures = {"avgift": fee, "avgiftstyp": names[kind]}
    voucher = _voucher(on_date, f"{names[kind]} från leverantör",
                       (OTHER_EXTERNAL_DEDUCTIBLE, D, fee), (SUPPLIERS, K, fee))
    return RecipeResult(MappingProxyType(figures), voucher)

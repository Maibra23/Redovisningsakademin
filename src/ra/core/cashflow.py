"""Kassaflödesanalys by the indirect method and nyckeltal, from the books.

Kassaflödesanalys (BFNAR 2012:1, K3, kapitel 7, which also applies to a voluntary one):
the year's result is adjusted for items that do not move cash and for the year's changes
in varulager, rörelsefordringar and rörelseskulder (7.9); investeringsverksamhet is the
change in anläggningstillgångar, finansieringsverksamhet the change in eget kapital other
than the result and in upplåning (7.7); together they give the change in likvida medel,
kassa och bank (7.4). Accounts are grouped by BAS kontoklass:

* 1000-1399 anläggningstillgångar; an account ending in 9 holds ackumulerade av- och
  nedskrivningar, added back as a non-cash item.
* 1400-1499 varulager, 1500-1599 kundfordringar, 1600-1899 other rörelsefordringar.
* 1900-1999 likvida medel.
* 2000-2098 eget kapital other than årets resultat (2099), 2100-2199 obeskattade reserver
  (a change is a bokslutsdisposition that moves no cash) and 1370 uppskjuten skattefordran
  (K3, no cash either), 2300-2399 långfristiga skulder.
* 2440 leverantörsskulder, the rest of 2200-2999 other rörelseskulder.

The year's result is the resultaträkning's årets resultat, so the statement is right both
before and after årets resultat is booked to 2099. Simplification, stated in the lessons:
a gain or loss on a sold inventarie stays in the result rather than moving the proceeds to
investeringsverksamhet.

Nyckeltal follow SCB's Nyckeltalshandboken: values at the year's end, justerat eget kapital
as eget kapital plus obeskattade reserver less deferred tax at the bolagsskatt rate, and the
räntetäckningsgrad as rörelseresultat plus finansiella intäkter divided by finansiella
kostnader. Last year's are computed the same way from its closing balances and its
resultaträkning, for comparison over periods.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from ra.core.money import Money, total

DEFERRED_TAX_ASSET = 1370  # Uppskjuten skattefordran: a change moves no cash


class CashFlowError(ValueError):
    """The statement does not reconcile with the change in likvida medel."""


def _in(account: int, low: int, high: int) -> bool:
    return low <= account <= high


def _change(opening: Mapping[int, Money], closing: Mapping[int, Money], account: int) -> Money:
    return closing.get(account, Money.zero()) - opening.get(account, Money.zero())


@dataclass(frozen=True)
class CashFlow:
    """The kassaflödesanalys; every amount is an inflow when positive."""

    result: Money
    depreciation: Money
    reserves: Money
    inventory: Money
    receivables: Money
    other_receivables: Money
    payables: Money
    other_liabilities: Money
    investing: Money
    equity: Money
    borrowing: Money
    cash_opening: Money
    cash_closing: Money

    @property
    def before_working_capital(self) -> Money:
        """Kassaflöde före förändring av rörelsekapital."""
        return self.result + self.depreciation + self.reserves

    @property
    def working_capital(self) -> Money:
        return total([self.inventory, self.receivables, self.other_receivables,
                      self.payables, self.other_liabilities])

    @property
    def operating(self) -> Money:
        """Kassaflöde från den löpande verksamheten."""
        return self.before_working_capital + self.working_capital

    @property
    def financing(self) -> Money:
        return self.equity + self.borrowing

    @property
    def net(self) -> Money:
        """Årets kassaflöde."""
        return self.operating + self.investing + self.financing


def cash_flow(opening: Mapping[int, Money], closing: Mapping[int, Money],
              year_result: Money) -> CashFlow:
    """The kassaflödesanalys between two sets of balances, debet positive, with the year's
    result (a profit positive). ``opening`` holds no result accounts."""
    buckets: dict[str, list[Money]] = {k: [] for k in (
        "depreciation", "investing", "reserves", "inventory", "receivables",
        "other_receivables", "payables", "other_liabilities", "equity", "borrowing", "cash")}
    for account in sorted(set(opening) | set(closing)):
        if account >= 3000 or account == 2099:
            continue
        flow = -_change(opening, closing, account)  # a growing asset uses cash
        if account == DEFERRED_TAX_ASSET:
            buckets["reserves"].append(flow)
        elif _in(account, 1000, 1399):
            buckets["depreciation" if account % 10 == 9 else "investing"].append(flow)
        elif _in(account, 1400, 1499):
            buckets["inventory"].append(flow)
        elif _in(account, 1500, 1599):
            buckets["receivables"].append(flow)
        elif _in(account, 1600, 1899):
            buckets["other_receivables"].append(flow)
        elif _in(account, 1900, 1999):
            buckets["cash"].append(-flow)
        elif _in(account, 2000, 2098):
            buckets["equity"].append(flow)
        elif _in(account, 2100, 2199):
            buckets["reserves"].append(flow)
        elif _in(account, 2300, 2399):
            buckets["borrowing"].append(flow)
        elif account == 2440:
            buckets["payables"].append(flow)
        else:
            buckets["other_liabilities"].append(flow)
    cash_open = total([opening.get(n, Money.zero()) for n in opening if _in(n, 1900, 1999)])
    cash_close = total([closing.get(n, Money.zero()) for n in closing if _in(n, 1900, 1999)])
    statement = CashFlow(
        year_result, total(buckets["depreciation"]), total(buckets["reserves"]),
        total(buckets["inventory"]), total(buckets["receivables"]),
        total(buckets["other_receivables"]), total(buckets["payables"]),
        total(buckets["other_liabilities"]), total(buckets["investing"]),
        total(buckets["equity"]), total(buckets["borrowing"]), cash_open, cash_close)
    if statement.net != cash_close - cash_open:
        raise CashFlowError(f"Årets kassaflöde {statement.net} is not the change in likvida "
                            f"medel {cash_close - cash_open}")
    return statement


# --- Nyckeltal (SCB, Nyckeltalshandboken) --------------------------------------------------

def _sum(balances: Mapping[int, Money], low: int, high: int) -> Money:
    return total([m for n, m in balances.items() if _in(n, low, high)])


@dataclass(frozen=True)
class KeyFigures:
    """Nyckeltal in procent, exact, and the räntetäckningsgrad in times (None without
    finansiella kostnader); the caller rounds for display."""

    kassalikviditet: Fraction
    soliditet: Fraction
    rorelsemarginal: Fraction
    avkastning_totalt_kapital: Fraction
    skuldsattningsgrad: Fraction
    rantetackningsgrad: Fraction | None = None


@dataclass(frozen=True)
class YearResult:
    """The resultaträkning figures the nyckeltal use, in öre, income positive."""

    revenue: Money
    operating: Money
    financial_income: Money
    financial_costs: Money


def year_result(closing: Mapping[int, Money]) -> YearResult:
    """The year's figures from the result accounts: nettoomsättning 3000-3799, rörelseresultat
    3000-7999, finansiella intäkter 8000-8399 and finansiella kostnader 8400-8499."""
    return YearResult(-_sum(closing, 3000, 3799), -_sum(closing, 3000, 7999),
                      -_sum(closing, 8000, 8399), _sum(closing, 8400, 8499))


def key_figures(closing: Mapping[int, Money], tax_rate: Fraction,
                result: YearResult | None = None) -> KeyFigures:
    """Nyckeltal from the balances at the year's end, debet positive. ``tax_rate`` is the
    bolagsskatt in procent, for the deferred tax in the obeskattade reserver. The year's
    figures come from the result accounts in ``closing`` unless ``result`` is given, as for
    last year, whose result accounts are already closed."""
    year = result if result is not None else year_result(closing)
    total_assets = Fraction(_sum(closing, 1000, 1999).ore)
    if total_assets <= 0:
        raise ValueError("The balansomslutning must be positive")
    equity = Fraction(-(_sum(closing, 2000, 2099) + _sum(closing, 3000, 8999)).ore)
    reserves = Fraction(-_sum(closing, 2100, 2199).ore)
    deferred = reserves * tax_rate / 100
    adjusted = equity + reserves - deferred
    current_liabilities = Fraction(-_sum(closing, 2400, 2999).ore)
    liabilities = Fraction(-_sum(closing, 2200, 2999).ore) + deferred
    quick_assets = Fraction(_sum(closing, 1500, 1999).ore)
    operating = Fraction(year.operating.ore)
    earned = operating + year.financial_income.ore

    def share(part: Fraction, whole: Fraction) -> Fraction:
        return part * 100 / whole if whole else Fraction(0)

    return KeyFigures(
        kassalikviditet=share(quick_assets, current_liabilities),
        soliditet=share(adjusted, total_assets),
        rorelsemarginal=share(operating, Fraction(year.revenue.ore)),
        avkastning_totalt_kapital=share(earned, total_assets),
        skuldsattningsgrad=share(liabilities, adjusted),
        rantetackningsgrad=(earned / year.financial_costs.ore if year.financial_costs.ore
                            else None))

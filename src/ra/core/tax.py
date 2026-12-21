"""Bolagsskatt: from the booked result to the beskattningsbar inkomst and the skatt.

The steps follow Inkomstdeklaration 2, part INK2S (Skattemässiga justeringar):
the booked result before skatt, plus bokförda kostnader som inte ska dras av
(4.3), minus bokförda intäkter som inte ska tas upp (4.5), plus intäkter som ska
tas upp men inte är bokförda, such as the schablonintäkt on periodiseringsfonder
(4.6 a), gives the överskott (4.15) or underskott (4.16). Skatten på årets resultat
is itself a booked cost that may not be deducted (4.3 a), so the överskott is the
same whether it is computed before or after the skatt is booked.

Rules, each checked against the source in docs/METHODOLOGY.md section 5:
* the beskattningsbar inkomst of a juridisk person is the överskott, minus allmänna
  avdrag, rounded down to whole tiotal kronor (inkomstskattelag 1 kap. 7 §);
* the statlig inkomstskatt is a dated percentage of it (65 kap. 10 §, 20,6 procent);
* avsättning till periodiseringsfond is at most a dated percentage of the överskott
  before the avdrag (30 kap. 5 §, 25 procent for a juridisk person);
* the schablonintäkt is the funds held at the start of the beskattningsår times the
  statslåneränta at the end of November the year before the year in which the
  beskattningsår ends, at least 0,5 procent (30 kap. 6 a §).

Amounts in the deklaration are whole kronor; the app keeps them in öre and rounds
only where a rule says how.
"""

from dataclasses import dataclass
from fractions import Fraction

from ra.core.money import Money

TIOTAL_ORE = 1000  # ten kronor
KRONA_ORE = 100


class TaxError(ValueError):
    """An amount or rate the tax calculation cannot use."""


@dataclass(frozen=True)
class TaxAdjustments:
    """The skattemässiga justeringar of one beskattningsår, each as a positive amount.

    ``non_deductible``: bokförda kostnader som inte ska dras av other than the skatt
    (INK2S 4.3 c), for example representation that is not deductible and kostnadsränta
    on the skattekonto. ``non_taxable``: bokförda intäkter som inte ska tas upp (4.5 c),
    for example intäktsränta on the skattekonto. ``standard_income``: the schablonintäkt
    on periodiseringsfonder (4.6 a). ``other_plus`` and ``other_minus``: andra
    skattemässiga justeringar (4.13).
    """

    non_deductible: Money = Money(0)
    non_taxable: Money = Money(0)
    standard_income: Money = Money(0)
    other_plus: Money = Money(0)
    other_minus: Money = Money(0)

    def __post_init__(self) -> None:
        for name in ("non_deductible", "non_taxable", "standard_income", "other_plus",
                     "other_minus"):
            if getattr(self, name).ore < 0:
                raise TaxError(f"{name} is entered as a positive amount")

    @property
    def net(self) -> Money:
        """What the justeringar add to the booked result before skatt."""
        return (self.non_deductible - self.non_taxable + self.standard_income
                + self.other_plus - self.other_minus)


def surplus(result_before_tax: Money, adjustments: TaxAdjustments) -> Money:
    """Överskott (positive) or underskott (negative) of näringsverksamheten: the booked
    result before skatt with the skattemässiga justeringar."""
    return result_before_tax + adjustments.net


def taxable_income(surplus_amount: Money) -> Money:
    """Beskattningsbar inkomst: the överskott rounded down to whole tiotal kronor, and
    zero for an underskott (no allmänna avdrag are modelled)."""
    if surplus_amount.ore <= 0:
        return Money(0)
    return Money(surplus_amount.ore // TIOTAL_ORE * TIOTAL_ORE)


def corporate_tax(taxable: Money, rate_percent: Fraction) -> Money:
    """Statlig inkomstskatt on the beskattningsbar inkomst. On whole tiotal kronor a rate
    with one decimal gives whole öre, so nothing is rounded."""
    if taxable.ore < 0:
        raise TaxError("The beskattningsbar inkomst cannot be negative")
    return taxable.percent(rate_percent)


def max_allocation(surplus_before_allocation: Money, max_percent: Fraction) -> Money:
    """The largest avsättning till periodiseringsfond, in whole kronor rounded down so
    that it never exceeds the share of the överskott before the avdrag."""
    if surplus_before_allocation.ore <= 0:
        return Money(0)
    exact = Fraction(surplus_before_allocation.ore) * max_percent / 100
    whole_kronor = int(exact) // KRONA_ORE * KRONA_ORE
    return Money(whole_kronor)


def standard_income(funds_at_start: Money, government_rate: Fraction,
                    floor_rate: Fraction) -> Money:
    """Schablonintäkt on periodiseringsfonder, rounded half up to whole öre."""
    if funds_at_start.ore < 0:
        raise TaxError("Periodiseringsfonder cannot be negative")
    return funds_at_start.percent(max(government_rate, floor_rate))


@dataclass(frozen=True)
class TaxComputation:
    """One year's bolagsskatt, from the result before the avsättning and the skatt."""

    result_before_allocation: Money
    adjustments: TaxAdjustments
    allocation: Money
    surplus: Money
    taxable_income: Money
    tax: Money

    @property
    def result_before_tax(self) -> Money:
        return self.result_before_allocation - self.allocation

    @property
    def net_result(self) -> Money:
        """Årets resultat once the avsättning and the skatt are booked."""
        return self.result_before_tax - self.tax


def compute(result_before_allocation: Money, adjustments: TaxAdjustments, allocation: Money,
            rate_percent: Fraction) -> TaxComputation:
    """Skatt for a year in which ``allocation`` is set aside to a periodiseringsfond."""
    if allocation.ore < 0:
        raise TaxError("An avsättning cannot be negative")
    surplus_amount = surplus(result_before_allocation - allocation, adjustments)
    taxable = taxable_income(surplus_amount)
    return TaxComputation(result_before_allocation, adjustments, allocation, surplus_amount,
                          taxable, corporate_tax(taxable, rate_percent))


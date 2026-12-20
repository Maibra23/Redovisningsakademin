"""Bokslutet from the learner's own books: a shorter year.

The learner books January, February and December in the simulator. Each month opens from
a reference, not from the learner's month before: February from January's reference
solution, December from the bokslut's råbalans minus December's reference bookings
(content/scenario_nordvik/december/manad.yaml). The learner's own books at the year end
are therefore the råbalans plus every month's deviation from its reference solution. What
the learner did not book, March to November and anything the months' openings add, is the
given part. A learner who booked every month right gets exactly the scenario's råbalans;
any mistake carries into the bokslut, and only there.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from ra.core.ledger import Journal, ledger, post
from ra.core.money import Money
from ra.simulator import evaluate
from ra.simulator.scenario import Month, Scenario

Balances = dict[int, Money]


def balances(journal: Journal) -> Balances:
    """Every account's utgående balans, debet positive; zero balances left out."""
    return {n: a.closing for n, a in ledger(journal).items() if a.closing.ore}


def reference_closing(scenario: Scenario, month: Month) -> Balances:
    """The month's books with every document and the bankavstämning booked right."""
    return balances(post(month.journal, evaluate.reconciliation_key(scenario, month).voucher))


@dataclass(frozen=True)
class MonthBooks:
    """One simulator month: its ingående balanser, the learner's utgående balanser and the
    reference solution's."""

    opening: Mapping[int, Money]
    learner: Mapping[int, Money]
    reference: Mapping[int, Money]


def _add(into: Balances, amounts: Mapping[int, Money], sign: int = 1) -> None:
    for account, amount in amounts.items():
        into[account] = into.get(account, Money.zero()) + (amount if sign > 0 else -amount)


def _nonzero(amounts: Mapping[int, Money]) -> Balances:
    return {n: m for n, m in sorted(amounts.items()) if m.ore}


@dataclass(frozen=True)
class YearStart:
    """The bokslut's ingående råbalans from the learner's own books: what the learner booked
    (from the first month's opening), what is given, and their sum."""

    own: Balances
    given: Balances
    raabalans: Balances


def year_start(raabalans: Mapping[int, Money], months: Sequence[MonthBooks]) -> YearStart:
    """The råbalans plus each month's deviation from its reference, split into the
    learner's own bookings and the given rest."""
    if not months:
        raise ValueError("No months")
    start: Balances = dict(raabalans)
    given: Balances = dict(raabalans)
    _add(given, months[0].opening, -1)
    for month in months:
        _add(start, month.learner)
        _add(start, month.reference, -1)
        _add(given, month.reference, -1)
        _add(given, month.opening)
    own = dict(start)
    _add(own, given, -1)
    return YearStart(_nonzero(own), _nonzero(given), _nonzero(start))

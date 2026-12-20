"""Bokslutet from the learner's own books: a shorter year.

The learner books January and February in the simulator. Each later month opens from the
month before's reference solution (content/scenario_nordvik/februari/manad.yaml), so the
learner's own books after the last month are that month's journal plus every earlier
month's deviation from its reference solution. The rest of the year, March to December,
is supplied as one summary: the bokslut scenario's råbalans minus the reference books
after the last month, for the same run seed. The bokslut then opens from the learner's
own books plus that summary. A learner who booked every month right gets exactly the
scenario's råbalans; any mistake carries into the bokslut, and only there.
"""

from collections.abc import Iterable, Mapping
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


def _add(into: Balances, amounts: Mapping[int, Money], sign: int = 1) -> None:
    for account, amount in amounts.items():
        into[account] = into.get(account, Money.zero()) + (amount if sign > 0 else -amount)


def _nonzero(amounts: Mapping[int, Money]) -> Balances:
    return {n: m for n, m in sorted(amounts.items()) if m.ore}


def own_closing(months: Iterable[tuple[Balances, Balances]]) -> Balances:
    """The learner's own books after the last month, from (learner, reference) closing
    balances per month in order: the last month's own balances plus the earlier months'
    deviations from their reference solutions."""
    pairs = list(months)
    if not pairs:
        raise ValueError("No months")
    result: Balances = dict(pairs[-1][0])
    for own, reference in pairs[:-1]:
        _add(result, own)
        _add(result, reference, -1)
    return _nonzero(result)


@dataclass(frozen=True)
class YearStart:
    """The bokslut's ingående råbalans from the learner's own books."""

    own: Balances
    rest_of_year: Balances
    raabalans: Balances


def year_start(raabalans: Mapping[int, Money], reference_last: Mapping[int, Money],
               own: Mapping[int, Money]) -> YearStart:
    """The supplied rest of the year (råbalans minus the reference books) and the råbalans
    the learner's own books give with it."""
    rest: Balances = dict(raabalans)
    _add(rest, reference_last, -1)
    start: Balances = dict(own)
    _add(start, rest)
    return YearStart(_nonzero(own), _nonzero(rest), _nonzero(start))

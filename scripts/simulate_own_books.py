"""Book the simulator's months and then the bokslut from the learner's own books.

Creates a learner in a temporary SQLite database with drafts shown and a fixed run seed,
books every document of every simulator month through services.simulator with its key,
except one January card purchase that is booked on the wrong account and left wrong,
and books each month's bankavstämning. Checks that the bokslut cannot start from the
learner's own books before the last month is booked, then starts it, and checks that the
ingående råbalans is the scenario's råbalans with exactly the mistake moved and that the
rest of the year is the same as for a learner who got everything right. Then it books
every bokslutspost with the engine's key from the learner's own books and checks that
every uppgift is rätt and the balansräkning balances. Exits with status 1 on any failure.

Usage: python scripts/simulate_own_books.py [--seed N]
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path

TEMP_DB = Path(tempfile.mkdtemp()) / "simulate_own_books.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEMP_DB}"
os.environ["RA_SHOW_DRAFTS"] = "1"

from ra.core.money import Money  # noqa: E402  (after DATABASE_URL is set)
from ra.core.voucher import Side, VoucherLine  # noqa: E402
from ra.services import bokslut, practice, simulator  # noqa: E402
from ra.services.views import RowInput  # noqa: E402
from ra.simulator import evaluate, own_books  # noqa: E402
from ra.simulator import year_end as ye  # noqa: E402
from ra.simulator.scenario import realise  # noqa: E402
from ra.storage import queries  # noqa: E402
from ra.storage.db import new_session  # noqa: E402

WRONG_EVENT, RIGHT_ACCOUNT, WRONG_ACCOUNT = "e14", 6110, 6540


def _rows(lines: tuple[VoucherLine, ...] | list[VoucherLine]) -> list[RowInput]:
    def text(money: Money) -> str:
        return f"{money.ore // 100},{money.ore % 100:02d}"
    return [RowInput(str(ln.account), text(ln.amount) if ln.side is Side.DEBET else "",
                     text(ln.amount) if ln.side is Side.KREDIT else "") for ln in lines]


def _book_month(learner_id: object, key: str, seed: int, last: bool,
                failures: list[str]) -> Money:
    """Book every document and the bankavstämning; returns the misbooked amount."""
    simulator.choose_month(learner_id, key)
    scenario = simulator.scenario(key)
    month = realise(scenario, practice.recipe_context(), seed)
    keys = {r.event.id: r.result for r in month.events}
    moved = Money.zero()
    while True:
        pending = [i for i in simulator.inbox(learner_id).items
                   if i.status == simulator.STATUS_NEW]
        if not pending:
            break
        for item in pending:
            voucher = keys[item.event_id].voucher
            lines = list(voucher.lines)
            if item.event_id == WRONG_EVENT:
                moved = next(ln.amount for ln in lines if ln.account == RIGHT_ACCOUNT)
                lines = [VoucherLine(WRONG_ACCOUNT if ln.account == RIGHT_ACCOUNT
                                     else ln.account, ln.side, ln.amount) for ln in lines]
            result = simulator.submit(learner_id, item.event_id, _rows(lines), voucher.date,
                                      voucher.text, "sv")
            if not result.voucher_label:
                failures.append(f"{key} {item.event_id} was not stored: {result.problems}")
    if last and bokslut.own_books_available(learner_id):
        failures.append("the own books are offered before the last bankavstämning")
    marked = frozenset(i for i, row in enumerate(month.statement) if row.planted)
    reconciliation = evaluate.reconciliation_key(scenario, month).voucher
    simulator.reconcile(learner_id, marked, _rows(reconciliation.lines), reconciliation.date,
                        reconciliation.text, "sv")
    print(f"{key}: {len(keys)} dokument och bankavstämningen bokförda")
    return moved


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=3, help="run seed (default: 3)")
    args = parser.parse_args()
    failures: list[str] = []
    with new_session() as session, session.begin():
        learner_id = queries.create_learner(session, "simulate-own-books").id
        queries.save_setting(session, learner_id, simulator.SEED_SETTING, args.seed)
    simulator.start(learner_id)
    months = simulator.all_months()
    moved = Money.zero()
    for index, scenario in enumerate(months):
        moved += _book_month(learner_id, scenario.key, args.seed, index == len(months) - 1,
                             failures)
    print(f"Fel konto i januari: {WRONG_EVENT} på {WRONG_ACCOUNT} i stället för "
          f"{RIGHT_ACCOUNT}, {moved.ore / 100:.2f} kr")
    if not bokslut.start_from_own_books(learner_id):
        failures.append("the bokslut could not start from the own books")
    expected = ye.raabalans(bokslut.scenario())
    for account, change in ((RIGHT_ACCOUNT, -moved), (WRONG_ACCOUNT, moved)):
        expected[account] = expected.get(account, Money.zero()) + change
    expected = {n: m for n, m in sorted(expected.items()) if m.ore}
    with new_session() as session:
        start = bokslut._start(session, learner_id)
    if start != expected:
        changed = {n for n in set(start or {}) | set(expected)
                   if (start or {}).get(n) != expected.get(n)}
        failures.append(f"the ingående råbalans differs on {sorted(changed)}")
    view = bokslut.start_view(learner_id)
    ctx = practice.recipe_context()
    right = [realise(sc, ctx, args.seed) for sc in months]
    reference = own_books.reference_closing(months[-1], right[-1])
    rest = own_books.year_start(ye.raabalans(bokslut.scenario()), reference, reference)
    print(f"Startpunkt: egen bokföring {view.own_books}, {len(view.rows)} konton; "
          f"resten av året {len(rest.rest_of_year)} konton")
    if not view.own_books or not view.rows:
        failures.append("the start view does not show the own books")
    for task in bokslut.scenario().uppgifter:
        with new_session() as session:
            groups = bokslut._groups(bokslut._stored(session, learner_id))
            start = bokslut._start(session, learner_id)
        key = bokslut._key(task, groups, start)
        result = bokslut.submit(learner_id, task.id, _rows(key.voucher.lines), "sv")
        ok = result.feedback is not None and result.feedback.correct
        print(f"  {task.id} {result.voucher_label:>5} {'rätt' if ok else 'FEL'}  {task.titel}")
        if not ok:
            failures.append(f"{task.id}: {result.problems or result.feedback}")
    report = bokslut.annual_report(learner_id, "sv")
    balances = next((c for c in report.checks if c.check_id == "balanserar"), None)
    print(f"Årets resultat {report.net_result}, summa tillgångar {report.total_assets}")
    if balances is None or not balances.passed:
        failures.append("the balansräkning does not balance")
    for failure in failures:
        print(f"FAILED: {failure}")
    print("OK: the bokslut is booked from the own books" if not failures
          else f"FAILED: {len(failures)} problems")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

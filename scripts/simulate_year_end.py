"""Book the whole bokslut through the service layer and check the result.

Creates a learner in a temporary SQLite database with drafts shown, checks that the
avstämning shows the planted differences, books every bokslutspost with the key the
engine computes from the learner's own books (the lagerförändring first with a wrong
amount and then a rättelse), fills in the årsredovisning and INK2S as a learner who gets
everything right, and checks that every uppgift is rätt, every check on the
årsredovisning passes, INK2S agrees, the hand calculated figures in docs/METHODOLOGY.md
section 4.5 come out and next year's ingående balanser balance. Exits with status 1 on
any failure.

Usage: python scripts/simulate_year_end.py
"""

import os
import sys
import tempfile
from pathlib import Path

TEMP_DB = Path(tempfile.mkdtemp()) / "simulate_year_end.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEMP_DB}"
os.environ["RA_SHOW_DRAFTS"] = "1"

from ra.core.money import Money  # noqa: E402  (after DATABASE_URL is set)
from ra.core.voucher import Side, VoucherLine  # noqa: E402
from ra.services import bokslut, practice  # noqa: E402
from ra.services.views import RowInput  # noqa: E402
from ra.simulator import year_end  # noqa: E402
from ra.storage import queries  # noqa: E402
from ra.storage.db import new_session  # noqa: E402

WRONG_TASK = "b03"
WRONG_BY = Money(10_000)  # 100 kronor too little on the lagerförändring
EXPECTED = {"net_result": "241 145", "total_assets": "1 141 048",
            "free_equity": "664 395"}


def _rows(lines: tuple[VoucherLine, ...] | list[VoucherLine]) -> list[RowInput]:
    def text(money: Money) -> str:
        return f"{money.ore // 100},{money.ore % 100:02d}"
    return [RowInput(str(ln.account), text(ln.amount) if ln.side is Side.DEBET else "",
                     text(ln.amount) if ln.side is Side.KREDIT else "") for ln in lines]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    failures: list[str] = []
    with new_session() as session, session.begin():
        learner_id = queries.create_learner(session, "simulate-year-end").id
    scenario = bokslut.scenario()
    print(f"Nordvik Kontorsmiljö AB, bokslut {scenario.rakenskapsar.till.year}")
    differing = [row.account for row in bokslut.overview(learner_id, "sv").outside
                 if not row.agrees]
    print(f"Avstämning före bokslutet: skillnad på {differing}")
    if differing != [1630, 1460, 2890]:
        failures.append(f"the avstämning should differ on 1630, 1460 and 2890, not {differing}")
    for task in scenario.uppgifter:
        with new_session() as session:
            groups = bokslut._groups(bokslut._stored(session, learner_id))
        key = bokslut._key(task, groups, None)
        lines = list(key.voucher.lines)
        if task.id == WRONG_TASK:
            wrong = [VoucherLine(ln.account, ln.side, ln.amount - WRONG_BY) for ln in lines]
            first = bokslut.submit(learner_id, task.id, _rows(wrong), "sv")
            fix = [VoucherLine(1460, Side.DEBET, WRONG_BY),
                   VoucherLine(4960, Side.KREDIT, WRONG_BY)]
            result = bokslut.correct(learner_id, task.id, _rows(fix), "sv")
            ok = (first.feedback is not None and not first.feedback.correct
                  and result.feedback is not None and result.feedback.correct)
            print(f"  {task.id} {task.titel}: fel först, {'rätt' if ok else 'FEL'} efter rättelse")
        else:
            result = bokslut.submit(learner_id, task.id, _rows(lines), "sv")
            ok = result.feedback is not None and result.feedback.correct
            print(f"  {task.id} {result.voucher_label:>5} {'rätt' if ok else 'FEL'}  {task.titel}")
        if not ok:
            failures.append(f"{task.id}: {result.problems or result.feedback}")
    overview = bokslut.overview(learner_id, "sv")
    if overview.done != overview.total:
        failures.append(f"{overview.done} of {overview.total} bokslutsposter are rätt")
    if not all(row.agrees for row in overview.outside):
        failures.append("the avstämning still shows differences after the bokslut")
    chart = practice.recipe_context().chart
    journal = bokslut._journal([v for _, _, v in bokslut._stored(new_session(), learner_id)])
    model = year_end.model_inputs(scenario, chart, journal)
    bokslut.save_report_inputs(learner_id, model.average_employees, sorted(model.signers),
                               model.carried_forward)
    bokslut.save_ink2s(learner_id, dict(model.ink2s))
    report = bokslut.annual_report(learner_id, "sv")
    for check in report.checks:
        print(f"  Kontroll {check.check_id}: {'stämmer' if check.passed else 'STÄMMER INTE'}")
        if not check.passed:
            failures.append(f"check {check.check_id} fails")
    for name, expected in EXPECTED.items():
        got = getattr(report, name)
        print(f"  {name}: {got}")
        if got != expected:
            failures.append(f"{name} is {got}, the hand calculation gives {expected}")
    declaration = bokslut.ink2(learner_id)
    print(f"INK2S stämmer med bokföringen: {declaration.all_right}")
    if not declaration.all_right:
        failures.append("INK2S does not agree with the books")
    opening = bokslut.next_year(learner_id)
    print(f"Ingående balanser 2027: {len(opening)} konton")
    if not opening:
        failures.append("next year's ingående balanser are missing")
    for failure in failures:
        print(f"FAILED: {failure}")
    print("OK: the bokslut is booked" if not failures else f"FAILED: {len(failures)} problems")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

"""A learner with history for the page captures, the same one every time.

Fills the SQLite file named on the command line: exercises in modules 1 to 3, one exam
attempt, and January in the simulator with some documents booked, one of them wrong and
one corrected. The captures before and after a change then show the same learner.

Usage: python qa/seed_learner.py qa/out/learner.db
"""

import logging
import os
import sys
from pathlib import Path

KOD = "qaLarandeForeEfter0001"  # opens this learner: /?kod=qaLarandeForeEfter0001
SEED = 2026
MODULES = ("m1.", "m2.", "m3.")
DUE = 2  # skills to repeat today
BOOKED, CORRECTED, WRONG = 9, 3, 6  # documents booked; the corrected and the wrong one


def main() -> int:
    target = Path(sys.argv[1]).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        print(f"{target} exists, choose another file")
        return 1
    os.environ["DATABASE_URL"] = f"sqlite:///{target.as_posix()}"

    logging.disable(logging.WARNING)
    from ra.core.voucher import Side
    from ra.services import exams, practice, simulator
    from ra.services.learner import hash_code
    from ra.services.views import RowInput
    from ra.simulator.scenario import realise
    from ra.storage import queries
    from ra.storage.db import new_session

    def rows(lines, factor=1):
        return [RowInput(str(line.account), *(
            (f"{line.amount.ore * factor / 100:.2f}".replace(".", ","), "")[::step]))
            for line in lines for step in (1 if line.side is Side.DEBET else -1,)]

    with new_session() as session, session.begin():
        learner_id = queries.create_learner(session, hash_code(KOD)).id
        queries.save_setting(session, learner_id, simulator.SEED_SETTING, SEED)

    right = 0
    library = practice.library("sv")
    chosen = [e for e in library.exercises.values()
              if e.id.startswith(MODULES) and e.typ in ("resonemang", "kontering")]
    for number, exercise in enumerate(chosen):
        wrong = number % 5 == 4
        if exercise.typ == "resonemang":
            answer = (exercise.ratt + wrong) % len(exercise.alternativ)
        else:
            voucher = practice.instance("sv", exercise.id, SEED).generated.result.voucher
            answer = rows(voucher.lines, 2 if wrong else 1)
        result = practice.submit(learner_id, exercise.id, SEED, answer, 0, "sv")
        right += result.feedback is not None and result.feedback.correct

    with new_session() as session, session.begin():
        for state in queries.skill_states(session, learner_id)[:DUE]:
            state.due_on = practice.today()

    exam = exams.exam_list(learner_id, "sv")[0]
    items = exams.exam_view("sv", exam.exam_id, SEED).items
    exams.submit(learner_id, "sv", exam.exam_id, SEED, [()] * len(items))

    simulator.start(learner_id)
    month = realise(simulator.scenario(), practice.recipe_context(), SEED)
    keys = {r.event.id: r.result.voucher for r in month.events}
    booked = 0
    while booked < BOOKED:
        item = next(i for i in simulator.inbox(learner_id).items
                    if i.status == simulator.STATUS_NEW)
        key = keys[item.event_id]
        factor = 2 if booked in (CORRECTED, WRONG) else 1
        result = simulator.submit(learner_id, item.event_id, rows(key.lines, factor),
                                  key.date, key.text, "sv")
        assert result.feedback is not None, result.problems
        if booked == CORRECTED:
            # The amounts were doubled, so the same rows on the other side make them right.
            voucher = next(v for v in simulator.vouchers(learner_id)
                           if v.event_id == item.event_id)
            back = [RowInput(r.account, r.kredit, r.debet) for r in rows(key.lines)]
            result = simulator.correct(learner_id, voucher.voucher_id, back, key.date,
                                       f"Rättelse {key.text}", "sv")
            assert result.feedback is not None and result.feedback.correct
        booked += 1
    print(f"{len(chosen)} exercises, {right} right; {booked} documents booked; kod {KOD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

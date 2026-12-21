"""Basic reads and writes. No business rules; callers own the transaction."""

import uuid
from collections.abc import Collection, Sequence
from datetime import date, datetime
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ra.storage.models import (
    Attempt,
    ExamAnswer,
    ExamResult,
    Learner,
    LlmUsage,
    SimVoucher,
    SimVoucherLine,
    SkillState,
    utc_now,
)


def find_learner_by_hash(session: Session, code_hash: str) -> Learner | None:
    return session.scalar(select(Learner).where(Learner.code_hash == code_hash))


def get_learner(session: Session, learner_id: uuid.UUID) -> Learner | None:
    return session.get(Learner, learner_id)


def create_learner(session: Session, code_hash: str) -> Learner:
    learner = Learner(code_hash=code_hash)
    session.add(learner)
    session.flush()
    return learner


def touch_learner(session: Session, learner_id: uuid.UUID) -> None:
    """Set last_seen_at to now."""
    learner = session.get(Learner, learner_id)
    if learner is not None:
        learner.last_seen_at = utc_now()


def count_learners(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Learner)) or 0


def inactive_learners(session: Session, seen_before: datetime) -> list[uuid.UUID]:
    """Learners not seen since ``seen_before``."""
    return list(session.scalars(select(Learner.id).where(Learner.last_seen_at < seen_before)))


def delete_sim_vouchers(session: Session, learner_id: uuid.UUID) -> None:
    """Remove every simulator verifikation and its lines for one learner."""
    voucher_ids = select(SimVoucher.id).where(SimVoucher.learner_id == learner_id)
    session.execute(delete(SimVoucherLine).where(SimVoucherLine.voucher_id.in_(voucher_ids)))
    session.execute(delete(SimVoucher).where(SimVoucher.learner_id == learner_id))


def delete_learner(session: Session, learner_id: uuid.UUID) -> None:
    """Remove the learner and every row that belongs to it.

    Child rows are deleted explicitly because SQLite ignores ON DELETE
    CASCADE unless foreign keys are switched on per connection.
    """
    delete_sim_vouchers(session, learner_id)
    results = select(ExamResult.id).where(ExamResult.learner_id == learner_id)
    session.execute(delete(ExamAnswer).where(ExamAnswer.exam_result_id.in_(results)))
    for table in (Attempt, SkillState, ExamResult):
        session.execute(delete(table).where(table.learner_id == learner_id))
    session.execute(delete(Learner).where(Learner.id == learner_id))


def get_skill_state(session: Session, learner_id: uuid.UUID, skill_id: str) -> SkillState | None:
    return session.get(SkillState, (learner_id, skill_id))


def skill_states(session: Session, learner_id: uuid.UUID) -> list[SkillState]:
    return list(session.scalars(select(SkillState).where(SkillState.learner_id == learner_id)))


def save_skill_state(session: Session, learner_id: uuid.UUID, skill_id: str,
                     values: dict[str, Any]) -> None:
    """Insert or overwrite the skill_state row with ``values``."""
    row = session.get(SkillState, (learner_id, skill_id))
    if row is None:
        session.add(SkillState(learner_id=learner_id, skill_id=skill_id, **values))
        return
    for column, value in values.items():
        setattr(row, column, value)


def add_attempt(session: Session, values: dict[str, Any]) -> None:
    session.add(Attempt(**values))


def count_attempts(session: Session, learner_id: uuid.UUID, item_id: str, seed: int) -> int:
    """Earlier attempts on one exercise instance (same exercise and seed)."""
    return session.scalar(
        select(func.count()).select_from(Attempt).where(
            Attempt.learner_id == learner_id, Attempt.item_id == item_id, Attempt.seed == seed)
    ) or 0


def total_xp(session: Session, learner_id: uuid.UUID) -> int:
    return session.scalar(
        select(func.coalesce(func.sum(Attempt.xp), 0)).where(Attempt.learner_id == learner_id)
    ) or 0


def save_streak(session: Session, learner_id: uuid.UUID, current: int, longest: int,
                last_active_on: date | None) -> None:
    learner = session.get(Learner, learner_id)
    if learner is not None:
        learner.streak_current = current
        learner.streak_longest = longest
        learner.last_active_on = last_active_on


def attempted_items(session: Session, learner_id: uuid.UUID, skill_id: str) -> set[str]:
    """Exercise ids the learner has attempted for one skill."""
    return set(session.scalars(select(Attempt.item_id).distinct().where(
        Attempt.learner_id == learner_id, Attempt.skill_id == skill_id)))


def count_correct_since(session: Session, learner_id: uuid.UUID, item_id: str,
                        since: datetime) -> int:
    return session.scalar(
        select(func.count()).select_from(Attempt).where(
            Attempt.learner_id == learner_id, Attempt.item_id == item_id,
            Attempt.is_correct.is_(True), Attempt.created_at >= since)
    ) or 0


def correct_items(session: Session, learner_id: uuid.UUID, item_ids: list[str]) -> set[str]:
    """Those of ``item_ids`` the learner has answered correctly at least once."""
    if not item_ids:
        return set()
    return set(session.scalars(select(Attempt.item_id).distinct().where(
        Attempt.learner_id == learner_id, Attempt.item_id.in_(item_ids),
        Attempt.is_correct.is_(True))))


def first_attempts(session: Session, learner_id: uuid.UUID, context: str, seed: int,
                   item_ids: Collection[str] | None = None) -> list[tuple[str, bool]]:
    """(skill, right) of every first attempt in one context and run, optionally only for
    the given items."""
    query = select(Attempt.skill_id, Attempt.is_correct).where(
        Attempt.learner_id == learner_id, Attempt.context == context,
        Attempt.seed == seed, Attempt.attempt_no == 1)
    if item_ids is not None:
        query = query.where(Attempt.item_id.in_(list(item_ids)))
    return [(row.skill_id, row.is_correct) for row in session.execute(query)]


def learner_settings(session: Session, learner_id: uuid.UUID) -> dict[str, Any]:
    learner = session.get(Learner, learner_id)
    return dict(learner.settings or {}) if learner is not None else {}


def save_setting(session: Session, learner_id: uuid.UUID, key: str, value: Any) -> None:
    """Set one key in the learner's settings (a new dict, so the JSON column is saved)."""
    learner = session.get(Learner, learner_id)
    if learner is not None:
        learner.settings = {**(learner.settings or {}), key: value}


def sim_seeds(session: Session, learner_id: uuid.UUID) -> set[int]:
    """Seeds of every simulator run the learner has booked in."""
    return set(session.scalars(select(SimVoucher.sim_seed).distinct().where(
        SimVoucher.learner_id == learner_id)))


def sim_vouchers(session: Session, learner_id: uuid.UUID,
                 sim_seed: int) -> list[tuple[SimVoucher, list[SimVoucherLine]]]:
    """The run's verifikationer in the order they were stored, each with its lines."""
    vouchers = list(session.scalars(select(SimVoucher).where(
        SimVoucher.learner_id == learner_id, SimVoucher.sim_seed == sim_seed
    ).order_by(SimVoucher.id)))
    lines: dict[int, list[SimVoucherLine]] = {v.id: [] for v in vouchers}
    if vouchers:
        for line in session.scalars(select(SimVoucherLine).where(
                SimVoucherLine.voucher_id.in_(list(lines))).order_by(SimVoucherLine.id)):
            lines[line.voucher_id].append(line)
    return [(v, lines[v.id]) for v in vouchers]


def add_sim_voucher(session: Session, values: dict[str, Any],
                    lines: list[dict[str, Any]]) -> SimVoucher:
    """Insert a verifikation and its lines. Stored verifikationer are never changed."""
    voucher = SimVoucher(**values)
    session.add(voucher)
    session.flush()
    session.add_all(SimVoucherLine(voucher_id=voucher.id, **line) for line in lines)
    return voucher


def llm_calls_on(session: Session, day: date) -> int:
    usage = session.get(LlmUsage, day)
    return usage.calls if usage else 0


def add_llm_call(session: Session, day: date) -> None:
    usage = session.get(LlmUsage, day, with_for_update=True)
    if usage is None:
        session.add(LlmUsage(day=day, calls=1))
    else:
        usage.calls += 1


def exam_results(session: Session, learner_id: uuid.UUID) -> list[ExamResult]:
    """Every stored exam result of the learner, oldest first."""
    return list(session.scalars(select(ExamResult).where(
        ExamResult.learner_id == learner_id).order_by(ExamResult.created_at, ExamResult.id)))


def has_exam_result(session: Session, learner_id: uuid.UUID, exam_id: str, seed: int) -> bool:
    return session.scalar(select(func.count()).select_from(ExamResult).where(
        ExamResult.learner_id == learner_id, ExamResult.exam_id == exam_id,
        ExamResult.seed == seed)) > 0


def add_exam_result(session: Session, values: dict[str, Any],
                    answers: Sequence[dict[str, Any]] = ()) -> None:
    """Store an exam result and the answer to each of its items, in item order."""
    result = ExamResult(**values)
    session.add(result)
    session.flush()
    session.add_all(ExamAnswer(exam_result_id=result.id, item_no=number, answer=answer)
                    for number, answer in enumerate(answers, start=1))


def exam_result(session: Session, learner_id: uuid.UUID, result_id: int) -> ExamResult | None:
    """One of the learner's exam results, or None when it is not theirs."""
    return session.scalar(select(ExamResult).where(
        ExamResult.id == result_id, ExamResult.learner_id == learner_id))


def exam_answers(session: Session, result_id: int) -> list[dict[str, Any]]:
    """The stored answers of one exam result, in item order."""
    return list(session.scalars(select(ExamAnswer.answer).where(
        ExamAnswer.exam_result_id == result_id).order_by(ExamAnswer.item_no)))


def reviewable_results(session: Session, learner_id: uuid.UUID) -> set[int]:
    """Ids of the learner's exam results that have stored answers."""
    return set(session.scalars(select(ExamAnswer.exam_result_id).distinct().join(
        ExamResult, ExamResult.id == ExamAnswer.exam_result_id).where(
        ExamResult.learner_id == learner_id)))


def attempt_outcomes(session: Session,
                     context: str | None = None) -> list[tuple[str, bool, list[str]]]:
    """(item, right, error codes) of every stored attempt, optionally in one context.

    No learner column is read, so callers can only aggregate per item.
    """
    query = select(Attempt.item_id, Attempt.is_correct, Attempt.error_codes)
    if context is not None:
        query = query.where(Attempt.context == context)
    return [(row.item_id, row.is_correct, list(row.error_codes or ()))
            for row in session.execute(query)]


def attempts_since(session: Session, learner_id: uuid.UUID,
                   since: datetime) -> list[tuple[datetime, bool]]:
    """Time and result of every attempt from ``since``, oldest first."""
    rows = session.execute(select(Attempt.created_at, Attempt.is_correct).where(
        Attempt.learner_id == learner_id, Attempt.created_at >= since
    ).order_by(Attempt.created_at))
    return [(created_at, is_correct) for created_at, is_correct in rows]


def last_attempt_by_skill(session: Session, learner_id: uuid.UUID) -> dict[str, datetime]:
    rows = session.execute(select(Attempt.skill_id, func.max(Attempt.created_at)).where(
        Attempt.learner_id == learner_id).group_by(Attempt.skill_id))
    return {skill_id: last for skill_id, last in rows}


def right_answers(session: Session, learner_id: uuid.UUID) -> set[tuple[str, str]]:
    """Item and skill of every right answer, any context."""
    rows = session.execute(select(Attempt.item_id, Attempt.skill_id).where(
        Attempt.learner_id == learner_id, Attempt.is_correct.is_(True)).distinct())
    return {(item_id, skill_id) for item_id, skill_id in rows}


def first_result(session: Session, learner_id: uuid.UUID, item_id: str, seed: int) -> bool | None:
    """Whether the first attempt on one instance was right; None before any attempt."""
    return session.scalar(select(Attempt.is_correct).where(
        Attempt.learner_id == learner_id, Attempt.item_id == item_id, Attempt.seed == seed
    ).order_by(Attempt.attempt_no, Attempt.id).limit(1))

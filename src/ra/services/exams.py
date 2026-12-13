"""Prov (methodology sections 2.4 and 2.9): the list, an exam in progress and its submission.

An exam is drawn by ``learning.exams`` from its seed, so the page keeps only
the exam id and the seed. Every item is graded at submission with the five part
feedback; the result is stored in exam_result and each item's answer in
exam_answer. A passed exam also counts as attempts for mastery (context prov),
in the same transaction. Submitting the same exam and seed again stores nothing
new. ``review`` rebuilds a stored attempt: the same seed gives the same items and
figures, and grading the stored answers again gives the five part feedback.
"""

import secrets
import uuid
from collections.abc import Mapping, Sequence
from typing import Any

from ra.learning import exams
from ra.learning.loader import natural_key
from ra.learning.schemas import Exam
from ra.services import practice
from ra.services.formatting import format_date
from ra.services.views import (
    AvstamningInput,
    ExamAttemptView,
    ExamItemResultView,
    ExamResultView,
    ExamSummaryView,
    ExamView,
    KedjaInput,
    RowInput,
)
from ra.storage import queries
from ra.storage.db import new_session

CONTEXT = "prov"
FINAL_EXAM = "prov.slutprov"
FINAL_BADGE = "Godkänt slutprov"
TEXT_LIMIT = 64  # typed text kept per field in a stored answer


class ExamError(LookupError):
    """Unknown exam, or answers that do not match its items."""


def _exam(lang: str, exam_id: str) -> Exam:
    exam = practice.library(lang).exams.get(exam_id)
    if exam is None:
        raise ExamError(f"Unknown exam {exam_id}")
    return exam


def _order(exam: Exam) -> tuple[int, tuple[tuple[int, int | str], ...]]:
    """Module exams in module order, the slutprov last."""
    return (exam.modul is None, natural_key(exam.modul or exam.id))


def exam_list(learner_id: uuid.UUID, lang: str) -> tuple[ExamSummaryView, ...]:
    with new_session() as session:
        results = queries.exam_results(session, learner_id)
    views = []
    for exam in sorted(practice.library(lang).exams.values(), key=_order):
        own = [r for r in results if r.exam_id == exam.id]
        best = max(own, key=lambda r: r.score, default=None)
        score = (exams.ExamScore(best.score, exam.antal, exam.godkant_procent)
                 if best is not None else None)
        views.append(ExamSummaryView(
            exam.id, exam.titel, exam.antal, exam.godkant_procent,
            score.correct if score else None, score.percent if score else None,
            any(r.passed for r in own), len(own)))
    return tuple(views)


def _items(lang: str, exam: Exam, seed: int) -> tuple[exams.ExamItem, ...]:
    return exams.draw(exam, practice.library(lang).exercises, seed)


def exam_view(lang: str, exam_id: str, seed: int) -> ExamView:
    exam = _exam(lang, exam_id)
    views = tuple(practice.exercise_view(lang, item.exercise_id, item.seed)
                  for item in _items(lang, exam, seed))
    return ExamView(exam.id, seed, exam.titel, exam.godkant_procent, views)


def start(lang: str, exam_id: str) -> ExamView:
    """A new exam with a new seed."""
    return exam_view(lang, exam_id, secrets.randbelow(exams.SEED_LIMIT))


def _text(value: Any) -> str:
    return value[:TEXT_LIMIT] if isinstance(value, str) else ""


def _row(row: RowInput) -> list[str]:
    return [_text(row.account), _text(row.debet), _text(row.kredit)]


def _rows(rows: Sequence[RowInput]) -> list[list[str]]:
    return [_row(row) for row in rows]


def encode(answer: practice.Answer) -> dict[str, Any]:
    """An answer as JSON for exam_answer; typed text (amounts, account search, a beräkning)
    is cut to TEXT_LIMIT characters."""
    if isinstance(answer, KedjaInput):
        return {"kedja": [_rows(step) for step in answer.steps]}
    if isinstance(answer, AvstamningInput):
        return {"markerade": sorted(answer.marked), "rader": _rows(answer.rows)}
    if isinstance(answer, str):
        return {"text": _text(answer)}
    if isinstance(answer, int) and not isinstance(answer, bool):
        return {"val": answer}
    if isinstance(answer, Mapping):
        # Items and groups come from the exercise's own lists, so they are kept whole.
        return {"grupper": {str(k): None if v is None else str(v) for k, v in answer.items()}}
    if isinstance(answer, Sequence):
        return {"rader": _rows([r for r in answer if isinstance(r, RowInput)])}
    return {}


def _decoded_rows(rows: Any) -> tuple[RowInput, ...]:
    return tuple(RowInput(r[0] or None, r[1], r[2]) for r in rows or ()
                 if isinstance(r, list) and len(r) == 3)


def decode(stored: Mapping[str, Any]) -> practice.Answer:
    """The answer as the grader takes it, from encode's JSON."""
    if "kedja" in stored:
        return KedjaInput(tuple(_decoded_rows(step) for step in stored["kedja"]))
    if "markerade" in stored:
        return AvstamningInput(frozenset(int(i) for i in stored["markerade"]),
                               _decoded_rows(stored.get("rader")))
    if "rader" in stored:
        return list(_decoded_rows(stored["rader"]))
    if "text" in stored:
        return str(stored["text"])
    if "val" in stored:
        return int(stored["val"])
    if "grupper" in stored:
        return {str(k): v for k, v in stored["grupper"].items()}
    return None


def _graded_items(lang: str, items: Sequence[exams.ExamItem],
                  answers: Sequence[practice.Answer]) -> list[practice.ItemGrade]:
    return [practice.grade_item(lang, item.exercise_id, item.seed, answer)
            for item, answer in zip(items, answers, strict=True)]


def _item_views(lang: str, items: Sequence[exams.ExamItem], answers: Sequence[practice.Answer],
                graded: Sequence[practice.ItemGrade]) -> tuple[ExamItemResultView, ...]:
    skills = practice.library(lang).skills
    return tuple(
        ExamItemResultView(number, g.grade.correct, g.feedback, g.problems,
                           practice.answer_lines(practice.instance(lang, item.exercise_id,
                                                                   item.seed), answer),
                           skill_id=g.exercise.kompetens,
                           skill_name=skills[g.exercise.kompetens].namn)
        for number, (item, answer, g) in enumerate(zip(items, answers, graded, strict=True),
                                                    start=1))


def submit(learner_id: uuid.UUID, lang: str, exam_id: str, seed: int,
           answers: Sequence[practice.Answer]) -> ExamResultView:
    """Grade every item, store the result with its answers and, when passed, the attempts;
    one transaction."""
    exam = _exam(lang, exam_id)
    items = _items(lang, exam, seed)
    if len(answers) != len(items):
        raise ExamError(f"{exam_id}: {len(answers)} answers for {len(items)} items")
    graded = _graded_items(lang, items, answers)
    score = exams.score(exam, (g.grade.correct for g in graded))
    with new_session() as session, session.begin():
        if not queries.has_exam_result(session, learner_id, exam.id, seed):
            queries.add_exam_result(session, {
                "learner_id": learner_id, "exam_id": exam.id, "seed": seed,
                "score": score.correct, "passed": score.passed},
                [encode(answer) for answer in answers])
            if score.passed:
                on_date = practice.today()
                for item, g in zip(items, graded, strict=True):
                    practice.record_graded(session, learner_id, g.exercise, item.seed, g.grade,
                                           0, CONTEXT, on_date)
    return ExamResultView(
        exam_id=exam.id, title=exam.titel, correct=score.correct, total=score.total,
        percent=score.percent, pass_percent=exam.godkant_procent, passed=score.passed,
        items=_item_views(lang, items, answers, graded),
        badge=FINAL_BADGE if score.passed and exam.id == FINAL_EXAM else None)


def attempts(learner_id: uuid.UUID, lang: str, exam_id: str) -> tuple[ExamAttemptView, ...]:
    """The learner's submitted attempts of one exam, newest first."""
    exam = _exam(lang, exam_id)
    with new_session() as session:
        results = [r for r in queries.exam_results(session, learner_id) if r.exam_id == exam.id]
        reviewable = queries.reviewable_results(session, learner_id)
    views = []
    for result in reversed(results):
        score = exams.ExamScore(result.score, exam.antal, exam.godkant_procent)
        views.append(ExamAttemptView(result.id, format_date(result.created_at.date(), lang),
                                     score.correct, score.total, score.percent, result.passed,
                                     result.id in reviewable))
    return tuple(views)


def review(learner_id: uuid.UUID, lang: str, result_id: int) -> ExamResultView:
    """A stored attempt with every item, the answer given and the five part feedback."""
    with new_session() as session:
        result = queries.exam_result(session, learner_id, result_id)
        if result is None:
            raise ExamError(f"Exam result {result_id} is not this learner's")
        stored = queries.exam_answers(session, result_id)
        exam_id, seed, taken_on = result.exam_id, result.seed, result.created_at.date()
        passed, correct = result.passed, result.score
    exam = _exam(lang, exam_id)
    items = _items(lang, exam, seed)
    if len(stored) != len(items):
        raise ExamError(f"Exam result {result_id} has no stored answers")
    answers = [decode(answer) for answer in stored]
    graded = _graded_items(lang, items, answers)
    score = exams.ExamScore(correct, exam.antal, exam.godkant_procent)
    return ExamResultView(
        exam_id=exam.id, title=exam.titel, correct=score.correct, total=score.total,
        percent=score.percent, pass_percent=exam.godkant_procent, passed=passed,
        items=_item_views(lang, items, answers, graded),
        badge=FINAL_BADGE if passed and exam.id == FINAL_EXAM else None,
        taken_on=format_date(taken_on, lang))

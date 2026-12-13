"""Placeringstest: draw the ten items, grade them and save the recommended lesson.

Only the recommended lesson is saved, in the learner's settings; no attempt is
stored, so the test changes neither mastery, XP nor the svit.
"""

import secrets
import uuid
from collections.abc import Sequence

from ra.learning import placement
from ra.learning.exams import SEED_LIMIT, ExamItem
from ra.learning.loader import natural_key
from ra.services import practice
from ra.services.views import ExamItemResultView, PlacementResultView, PlacementView
from ra.storage import queries
from ra.storage.db import new_session

START_SETTING = "startlektion"


class PlacementError(LookupError):
    """No placement test in the content, or answers that do not match its items."""


def _items(lang: str, seed: int) -> tuple[ExamItem, ...]:
    ids = practice.library(lang).placement
    if not ids:
        raise PlacementError("The content has no placeringstest")
    return placement.draw(ids, seed)


def available(lang: str) -> bool:
    return bool(practice.library(lang).placement)


def test_view(lang: str, seed: int) -> PlacementView:
    return PlacementView(seed, tuple(practice.exercise_view(lang, item.exercise_id, item.seed)
                                     for item in _items(lang, seed)))


def start(lang: str) -> PlacementView:
    """A new test with a new seed."""
    return test_view(lang, secrets.randbelow(SEED_LIMIT))


def _lesson_order(lang: str) -> tuple[str, ...]:
    return tuple(sorted(practice.library(lang).lessons, key=natural_key))


def _lesson_of(exercise_id: str) -> str:
    return exercise_id.rsplit(".", 1)[0]


def submit(learner_id: uuid.UUID, lang: str, seed: int,
           answers: Sequence[practice.Answer]) -> PlacementResultView:
    """Grade every item and save the recommended lesson; no attempt is stored."""
    items = _items(lang, seed)
    if len(answers) != len(items):
        raise PlacementError(f"{len(answers)} answers for {len(items)} items")
    graded = [practice.grade_item(lang, item.exercise_id, item.seed, answer)
              for item, answer in zip(items, answers, strict=True)]
    correct = [g.grade.correct for g in graded]
    lesson_id = placement.recommended_lesson([_lesson_of(i.exercise_id) for i in items],
                                             correct, _lesson_order(lang))
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, START_SETTING, lesson_id)
    library = practice.library(lang)
    lesson = library.lessons[lesson_id]
    return PlacementResultView(
        correct=sum(correct), total=len(items), lesson_id=lesson_id, lesson_title=lesson.titel,
        all_right=all(correct),
        items=tuple(ExamItemResultView(n, g.grade.correct, g.feedback, g.problems,
                                       skill_id=g.exercise.kompetens,
                                       skill_name=library.skills[g.exercise.kompetens].namn)
                    for n, g in enumerate(graded, start=1)))


def start_lesson(learner_id: uuid.UUID, lang: str) -> tuple[str, str] | None:
    """The saved starting point as lesson id and title, if the learner has taken the test."""
    with new_session() as session:
        learner = queries.get_learner(session, learner_id)
        lesson_id = (learner.settings or {}).get(START_SETTING) if learner else None
    lesson = practice.library(lang).lessons.get(lesson_id) if lesson_id else None
    return (lesson.id, lesson.titel) if lesson is not None else None

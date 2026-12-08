"""Placeringstest: ten items in the order of the course that suggest where to start.

The learner answers every item; the run of right answers from the first item
shows how far the learner already knows the course. The recommended lesson is
the one after the lesson of the last item in that run, or the first lesson when
the first item is wrong. Nothing here changes mastery: the result is a starting
point, not a level.
"""

import random
from collections.abc import Sequence

from ra.learning.exams import SEED_LIMIT, ExamItem


def draw(exercise_ids: Sequence[str], seed: int) -> tuple[ExamItem, ...]:
    """The test's items in their fixed order, each with its own recipe seed from ``seed``."""
    rng = random.Random(f"placering:{seed}")
    return tuple(ExamItem(exercise_id, rng.randrange(SEED_LIMIT)) for exercise_id in exercise_ids)


def recommended_lesson(item_lessons: Sequence[str], correct: Sequence[bool],
                       lesson_order: Sequence[str]) -> str:
    """The lesson to start with, given each item's lesson, whether it was right and the
    lessons in course order. With every item right, the lesson after the last item's,
    or the last lesson when there is none."""
    known = None
    for lesson, right in zip(item_lessons, correct, strict=True):
        if not right:
            break
        known = lesson
    if known is None:
        return lesson_order[0]
    following = lesson_order.index(known) + 1
    return lesson_order[min(following, len(lesson_order) - 1)]

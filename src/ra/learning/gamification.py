"""XP, nivåer and svit (streak), as in methodology section 2.6. Points follow demonstrated skill.

XP per graded attempt by difficulty: full on a correct first attempt without
hints, half (rounded down) on a correct first attempt with hints, none for a
wrong answer or for any later attempt on the same instance, because the
feedback after the first attempt shows the solution. New numbers on the same
exercise give full XP twice a day, half XP twice more and then nothing, so
one easy exercise cannot be farmed.
"""

import datetime as dt
from collections.abc import Mapping, Set
from dataclasses import dataclass

XP_BY_DIFFICULTY: Mapping[str, int] = {"grund": 10, "medel": 20, "avancerad": 35}
FULL_XP_PER_EXERCISE_PER_DAY = 2
HALF_XP_PER_EXERCISE_PER_DAY = 2


@dataclass(frozen=True)
class Level:
    """A nivå: the XP it needs and the role target whose skills must be at Kompetent."""

    name: str
    min_xp: int
    role: str | None = None


# XP thresholds are the app's own choice (methodology section 2.6 names the levels only).
# Avancerad nivå has a general name. Redovisningsekonom needs the role target of the same
# name, which covers bokslut, årsredovisning and skatt; XP alone never reaches it, and the
# level is left out while that role target is hidden as a draft.
LEVELS: tuple[Level, ...] = (
    Level("Praktikant", 0),
    Level("Bokföringsbiträde", 250),
    Level("Ekonomiassistent", 750, "ekonomiassistent"),
    Level("Redovisningsassistent", 1500, "redovisningsassistent"),
    Level("Avancerad nivå", 3000, "redovisningsassistent"),
    Level("Redovisningsekonom", 5000, "redovisningsekonom"),
)


def xp_for(difficulty: str, correct: bool, attempt_no: int, hints_used: int,
           correct_today: int = 0) -> int:
    """XP for one graded attempt; ``correct_today`` is earlier correct answers on the exercise."""
    if not correct or attempt_no > 1:
        return 0
    if correct_today >= FULL_XP_PER_EXERCISE_PER_DAY + HALF_XP_PER_EXERCISE_PER_DAY:
        return 0
    full = XP_BY_DIFFICULTY[difficulty]
    halved = hints_used > 0 or correct_today >= FULL_XP_PER_EXERCISE_PER_DAY
    return full // 2 if halved else full


def levels(roles: Mapping[str, Set[str]]) -> tuple[Level, ...]:
    """The levels a learner can see: those without a role and those whose role target is
    in ``roles`` (a draft role target is not)."""
    return tuple(lv for lv in LEVELS if lv.role is None or lv.role in roles)


def level(xp: int, competent_skills: Set[str], roles: Mapping[str, Set[str]]) -> Level:
    """Highest level reached in order; a gated level also needs its role's skills."""
    ladder = levels(roles)
    reached = ladder[0]
    for candidate in ladder[1:]:
        required = roles.get(candidate.role) if candidate.role else frozenset()
        gate_open = required is not None and required <= competent_skills
        if xp < candidate.min_xp or not gate_open:
            break
        reached = candidate
    return reached


@dataclass(frozen=True)
class Streak:
    """Svit: days in a row with at least one graded activity."""

    current: int = 0
    longest: int = 0
    last_active_on: dt.date | None = None


def update_streak(streak: Streak, today: dt.date) -> Streak:
    """Count today once; a gap of more than one day starts the svit again."""
    if streak.last_active_on == today:
        return streak
    yesterday = today - dt.timedelta(days=1)
    current = streak.current + 1 if streak.last_active_on == yesterday else 1
    return Streak(current, max(streak.longest, current), today)

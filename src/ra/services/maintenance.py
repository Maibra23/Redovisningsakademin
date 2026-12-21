"""Maintenance outside the app: removing learners who have not been seen for a long time.

Progress is tied to a sparkod in the page address and holds no personal data, but it
should not be kept forever. A learner not seen for 18 months (the architecture's limit,
docs/METHODOLOGY.md section 3.5) is removed with every row that belongs to them. The
script ``scripts/cleanup_inactive_learners.py`` runs this; it only counts unless told to
delete.
"""

import datetime as dt
import uuid

from ra.storage import queries
from ra.storage.db import new_session

INACTIVE_MONTHS = 18


def cutoff(today: dt.date, months: int = INACTIVE_MONTHS) -> dt.datetime:
    """The start of the day ``months`` calendar months before ``today``, in UTC; a day that
    does not exist in that month becomes the month's last day."""
    total = today.year * 12 + today.month - 1 - months
    year, month = divmod(total, 12)
    month += 1
    following = dt.date(year + month // 12, month % 12 + 1, 1)
    day = min(today.day, (following - dt.timedelta(days=1)).day)
    return dt.datetime(year, month, day, tzinfo=dt.UTC)


def inactive(today: dt.date, months: int = INACTIVE_MONTHS) -> list[uuid.UUID]:
    with new_session() as session:
        return queries.inactive_learners(session, cutoff(today, months))


def remove_inactive(today: dt.date, months: int = INACTIVE_MONTHS) -> int:
    """Remove every learner not seen since the cutoff; returns how many were removed."""
    with new_session() as session, session.begin():
        ids = queries.inactive_learners(session, cutoff(today, months))
        for learner_id in ids:
            queries.delete_learner(session, learner_id)
    return len(ids)

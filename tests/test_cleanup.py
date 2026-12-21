"""Removal of inactive learners (version 1.1 roadmap): the cutoff and the queries."""

import datetime as dt

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ra.services import maintenance
from ra.storage import queries
from ra.storage.models import Base, Learner


def test_cutoff_counts_calendar_months() -> None:
    assert maintenance.cutoff(dt.date(2026, 12, 21)) == dt.datetime(2025, 6, 21, tzinfo=dt.UTC)
    # 31 August less 18 months has no 31st: the last day of February 2025.
    assert maintenance.cutoff(dt.date(2026, 8, 31)) == dt.datetime(2025, 2, 28, tzinfo=dt.UTC)


def test_only_learners_not_seen_since_the_cutoff_are_removed() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session, session.begin():
        old = queries.create_learner(session, "a" * 64)
        new = queries.create_learner(session, "b" * 64)
        old.last_seen_at = dt.datetime(2025, 1, 1, tzinfo=dt.UTC)
        new.last_seen_at = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
        queries.save_setting(session, old.id, "x", 1)
        old_id, new_id = old.id, new.id
    limit = maintenance.cutoff(dt.date(2026, 12, 21))
    with Session(engine) as session, session.begin():
        ids = queries.inactive_learners(session, limit)
        assert ids == [old_id]
        for learner_id in ids:
            queries.delete_learner(session, learner_id)
    with Session(engine) as session:
        assert [row.id for row in session.query(Learner)] == [new_id]

"""Simulator use cases: start, inbox, document, submit, correct, reports, reset.

The learner keeps the books of Nordvik Kontorsmiljö AB, one month at a time. A run
is identified by a seed kept in the learner's settings; the documents and their
keys are realised from the scenario with that seed, so amounts differ per run.
The chosen month is kept in the settings too. A later month opens from the app's
reference solution of the month before, not from the learner's own bookings, so
each month's journal holds that month's verifikationer only; the numbers of the
series continue through the run. A month with status utkast is offered only when
drafts are shown.
``submit`` validates the verifikation with core, evaluates it against the
event's recipe solution and, in one transaction, stores the verifikation, the
attempt and the skill state. Stored verifikationer are never changed or
deleted: ``correct`` adds a new verifikation that points at the old one, and
``reset`` starts a new run with a new seed. Reports are recomputed from the
stored lines on every call. ``missions`` leads through the month in order,
``reconcile`` books the bankavstämning and ``month_summary`` closes the month.
"""

import datetime as dt
import secrets
import uuid
from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import lru_cache

from sqlalchemy.orm import Session

from ra.core import payroll, sie, vat
from ra.core import reports as core_reports
from ra.core import subledger as core_subledger
from ra.core.ledger import Journal, ledger, open_journal, post, trial_balance
from ra.core.money import Money, total
from ra.core.voucher import IssueCode, Side, Voucher, VoucherKey, VoucherLine, validate
from ra.learning import feedback, recipes
from ra.learning.grading import Grade
from ra.learning.loader import DRAFT
from ra.learning.recipes import RecipeResult
from ra.learning.schemas import Exercise
from ra.paths import content_root
from ra.services import accounts, practice
from ra.services.formatting import format_date, format_ore, month_label
from ra.services.views import (
    AgiRowView,
    AgiView,
    BalanceSheetView,
    ComingDocumentView,
    CompanyView,
    CorrectionView,
    DocumentView,
    FacitComparisonView,
    InboxItemView,
    InboxView,
    IncomeStatementView,
    InputProblem,
    LedgerAccountView,
    LedgerEntryView,
    MissionView,
    MonthSummaryView,
    ReconciliationView,
    ReportChangeView,
    ReportLineView,
    RowInput,
    SimMonthView,
    SimNextActionView,
    SimOverviewView,
    SimReportsView,
    SimSubmitResult,
    SimVoucherView,
    SkillAccuracyView,
    StatementLineView,
    SubledgerRowView,
    SubledgerView,
    TrialBalanceRowView,
    TrialBalanceView,
    VatReportView,
    document_view,
    feedback_view,
    voucher_view,
)
from ra.simulator import documents, evaluate, own_books
from ra.simulator import subledger as sim_subledger
from ra.simulator.scenario import SCENARIO_DIR, Event, Month, Scenario, load_months, realise
from ra.storage import queries
from ra.storage.db import new_session

SEED_SETTING = "sim_seed"
MONTH_SETTING = "sim_manad"
CONTEXT = "simulator"
MAX_VOUCHERS = 500  # per learner and run, methodology section 3.5
OPENING_LABEL = "IB"
STATUS_NEW, STATUS_BOOKED, STATUS_CORRECTED = "ny", "bokford", "rattad"
MISSION_DONE, MISSION_ACTIVE, MISSION_WAITING = "klart", "pagar", "vantar"
BANK = 1930  # Företagskonto
ISSUE_PROBLEMS = {
    IssueCode.UNBALANCED: InputProblem.OBALANS,
    IssueCode.TOO_FEW_LINES: InputProblem.OBALANS,
    IssueCode.MISSING_TEXT: InputProblem.TEXT_SAKNAS,
    IssueCode.UNKNOWN_ACCOUNT: InputProblem.KONTO_SAKNAS,
    IssueCode.NON_POSITIVE_AMOUNT: InputProblem.BELOPP_OLASLIGT,
}


class SimulatorError(LookupError):
    """Unknown document or verifikation for this learner's run."""


@lru_cache(maxsize=1)
def all_months() -> tuple[Scenario, ...]:
    """Every month of the scenario, loaded and checked once per process."""
    return load_months(content_root() / SCENARIO_DIR, practice.recipe_context())


def _months() -> tuple[Scenario, ...]:
    """The months offered: published ones, and drafts when drafts are shown."""
    return tuple(m for m in all_months() if m.status != DRAFT or practice.show_drafts())


def scenario(key: str | None = None) -> Scenario:
    """The month ``key`` (2026-02), or the first month."""
    return next((m for m in all_months() if m.key == key), all_months()[0])


@lru_cache(maxsize=32)
def _realised(key: str, seed: int) -> Month:
    return realise(scenario(key), practice.recipe_context(), seed)


def _month(sc: Scenario, seed: int) -> Month:
    return _realised(sc.key, seed)


@dataclass(frozen=True)
class Stored:
    """A stored verifikation as core sees it, with its database id and links."""

    row_id: int
    voucher: Voucher
    document_id: str | None
    corrects_id: int | None


def _stored(session: Session, learner_id: uuid.UUID, seed: int) -> list[Stored]:
    rows = queries.sim_vouchers(session, learner_id, seed)
    by_id = {v.id: v for v, _ in rows}
    stored = []
    for row, lines in rows:
        target = by_id.get(row.corrects_id) if row.corrects_id is not None else None
        voucher = Voucher(
            row.series, row.entry_date, row.text,
            tuple(VoucherLine(ln.account_no, Side.DEBET if ln.debit_ore else Side.KREDIT,
                              Money(ln.debit_ore or ln.credit_ore)) for ln in lines),
            row.number, VoucherKey(target.series, target.number) if target else None)
        stored.append(Stored(row.id, voucher, row.document_id, row.corrects_id))
    return stored


def _of_month(sc: Scenario, stored: Sequence[Stored]) -> list[Stored]:
    """The stored verifikationer of one month: its documents and its bankavstämning."""
    ids = {e.id for e in sc.events} | {sc.reconciliation_id}
    return [s for s in stored if s.document_id in ids]


def _journal(month: Month, stored: Sequence[Stored], without: str | None = None) -> Journal:
    """The learner's journal for the month, from its ingående balanser. ``without`` leaves
    out one document's verifikationer, for a key that depends on the other bookings; links
    are dropped then, as numbers shift."""
    journal = open_journal(practice.recipe_context().chart, dict(month.journal.opening))
    for item in stored:
        if without is not None and item.document_id == without:
            continue
        voucher = replace(item.voucher, number=None)
        journal = post(journal, voucher if without is None else replace(voucher, corrects=None))
    return journal


def _label(voucher: Voucher) -> str:
    return f"{voucher.series} {voucher.number}"


def _groups(stored: Sequence[Stored]) -> dict[str, list[Stored]]:
    groups: dict[str, list[Stored]] = {}
    for item in stored:
        if item.document_id is not None:
            groups.setdefault(item.document_id, []).append(item)
    return groups


def _new_seed(session: Session, learner_id: uuid.UUID) -> int:
    used = queries.sim_seeds(session, learner_id)
    seed = secrets.randbelow(practice.SEED_LIMIT)
    while seed in used:
        seed = secrets.randbelow(practice.SEED_LIMIT)
    queries.save_setting(session, learner_id, SEED_SETTING, seed)
    return seed


def _seed(session: Session, learner_id: uuid.UUID) -> int:
    """The seed of the learner's current run; the first call starts a run."""
    seed = queries.learner_settings(session, learner_id).get(SEED_SETTING)
    return seed if isinstance(seed, int) else _new_seed(session, learner_id)


def _current(session: Session, learner_id: uuid.UUID) -> tuple[Scenario, int]:
    """The learner's chosen month (the first offered one by default) and run seed."""
    seed = _seed(session, learner_id)
    key = queries.learner_settings(session, learner_id).get(MONTH_SETTING)
    offered = _months()
    return next((m for m in offered if m.key == key), offered[0]), seed


def _run(learner_id: uuid.UUID) -> tuple[Scenario, int, list[Stored]]:
    """Month, seed and that month's stored verifikationer, in one read."""
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        stored = _of_month(sc, _stored(session, learner_id, seed))
    return sc, seed, stored


def company(sc: Scenario | None = None, lang: str = "sv") -> CompanyView:
    sc = sc or scenario()
    profile = sc.company
    return CompanyView(profile.namn, profile.orgnr, profile.momsnr, profile.verksamhet,
                       month_label(sc.month_start, lang), format_date(sc.month_start, lang),
                       format_date(sc.month_end, lang),
                       profile.redovisningsval, sc.month_start, sc.month_end, sc.key,
                       sc.previous is not None)


def start(learner_id: uuid.UUID, lang: str = "sv") -> CompanyView:
    """Make sure the learner has a run, and describe the company in the chosen month."""
    with new_session() as session, session.begin():
        sc, _ = _current(session, learner_id)
    return company(sc, lang)


def month_choices(learner_id: uuid.UUID, lang: str = "sv") -> tuple[SimMonthView, ...]:
    """The months the learner can keep the books for, with the current one marked."""
    with new_session() as session, session.begin():
        current, _ = _current(session, learner_id)
    return tuple(SimMonthView(m.key, month_label(m.month_start, lang), m.key == current.key)
                 for m in _months())


def choose_month(learner_id: uuid.UUID, key: str) -> None:
    """Switch to another offered month; the run and its seed stay the same."""
    if key not in {m.key for m in _months()}:
        raise SimulatorError(f"Month {key} is not offered")
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, MONTH_SETTING, key)


def reset(learner_id: uuid.UUID) -> None:
    """Start over with a new seed and new amounts. The old run's verifikationer stay
    stored and unchanged; they belong to the old seed and are no longer shown."""
    with new_session() as session, session.begin():
        _new_seed(session, learner_id)


def _grade(sc: Scenario, month: Month, event: Event, group: Sequence[Stored],
           stored: Sequence[Stored]) -> tuple[Grade, RecipeResult]:
    solution = evaluate.key(practice.recipe_context(), sc, month, event,
                            _journal(month, stored, without=event.id))
    grade = evaluate.grade_group(practice.recipe_context().chart, solution,
                                 [g.voucher.lines for g in group])
    return grade, solution


def _document_total(sc: Scenario, month: Month, event: Event) -> str:
    """The amount the document itself shows as its total: its last total row, or its one row
    when it has no total rows (a bank line, a hyresavi). Empty when that figure is still to
    be computed by the learner (the momsomföring)."""
    realised = next(r for r in month.events if r.event.id == event.id)
    doc = documents.render(sc, practice.library("sv").templates, realised)
    rows = doc.totals or (doc.rows if len(doc.rows) == 1 else ())
    amount = rows[-1].amount if rows else None
    return format_ore(amount.ore) if amount is not None else ""


def _item(sc: Scenario, month: Month, event: Event, groups: dict[str, list[Stored]],
          stored: Sequence[Stored], lang: str) -> InboxItemView:
    group = groups.get(event.id, [])
    if not group:
        status, correct = STATUS_NEW, None
    else:
        corrected = any(g.corrects_id is not None for g in group)
        status = STATUS_CORRECTED if corrected else STATUS_BOOKED
        correct = _grade(sc, month, event, group, stored)[0].correct
    party = sc.party(event.motpart) if event.motpart else None
    return InboxItemView(event.id, format_date(event.datum, lang), event.titel, event.dokument,
                         party.namn if party else sc.company.namn, status, correct,
                         tuple(_label(g.voucher) for g in group), event.datum,
                         _document_total(sc, month, event))


def inbox(learner_id: uuid.UUID, lang: str = "sv") -> InboxView:
    """The documents that have arrived, in date order, with their status, and the date and
    title of those still to come."""
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        everything = _stored(session, learner_id, seed)
    stored = _of_month(sc, everything)
    month = _month(sc, seed)
    groups = _groups(stored)
    shown = documents.visible(sc, set(groups))
    return InboxView(
        current_day=format_date(documents.current_day(sc, set(groups)), lang),
        items=tuple(_item(sc, month, e, groups, stored, lang) for e in shown),
        waiting=len(sc.events) - len(shown),
        done=all(e.id in groups for e in sc.events),
        coming=tuple(ComingDocumentView(e.datum.isoformat(), e.titel)
                     for e in sorted(sc.events, key=lambda e: e.datum) if e not in shown),
        next_label=f"{sc.company.serie} {_next_number(everything, sc.company.serie)}")


def document(learner_id: uuid.UUID, event_id: str) -> DocumentView:
    """One document from the Inkorg, laid out for the document viewer."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    if event_id not in {e.id for e in documents.visible(sc, set(_groups(stored)))}:
        raise SimulatorError(f"Document {event_id} is not in the Inkorg")
    realised = next(r for r in month.events if r.event.id == event_id)
    return document_view(documents.render(sc, practice.library("sv").templates, realised))


def _refusal(sc: Scenario, voucher: Voucher, count: int) -> tuple[InputProblem, ...]:
    """Why a verifikation cannot be stored, as real systems refuse it."""
    problems = [ISSUE_PROBLEMS[i.code] for i in validate(practice.recipe_context().chart,
                                                         voucher)]
    if not sc.month_start <= voucher.date <= sc.month_end:
        problems.append(InputProblem.DATUM_UTANFOR)
    if count >= MAX_VOUCHERS:
        problems.append(InputProblem.FOR_MANGA)
    return tuple(dict.fromkeys(problems))


def _next_number(stored: Sequence[Stored], series: str) -> int:
    return max((s.voucher.number or 0 for s in stored if s.voucher.series == series),
               default=0) + 1


def _store(session: Session, learner_id: uuid.UUID, seed: int, voucher: Voucher,
           event_id: str, corrects_id: int | None) -> None:
    queries.add_sim_voucher(session, {
        "learner_id": learner_id, "sim_seed": seed, "series": voucher.series,
        "number": voucher.number, "entry_date": voucher.date, "text": voucher.text,
        "document_id": event_id, "corrects_id": corrects_id,
    }, [{"account_no": ln.account,
         "debit_ore": ln.amount.ore if ln.side is Side.DEBET else 0,
         "credit_ore": ln.amount.ore if ln.side is Side.KREDIT else 0} for ln in voucher.lines])


def _answer(group: Sequence[Stored]) -> tuple[str, ...]:
    """The booked rows as text, every verifikation of the document in order."""
    chart = practice.recipe_context().chart
    return tuple(
        f"{item.voucher.series} {item.voucher.number}: {ln.account} "
        f"{chart[ln.account].name if ln.account in chart else ''} {ln.side.value} "
        f"{format_ore(ln.amount.ore)}"
        for item in group for ln in item.voucher.lines)


def _result(lang: str, exercise: Exercise, grade: Grade, treatment: feedback.Treatment,
            label: str, recorded: practice.Recorded, document_id: str = "",
            group: Sequence[Stored] = (),
            solution: RecipeResult | None = None) -> SimSubmitResult:
    chart, texts = practice.recipe_context().chart, practice.feedback_texts(lang)
    built = feedback.build(grade, exercise, practice.library(lang).rules[exercise.regel], texts,
                           treatment)
    mix = (accounts.mixups(chart, [ln for g in group for ln in g.voucher.lines], solution,
                           built.codes, lang) if solution is not None else ())
    return SimSubmitResult(feedback=feedback_view(chart, built, account_mix=mix),
                           voucher_label=label,
                           xp=recorded.xp, total_xp=recorded.total_xp,
                           attempt_no=recorded.attempt_no, document_id=document_id,
                           rule_id=exercise.regel, answer=_answer(group))


def _kontering(lang: str, solution: RecipeResult) -> feedback.Treatment:
    return feedback.kontering_treatment(practice.feedback_texts(lang),
                                        practice.recipe_context().chart, solution)


def submit(learner_id: uuid.UUID, event_id: str, rows: Sequence[RowInput],
           entry_date: dt.date, text: str, lang: str) -> SimSubmitResult:
    """Bokför a document: refuse what core rejects, else store, grade and give feedback."""
    lines, problems = practice.parse_rows(rows)
    if problems:
        return SimSubmitResult(problems=problems)
    chart = practice.recipe_context().chart
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        voucher = Voucher(sc.company.serie, entry_date, text.strip(), lines)
        everything = _stored(session, learner_id, seed)
        stored = _of_month(sc, everything)
        groups = _groups(stored)
        event = sc.event(event_id)
        if event is None or event not in documents.visible(sc, set(groups)):
            return SimSubmitResult(problems=(InputProblem.INTE_I_INKORGEN,))
        if event.id in groups:
            return SimSubmitResult(problems=(InputProblem.REDAN_BOKFORD,))
        refusal = _refusal(sc, voucher, len(everything))
        if refusal:
            return SimSubmitResult(problems=refusal, totals=voucher_view(chart, lines))
        numbered = replace(voucher, number=_next_number(everything, voucher.series))
        booked = [Stored(0, numbered, event.id, None)]
        grade, solution = _grade(sc, _month(sc, seed), event, booked, stored)
        _store(session, learner_id, seed, numbered, event.id, None)
        recorded = practice.record_graded(session, learner_id, evaluate.as_exercise(event),
                                          seed, grade, 0, CONTEXT, practice.today())
    return _result(lang, evaluate.as_exercise(event), grade, _kontering(lang, solution),
                   _label(numbered), recorded, event.id, booked, solution)


def correct(learner_id: uuid.UUID, voucher_id: int, rows: Sequence[RowInput],
            entry_date: dt.date, text: str, lang: str) -> SimSubmitResult:
    """Rättelse: a new verifikation that points at the stored one; the old stays unchanged.

    The document, or the bankavstämning, is graded again on the net effect of all its
    verifikationer.
    """
    lines, problems = practice.parse_rows(rows)
    if problems:
        return SimSubmitResult(problems=problems)
    chart = practice.recipe_context().chart
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        everything = _stored(session, learner_id, seed)
        stored = _of_month(sc, everything)
        target = next((s for s in stored if s.row_id == voucher_id), None)
        document_id = target.document_id if target else None
        event = sc.event(document_id) if document_id else None
        if target is None or (event is None and document_id != sc.reconciliation_id):
            raise SimulatorError(f"Verifikation {voucher_id} is not in this month")
        key = VoucherKey(target.voucher.series, target.voucher.number or 0)
        voucher = Voucher(sc.company.serie, entry_date, text.strip(), lines, corrects=key)
        refusal = _refusal(sc, voucher, len(everything))
        if refusal:
            return SimSubmitResult(problems=refusal, totals=voucher_view(chart, lines))
        numbered = replace(voucher, number=_next_number(everything, voucher.series))
        group_id = document_id or ""
        group = [*_groups(stored)[group_id], Stored(0, numbered, group_id, target.row_id)]
        month = _month(sc, seed)
        solution: RecipeResult | None = None
        if event is None:
            grade, treatment = _reconciliation_grade(lang, sc, month, stored, group, None)
            exercise = evaluate.reconciliation_exercise(sc)
        else:
            grade, solution = _grade(sc, month, event, group, stored)
            treatment, exercise = _kontering(lang, solution), evaluate.as_exercise(event)
        _store(session, learner_id, seed, numbered, group_id, target.row_id)
        recorded = practice.record_graded(session, learner_id, exercise, seed, grade, 0,
                                          CONTEXT, practice.today())
    return _result(lang, exercise, grade, treatment, _label(numbered), recorded,
                   event.id if event is not None else "", group, solution)


def _bank_ready(month: Month, groups: dict[str, list[Stored]]) -> bool:
    """Every document that moves the bank account has a verifikation."""
    return all(row.event_id in groups for row in month.statement if row.event_id)


def _reconciliation_grade(lang: str, sc: Scenario, month: Month, stored: Sequence[Stored],
                          group: Sequence[Stored],
                          marked: frozenset[int] | None) -> tuple[Grade, feedback.Treatment]:
    """Marks against the lines core leaves unmatched, bookings on their net effect.

    ``marked`` None grades the bookings only (a rättelse of a bankavstämning booking)."""
    chart = practice.recipe_context().chart
    expected = evaluate.differing(month, _journal(month, stored, without=sc.reconciliation_id))
    solution = evaluate.reconciliation_key(sc, month)
    booking = evaluate.grade_reconciliation(chart, sc, month, [g.voucher.lines for g in group])
    marks_right = marked is None or set(marked) == set(expected)
    grade = Grade(True) if booking.correct and marks_right else Grade(False, booking.codes)
    differing = tuple(f"{format_date(row.on_date, lang)}, {row.text}, "
                      f"{format_ore(row.amount.ore)}"
                      for i, row in enumerate(month.statement) if i in expected)
    treatment = feedback.reconciliation_treatment(practice.feedback_texts(lang),
                                                  solution.voucher.lines, differing)
    return grade, treatment


def reconcile(learner_id: uuid.UUID, marked: frozenset[int], rows: Sequence[RowInput],
              entry_date: dt.date, text: str, lang: str) -> SimSubmitResult:
    """Bankavstämning: grade the marked kontoutdrag lines and book what is missing.

    Several bookings are allowed; together they are graded on their net effect.
    """
    lines, problems = practice.parse_rows(rows)
    if problems:
        return SimSubmitResult(problems=problems)
    chart = practice.recipe_context().chart
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        voucher = Voucher(sc.company.serie, entry_date, text.strip(), lines)
        everything = _stored(session, learner_id, seed)
        stored = _of_month(sc, everything)
        groups, month = _groups(stored), _month(sc, seed)
        if not _bank_ready(month, groups):
            raise SimulatorError("Book every bank document before the bankavstämning")
        refusal = _refusal(sc, voucher, len(everything))
        if refusal:
            return SimSubmitResult(problems=refusal, totals=voucher_view(chart, lines))
        numbered = replace(voucher, number=_next_number(everything, voucher.series))
        group = [*groups.get(sc.reconciliation_id, []),
                 Stored(0, numbered, sc.reconciliation_id, None)]
        grade, treatment = _reconciliation_grade(lang, sc, month, stored, group, marked)
        exercise = evaluate.reconciliation_exercise(sc)
        _store(session, learner_id, seed, numbered, sc.reconciliation_id, None)
        recorded = practice.record_graded(session, learner_id, exercise, seed, grade, 0,
                                          CONTEXT, practice.today())
    return _result(lang, exercise, grade, treatment, _label(numbered), recorded)


def _bank_entries(journal: Journal, lang: str) -> tuple[StatementLineView, ...]:
    entries: list[StatementLineView] = []
    for voucher in journal.vouchers:
        moved = sum((ln.amount.ore if ln.side is Side.DEBET else -ln.amount.ore)
                    for ln in voucher.lines if ln.account == BANK)
        if moved:
            entries.append(StatementLineView(len(entries), format_date(voucher.date, lang),
                                             f"{_label(voucher)} {voucher.text}",
                                             format_ore(moved)))
    return tuple(entries)


def reconciliation(learner_id: uuid.UUID, lang: str = "sv") -> ReconciliationView:
    """The kontoutdrag beside the bank account in the huvudbok, with both balances."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    journal = _journal(month, stored)
    closing = ledger(journal)[BANK].closing
    statement = tuple(StatementLineView(i, format_date(row.on_date, lang), row.text,
                                        format_ore(row.amount.ore))
                      for i, row in enumerate(month.statement))
    booked = tuple(v for v in _voucher_views(sc, month, stored, lang)
                   if v.event_id == sc.reconciliation_id)
    return ReconciliationView(
        statement=statement, ledger=_bank_entries(journal, lang),
        statement_opening=format_ore(month.statement_opening.ore),
        statement_closing=format_ore(month.statement_closing.ore),
        ledger_closing=format_ore(closing.ore),
        difference=format_ore((month.statement_closing - closing).ore),
        ready=_bank_ready(month, _groups(stored)), complete=closing == month.statement_closing,
        booked=booked, last_on=sc.month_end)


def _mission_views(sc: Scenario, month: Month, stored: Sequence[Stored],
                   journal: Journal) -> tuple[MissionView, ...]:
    groups = _groups(stored)
    shown = {e.id for e in documents.visible(sc, set(groups))}
    views = []
    for mission in sc.missions:
        if mission.avstamning:
            complete = ledger(journal)[BANK].closing == month.statement_closing
            ready = _bank_ready(month, groups)
            status = (MISSION_DONE if complete else MISSION_ACTIVE if ready
                      else MISSION_WAITING)
            views.append(MissionView(mission.id, mission.grupp, mission.titel,
                                     mission.beskrivning, status, int(complete), 1, None, True))
            continue
        events = [e for e in sc.events if e.id in mission.handelser]
        right = {e.id for e in events if e.id in groups
                 and _grade(sc, month, e, groups[e.id], stored)[0].correct}
        open_events = [e.id for e in events if e.id in shown and e.id not in right]
        status = (MISSION_DONE if len(right) == len(events)
                  else MISSION_ACTIVE if open_events else MISSION_WAITING)
        views.append(MissionView(mission.id, mission.grupp, mission.titel, mission.beskrivning,
                                 status, len(right), len(events),
                                 open_events[0] if open_events else None, False))
    return tuple(views)


def missions(learner_id: uuid.UUID) -> tuple[MissionView, ...]:
    """Uppdrag in order, each klart, pågår or väntar, with the next document to open."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    return _mission_views(sc, month, stored, _journal(month, stored))


def _next_action(sc: Scenario, month: Month, shown: Sequence[Event], right: set[str],
                 groups: dict[str, list[Stored]], journal: Journal,
                 lang: str) -> SimNextActionView:
    """In order: the earliest document not booked, the bankavstämning once it is ready,
    the earliest document booked but not right, and otherwise the finished month."""
    def document_step(event: Event) -> SimNextActionView:
        return SimNextActionView("dokument", event.id, event.titel,
                                 format_date(event.datum, lang), event.id in groups)

    new = next((e for e in shown if e.id not in groups), None)
    if new is not None:
        return document_step(new)
    reconciled = ledger(journal)[BANK].closing == month.statement_closing
    if _bank_ready(month, groups) and not reconciled:
        return SimNextActionView("avstamning")
    wrong = next((e for e in shown if e.id not in right), None)
    if wrong is not None:
        return document_step(wrong)
    return SimNextActionView("klar")


def overview(learner_id: uuid.UUID, lang: str = "sv") -> SimOverviewView:
    """Counts for the month and the one next step, read in one call: uppdrag done,
    documents right, booked, new and not yet arrived, verifikationer and rättelser."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    groups = _groups(stored)
    shown = documents.visible(sc, set(groups))
    right = {e.id for e in sc.events if e.id in groups
             and _grade(sc, month, e, groups[e.id], stored)[0].correct}
    journal = _journal(month, stored)
    missions = _mission_views(sc, month, stored, journal)
    return SimOverviewView(
        current_day=format_date(documents.current_day(sc, set(groups)), lang),
        missions_done=sum(m.status == MISSION_DONE for m in missions),
        missions_total=len(missions),
        documents_total=len(sc.events),
        documents_right=len(right),
        documents_booked=sum(e.id in groups for e in sc.events),
        documents_new=sum(e.id not in groups for e in shown),
        documents_waiting=len(sc.events) - len(shown),
        vouchers=len(stored),
        corrections=sum(s.corrects_id is not None for s in stored),
        next_action=_next_action(sc, month, shown, right, groups, journal, lang))


def _complete(sc: Scenario, seed: int, stored: Sequence[Stored]) -> bool:
    month = _month(sc, seed)
    return all(m.status == MISSION_DONE
               for m in _mission_views(sc, month, stored, _journal(month, stored)))


def month_finished(learner_id: uuid.UUID) -> bool:
    """True when every uppdrag of a month is klart in any run, the current one or one left
    by "Börja om", whose verifikationer stay stored."""
    with new_session() as session:
        runs = {seed: _stored(session, learner_id, seed)
                for seed in queries.sim_seeds(session, learner_id)}
    return any(_complete(sc, seed, _of_month(sc, stored))
               for seed, stored in runs.items() for sc in _months())


def month_summary(learner_id: uuid.UUID, lang: str) -> MonthSummaryView:
    """The month's resultaträkning and balansräkning, accuracy per skill at the first
    booking, and the badge "Månaden avslutad" once every uppdrag is done."""
    with new_session() as session, session.begin():
        sc, seed = _current(session, learner_id)
        stored = _of_month(sc, _stored(session, learner_id, seed))
        items = {evaluate.as_exercise(e).id for e in sc.events}
        items.add(evaluate.reconciliation_exercise(sc).id)
        attempts = queries.first_attempts(session, learner_id, CONTEXT, seed, items)
    journal = _journal(_month(sc, seed), stored)
    complete = _complete(sc, seed, stored)
    skills = practice.library(lang).skills
    by_skill: dict[str, list[bool]] = {}
    for skill_id, right in attempts:
        by_skill.setdefault(skill_id, []).append(right)
    accuracy = tuple(
        SkillAccuracyView(skill_id, skills[skill_id].namn if skill_id in skills else skill_id,
                          sum(results), len(results), round(100 * sum(results) / len(results)))
        for skill_id, results in sorted(by_skill.items()))
    return MonthSummaryView(complete, _income_view(journal), _balance_view(journal), accuracy,
                            complete)


def _amount(money: Money) -> str:
    return format_ore(money.ore) if money.ore else ""


def _opening_voucher(sc: Scenario, month: Month) -> Voucher:
    """The ingående balanser as one verifikation: from the scenario in the first month,
    else the balances carried from the month before."""
    if sc.previous is None:
        return sc.opening_voucher()
    lines = tuple(VoucherLine(n, Side.DEBET if m.ore > 0 else Side.KREDIT, Money(abs(m.ore)))
                  for n, m in sorted(month.journal.opening.items()))
    return Voucher(sc.company.serie, sc.month_start, "Ingående balanser", lines)


def _voucher_views(sc: Scenario, month: Month, stored: Sequence[Stored],
                   lang: str = "sv") -> tuple[SimVoucherView, ...]:
    chart = practice.recipe_context().chart
    opening = _opening_voucher(sc, month)
    views = [SimVoucherView(None, OPENING_LABEL, format_date(opening.date, lang), opening.text,
                            None,
                            None, (), voucher_view(chart, opening.lines))]
    labels = {s.row_id: _label(s.voucher) for s in stored}
    for item in stored:
        corrected_by = tuple(labels[s.row_id] for s in stored if s.corrects_id == item.row_id)
        views.append(SimVoucherView(
            item.row_id, labels[item.row_id], format_date(item.voucher.date, lang),
            item.voucher.text,
            item.document_id, labels.get(item.corrects_id) if item.corrects_id else None,
            corrected_by, voucher_view(chart, item.voucher.lines)))
    return tuple(views)


def vouchers(learner_id: uuid.UUID, lang: str = "sv") -> tuple[SimVoucherView, ...]:
    """The month's verifikationer after the ingående balanser, with rättelse links both ways."""
    sc, seed, stored = _run(learner_id)
    return _voucher_views(sc, _month(sc, seed), stored, lang)


def _net_lines(group: Sequence[Stored]) -> tuple[VoucherLine, ...]:
    """The combined effect per account of a verifikation and its rättelser: debet minus
    kredit, on the side of the net, in the order the accounts first appear."""
    net: dict[int, int] = {}
    for item in group:
        for line in item.voucher.lines:
            signed = line.amount.ore if line.side is Side.DEBET else -line.amount.ore
            net[line.account] = net.get(line.account, 0) + signed
    return tuple(VoucherLine(account, Side.DEBET if ore > 0 else Side.KREDIT, Money(abs(ore)))
                 for account, ore in net.items() if ore)


def correction_view(learner_id: uuid.UUID, event_id: str,
                    lang: str = "sv") -> CorrectionView | None:
    """A document's original verifikation, its rättelser and their combined effect; None
    while the document has no rättelse."""
    sc, seed, stored = _run(learner_id)
    group = _groups(stored).get(event_id, [])
    if len(group) < 2:
        return None
    views = [v for v in _voucher_views(sc, _month(sc, seed), stored, lang)
             if v.event_id == event_id]
    return CorrectionView(views[0], tuple(views[1:]),
                          voucher_view(practice.recipe_context().chart, _net_lines(group)))


def _ledger_views(journal: Journal, lang: str) -> tuple[LedgerAccountView, ...]:
    chart = journal.chart
    views = []
    for number, account in ledger(journal).items():
        entries = tuple(
            LedgerEntryView(format_date(v.date, lang), _label(v), v.text,
                            _amount(ln.amount) if ln.side is Side.DEBET else "",
                            _amount(ln.amount) if ln.side is Side.KREDIT else "")
            for v in journal.vouchers for ln in v.lines if ln.account == number)
        views.append(LedgerAccountView(
            number, chart[number].name, format_ore(account.opening.ore),
            format_ore(account.debet.ore), format_ore(account.kredit.ore),
            format_ore(account.closing.ore), entries))
    return tuple(views)


def _trial_balance_view(journal: Journal) -> TrialBalanceView:
    balance = trial_balance(journal)
    rows = tuple(
        TrialBalanceRowView(a.number, journal.chart[a.number].name,
                            format_ore(a.closing.ore) if a.closing.ore > 0 else "",
                            format_ore(-a.closing.ore) if a.closing.ore < 0 else "")
        for a in balance.accounts if a.closing.ore)
    return TrialBalanceView(rows, format_ore(balance.total_debet.ore),
                            format_ore(balance.total_kredit.ore), balance.balances)


def _lines(lines: Sequence[core_reports.ReportLine]) -> tuple[ReportLineView, ...]:
    return tuple(ReportLineView(ln.label, format_ore(ln.amount.ore), ln.amount.ore)
                 for ln in lines)


OPTIONAL_VAT_FIELDS = frozenset({"24", "36", "41", "50", "60"})


def _vat_view(sc: Scenario, journal: Journal) -> VatReportView:
    month = vat.report(journal.chart, journal, sc.month_start, sc.month_end)
    rows = (
        ("10", month.output_by_rate.get(25, Money.zero())),
        ("11", month.output_by_rate.get(12, Money.zero())),
        ("12", month.output_by_rate.get(6, Money.zero())),
        ("20", month.eu_goods_purchases), ("21", month.eu_services_purchases),
        ("24", month.domestic_reverse_purchases),
        ("30", month.reverse_charge_output), ("35", month.eu_goods_sales),
        ("36", month.export_sales), ("39", month.eu_services_sales),
        ("41", month.domestic_reverse_sales), ("48", month.input_vat),
        ("50", month.import_base), ("60", month.import_output),
    )
    # The fält of version 2.0, phase 3 are shown only when the month uses them.
    rows = tuple((code, amount) for code, amount in rows
                 if amount.ore or code not in OPTIONAL_VAT_FIELDS)
    return VatReportView(tuple((code, format_ore(amount.ore)) for code, amount in rows),
                         format_ore(abs(month.net.ore)), month.net.ore >= 0,
                         format_ore(month.output_total.ore), format_ore(month.input_vat.ore),
                         month.output_total.ore, month.input_vat.ore, month.net.ore)


def _income_view(journal: Journal) -> IncomeStatementView:
    income = core_reports.income_statement(journal.chart, journal)
    return IncomeStatementView(
        _lines(income.operating), format_ore(income.operating_result.ore),
        _lines(income.financial), format_ore(income.result_after_financial_items.ore),
        _lines(income.tax), format_ore(income.net_result.ore),
        income.operating_result.ore, income.result_after_financial_items.ore,
        income.net_result.ore)


def _balance_view(journal: Journal) -> BalanceSheetView:
    balance = core_reports.balance_sheet(journal.chart, journal)
    return BalanceSheetView(
        _lines(balance.assets), format_ore(balance.total_assets.ore),
        _lines(balance.equity_and_liabilities),
        format_ore(balance.total_equity_and_liabilities.ore),
        balance.total_assets == balance.total_equity_and_liabilities)


def _change(label: str, first: Money, second: Money) -> ReportChangeView:
    return ReportChangeView(label, format_ore(first.ore), format_ore(second.ore),
                            format_ore((second - first).ore), first.ore, second.ore,
                            (second - first).ore)


def _changes(first: Sequence[core_reports.ReportLine],
             second: Sequence[core_reports.ReportLine]) -> tuple[ReportChangeView, ...]:
    """The lines of two versions of one report, paired by their report line, in the order
    of the first."""
    seconds = {line.code: line for line in second}
    labels = {line.code: line.label for line in (*first, *second)}
    firsts = {line.code: line for line in first}
    codes = list(dict.fromkeys([*firsts, *seconds]))
    return tuple(_change(labels[code],
                         firsts[code].amount if code in firsts else Money.zero(),
                         seconds[code].amount if code in seconds else Money.zero())
                 for code in codes)


def _reference_journal(sc: Scenario, month: Month, groups: dict[str, list[Stored]]) -> Journal:
    """The month as the correct bookings of the documents the learner has booked give it,
    with the bankavstämning when the learner has booked one."""
    journal = open_journal(practice.recipe_context().chart, dict(month.journal.opening))
    for realised in month.events:
        if realised.event.id in groups:
            journal = post(journal, replace(realised.result.voucher, number=None,
                                            corrects=None))
    if sc.reconciliation_id in groups:
        journal = post(journal, evaluate.reconciliation_key(sc, month).voucher)
    return journal


def _income_lines(report: core_reports.IncomeStatement) -> tuple[core_reports.ReportLine, ...]:
    return (*report.operating, *report.financial, *report.tax)


def _comparison(sc: Scenario, month: Month, stored: Sequence[Stored],
                journal: Journal) -> FacitComparisonView:
    groups = _groups(stored)
    chart, facit = journal.chart, _reference_journal(sc, month, groups)
    income = core_reports.income_statement(chart, facit), core_reports.income_statement(
        chart, journal)
    balance = core_reports.balance_sheet(chart, facit), core_reports.balance_sheet(
        chart, journal)
    return FacitComparisonView(
        documents=sum(e.id in groups for e in sc.events),
        reconciled=sc.reconciliation_id in groups,
        income=_changes(_income_lines(income[0]), _income_lines(income[1])),
        balance=_changes((*balance[0].assets, *balance[0].equity_and_liabilities),
                         (*balance[1].assets, *balance[1].equity_and_liabilities)),
        net_result=_change("", income[0].net_result, income[1].net_result),
        accounts=_account_differences(facit, journal))


def _account_differences(facit: Journal, journal: Journal) -> tuple[ReportChangeView, ...]:
    """The accounts whose utgående balans differs from facit, in account order. A wrong
    account inside the same report line shows here and not in the reports."""
    chart, right, own = journal.chart, ledger(facit), ledger(journal)
    rows = []
    for number in sorted(set(right) | set(own)):
        first = right[number].closing if number in right else Money.zero()
        second = own[number].closing if number in own else Money.zero()
        if first != second:
            rows.append(_change(f"{number} {chart[number].name}", first, second))
    return tuple(rows)


def _balance_changes(month: Month, journal: Journal) -> tuple[ReportChangeView, ...]:
    """Every balansräkning line at the start of the month and now."""
    opening = open_journal(journal.chart, dict(month.journal.opening))
    start = core_reports.balance_sheet(journal.chart, opening)
    now = core_reports.balance_sheet(journal.chart, journal)
    return _changes((*start.assets, *start.equity_and_liabilities),
                    (*now.assets, *now.equity_and_liabilities))


def reports(learner_id: uuid.UUID, lang: str = "sv") -> SimReportsView:
    """Verifikationslista, huvudbok, råbalans, resultaträkning, balansräkning and momsrapport,
    all computed by core from the learner's stored verifikationer for the month, with the
    balansräkning's change since the month began and the reports against facit."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    journal = _journal(month, stored)
    return SimReportsView(
        vouchers=_voucher_views(sc, month, stored, lang),
        ledger=_ledger_views(journal, lang),
        trial_balance=_trial_balance_view(journal),
        income=_income_view(journal),
        balance=_balance_view(journal),
        vat=_vat_view(sc, journal),
        balance_changes=_balance_changes(month, journal),
        comparison=_comparison(sc, month, stored, journal))


def reskontra(learner_id: uuid.UUID, lang: str = "sv") -> tuple[SubledgerView, SubledgerView]:
    """Kundreskontra and leverantörsreskontra for the month from the documents the learner
    has booked, each with its avstämning against the learner's 1510 or 2440 at month end."""
    sc, seed, stored = _run(learner_id)
    month = _month(sc, seed)
    journal = _journal(month, stored)
    balances = ledger(journal)
    booked = set(_groups(stored))
    views = []
    for kind in ("kund", "leverantor"):
        book = sim_subledger.build(sc, month, booked, kind)
        rows = core_subledger.statuses(book.items, book.movements, sc.month_end)
        entry = balances.get(book.account)
        balance = entry.closing if entry else Money.zero()
        balance = balance if kind == "kund" else -balance
        difference = core_subledger.difference(rows, balance)
        views.append(SubledgerView(
            kind, book.account, journal.chart[book.account].name,
            tuple(SubledgerRowView(
                row.item.reference, book.party_names.get(row.item.party, row.item.party),
                format_date(row.item.invoice_date, lang), format_date(row.item.due_date, lang),
                format_ore(row.item.amount.ore), format_ore(row.settled.ore),
                format_ore(row.remaining.ore), row.state, row.days_overdue)
                for row in rows),
            format_ore(core_subledger.open_total(rows).ore), format_ore(balance.ore),
            format_ore(difference.ore), difference.ore == 0, format_date(sc.month_end, lang)))
    return views[0], views[1]

def own_books_months(learner_id: uuid.UUID
                     ) -> tuple[int, tuple[own_books.MonthBooks, ...]] | None:
    """Each month of the current run with its opening, the learner's books and the reference
    books, for the bokslut from the learner's own books (simulator.own_books). None until
    every document and the bankavstämning of every month in the run is booked, right or
    wrong: mistakes that are left carry into the bokslut."""
    with new_session() as session, session.begin():
        seed = _seed(session, learner_id)
        stored = _stored(session, learner_id, seed)
    months = []
    for sc in all_months():
        month, mine = _month(sc, seed), _of_month(sc, stored)
        booked = set(_groups(mine))
        if not {e.id for e in sc.events} | {sc.reconciliation_id} <= booked:
            return None
        months.append(own_books.MonthBooks(dict(month.journal.opening),
                                           own_books.balances(_journal(month, mine)),
                                           own_books.reference_closing(sc, month)))
    return seed, tuple(months)

def employer_declaration(learner_id: uuid.UUID, lang: str = "sv") -> AgiView:
    """The month's arbetsgivardeklaration from the pay run: an individuppgift per employee
    (ruta 011 bruttolön, 012 förmåner, 001 avdragen skatt) and the avgifter per person, as
    Skatteverket's e-tjänst computes them, against what the learner booked on 2710 and 2731
    for the month's salaries."""
    sc, _, stored = _run(learner_id)
    salary = next((e for e in sc.events if e.recept == "lon_manad"), None)
    fee_event = next((e for e in sc.events if e.recept == "arbetsgivaravgifter_manad"), None)
    period = month_label(sc.month_start, lang)
    if salary is None:
        return AgiView(False, period, (), "", "", "", "", False, False, "")
    rate = practice.recipe_context().params.value_for(payroll.EMPLOYER_FEE_KEY, salary.datum)
    rows, taxes, fees = [], [], []
    for employee in sc.employees:
        gross = Money(employee.bruttolon_ore)
        tax = recipes.tax_withheld(gross, employee.skatt_procent)
        fee = gross.percent(rate)
        taxes.append(tax)
        fees.append(fee)
        rows.append(AgiRowView(employee.namn, _amount(gross), _amount(Money.zero()),
                               _amount(tax), _amount(fee)))
    groups = _groups(stored)

    def credited(event: Event | None, account: int) -> Money | None:
        if event is None or event.id not in groups:
            return None
        return total([ln.amount for item in groups[event.id] for ln in item.voucher.lines
                      if ln.account == account and ln.side is Side.KREDIT])

    booked_tax, booked_fees = credited(salary, 2710), credited(fee_event, 2731)
    tax_total, fee_total = total(taxes), total(fees)
    return AgiView(True, period, tuple(rows), _amount(tax_total), _amount(fee_total),
                   _amount(booked_tax) if booked_tax is not None else "",
                   _amount(booked_fees) if booked_fees is not None else "",
                   booked_tax == tax_total, booked_fees == fee_total,
                   recipes.percent_text(rate))

def sie_file(learner_id: uuid.UUID) -> tuple[str, bytes]:
    """The learner's books for the current month as an SIE 4E file, with its file name."""
    sc, seed, stored = _run(learner_id)
    journal = _journal(_month(sc, seed), stored)
    closing = {n: a.closing for n, a in ledger(journal).items()}
    year = sc.month_start.year
    company = sie.SieCompany(sc.company.namn, dt.date(year, 1, 1), dt.date(year, 12, 31))
    data = sie.export(journal.chart, company, journal.opening, journal.vouchers, closing,
                      practice.today())
    return f"nordvik_{sc.key}.se", data


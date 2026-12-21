"""Use cases for the bokslut workspace: book the bokslutsposter, read the årsredovisning,
fill in Inkomstdeklaration 2 and see next year's ingående balanser.

The learner's verifikationer are stored like the simulator's (sim_voucher) under the
workspace's own serie and a run number of its own, a negative sim_seed that the
simulator never draws. Every booking that balances is stored, right or wrong, and a
wrong one is put right with a rättelse, graded on the net effect as in the simulator.
The inputs for the årsredovisning and the deklaration are kept in the learner's settings.
The bokslut opens from the scenario's råbalans, or, when the learner chooses it after
booking every document of the simulator's months, from the learner's own books plus the
supplied rest of the year (simulator.own_books). That start is kept in the settings as a
snapshot, so later changes in the simulator do not move it.
The scenario has status utkast until it is reviewed, and the page is shown only when
drafts are shown.
"""

import uuid
from collections.abc import Mapping, Sequence
from dataclasses import replace
from fractions import Fraction
from functools import lru_cache
from typing import Any

from sqlalchemy.orm import Session

from ra.core import cashflow, reports, sie
from ra.core.ledger import Journal, ledger, post, trial_balance
from ra.core.money import Money
from ra.core.voucher import IssueCode, Side, Voucher, VoucherKey, VoucherLine, validate
from ra.learning import documents as learning_documents
from ra.learning import feedback
from ra.learning.grading import Grade
from ra.learning.recipes import RecipeResult
from ra.paths import content_root
from ra.services import accounts, practice
from ra.services import simulator as sim_service
from ra.services.formatting import format_date, format_ore
from ra.services.views import (
    AnnualReportLineView,
    AnnualReportView,
    BokslutOverviewView,
    BokslutStartView,
    BokslutTaskView,
    CheckView,
    DocumentView,
    FigureRowView,
    Ink2FieldView,
    Ink2View,
    InputProblem,
    KeyFiguresView,
    OpeningRowView,
    OutsideRowView,
    RowInput,
    SimSubmitResult,
    StartRowView,
    TrialBalanceRowView,
    TrialBalanceView,
    document_view,
    feedback_view,
    voucher_view,
)
from ra.simulator import evaluate, own_books
from ra.simulator import year_end as ye
from ra.storage import queries
from ra.storage.db import new_session

CONTEXT = "bokslut"
MAX_VOUCHERS = 200  # per learner and run, as the simulator caps a run
RUN_SETTING = "bokslut_run"
INPUTS_SETTING = "bokslut_inputs"
START_SETTING = "bokslut_start"
OWN_BOOKS = "egen"
STATUS_LOCKED, STATUS_NEW, STATUS_RIGHT, STATUS_WRONG = "last", "ny", "ratt", "fel"
INK2S_INPUTS = ("4.1", "4.3a", "4.3c", "4.5c", "4.15")
HIDDEN_FIGURES = frozenset({"skatt", "max_avsattning", "moms_att_betala"})
ISSUE_PROBLEMS = {
    IssueCode.UNBALANCED: InputProblem.OBALANS,
    IssueCode.TOO_FEW_LINES: InputProblem.OBALANS,
    IssueCode.MISSING_TEXT: InputProblem.TEXT_SAKNAS,
    IssueCode.UNKNOWN_ACCOUNT: InputProblem.KONTO_SAKNAS,
    IssueCode.NON_POSITIVE_AMOUNT: InputProblem.BELOPP_OLASLIGT,
}


class BokslutError(LookupError):
    """Unknown uppgift or a step that is not open yet."""


@lru_cache(maxsize=1)
def scenario() -> ye.YearEndFile:
    return ye.load(content_root())


def available() -> bool:
    """The workspace is offered when the scenario is published or drafts are shown."""
    try:
        status = scenario().status
    except (OSError, ye.YearEndError):
        return False
    return status != "utkast" or practice.show_drafts()


def _run(session: Session, learner_id: uuid.UUID) -> int:
    return int(queries.learner_settings(session, learner_id).get(RUN_SETTING, 1))


def _seed(run: int) -> int:
    return -run


def _stored(session: Session, learner_id: uuid.UUID) -> list[tuple[int, str | None, Voucher]]:
    """The run's verifikationer as (row id, uppgift id, voucher), in the order stored."""
    rows = queries.sim_vouchers(session, learner_id, _seed(_run(session, learner_id)))
    by_id = {voucher.id: voucher for voucher, _ in rows}
    stored = []
    for row, lines in rows:
        target = by_id.get(row.corrects_id) if row.corrects_id else None
        voucher = Voucher(row.series, row.entry_date, row.text, tuple(
            VoucherLine(ln.account_no, Side.DEBET if ln.debit_ore else Side.KREDIT,
                        Money(ln.debit_ore or ln.credit_ore)) for ln in lines),
            row.number, VoucherKey(target.series, target.number) if target else None)
        stored.append((row.id, row.document_id, voucher))
    return stored


Start = Mapping[int, Money] | None


def _amounts(raw: Mapping[str, int]) -> dict[int, Money]:
    return {int(n): Money(int(ore)) for n, ore in raw.items()}


def _start_setting(session: Session, learner_id: uuid.UUID) -> dict[str, Any]:
    raw = queries.learner_settings(session, learner_id).get(START_SETTING)
    return raw if isinstance(raw, dict) and raw.get("kalla") == OWN_BOOKS else {}


def _start(session: Session, learner_id: uuid.UUID) -> Start:
    """The ingående råbalans from the learner's own books, or None for the scenario's."""
    raw = _start_setting(session, learner_id)
    return _amounts(raw["raabalans"]) if raw else None


def _journal(vouchers: Sequence[Voucher], start: Start = None) -> Journal:
    """The råbalans with the given verifikationer; the journal numbers them itself."""
    journal = ye.open_year(scenario(), practice.recipe_context().chart, start)
    for voucher in vouchers:
        journal = post(journal, replace(voucher, number=None, corrects=None))
    return journal


def _groups(stored: Sequence[tuple[int, str | None, Voucher]]) -> dict[str, list[Voucher]]:
    groups: dict[str, list[Voucher]] = {}
    for _, task_id, voucher in stored:
        if task_id:
            groups.setdefault(task_id, []).append(voucher)
    return groups


def _key(task: ye.Task, groups: Mapping[str, list[Voucher]], start: Start) -> RecipeResult:
    """The task's key, from the råbalans and the learner's bookings for the tasks before it."""
    earlier: list[Voucher] = []
    for other in scenario().uppgifter:
        if other.id == task.id:
            break
        earlier += groups.get(other.id, [])
    return ye.task_key(scenario(), practice.recipe_context(), task, _journal(earlier, start))


def _grade(task: ye.Task, groups: Mapping[str, list[Voucher]],
           start: Start) -> tuple[Grade, RecipeResult]:
    solution = _key(task, groups, start)
    grade = evaluate.grade_group(practice.recipe_context().chart, solution,
                                 [v.lines for v in groups[task.id]])
    return grade, solution


def _statuses(groups: Mapping[str, list[Voucher]], start: Start) -> dict[str, str]:
    statuses: dict[str, str] = {}
    open_next = True
    for task in scenario().uppgifter:
        if task.id in groups:
            right = _grade(task, groups, start)[0].correct
            statuses[task.id] = STATUS_RIGHT if right else STATUS_WRONG
        else:
            statuses[task.id] = STATUS_NEW if open_next else STATUS_LOCKED
            open_next = False
    return statuses


def _task(task_id: str) -> ye.Task:
    task = next((t for t in scenario().uppgifter if t.id == task_id), None)
    if task is None:
        raise BokslutError(f"Unknown uppgift {task_id}")
    return task


def _document(task: ye.Task, solution: RecipeResult, lang: str) -> DocumentView:
    """The underlag: the recipe's template with the key's figures, the uppgift's own text,
    and for årets resultat the result accounts' totals."""
    templates = practice.library(lang).templates
    name = task.recept or {"momsomforing": "momsomforing_belopp",
                           "periodiseringsfond": "avsattning_periodiseringsfond",
                           "skatt": "beraknad_skatt"}.get(task.fran_bokforingen or "", "")
    if name in templates:
        document = learning_documents.render(templates[name], solution.figures, task.datum,
                                             HIDDEN_FIGURES)
        view = document_view(document, lang)
    else:
        view = DocumentView("internt_underlag", task.titel, "Internt underlag",
                            format_date(task.datum, lang), "", (), ())
    return replace(view, title=task.titel, text=task.text)


def _task_view(task: ye.Task, status: str, groups: Mapping[str, list[Voucher]],
               start: Start, lang: str) -> BokslutTaskView:
    chart = practice.recipe_context().chart
    booked = tuple(voucher_view(chart, v.lines) for v in groups.get(task.id, []))
    document = (_document(task, _key(task, groups, start), lang)
                if status != STATUS_LOCKED else None)
    skills = practice.library(lang).skills
    return BokslutTaskView(task.id, task.titel, format_date(task.datum, lang), status,
                           skills[task.kompetens].namn if task.kompetens in skills else "",
                           task.tips, document, booked)


def _trial_balance(journal: Journal) -> TrialBalanceView:
    chart = journal.chart
    balance = trial_balance(journal)
    rows = tuple(TrialBalanceRowView(
        a.number, chart[a.number].name,
        format_ore(a.closing.ore) if a.closing.ore > 0 else "",
        format_ore(-a.closing.ore) if a.closing.ore < 0 else "")
        for a in balance.accounts if a.closing.ore)
    return TrialBalanceView(rows, format_ore(balance.total_debet.ore),
                            format_ore(balance.total_kredit.ore), balance.balances)


def overview(learner_id: uuid.UUID, lang: str) -> BokslutOverviewView:
    """The uppgifter with their status, the råbalans as booked so far and the avstämning of
    the balance accounts against the underlag outside the books."""
    with new_session() as session:
        stored = _stored(session, learner_id)
        start = _start(session, learner_id)
    groups = _groups(stored)
    journal = _journal([v for _, _, v in stored], start)
    statuses = _statuses(groups, start)
    chart = journal.chart
    balances = ledger(journal)
    outside = tuple(OutsideRowView(
        row.konto, chart[row.konto].name, row.text, format_ore(row.belopp * 100),
        format_ore(_signed(balances, row.konto)),
        format_ore(_signed(balances, row.konto) - row.belopp * 100),
        _signed(balances, row.konto) == row.belopp * 100)
        for row in scenario().externa_underlag)
    tasks = tuple(_task_view(task, statuses[task.id], groups, start, lang)
                  for task in scenario().uppgifter)
    done = sum(1 for s in statuses.values() if s == STATUS_RIGHT)
    next_task = next((task.id for task in scenario().uppgifter
                      if statuses[task.id] in (STATUS_NEW, STATUS_WRONG)), None)
    return BokslutOverviewView(
        "Nordvik Kontorsmiljö AB",
        f"{format_date(scenario().rakenskapsar.fran, lang)} – "
        f"{format_date(scenario().rakenskapsar.till, lang)}",
        tasks, done, len(tasks), next_task, outside, _trial_balance(journal))


def _signed(balances: Mapping[int, Any], account: int) -> int:
    """A balance account's utgående balans as the underlag shows it: assets in debet,
    liabilities in kredit, both positive."""
    entry = balances.get(account)
    if entry is None:
        return 0
    closing = entry.closing.ore
    return closing if account < 2000 else -closing


def _result(lang: str, task: ye.Task, grade: Grade, solution: RecipeResult,
            label: str, recorded: practice.Recorded,
            group: Sequence[Voucher]) -> SimSubmitResult:
    chart, texts = practice.recipe_context().chart, practice.feedback_texts(lang)
    exercise = ye.as_exercise(task)
    treatment = feedback.kontering_treatment(texts, chart, solution)
    built = feedback.build(grade, exercise, practice.library(lang).rules[task.regel], texts,
                           treatment)
    mix = accounts.mixups(chart, [ln for v in group for ln in v.lines], solution,
                          built.codes, lang)
    return SimSubmitResult(feedback=feedback_view(chart, built, account_mix=mix),
                           voucher_label=label, xp=recorded.xp, total_xp=recorded.total_xp,
                           attempt_no=recorded.attempt_no, document_id=task.id,
                           rule_id=task.regel)


def _refusal(voucher: Voucher, count: int) -> tuple[InputProblem, ...]:
    """Why a verifikation cannot be stored, as in the simulator."""
    problems = [ISSUE_PROBLEMS.get(i.code, InputProblem.OBALANS)
                for i in validate(practice.recipe_context().chart, voucher)]
    if count >= MAX_VOUCHERS:
        problems.append(InputProblem.FOR_MANGA)
    return tuple(dict.fromkeys(problems))


def _book(learner_id: uuid.UUID, task_id: str, rows: Sequence[RowInput], lang: str,
          correcting: bool) -> SimSubmitResult:
    lines, problems = practice.parse_rows(rows)
    if problems:
        return SimSubmitResult(problems=problems)
    task = _task(task_id)
    chart = practice.recipe_context().chart
    with new_session() as session, session.begin():
        stored = _stored(session, learner_id)
        start = _start(session, learner_id)
        groups = _groups(stored)
        statuses = _statuses(groups, start)
        if statuses[task.id] == STATUS_LOCKED:
            return SimSubmitResult(problems=(InputProblem.INTE_I_INKORGEN,))
        if (task.id in groups) != correcting:
            return SimSubmitResult(problems=(InputProblem.REDAN_BOKFORD,))
        number = max((v.number or 0 for _, _, v in stored), default=0) + 1
        target = groups[task.id][0] if correcting else None
        text = f"Rättelse: {task.titel}" if correcting else task.titel
        voucher = Voucher(scenario().serie, task.datum, text, lines, number,
                          VoucherKey(target.series, target.number or 0) if target else None)
        refusal = _refusal(voucher, len(stored))
        if refusal:
            return SimSubmitResult(problems=refusal, totals=voucher_view(chart, lines))
        run = _run(session, learner_id)
        target_row = next((row_id for row_id, task_ref, v in stored
                           if task_ref == task.id and v.corrects is None), None)
        queries.add_sim_voucher(session, {
            "learner_id": learner_id, "sim_seed": _seed(run), "series": voucher.series,
            "number": number, "entry_date": voucher.date, "text": voucher.text,
            "document_id": task.id, "corrects_id": target_row if correcting else None,
        }, [{"account_no": ln.account,
             "debit_ore": ln.amount.ore if ln.side is Side.DEBET else 0,
             "credit_ore": ln.amount.ore if ln.side is Side.KREDIT else 0}
            for ln in voucher.lines])
        groups.setdefault(task.id, []).append(voucher)
        grade, solution = _grade(task, groups, start)
        recorded = practice.record_graded(session, learner_id, ye.as_exercise(task), run,
                                          grade, 0, CONTEXT, practice.today())
    return _result(lang, task, grade, solution, f"{voucher.series} {number}", recorded,
                   groups[task.id])


def submit(learner_id: uuid.UUID, task_id: str, rows: Sequence[RowInput],
           lang: str) -> SimSubmitResult:
    """Bokför an uppgift: refuse what core rejects, else store, grade and give feedback."""
    return _book(learner_id, task_id, rows, lang, correcting=False)


def correct(learner_id: uuid.UUID, task_id: str, rows: Sequence[RowInput],
            lang: str) -> SimSubmitResult:
    """Rättelse of a booked uppgift: a new verifikation that points at the first one; the
    uppgift is graded on the net effect of all its verifikationer."""
    return _book(learner_id, task_id, rows, lang, correcting=True)


def restart(learner_id: uuid.UUID) -> None:
    """Börja om: a new run from the same start; the old verifikationer stay stored but are
    no longer read."""
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, RUN_SETTING, _run(session, learner_id) + 1)
        queries.save_setting(session, learner_id, INPUTS_SETTING, {})


# --- Årsredovisning, INK2 and next year ---------------------------------------------------

def _inputs(session: Session, learner_id: uuid.UUID) -> ye.Inputs:
    raw = queries.learner_settings(session, learner_id).get(INPUTS_SETTING) or {}
    return ye.Inputs(average_employees=raw.get("medelantal"),
                     signers=frozenset(raw.get("underskrifter", ())),
                     carried_forward=raw.get("balanseras"),
                     ink2s={k: int(v) for k, v in (raw.get("ink2s") or {}).items()})


def save_report_inputs(learner_id: uuid.UUID, average_employees: int | None,
                       signers: Sequence[str], carried_forward: int | None) -> None:
    with new_session() as session, session.begin():
        raw = dict(queries.learner_settings(session, learner_id).get(INPUTS_SETTING) or {})
        raw.update(medelantal=average_employees, underskrifter=sorted(signers),
                   balanseras=carried_forward)
        queries.save_setting(session, learner_id, INPUTS_SETTING, raw)


def save_ink2s(learner_id: uuid.UUID, values: Mapping[str, int | None]) -> None:
    with new_session() as session, session.begin():
        raw = dict(queries.learner_settings(session, learner_id).get(INPUTS_SETTING) or {})
        raw["ink2s"] = {k: int(v) for k, v in values.items() if v}
        queries.save_setting(session, learner_id, INPUTS_SETTING, raw)


def _state(learner_id: uuid.UUID) -> tuple[Journal, set[str], ye.Inputs]:
    with new_session() as session:
        stored = _stored(session, learner_id)
        inputs = _inputs(session, learner_id)
        start = _start(session, learner_id)
    groups = _groups(stored)
    return _journal([v for _, _, v in stored], start), set(groups), inputs


def _kr(amount: int) -> str:
    """Whole kronor with the Swedish thousands space, as in the årsredovisning."""
    text = f"{abs(amount):,}".replace(",", " ")
    return f"−{text}" if amount < 0 else text


def _report_lines(lines: Sequence[ye.Line]) -> tuple[AnnualReportLineView, ...]:
    return tuple(AnnualReportLineView(ln.code, ln.label, _kr(ln.this_year), _kr(ln.last_year))
                 for ln in lines)


def annual_report(learner_id: uuid.UUID, lang: str) -> AnnualReportView:
    """The årsredovisning from the learner's own books, with the learner's inputs and the
    checks on it."""
    journal, booked, inputs = _state(learner_id)
    chart = journal.chart
    sc = scenario()
    report = ye.annual_report(sc, chart, journal)
    checks = ye.report_checks(sc, chart, journal, booked, inputs)
    note = report.equipment
    return AnnualReportView(
        company="Nordvik Kontorsmiljö AB", orgnr="559214-7387",
        period=f"{format_date(sc.rakenskapsar.fran, lang)} – "
               f"{format_date(sc.rakenskapsar.till, lang)}",
        year=sc.rakenskapsar.till.year,
        activity=("Nordvik säljer kontorsmöbler till företag och gör ergonomigenomgångar på "
                  "kundernas arbetsplatser. Bolaget har sitt säte i Sundsvall."),
        events=sc.vasentliga_handelser,
        multi_year=tuple((str(y.ar), _kr(y.nettoomsattning),
                          _kr(y.resultat_efter_finansiella_poster), f"{y.soliditet} %")
                         for y in report.multi_year),
        equity_changes=tuple((c.label, _kr(c.share_capital), _kr(c.retained),
                              _kr(c.year_result)) for c in report.equity_changes),
        free_equity=_kr(report.free_equity),
        retained=_kr(report.free_equity - report.net_result),
        net_result=_kr(report.net_result),
        dividend=_kr(sc.styrelsens_forslag_utdelning),
        carried_forward=_kr(inputs.carried_forward) if inputs.carried_forward is not None
        else "",
        carried_value=inputs.carried_forward,
        income=_report_lines(report.income),
        operating_result=_kr(report.operating_result),
        result_after_financial=_kr(report.result_after_financial),
        result_before_tax=_kr(report.result_before_tax),
        assets=_report_lines(report.assets),
        equity_and_liabilities=_report_lines(report.equity_and_liabilities),
        total_assets=_kr(report.total_assets),
        total_equity_and_liabilities=_kr(report.total_equity_and_liabilities),
        last_total=_kr(report.last_total_assets),
        principles=sc.redovisningsprinciper,
        average_employees=inputs.average_employees,
        equipment=(("Ingående anskaffningsvärde", _kr(note.cost_start)),
                   ("Inköp", _kr(note.additions)),
                   ("Avyttringar", _kr(-note.disposals)),
                   ("Utgående anskaffningsvärde", _kr(note.cost_end)),
                   ("Ingående avskrivningar", _kr(-note.depreciation_start)),
                   ("Avyttringar", _kr(note.depreciation_disposed)),
                   ("Årets avskrivningar", _kr(-note.depreciation_year)),
                   ("Utgående avskrivningar", _kr(-note.depreciation_end)),
                   ("Redovisat värde", _kr(note.carrying))),
        board=tuple((m.namn, m.roll) for m in sc.styrelse),
        signers=tuple(sorted(inputs.signers)),
        signature_date=format_date(sc.underskriftsdatum, lang),
        checks=tuple(CheckView(c.id, c.passed) for c in checks),
    )


def ink2(learner_id: uuid.UUID) -> Ink2View:
    """INK2R from the learner's books, and INK2S as the learner filled it in, each field
    marked against what the books give."""
    from ra.core import ink2 as core_ink2
    journal, _, inputs = _state(learner_id)
    chart = journal.chart
    form = core_ink2.load_ink2(content_root() / "ink2.yaml")
    income = reports.income_statement(chart, journal, year_to_date=True)
    sheet = reports.balance_sheet(chart, journal)
    statement = tuple(Ink2FieldView(v.field.number, v.field.code, v.field.text, _kr(v.kronor),
                                    None, None)
                      for v in core_ink2.statement_fields(form, income, sheet))
    expected = ye.ink2s_expected(scenario(), chart, journal)
    entered = dict(inputs.ink2s)
    adjustments = tuple(Ink2FieldView(
        number, form.field(number).code, form.field(number).text, None,
        entered.get(number), (entered.get(number) == expected.get(number, 0))
        if entered else None) for number in INK2S_INPUTS)
    return Ink2View(form.version, statement, adjustments, bool(entered),
                    all(f.ok for f in adjustments) if entered else False)


def next_year(learner_id: uuid.UUID) -> tuple[OpeningRowView, ...]:
    """Next year's ingående balanser, empty until årets resultat is booked."""
    journal, _, _ = _state(learner_id)
    if reports.result_to_date(journal.chart, journal).ore != 0:
        return ()
    chart = journal.chart
    return tuple(OpeningRowView(n, chart[n].name,
                                format_ore(m.ore) if m.ore > 0 else "",
                                format_ore(-m.ore) if m.ore < 0 else "")
                 for n, m in sorted(ye.next_year_opening(chart, journal).items()))

# --- Where the bokslut starts -------------------------------------------------------------

def own_books_available(learner_id: uuid.UUID) -> bool:
    """True when every document and bankavstämning of the learner's current simulator run
    is booked."""
    return sim_service.own_books_months(learner_id) is not None


def _encode(amounts: Mapping[int, Money]) -> dict[str, int]:
    return {str(n): m.ore for n, m in amounts.items()}


def start_from_own_books(learner_id: uuid.UUID) -> bool:
    """Start a new bokslut run from the learner's own books after the simulator's months
    and the supplied rest of the year. False, and nothing changed, while a document or a
    bankavstämning in the simulator is not booked."""
    found = sim_service.own_books_months(learner_id)
    if found is None:
        return False
    seed, months = found
    start = own_books.year_start(ye.raabalans(scenario()), months)
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, START_SETTING, {
            "kalla": OWN_BOOKS, "seed": seed, "eget": _encode(start.own),
            "ovrigt": _encode(start.given), "raabalans": _encode(start.raabalans)})
    restart(learner_id)
    return True


def start_from_scenario(learner_id: uuid.UUID) -> None:
    """Start a new bokslut run from the scenario's råbalans."""
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, START_SETTING, {})
    restart(learner_id)


def _signed_text(amount: Money | None) -> str:
    return format_ore(amount.ore) if amount is not None and amount.ore else ""


def start_view(learner_id: uuid.UUID) -> BokslutStartView:
    """The current start, whether the learner's own books can be used, and for a start from
    them, each account's own balance, the rest of the year and the råbalans."""
    with new_session() as session:
        raw = _start_setting(session, learner_id)
    available = own_books_available(learner_id)
    if not raw:
        return BokslutStartView(False, available, ())
    own, rest, start = (_amounts(raw[k]) for k in ("eget", "ovrigt", "raabalans"))
    chart = practice.recipe_context().chart
    rows = tuple(StartRowView(n, chart[n].name, _signed_text(own.get(n)),
                              _signed_text(rest.get(n)), _signed_text(start.get(n)))
                 for n in sorted(set(own) | set(rest) | set(start)))
    return BokslutStartView(True, available, rows)

# --- Nyckeltal and kassaflödesanalys (version 2.0, phase 3) -------------------------------

TAX_RATE_KEY = "bolagsskatt"
RATIO_TEXTS = (
    ("kassalikviditet", "Kassalikviditet",
     "Omsättningstillgångar utom varulager i procent av kortfristiga skulder"),
    ("soliditet", "Soliditet",
     "Justerat eget kapital i procent av balansomslutningen"),
    ("rorelsemarginal", "Rörelsemarginal", "Rörelseresultat i procent av nettoomsättningen"),
    ("avkastning_totalt_kapital", "Avkastning på totalt kapital",
     "Rörelseresultat plus finansiella intäkter i procent av balansomslutningen"),
    ("skuldsattningsgrad", "Skuldsättningsgrad",
     "Avsättningar och skulder med uppskjuten skatt i procent av justerat eget kapital"),
    ("rantetackningsgrad", "Räntetäckningsgrad",
     "Rörelseresultat plus finansiella intäkter delat med finansiella kostnader"),
)


def _last_year(rate: Fraction) -> cashflow.KeyFigures:
    """Last year's nyckeltal: the balances at its end are this year's ingående balanser,
    and its resultaträkning is the jämförelsetal of the årsredovisning."""
    lines = scenario().jamforelsetal.resultatrakning
    operating = sum(lines.get(code, 0) for code, _ in reports.OPERATING_LINES)
    income = lines.get("rr.ranteintakter", 0)
    costs = -lines.get("rr.rantekostnader", 0)
    result = cashflow.YearResult(ye.kr(lines.get("rr.nettoomsattning", 0)), ye.kr(operating),
                                 ye.kr(income), ye.kr(costs))
    return cashflow.key_figures(sim_service.scenario().opening_balances(), rate, result)


def _ratio_text(key: str, value: Any) -> str:
    if value is None:
        return "–"
    if key == "rantetackningsgrad":
        return _percent(value).replace(" %", " ggr")
    return _percent(value)


def _percent(value: Any) -> str:
    """One decimal, half away from zero, with a decimal comma."""
    tenths = int(abs(value) * 10 + Fraction(1, 2))
    sign = "-" if value < 0 and tenths else ""
    return f"{sign}{tenths // 10},{tenths % 10} %"


def key_figures(learner_id: uuid.UUID) -> KeyFiguresView:
    """The nyckeltal (SCB) and the kassaflödesanalys (K3 kapitel 7) from the learner's books,
    once årets resultat is booked; the year starts from January's ingående balanser."""
    journal, _, _ = _state(learner_id)
    chart = journal.chart
    if reports.result_to_date(chart, journal).ore != 0:
        return KeyFiguresView((), (), False)
    closing = {n: a.closing for n, a in ledger(journal).items() if a.closing.ore}
    opening = sim_service.scenario().opening_balances()
    result = reports.income_statement(chart, journal, year_to_date=True).net_result
    rate = practice.recipe_context().params.value_for(TAX_RATE_KEY, scenario().rakenskapsar.till)
    figures, last = cashflow.key_figures(closing, rate), _last_year(rate)
    ratios = tuple(FigureRowView(label, _ratio_text(key, getattr(figures, key)), formula,
                                 last_year=_ratio_text(key, getattr(last, key)))
                   for key, label, formula in RATIO_TEXTS)
    try:
        flow = cashflow.cash_flow(opening, closing, result)
    except cashflow.CashFlowError:
        return KeyFiguresView(ratios, (), False)
    row = FigureRowView
    lines = (
        row("Årets resultat", format_ore(flow.result.ore)),
        row("Avskrivningar", format_ore(flow.depreciation.ore)),
        row("Förändring av periodiseringsfonder", format_ore(flow.reserves.ore)),
        row("Kassaflöde före förändring av rörelsekapital",
            format_ore(flow.before_working_capital.ore), total=True),
        row("Förändring av varulager", format_ore(flow.inventory.ore)),
        row("Förändring av kundfordringar", format_ore(flow.receivables.ore)),
        row("Förändring av övriga rörelsefordringar", format_ore(flow.other_receivables.ore)),
        row("Förändring av leverantörsskulder", format_ore(flow.payables.ore)),
        row("Förändring av övriga rörelseskulder", format_ore(flow.other_liabilities.ore)),
        row("Kassaflöde från den löpande verksamheten", format_ore(flow.operating.ore),
            total=True),
        row("Kassaflöde från investeringsverksamheten", format_ore(flow.investing.ore),
            total=True),
        row("Kassaflöde från finansieringsverksamheten", format_ore(flow.financing.ore),
            total=True),
        row("Årets kassaflöde", format_ore(flow.net.ore), total=True),
        row("Likvida medel vid årets början", format_ore(flow.cash_opening.ore)),
        row("Likvida medel vid årets slut", format_ore(flow.cash_closing.ore), total=True),
    )
    return KeyFiguresView(ratios, lines, True)

def sie_file(learner_id: uuid.UUID) -> tuple[str, bytes]:
    """The learner's bokslut as an SIE 4E file, with its file name."""
    journal, _, _ = _state(learner_id)
    closing = {n: a.closing for n, a in ledger(journal).items()}
    year = scenario().rakenskapsar
    company = sie.SieCompany("Nordvik Kontorsmiljö AB", year.fran, year.till)
    data = sie.export(journal.chart, company, journal.opening, journal.vouchers, closing,
                      practice.today())
    return f"nordvik_bokslut_{year.till.year}.se", data


"""View models the interface renders. Amounts and dates arrive formatted as text."""

import datetime as dt
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

from ra.core.chart import Chart
from ra.core.money import Money, total
from ra.core.voucher import Side, VoucherLine
from ra.learning.documents import Document
from ra.learning.feedback import Feedback
from ra.learning.mastery import SkillLevel
from ra.services.formatting import format_date, format_ore


class InputProblem(StrEnum):
    """Why an answer could not be read; the interface words each one."""

    BELOPP_OLASLIGT = "belopp_olasligt"
    KONTO_SAKNAS = "konto_saknas"
    BADA_SIDOR = "bada_sidor"
    TOMT_SVAR = "tomt_svar"
    OBALANS = "obalans"
    TEXT_SAKNAS = "text_saknas"
    DATUM_UTANFOR = "datum_utanfor"
    REDAN_BOKFORD = "redan_bokford"
    INTE_I_INKORGEN = "inte_i_inkorgen"
    FOR_MANGA = "for_manga"


@dataclass(frozen=True)
class RowInput:
    """One row of the verifikation grid as typed: account label, debet and kredit text."""

    account: str | None
    debet: str = ""
    kredit: str = ""


@dataclass(frozen=True)
class KedjaInput:
    """Kedja answer: the rows of each step's verifikation, in step order."""

    steps: tuple[tuple[RowInput, ...], ...]


@dataclass(frozen=True)
class AvstamningInput:
    """Avstämning answer: indexes of the marked kontoutdrag lines and the booked rows."""

    marked: frozenset[int]
    rows: tuple[RowInput, ...]


@dataclass(frozen=True)
class AccountOption:
    number: int
    label: str


@dataclass(frozen=True)
class VoucherRowView:
    account: int
    name: str
    debet: str
    kredit: str


@dataclass(frozen=True)
class TAccountView:
    """One account drawn as a T-konto: its debet and kredit amounts in the verifikation, and
    the sum of a side when the side has more than one amount (empty otherwise)."""

    account: int
    name: str
    debet: tuple[str, ...]
    kredit: tuple[str, ...]
    sum_debet: str
    sum_kredit: str


@dataclass(frozen=True)
class VoucherView:
    """Konto, kontonamn, debet, kredit, totals and whether the verifikation balances, and the
    same rows as one T-konto per account."""

    rows: tuple[VoucherRowView, ...]
    total_debet: str
    total_kredit: str
    difference: str
    balanced: bool
    t_accounts: tuple[TAccountView, ...] = ()


@dataclass(frozen=True)
class DocumentView:
    kind: str
    title: str
    counterparty: str
    date: str
    text: str
    rows: tuple[tuple[str, str | None], ...]
    totals: tuple[tuple[str, str | None], ...]


@dataclass(frozen=True)
class StatementLineView:
    """A line on a kontoutdrag or in the huvudbok: date, text and signed amount."""

    index: int
    date: str
    text: str
    amount: str


@dataclass(frozen=True)
class ExerciseView:
    exercise_id: str
    seed: int
    typ: str
    skill_id: str
    difficulty: str
    instruction: str
    hint: str
    document: DocumentView | None = None
    question: str = ""
    options: tuple[str, ...] = ()
    option_order: tuple[int, ...] = ()  # indices into options, in the order they are shown
    chain_documents: tuple[DocumentView, ...] = ()  # kedja: one underlag per step
    categories: tuple[str, ...] = ()
    items: tuple[str, ...] = ()
    booked: VoucherView | None = None
    statement: tuple[StatementLineView, ...] = ()
    ledger: tuple[StatementLineView, ...] = ()
    story_by_ai: bool = False


@dataclass(frozen=True)
class SkillChoice:
    skill_id: str
    name: str
    difficulties: tuple[str, ...]


@dataclass(frozen=True)
class SkillView:
    skill_id: str
    name: str
    state: SkillLevel
    total: int
    recent_percent: int | None
    due_on: str | None


@dataclass(frozen=True)
class PlannedSkillView:
    """A skill planned for repetition, with its successful repetitions so far."""

    skill_id: str
    name: str
    repetitions_ok: int


@dataclass(frozen=True)
class RepetitionDayView:
    on: dt.date
    label: str
    skills: tuple[PlannedSkillView, ...]


@dataclass(frozen=True)
class RepetitionPlanView:
    """Today first, holding every skill due today or earlier, then the next six days."""

    days: tuple[RepetitionDayView, ...]


@dataclass(frozen=True)
class CalcStepView:
    """One step of a beräkning for the calculation chain in the feedback: ``left`` combined
    with ``right`` gives ``result``. The names are in the feedback's language, the values
    are the recipe's own, formatted."""

    name: str
    left_name: str
    left: str
    operation: str  # procent, moms_i_brutto, manader, minus or plus
    right_name: str
    right: str  # an amount, a rate in procent or a number of months
    base: str  # moms_i_brutto: 100 plus the rate; empty otherwise
    result: str
    rounded: bool = False  # manader: rounded down to whole öre, the rest in the last month


@dataclass(frozen=True)
class AccountMixView:
    """An account the learner chose where the key has another one on the same side, with
    what each account is used for (empty when the account has no text)."""

    chosen: str
    right: str
    chosen_use: str
    right_use: str


@dataclass(frozen=True)
class FeedbackView:
    correct: bool
    heading: str
    what: str
    why: str
    treatment: str
    treatment_voucher: VoucherView | None
    notes: tuple[str, ...]
    rule_title: str
    rule_reference: str
    rule_url: str
    rule_id: str
    rule_checked: str  # the date the source was last checked
    tip: str
    codes: tuple[str, ...]
    treatment_steps: tuple[tuple[str, VoucherView], ...] = ()  # kedja: title and verifikation
    calc_steps: tuple[CalcStepView, ...] = ()  # beräkning: the calculation as a chain
    account_mix: tuple[AccountMixView, ...] = ()  # kontering: the accounts mixed up


@dataclass(frozen=True)
class SubmitResult:
    """Feedback and progress after a graded answer, or the problems that stopped grading."""

    problems: tuple[InputProblem, ...] = ()
    feedback: FeedbackView | None = None
    xp: int = 0
    total_xp: int = 0
    attempt_no: int = 0
    xp_capped: bool = False
    skill: SkillView | None = None
    answer: tuple[str, ...] = ()


@dataclass(frozen=True)
class ExamSummaryView:
    """One exam in the list: size, pass mark and the learner's best result so far."""

    exam_id: str
    title: str
    items: int
    pass_percent: int
    best_correct: int | None
    best_percent: int | None
    passed: bool
    attempts: int


@dataclass(frozen=True)
class ExamView:
    """An exam in progress: its items as exercise views, without tips or feedback."""

    exam_id: str
    seed: int
    title: str
    pass_percent: int
    items: tuple[ExerciseView, ...]


@dataclass(frozen=True)
class ExamItemResultView:
    number: int
    correct: bool
    feedback: FeedbackView
    problems: tuple[InputProblem, ...]
    answer: tuple[str, ...] = ()  # the answer given, as text lines
    skill_id: str = ""  # the item's skill, for the result per skill (U3.6)
    skill_name: str = ""


@dataclass(frozen=True)
class ExamAttemptView:
    """One submitted attempt of an exam, for the list of earlier attempts."""

    result_id: int
    taken_on: str
    correct: int
    total: int
    percent: int
    passed: bool
    reviewable: bool  # False for attempts stored before answers were kept


@dataclass(frozen=True)
class ExamResultView:
    """Score, pass or fail and the feedback per item after submission."""

    exam_id: str
    title: str
    correct: int
    total: int
    percent: int
    pass_percent: int
    passed: bool
    items: tuple[ExamItemResultView, ...]
    badge: str | None
    taken_on: str = ""  # set when an earlier attempt is reviewed


@dataclass(frozen=True)
class PlacementView:
    """A placeringstest in progress: its ten items as exercise views."""

    seed: int
    items: tuple[ExerciseView, ...]


@dataclass(frozen=True)
class PlacementResultView:
    """Right items, the recommended lesson and the feedback per item."""

    correct: int
    total: int
    lesson_id: str
    lesson_title: str
    all_right: bool
    items: tuple[ExamItemResultView, ...]


class NextStep(StrEnum):
    """The one recommended next step on Översikt, in order of priority."""

    REPETITION = "repetition"
    SKILL = "skill"
    LESSON = "lesson"
    SIMULATOR = "simulator"


@dataclass(frozen=True)
class NextStepView:
    kind: NextStep
    target_id: str | None = None
    title: str = ""


@dataclass(frozen=True)
class ActivityDayView:
    on: dt.date
    label: str
    correct: int
    wrong: int


@dataclass(frozen=True)
class LevelView:
    """Nivå and XP; ``next_needs_role`` names the role target that holds back the next level."""

    name: str
    xp: int
    next_name: str | None
    xp_to_next: int | None
    next_needs_role: str | None


@dataclass(frozen=True)
class OverviewView:
    has_history: bool
    next_step: NextStepView
    due_count: int
    streak: int
    longest_streak: int
    level: LevelView
    weakest: tuple[SkillView, ...]
    activity: tuple[ActivityDayView, ...]
    right_this_week: int = 0  # right answers in the last 7 days, today included
    right_last_week: int = 0  # right answers in the 7 days before those


@dataclass(frozen=True)
class ProfileSkillView:
    skill_id: str
    name: str
    module_title: str
    state: SkillLevel
    recent_percent: int | None
    total: int
    last_on: str | None
    due_on: str | None = None  # the next repetition (U5.1)
    repetitions_ok: int = 0  # successful repetitions on later days, toward Befäst


@dataclass(frozen=True)
class RoleProgressView:
    """Skills of a role target at Kompetent or Befäst, and the ones still missing."""

    name: str
    done: int
    total: int
    missing: tuple[str, ...]


@dataclass(frozen=True)
class PassedExamView:
    title: str
    correct: int
    total: int
    percent: int
    on: str


@dataclass(frozen=True)
class ProfileView:
    has_history: bool
    skills: tuple[ProfileSkillView, ...]
    roles: tuple[RoleProgressView, ...]
    exams: tuple[PassedExamView, ...]


@dataclass(frozen=True)
class BadgeView:
    name: str
    description: str
    earned: bool


@dataclass(frozen=True)
class LevelRowView:
    """One nivå with its XP threshold, the role target it needs and whether it is reached."""

    name: str
    min_xp: int
    role: str | None
    reached: bool


@dataclass(frozen=True)
class AchievementsView:
    badges: tuple[BadgeView, ...]
    level: LevelView
    levels: tuple[LevelRowView, ...]


@dataclass(frozen=True)
class ChallengeItemView:
    """One of Dagens utmaning's items; ``right`` is the first answer's result, if any."""

    exercise_id: str
    seed: int
    skill_name: str
    right: bool | None


@dataclass(frozen=True)
class ChallengeView:
    on: str
    items: tuple[ChallengeItemView, ...]

    @property
    def done(self) -> int:
        return sum(item.right is not None for item in self.items)

    @property
    def right(self) -> int:
        return sum(item.right is True for item in self.items)


class TutorStatus(StrEnum):
    """Why the tutor shows text or the page's own message instead."""

    OK = "ok"
    DECLINED = "declined"
    NOT_AVAILABLE = "not_available"
    SESSION_FULL = "session_full"
    DAILY_FULL = "daily_full"


@dataclass(frozen=True)
class TutorReply:
    """Model text that passed the guard, or None and the status the page words."""

    text: str | None
    status: TutorStatus


@dataclass(frozen=True)
class CompanyView:
    """The simulator's company: name, numbers, business, month and redovisningsval."""

    name: str
    orgnr: str
    vat_number: str
    description: str
    month: str
    first_day: str
    last_day: str
    choices: tuple[str, ...]
    first_on: dt.date
    last_on: dt.date
    key: str = ""
    from_previous: bool = False  # a later month, opened from the month before


@dataclass(frozen=True)
class SimMonthView:
    """A month the learner can choose in the simulator."""

    key: str
    label: str
    current: bool


@dataclass(frozen=True)
class InboxItemView:
    """One document in the Inkorg; ``status`` is ny, bokford or rattad."""

    event_id: str
    date: str
    title: str
    kind: str
    counterparty: str
    status: str
    correct: bool | None
    vouchers: tuple[str, ...]
    on: dt.date
    amount: str = ""  # the document's total as the document shows it (U4.3)


@dataclass(frozen=True)
class SimNextActionView:
    """The one next step in the month: ``kind`` is dokument (book or correct ``event_id``),
    avstamning (the bankavstämning) or klar (every uppdrag is done)."""

    kind: str
    event_id: str | None = None
    title: str = ""
    date: str = ""
    booked: bool = False  # the document is booked but not right: the step is a rättelse


@dataclass(frozen=True)
class SimOverviewView:
    """Where the learner stands in the month, for the simulator's overview strip (U4.1)."""

    current_day: str
    missions_done: int
    missions_total: int
    documents_total: int
    documents_right: int
    documents_booked: int
    documents_new: int  # arrived and not booked
    documents_waiting: int  # not arrived yet
    vouchers: int  # booked this month, the ingående balanser not counted
    corrections: int
    next_action: SimNextActionView


@dataclass(frozen=True)
class ComingDocumentView:
    """A document that has not arrived: its date and title, and no way to open it."""

    date: str
    title: str


@dataclass(frozen=True)
class InboxView:
    current_day: str
    items: tuple[InboxItemView, ...]
    waiting: int
    done: bool
    coming: tuple[ComingDocumentView, ...]  # the documents that wait, in date order
    next_label: str  # the number the next verifikation gets


@dataclass(frozen=True)
class SimVoucherView:
    """A stored verifikation with its links: the one it corrects and those correcting it."""

    voucher_id: int | None
    label: str
    date: str
    text: str
    event_id: str | None
    corrects: str | None
    corrected_by: tuple[str, ...]
    voucher: VoucherView


@dataclass(frozen=True)
class SimSubmitResult:
    """Feedback after a booking, or why it was refused (with the totals for an obalans)."""

    problems: tuple[InputProblem, ...] = ()
    totals: VoucherView | None = None
    feedback: FeedbackView | None = None
    voucher_label: str = ""
    xp: int = 0
    total_xp: int = 0
    attempt_no: int = 0
    document_id: str = ""  # the event booked, for the AI explanation; empty for the avstämning
    rule_id: str = ""
    answer: tuple[str, ...] = ()  # the booked rows as text, the original and its rättelser


@dataclass(frozen=True)
class LedgerEntryView:
    date: str
    label: str
    text: str
    debet: str
    kredit: str


@dataclass(frozen=True)
class LedgerAccountView:
    """One konto in the huvudbok: ingående balans, each entry and utgående balans."""

    number: int
    name: str
    opening: str
    debet: str
    kredit: str
    closing: str
    entries: tuple[LedgerEntryView, ...]


@dataclass(frozen=True)
class TrialBalanceRowView:
    number: int
    name: str
    debet: str
    kredit: str


@dataclass(frozen=True)
class TrialBalanceView:
    rows: tuple[TrialBalanceRowView, ...]
    total_debet: str
    total_kredit: str
    balanced: bool


@dataclass(frozen=True)
class ReportLineView:
    label: str
    amount: str
    ore: int = 0  # the same amount in öre, for the report charts (U4.7)


@dataclass(frozen=True)
class IncomeStatementView:
    operating: tuple[ReportLineView, ...]
    operating_result: str
    financial: tuple[ReportLineView, ...]
    result_after_financial: str
    tax: tuple[ReportLineView, ...]
    net_result: str
    operating_result_ore: int = 0  # the totals in öre, for the result chart (U4.7)
    result_after_financial_ore: int = 0
    net_result_ore: int = 0


@dataclass(frozen=True)
class BalanceSheetView:
    assets: tuple[ReportLineView, ...]
    total_assets: str
    equity_and_liabilities: tuple[ReportLineView, ...]
    total_equity_and_liabilities: str
    balanced: bool


@dataclass(frozen=True)
class VatReportView:
    """Momsrapport as (fält, amount) pairs; the interface names each fält. The net is
    fält 49, moms to pay when ``to_pay`` and to get back otherwise."""

    rows: tuple[tuple[str, str], ...]
    net: str
    to_pay: bool
    output_vat: str = ""  # utgående moms in all, fält 10 to 12 and 30 (U4.7)
    input_vat: str = ""  # ingående moms, fält 48
    output_ore: int = 0
    input_ore: int = 0
    net_ore: int = 0  # utgående minus ingående moms, positive when there is moms to pay


@dataclass(frozen=True)
class ReportChangeView:
    """One report line in two versions, for a comparison: ``first`` and ``second`` as
    formatted amounts, ``difference`` as second minus first, and all three in öre for the
    bars."""

    label: str
    first: str
    second: str
    difference: str
    first_ore: int
    second_ore: int
    difference_ore: int


@dataclass(frozen=True)
class FacitComparisonView:
    """The learner's reports beside what the correct bookings of the same documents give,
    line by line; ``first`` is the facit and ``second`` the learner's figure."""

    documents: int  # documents booked so far, which the comparison covers
    reconciled: bool  # the bankavstämning is booked and included
    income: tuple[ReportChangeView, ...]
    balance: tuple[ReportChangeView, ...]
    net_result: ReportChangeView
    accounts: tuple[ReportChangeView, ...] = ()  # only the accounts whose balance differs


@dataclass(frozen=True)
class SimReportsView:
    vouchers: tuple[SimVoucherView, ...]
    ledger: tuple[LedgerAccountView, ...]
    trial_balance: TrialBalanceView
    income: IncomeStatementView
    balance: BalanceSheetView
    vat: VatReportView
    balance_changes: tuple[ReportChangeView, ...] = ()  # ingående to utgående per line
    comparison: FacitComparisonView | None = None  # the learner's reports against facit


@dataclass(frozen=True)
class CorrectionView:
    """A corrected document: the original verifikation, its rättelser, and their combined
    effect per account, which is what the document is graded on (U4.5)."""

    original: SimVoucherView
    corrections: tuple[SimVoucherView, ...]
    combined: VoucherView


@dataclass(frozen=True)
class MissionView:
    """One uppdrag; ``status`` is klart, pagar or vantar. ``next_event`` is the document to
    open next, ``reconciliation`` marks the bankavstämning."""

    mission_id: str
    group: str
    title: str
    description: str
    status: str
    done: int
    total: int
    next_event: str | None
    reconciliation: bool


@dataclass(frozen=True)
class ReconciliationView:
    """Kontoutdrag beside the bank account in the huvudbok, with both balances.

    ``ready`` is true when every document that moves the bank is booked; ``complete``
    when the ledger balance equals the kontoutdrag's closing balance."""

    statement: tuple[StatementLineView, ...]
    ledger: tuple[StatementLineView, ...]
    statement_opening: str
    statement_closing: str
    ledger_closing: str
    difference: str
    ready: bool
    complete: bool
    booked: tuple[SimVoucherView, ...]
    last_on: dt.date


@dataclass(frozen=True)
class SkillAccuracyView:
    skill_id: str
    name: str
    correct: int
    total: int
    percent: int


@dataclass(frozen=True)
class MonthSummaryView:
    """The month's result: reports, accuracy per skill at the first booking, and the badge."""

    complete: bool
    income: IncomeStatementView
    balance: BalanceSheetView
    skills: tuple[SkillAccuracyView, ...]
    badge: bool


def _amount_text(amount: Money) -> str:
    return format_ore(amount.ore) if amount.ore else ""


def _side_sum(amounts: list[Money]) -> str:
    return format_ore(total(amounts).ore) if len(amounts) > 1 else ""


def t_account_views(chart: Chart, lines: Iterable[VoucherLine]) -> tuple[TAccountView, ...]:
    """One T-konto per account, in the order the accounts first appear."""
    sides: dict[int, tuple[list[Money], list[Money]]] = {}
    for line in lines:
        debet, kredit = sides.setdefault(line.account, ([], []))
        (debet if line.side is Side.DEBET else kredit).append(line.amount)
    return tuple(
        TAccountView(account, chart[account].name if account in chart else "",
                     tuple(_amount_text(m) for m in debet),
                     tuple(_amount_text(m) for m in kredit),
                     _side_sum(debet), _side_sum(kredit))
        for account, (debet, kredit) in sides.items())


def voucher_view(chart: Chart, lines: Iterable[VoucherLine]) -> VoucherView:
    rows = tuple(lines)
    debet = total([ln.amount for ln in rows if ln.side is Side.DEBET])
    kredit = total([ln.amount for ln in rows if ln.side is Side.KREDIT])
    return VoucherView(
        rows=tuple(
            VoucherRowView(
                account=ln.account,
                name=chart[ln.account].name if ln.account in chart else "",
                debet=_amount_text(ln.amount) if ln.side is Side.DEBET else "",
                kredit=_amount_text(ln.amount) if ln.side is Side.KREDIT else "",
            ) for ln in rows
        ),
        total_debet=format_ore(debet.ore),
        total_kredit=format_ore(kredit.ore),
        difference=format_ore((debet - kredit).ore),
        balanced=debet == kredit,
        t_accounts=t_account_views(chart, rows),
    )


def document_view(document: Document, lang: str = "sv") -> DocumentView:
    """An underlag for the viewer; its date follows ``lang``, its contents stay Swedish."""
    def rows(items: Iterable) -> tuple[tuple[str, str | None], ...]:
        return tuple((r.text, format_ore(r.amount.ore) if r.amount else None) for r in items)

    return DocumentView(document.kind, document.title, document.counterparty,
                        format_date(document.date, lang), document.text, rows(document.rows),
                        rows(document.totals))


def feedback_view(chart: Chart, feedback: Feedback,
                  calc_steps: tuple[CalcStepView, ...] = (),
                  account_mix: tuple[AccountMixView, ...] = ()) -> FeedbackView:
    lines = feedback.treatment.lines
    return FeedbackView(
        correct=feedback.correct,
        heading=feedback.heading,
        what=feedback.what,
        why=feedback.why,
        treatment=feedback.treatment.text,
        treatment_voucher=voucher_view(chart, lines) if lines else None,
        notes=feedback.treatment.notes,
        rule_title=feedback.rule.title,
        rule_reference=feedback.rule.reference,
        rule_url=feedback.rule.source_url,
        rule_id=feedback.rule.rule_id,
        rule_checked=feedback.rule.checked.isoformat(),
        tip=feedback.tip,
        codes=feedback.codes,
        treatment_steps=tuple((title, voucher_view(chart, step_lines))
                              for title, step_lines in feedback.treatment.steps),
        calc_steps=calc_steps,
        account_mix=account_mix,
    )


# --- Bokslut, årsredovisning and Inkomstdeklaration 2 ------------------------------------

@dataclass(frozen=True)
class BokslutTaskView:
    """One bokslutspost: its status (last, ny, ratt or fel), the underlag once it is open
    and the verifikationer booked for it."""

    task_id: str
    title: str
    date: str
    status: str
    skill_name: str
    tip: str
    document: DocumentView | None
    booked: tuple[VoucherView, ...]


@dataclass(frozen=True)
class OutsideRowView:
    """A balance account against its underlag outside the books."""

    account: int
    name: str
    text: str
    document_amount: str
    book_amount: str
    difference: str
    agrees: bool


@dataclass(frozen=True)
class BokslutOverviewView:
    company: str
    period: str
    tasks: tuple[BokslutTaskView, ...]
    done: int
    total: int
    next_task_id: str | None
    outside: tuple[OutsideRowView, ...]
    trial_balance: TrialBalanceView


@dataclass(frozen=True)
class AnnualReportLineView:
    code: str
    label: str
    this_year: str
    last_year: str


@dataclass(frozen=True)
class CheckView:
    check_id: str
    passed: bool


@dataclass(frozen=True)
class AnnualReportView:
    """The årsredovisning in hela kronor, from the learner's books and inputs."""

    company: str
    orgnr: str
    period: str
    year: int
    activity: str
    events: str
    multi_year: tuple[tuple[str, str, str, str], ...]
    equity_changes: tuple[tuple[str, str, str, str], ...]
    free_equity: str
    retained: str
    net_result: str
    dividend: str
    carried_forward: str
    carried_value: int | None
    income: tuple[AnnualReportLineView, ...]
    operating_result: str
    result_after_financial: str
    result_before_tax: str
    assets: tuple[AnnualReportLineView, ...]
    equity_and_liabilities: tuple[AnnualReportLineView, ...]
    total_assets: str
    total_equity_and_liabilities: str
    last_total: str
    principles: str
    average_employees: int | None
    equipment: tuple[tuple[str, str], ...]
    board: tuple[tuple[str, str], ...]
    signers: tuple[str, ...]
    signature_date: str
    checks: tuple[CheckView, ...]


@dataclass(frozen=True)
class Ink2FieldView:
    """One field of Inkomstdeklaration 2: from the books (amount), or as the learner filled
    it in (entered) with whether it agrees with the books (ok)."""

    number: str
    code: int
    text: str
    amount: str | None
    entered: int | None
    ok: bool | None


@dataclass(frozen=True)
class Ink2View:
    version: str
    statement: tuple[Ink2FieldView, ...]
    adjustments: tuple[Ink2FieldView, ...]
    checked: bool
    all_right: bool


@dataclass(frozen=True)
class OpeningRowView:
    number: int
    name: str
    debet: str
    kredit: str


@dataclass(frozen=True)
class StartRowView:
    """One account of the bokslut's ingående råbalans from the learner's own books: what
    the learner booked in the simulator's months (from January's ingående balanser), what is
    given (March to November) and the sum. Amounts are signed, debet positive."""

    number: int
    name: str
    own: str
    given: str
    raabalans: str


@dataclass(frozen=True)
class FigureRowView:
    """One line of the kassaflödesanalys or one nyckeltal: its name and its value, with
    the formula for a nyckeltal; ``total`` marks a sum line."""

    label: str
    value: str
    formula: str = ""
    total: bool = False
    last_year: str = ""


@dataclass(frozen=True)
class KeyFiguresView:
    """Nyckeltal and the kassaflödesanalys from the learner's bokslut, empty until årets
    resultat is booked."""

    ratios: tuple[FigureRowView, ...]
    cash_flow: tuple[FigureRowView, ...]
    reconciles: bool


@dataclass(frozen=True)
class BokslutStartView:
    """Where the bokslut starts: the scenario's råbalans or the learner's own books, and
    whether the learner's own books can be used yet."""

    own_books: bool
    available: bool
    rows: tuple[StartRowView, ...]


# --- Arbetsgivardeklaration (version 2.0, phase 2) ----------------------------------------

@dataclass(frozen=True)
class AgiRowView:
    """One employee's individuppgift: ruta 011, 012 and 001 and the avgifter on 011 + 012."""

    name: str
    ruta_011: str
    ruta_012: str
    ruta_001: str
    fees: str


@dataclass(frozen=True)
class AgiView:
    """The month's arbetsgivardeklaration from the pay run, and whether the learner's
    bookings on 2710 and 2731 agree with its totals (ruta 497 and 487)."""

    has_salaries: bool
    period: str
    rows: tuple[AgiRowView, ...]
    total_tax: str
    total_fees: str
    booked_tax: str
    booked_fees: str
    tax_agrees: bool
    fees_agrees: bool
    rate: str


# --- Reskontra (version 2.0, phase 2) -----------------------------------------------------

@dataclass(frozen=True)
class SubledgerRowView:
    """One invoice: its counterparty, dates, amount, what is settled and what remains."""

    reference: str
    party: str
    invoice_date: str
    due_date: str
    amount: str
    settled: str
    remaining: str
    state: str  # betald, delvis_betald, forfallen or ej_forfallen
    days_overdue: int


@dataclass(frozen=True)
class SubledgerView:
    """A kundreskontra or leverantörsreskontra and its avstämning against the huvudbok."""

    kind: str
    account: int
    account_name: str
    rows: tuple[SubledgerRowView, ...]
    open_total: str
    ledger_balance: str
    difference: str
    agrees: bool
    as_of: str

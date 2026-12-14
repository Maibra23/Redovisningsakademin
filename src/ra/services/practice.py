"""Practice use cases: pick an exercise, grade an answer, store the progress.

``next_exercise`` returns an exercise instance identified by exercise id
and seed; ``submit`` regenerates the same instance from them, grades the
answer and, in one transaction, stores the attempt, updates the skill state
and the svit, and returns the feedback with XP. Only the first attempt on an
instance counts for mastery and XP: the feedback after it shows the solution.

Content with status utkast is shown only when the environment variable
RA_SHOW_DRAFTS is "1" (for the owner's review, never in production).
"""

import datetime as dt
import os
import random
import re
import secrets
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
from zoneinfo import ZoneInfo

import streamlit as st
from sqlalchemy.orm import Session

from ra.core.chart import Chart
from ra.core.money import Money, MoneyParseError
from ra.core.reconciliation import StatementLine
from ra.core.voucher import Side, VoucherLine
from ra.learning import (
    avstamning,
    chains,
    documents,
    feedback,
    gamification,
    hitta_felet,
    mastery,
    recipes,
)
from ra.learning.gamification import XP_BY_DIFFICULTY
from ra.learning.grading import (
    Grade,
    grade_amount,
    grade_choice,
    grade_classification,
    grade_kontering,
)
from ra.learning.loader import ContentLibrary, load_content
from ra.learning.schemas import Exercise, FeedbackTexts
from ra.llm.scenario_text import ScenarioText
from ra.paths import content_root
from ra.services import accounts
from ra.services import progress as progress_service
from ra.services.formatting import format_date, format_ore
from ra.services.views import (
    AccountMixView,
    AccountOption,
    AvstamningInput,
    CalcStepView,
    DocumentView,
    ExerciseView,
    FeedbackView,
    InputProblem,
    KedjaInput,
    PlannedSkillView,
    RepetitionDayView,
    RepetitionPlanView,
    RowInput,
    SkillChoice,
    SkillView,
    StatementLineView,
    SubmitResult,
    VoucherView,
    document_view,
    feedback_view,
    voucher_view,
)
from ra.storage import queries
from ra.storage.db import new_session
from ra.storage.models import SkillState

SHOW_DRAFTS_ENV = "RA_SHOW_DRAFTS"
TIMEZONE = ZoneInfo("Europe/Stockholm")
CONTEXT = "ovning"
SEED_LIMIT = 2**31
DIFFICULTIES = ("grund", "medel", "avancerad")
STORY_PREFIX = "story_"
PLAN_DAYS = 7  # today and the next six days on the Repetition page
ACCOUNT_LABEL = re.compile(r"^\s*(\d{4})\b")

Answer = (Sequence[RowInput] | AvstamningInput | KedjaInput | str | Mapping[str, str] | int
          | None)


class PracticeError(LookupError):
    """Unknown exercise or skill."""


def show_drafts() -> bool:
    return os.environ.get(SHOW_DRAFTS_ENV) == "1"


@lru_cache(maxsize=1)
def _context() -> recipes.RecipeContext:
    return recipes.load_context(content_root())


@lru_cache(maxsize=4)
def _library(lang: str, drafts: bool) -> ContentLibrary:
    return load_content(content_root(), lang, include_drafts=drafts)


def library(lang: str) -> ContentLibrary:
    return _library(lang, show_drafts())


def recipe_context() -> recipes.RecipeContext:
    """Kontoplan, momssatser and parametrar, loaded once per process."""
    return _context()


def today() -> dt.date:
    return dt.datetime.now(TIMEZONE).date()


def account_options() -> tuple[AccountOption, ...]:
    """Every account in the kontoplan as "1930 Företagskonto", for search by number or name."""
    chart = _context().chart
    return tuple(AccountOption(n, f"{n} {chart[n].name}") for n in chart)


def available_skills(lang: str) -> tuple[SkillChoice, ...]:
    """Skills that have published övningar, with the difficulties on offer."""
    lib = library(lang)
    choices = []
    for skill in lib.skills.values():
        found = {e.niva for e in lib.practice_exercises(skill.id)}
        if found:
            levels = tuple(d for d in DIFFICULTIES if d in found)
            choices.append(SkillChoice(skill.id, skill.namn, levels))
    return tuple(choices)


@dataclass(frozen=True)
class Instance:
    """One exercise with its seed and what was generated for it: recipe figures and key,
    a planted error (hitta felet) or a month to reconcile (avstämning)."""

    exercise: Exercise
    seed: int
    generated: recipes.Generated | None = None
    planted: hitta_felet.PlantedError | None = None
    task: avstamning.ReconciliationTask | None = None
    chain: tuple[recipes.Generated, ...] = ()
    lang: str = "sv"  # the language dates in its views and feedback are written in


def instance(lang: str, exercise_id: str, seed: int) -> Instance:
    exercise = library(lang).exercises.get(exercise_id)
    if exercise is None:
        raise PracticeError(f"Unknown exercise {exercise_id}")
    ctx = _context()
    if exercise.typ == "avstamning":
        return Instance(exercise, seed, task=avstamning.generate(ctx, seed), lang=lang)
    if exercise.typ == "kedja":
        return Instance(exercise, seed, chain=chains.generate(ctx, exercise.steg, seed),
                        lang=lang)
    generated = (recipes.generate(ctx, exercise.recept, seed, exercise.parametrar)
                 if exercise.recept else None)
    planted = (hitta_felet.plant(ctx.chart, generated.result.voucher, seed)
               if generated is not None and exercise.typ == "hitta_felet" else None)
    return Instance(exercise, seed, generated, planted, lang=lang)


def _statement_views(lines: Sequence[StatementLine],
                     lang: str) -> tuple[StatementLineView, ...]:
    return tuple(StatementLineView(i, format_date(ln.date, lang), ln.text,
                                   format_ore(ln.amount.ore)) for i, ln in enumerate(lines))


@dataclass(frozen=True)
class Story:
    """A Nytt scenario story for one instance; ``category`` is the recipe's own description."""

    text: ScenarioText
    by_ai: bool
    category: str | None


def story_key(exercise_id: str, seed: int) -> str:
    return f"{STORY_PREFIX}{exercise_id}_{seed}"


def forget_story(exercise_id: str, seed: int) -> None:
    st.session_state.pop(story_key(exercise_id, seed), None)


def _story(exercise_id: str, seed: int) -> Story | None:
    story = st.session_state.get(story_key(exercise_id, seed))
    return story if isinstance(story, Story) else None


def _lower_first(text: str) -> str:
    """Lower case the first letter, except in an abbreviation such as IT."""
    return text if text[1:2].isupper() else text[:1].lower() + text[1:]


def with_story(document: DocumentView, story: Story) -> DocumentView:
    """The underlag with the story's counterparty and situation.

    The recipe's description stays first on its row, because it decides the
    account; the story's description is only added after it.
    """
    text, rows = story.text, document.rows
    if story.category and text.beskrivning.casefold() != story.category.casefold():
        detailed = f"{story.category}: {_lower_first(text.beskrivning)}"
        rows = tuple((label.replace(story.category, detailed, 1)
                      if label.startswith(story.category) else label, amount)
                     for label, amount in rows)
    return replace(document, counterparty=f"{text.motpart} ({_lower_first(text.bransch)})",
                   text=f"{text.situation} {document.text}".strip(), rows=rows)


def _option_order(exercise_id: str, seed: int, count: int) -> tuple[int, ...]:
    """The alternativ in an order drawn from the instance, so the right one has no fixed
    place; the radio returns the content index, so grading is unchanged."""
    order = list(range(count))
    random.Random(f"{exercise_id}:{seed}").shuffle(order)
    return tuple(order)


def _exercise_view(lang: str, inst: Instance) -> ExerciseView:
    exercise, lib, chart = inst.exercise, library(lang), _context().chart
    document = None
    story = _story(exercise.id, inst.seed)
    if inst.generated is not None:
        template = lib.templates[exercise.dokument or exercise.recept or ""]
        hidden = {exercise.svar} if exercise.svar else set()
        document = document_view(documents.render(template, inst.generated.result.figures,
                                                  inst.generated.on_date, hidden), lang)
        if story is not None:
            document = with_story(document, story)
    return ExerciseView(
        exercise_id=exercise.id, seed=inst.seed, typ=exercise.typ, skill_id=exercise.kompetens,
        difficulty=exercise.niva, instruction=exercise.uppgift or "", hint=exercise.tips,
        document=document, question=exercise.fraga or "", options=exercise.alternativ,
        option_order=_option_order(exercise.id, inst.seed, len(exercise.alternativ)),
        chain_documents=tuple(
            document_view(documents.render(lib.templates[step.recept], generated.result.figures,
                                           generated.on_date), lang)
            for step, generated in zip(exercise.steg, inst.chain, strict=True)),
        categories=exercise.kategorier, items=tuple(p.text for p in exercise.poster),
        booked=voucher_view(chart, inst.planted.booked.lines) if inst.planted else None,
        statement=_statement_views(inst.task.statement, lang) if inst.task else (),
        ledger=_statement_views(inst.task.ledger, lang) if inst.task else (),
        story_by_ai=story is not None and story.by_ai,
    )


def exercise_view(lang: str, exercise_id: str, seed: int) -> ExerciseView:
    """The same exercise instance again, for example after a rerun of the page."""
    return _exercise_view(lang, instance(lang, exercise_id, seed))


def next_exercise(learner_id: uuid.UUID, skill_id: str, difficulty: str | None, lang: str,
                  seed: int | None = None) -> ExerciseView | None:
    """A new exercise instance for the skill, preferring exercises the learner has not done.

    ``difficulty`` None draws from every difficulty (used by Repetition)."""
    candidates = library(lang).practice_exercises(skill_id, difficulty)
    if not candidates:
        return None
    with new_session() as session:
        done = queries.attempted_items(session, learner_id, skill_id)
    fresh = [e for e in candidates if e.id not in done] or list(candidates)
    chosen_seed = secrets.randbelow(SEED_LIMIT) if seed is None else seed
    exercise = random.Random(chosen_seed).choice(fresh)
    return _exercise_view(lang, instance(lang, exercise.id, chosen_seed))


def start_exercise(lang: str, exercise_id: str, seed: int | None = None) -> ExerciseView:
    """A new instance of one named exercise, for the Gör and Kontroll steps of a lesson."""
    chosen_seed = secrets.randbelow(SEED_LIMIT) if seed is None else seed
    return _exercise_view(lang, instance(lang, exercise_id, chosen_seed))


def progress_of(row: SkillState | None) -> mastery.SkillProgress:
    if row is None:
        return mastery.SkillProgress()
    return mastery.SkillProgress(
        state=mastery.SkillLevel(row.state), total=row.total, recent=tuple(row.recent),
        kontering_passed=row.kontering_passed, repetitions_ok=row.repetitions_ok,
        due_on=row.due_on)


def skill_view_of(lang: str, skill_id: str, progress: mastery.SkillProgress) -> SkillView:
    skill = library(lang).skills.get(skill_id)
    share = progress.recent_share
    return SkillView(
        skill_id=skill_id, name=skill.namn if skill else skill_id, state=progress.state,
        total=progress.total,
        recent_percent=round(share * 100) if progress.recent else None,
        due_on=format_date(progress.due_on, lang) if progress.due_on else None)


def skill_view(learner_id: uuid.UUID, skill_id: str, lang: str) -> SkillView:
    with new_session() as session:
        row = queries.get_skill_state(session, learner_id, skill_id)
        return skill_view_of(lang, skill_id, progress_of(row))


def due_skills(learner_id: uuid.UUID, lang: str) -> tuple[SkillView, ...]:
    """Skills due for repetition today that have published övningar, earliest first."""
    on_date, practised = today(), {c.skill_id for c in available_skills(lang)}
    with new_session() as session:
        rows = [r for r in queries.skill_states(session, learner_id)
                if r.due_on is not None and r.due_on <= on_date and r.skill_id in practised]
        rows.sort(key=lambda r: (r.due_on, r.skill_id))
        return tuple(skill_view_of(lang, r.skill_id, progress_of(r)) for r in rows)


def repetition_plan(learner_id: uuid.UUID, lang: str) -> RepetitionPlanView:
    """Skills to repeat today (overdue ones included) and on each of the next six days,
    from one query of the skill states; only skills with published övningar, as in
    due_skills."""
    on_date, practised = today(), {c.skill_id for c in available_skills(lang)}
    skills = library(lang).skills
    with new_session() as session:
        rows = [(r.due_on, r.skill_id, r.repetitions_ok)
                for r in queries.skill_states(session, learner_id)
                if r.due_on is not None and r.skill_id in practised]
    days: dict[dt.date, list[PlannedSkillView]] = {
        on_date + dt.timedelta(days=offset): [] for offset in range(PLAN_DAYS)}
    for due_on, skill_id, repetitions_ok in sorted(rows):
        day = max(due_on, on_date)
        if day in days:
            days[day].append(PlannedSkillView(skill_id, skills[skill_id].namn, repetitions_ok))
    return RepetitionPlanView(tuple(RepetitionDayView(day, format_date(day, lang), tuple(planned))
                                    for day, planned in days.items()))


def parse_rows(
    rows: Sequence[RowInput],
) -> tuple[tuple[VoucherLine, ...], tuple[InputProblem, ...]]:
    """Grid rows to kontering lines; blank rows are skipped, problems collected."""
    lines: list[VoucherLine] = []
    problems: list[InputProblem] = []
    for row in rows:
        debet, kredit = (row.debet or "").strip(), (row.kredit or "").strip()
        match = ACCOUNT_LABEL.match(row.account or "")
        if not debet and not kredit:
            continue
        if match is None:
            problems.append(InputProblem.KONTO_SAKNAS)
            continue
        if debet and kredit:
            problems.append(InputProblem.BADA_SIDOR)
            continue
        try:
            amount = Money.parse(debet or kredit)
        except MoneyParseError:
            problems.append(InputProblem.BELOPP_OLASLIGT)
            continue
        if amount.ore <= 0:
            problems.append(InputProblem.BELOPP_OLASLIGT)
            continue
        lines.append(VoucherLine(int(match.group(1)), Side.DEBET if debet else Side.KREDIT,
                                 amount))
    if not lines and not problems:
        problems.append(InputProblem.TOMT_SVAR)
    return tuple(lines), tuple(dict.fromkeys(problems))


def totals(rows: Sequence[RowInput]) -> VoucherView:
    """Running totals and balance for the rows that can be read so far."""
    lines, _ = parse_rows(rows)
    return voucher_view(_context().chart, lines)


@dataclass(frozen=True)
class Graded:
    grade: Grade
    treatment: feedback.Treatment
    what: str | None = None


def feedback_texts(lang: str) -> FeedbackTexts:
    texts = library(lang).feedback
    if texts is None:
        raise PracticeError("content/feedback.yaml is missing")
    return texts


GradeOutcome = Graded | tuple[InputProblem, ...]


def _rows(answer: Answer) -> list[RowInput]:
    rows = answer.rows if isinstance(answer, AvstamningInput) else answer
    if isinstance(rows, str) or not isinstance(rows, Sequence):
        return []
    return [r for r in rows if isinstance(r, RowInput)]


def _expected_amount(inst: Instance) -> Money:
    result, svar = _required(inst.generated, inst).result, inst.exercise.svar or ""
    expected = result.figures.get(svar)
    if not isinstance(expected, Money):
        raise PracticeError(f"{inst.exercise.id}: svar {svar} is not an amount")
    return expected


def _treatment(texts: FeedbackTexts, inst: Instance) -> feedback.Treatment:
    """The correct treatment of an instance, which does not depend on the answer."""
    chart, exercise = _context().chart, inst.exercise
    if exercise.typ == "kontering":
        return feedback.kontering_treatment(texts, chart, _required(inst.generated, inst).result)
    if exercise.typ == "berakning":
        steps = _required(inst.generated, inst).result.steps.get(exercise.svar or "", ())
        return feedback.amount_treatment(texts, _expected_amount(inst), steps)
    if exercise.typ == "klassificering":
        return feedback.classification_treatment(
            texts, {p.text: p.kategori for p in exercise.poster})
    if exercise.typ == "resonemang":
        return feedback.choice_treatment(texts, exercise.alternativ[_required(exercise.ratt,
                                                                             inst)])
    if exercise.typ == "hitta_felet":
        return feedback.correction_treatment(
            texts, hitta_felet.suggested_correction(chart, _required(inst.planted, inst)))
    if exercise.typ == "kedja":
        return feedback.chain_treatment(texts, chart, tuple(g.result for g in inst.chain))
    task = _required(inst.task, inst)
    differing = tuple(f"{format_date(ln.date, inst.lang)}, {ln.text}, "
                      f"{format_ore(ln.amount.ore)}"
                      for i, ln in enumerate(task.statement) if i in task.differing)
    return feedback.reconciliation_treatment(texts, task.key.lines, differing)


def _grade_kontering(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    chart, result = _context().chart, _required(inst.generated, inst).result
    lines, problems = parse_rows(_rows(answer))
    if problems:
        return problems
    return Graded(grade_kontering(chart, lines, result), _treatment(texts, inst))


def _grade_berakning(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    result, expected = _required(inst.generated, inst).result, _expected_amount(inst)
    try:
        given = Money.parse(answer.strip() if isinstance(answer, str) else "")
    except MoneyParseError:
        return (InputProblem.BELOPP_OLASLIGT,)
    return Graded(grade_amount(given, expected, result.figures, inst.exercise.svar or ""),
                  _treatment(texts, inst))


def _grade_klassificering(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    expected = {p.text: p.kategori for p in inst.exercise.poster}
    given = dict(answer) if isinstance(answer, Mapping) else {}
    return Graded(grade_classification(given, expected),
                  feedback.classification_treatment(texts, expected, given))


def _grade_resonemang(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    right = _required(inst.exercise.ratt, inst)
    chosen = answer if isinstance(answer, int) else None
    explanation = inst.exercise.forklaringar.get(chosen) if chosen is not None else None
    return Graded(grade_choice(chosen, right), _treatment(texts, inst), explanation)


def _grade_hitta_felet(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    chart, planted = _context().chart, _required(inst.planted, inst)
    lines, problems = parse_rows(_rows(answer))
    if problems:
        return problems
    return Graded(hitta_felet.grade_correction(chart, planted, lines), _treatment(texts, inst))


def _grade_avstamning(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    chart, task = _context().chart, _required(inst.task, inst)
    lines, problems = parse_rows(_rows(answer))
    if problems:
        return problems
    marked = answer.marked if isinstance(answer, AvstamningInput) else frozenset()
    result = avstamning.grade(chart, task, marked, lines)
    grade = Grade(True) if result.correct else Grade(False, result.booking.codes)
    return Graded(grade, _treatment(texts, inst))


def _grade_kedja(texts: FeedbackTexts, inst: Instance, answer: Answer) -> GradeOutcome:
    """Every step graded as a kontering; the answer is right when every step is."""
    chart = _context().chart
    given = answer.steps if isinstance(answer, KedjaInput) else ()
    grades: list[Grade] = []
    for position, generated in enumerate(inst.chain):
        rows = given[position] if position < len(given) else ()
        lines, problems = parse_rows(list(rows))
        if problems:
            return problems
        grades.append(grade_kontering(chart, lines, generated.result))
    codes = tuple(dict.fromkeys(code for grade in grades for code in grade.codes))
    keys = tuple(g.result for g in inst.chain)
    return Graded(Grade(all(grade.correct for grade in grades), codes),
                  feedback.chain_treatment(texts, chart, keys, tuple(grades)))


GRADERS = {
    "kontering": _grade_kontering, "berakning": _grade_berakning,
    "klassificering": _grade_klassificering, "resonemang": _grade_resonemang,
    "hitta_felet": _grade_hitta_felet, "avstamning": _grade_avstamning,
    "kedja": _grade_kedja,
}


def _required[T](value: T | None, inst: Instance) -> T:
    if value is None:
        raise PracticeError(f"{inst.exercise.id}: the exercise lacks what its type needs")
    return value


def _step_value(value: Money | Fraction | int) -> str:
    if isinstance(value, Money):
        return format_ore(value.ore)
    if isinstance(value, Fraction):
        return recipes.percent_text(value)
    return str(value)


def calc_steps(lang: str, inst: Instance) -> tuple[CalcStepView, ...]:
    """A beräkning's calculation, step by step with the recipe's own values, for the chain
    in the feedback; the same steps the feedback writes as sentences."""
    if inst.exercise.typ != "berakning" or inst.generated is None:
        return ()
    names = feedback_texts(lang).berakningssteg
    steps = inst.generated.result.steps.get(inst.exercise.svar or "", ())
    return tuple(CalcStepView(
        name=names.get(step.name, step.name), left_name=names.get(step.left_name, step.left_name),
        left=format_ore(step.left.ore), operation=step.operation.value,
        right_name=names.get(step.right_name, step.right_name), right=_step_value(step.right),
        base=(recipes.percent_text(100 + step.right) if isinstance(step.right, Fraction)
              and step.operation is recipes.Operation.VAT_IN_GROSS else ""),
        result=format_ore(step.result.ore),
        rounded=(step.operation is recipes.Operation.MONTHS and isinstance(step.right, int)
                 and step.left.ore % step.right != 0))
        for step in steps)


def account_mix(lang: str, inst: Instance, answer: Answer,
                codes: Sequence[str]) -> tuple[AccountMixView, ...]:
    """For a kontering graded FEL_KONTO or FEL_KONTOKLASS: the accounts chosen instead of a
    key account, each with the account that fits and what both are used for."""
    if inst.exercise.typ != "kontering" or inst.generated is None:
        return ()
    lines, problems = parse_rows(_rows(answer))
    if problems:
        return ()
    return accounts.mixups(_context().chart, lines, inst.generated.result, codes, lang)


def _feedback_view(lang: str, inst: Instance, answer: Answer,
                   built: feedback.Feedback) -> FeedbackView:
    return feedback_view(_context().chart, built, calc_steps(lang, inst),
                         account_mix(lang, inst, answer, built.codes))


def _grade(lang: str, inst: Instance, answer: Answer) -> GradeOutcome:
    grader = GRADERS.get(inst.exercise.typ)
    if grader is None:
        raise PracticeError(f"Exercise type {inst.exercise.typ} cannot be graded")
    return grader(feedback_texts(lang), inst, answer)


@dataclass(frozen=True)
class Recorded:
    """What storing one graded answer gave: attempt number, XP and the skill's progress."""

    attempt_no: int
    xp: int
    xp_capped: bool
    total_xp: int
    progress: mastery.SkillProgress


def record_graded(session: Session, learner_id: uuid.UUID, exercise: Exercise, seed: int,
                  grade: Grade, hints_used: int, context: str, on_date: dt.date) -> Recorded:
    """Store the attempt, update the skill state on a first attempt and the svit.

    Shared by practice and the simulator so XP and mastery follow one set of
    rules. The caller owns the transaction.
    """
    attempt_no = queries.count_attempts(session, learner_id, exercise.id, seed) + 1
    earlier = progress_service.correct_today(session, learner_id, exercise.id, on_date,
                                             TIMEZONE)
    xp = gamification.xp_for(exercise.niva, grade.correct, attempt_no, hints_used, earlier)
    xp_capped = grade.correct and attempt_no == 1 and xp < XP_BY_DIFFICULTY[exercise.niva]
    progress = progress_of(queries.get_skill_state(session, learner_id, exercise.kompetens))
    if attempt_no == 1:
        progress = mastery.update(progress, mastery.Outcome(
            grade.correct, hints_used, exercise.typ, on_date))
        queries.save_skill_state(session, learner_id, exercise.kompetens, {
            "state": progress.state.value, "total": progress.total,
            "recent": list(progress.recent), "kontering_passed": progress.kontering_passed,
            "repetitions_ok": progress.repetitions_ok, "due_on": progress.due_on})
    progress_service.record_attempt(session, learner_id, {
        "item_id": exercise.id, "skill_id": exercise.kompetens, "context": context,
        "difficulty": exercise.niva, "seed": seed, "is_correct": grade.correct,
        "attempt_no": attempt_no, "hints_used": hints_used,
        "error_codes": [c.value for c in grade.codes], "xp": xp}, on_date)
    return Recorded(attempt_no, xp, xp_capped, queries.total_xp(session, learner_id), progress)


@dataclass(frozen=True)
class ItemGrade:
    """One graded item that is not stored: an unreadable answer is graded wrong."""

    exercise: Exercise
    grade: Grade
    feedback: FeedbackView
    problems: tuple[InputProblem, ...]


def grade_item(lang: str, exercise_id: str, seed: int, answer: Answer) -> ItemGrade:
    """Grade one exam item with the five part feedback; nothing is stored here."""
    inst, texts = instance(lang, exercise_id, seed), feedback_texts(lang)
    outcome = _grade(lang, inst, answer)
    graded = (outcome if isinstance(outcome, Graded)
              else Graded(Grade(False), _treatment(texts, inst)))
    built = feedback.build(graded.grade, inst.exercise, library(lang).rules[inst.exercise.regel],
                           texts, graded.treatment, graded.what)
    return ItemGrade(inst.exercise, graded.grade, _feedback_view(lang, inst, answer, built),
                     () if isinstance(outcome, Graded) else outcome)


def _row_text(chart: Chart, line: VoucherLine) -> str:
    name = chart[line.account].name if line.account in chart else ""
    return f"{line.account} {name} {line.side.value} {format_ore(line.amount.ore)}"


def answer_lines(inst: Instance, answer: Answer) -> tuple[str, ...]:
    """The learner's answer as text lines, for the tutor's facts."""
    exercise, chart = inst.exercise, _context().chart
    if exercise.typ == "kedja" and isinstance(answer, KedjaInput):
        return tuple(f"Händelse {number}: {line}"
                     for number, rows in enumerate(answer.steps, start=1)
                     for line in (_row_text(chart, ln) for ln in parse_rows(list(rows))[0]))
    if exercise.typ in ("kontering", "hitta_felet", "avstamning"):
        lines, _ = parse_rows(_rows(answer))
        found = [f"{ln.account} {chart[ln.account].name if ln.account in chart else ''} "
                 f"{ln.side.value} {format_ore(ln.amount.ore)}" for ln in lines]
        if isinstance(answer, AvstamningInput) and inst.task is not None:
            found += [f"Markerad rad på kontoutdraget: {format_date(ln.date, inst.lang)}, "
                      f"{ln.text}, "
                      f"{format_ore(ln.amount.ore)}"
                      for i, ln in enumerate(inst.task.statement) if i in answer.marked]
        return tuple(found)
    if exercise.typ == "berakning":
        try:
            return (format_ore(Money.parse(answer.strip() if isinstance(answer, str) else "").ore),)
        except MoneyParseError:
            return ()
    if exercise.typ == "klassificering" and isinstance(answer, Mapping):
        return tuple(f"{item}: {group or 'ingen grupp'}" for item, group in answer.items())
    if exercise.typ == "resonemang" and isinstance(answer, int):
        return (exercise.alternativ[answer],)
    return ()


def submit(learner_id: uuid.UUID, exercise_id: str, seed: int, answer: Answer,
           hints_used: int, lang: str, context: str = CONTEXT) -> SubmitResult:
    """Grade, store the attempt, update skill state and svit; one transaction."""
    inst = instance(lang, exercise_id, seed)
    graded = _grade(lang, inst, answer)
    if not isinstance(graded, Graded):
        return SubmitResult(problems=graded)
    exercise, lib, on_date = inst.exercise, library(lang), today()
    built = feedback.build(graded.grade, exercise, lib.rules[exercise.regel], feedback_texts(lang),
                           graded.treatment, graded.what)
    with new_session() as session, session.begin():
        recorded = record_graded(session, learner_id, exercise, seed, graded.grade, hints_used,
                                 context, on_date)
    return SubmitResult(
        feedback=_feedback_view(lang, inst, answer, built), xp=recorded.xp,
        total_xp=recorded.total_xp, attempt_no=recorded.attempt_no,
        xp_capped=recorded.xp_capped,
        skill=skill_view_of(lang, exercise.kompetens, recorded.progress),
        answer=answer_lines(inst, answer))


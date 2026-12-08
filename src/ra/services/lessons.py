"""Lesson use cases: the module list with progress and one lesson with its worked example.

A lesson is done when every Kontroll item has been answered correctly at
least once. The lesson view also names the next lesson and the skill to practise,
so a finished lesson can lead on. The worked example (Visa) is computed by its recipe with fixed
parameters; its effect on the resultaträkning and the balansräkning comes
from core.reports on a journal holding that one verifikation.
"""

import uuid
from dataclasses import dataclass

from ra.core.chart import Chart
from ra.core.ledger import open_journal, post
from ra.core.money import Money
from ra.core.reports import ReportLine, balance_sheet, income_statement
from ra.core.voucher import Voucher
from ra.learning import documents, recipes
from ra.learning.loader import ContentLibrary, natural_key
from ra.learning.schemas import Lesson, Rule
from ra.services import practice
from ra.services.formatting import format_ore
from ra.services.views import DocumentView, VoucherView, document_view, voucher_view
from ra.storage import queries
from ra.storage.db import new_session

KONTROLL = "kontroll"


class LessonError(LookupError):
    """Unknown lesson."""


@dataclass(frozen=True)
class LessonSummary:
    lesson_id: str
    title: str
    done: bool


@dataclass(frozen=True)
class LessonLink:
    lesson_id: str
    title: str


@dataclass(frozen=True)
class ModuleView:
    module_id: str
    title: str
    description: str
    lessons: tuple[LessonSummary, ...]

    @property
    def done_count(self) -> int:
        return sum(lesson.done for lesson in self.lessons)


@dataclass(frozen=True)
class RuleRef:
    rule_id: str
    reference: str
    title: str


@dataclass(frozen=True)
class EffectLine:
    """One report line the example changes, with the change as signed text."""

    label: str
    amount: str


@dataclass(frozen=True)
class RowReason:
    """Why one row of the worked example is on its side."""

    account: int
    name: str
    side: str  # "debet" or "kredit"
    text: str


@dataclass(frozen=True)
class ExampleView:
    text: str
    document: DocumentView
    voucher: VoucherView
    income_lines: tuple[EffectLine, ...]
    balance_assets: tuple[EffectLine, ...]
    balance_equity_liabilities: tuple[EffectLine, ...]
    total_assets: str
    total_equity_liabilities: str
    reasons: tuple[RowReason, ...] = ()


@dataclass(frozen=True)
class LessonView:
    lesson_id: str
    module_id: str
    module_title: str
    title: str
    vad: str
    varfor: str
    hur: str
    nar: str
    simplification: str | None
    key_points: tuple[str, ...]
    rules: tuple[RuleRef, ...]
    example: ExampleView
    exercise_ids: tuple[str, ...]
    check_ids: tuple[str, ...]
    done: bool
    correct_ids: frozenset[str]
    next_lesson: LessonLink | None
    practice_skill: str | None


def rule_reference(rule: Rule) -> str:
    """"Bokföringslag (1999:1078) 5 kap. 7 §", or the source and lagrum for guidance."""
    return f"{rule.namn} {rule.lagrum}"


def _done_lessons(learner_id: uuid.UUID, lessons: list[Lesson]) -> set[str]:
    checks = [e.id for lesson in lessons for e in lesson.kontroll]
    with new_session() as session:
        correct = queries.correct_items(session, learner_id, checks)
    return {lesson.id for lesson in lessons if all(e.id in correct for e in lesson.kontroll)}


def _ordered(lib: ContentLibrary) -> list[Lesson]:
    return sorted(lib.lessons.values(), key=lambda lesson: natural_key(lesson.id))


def _next_lesson(lib: ContentLibrary, lesson_id: str) -> LessonLink | None:
    """The lesson after ``lesson_id`` in module order; None after the last lesson."""
    ids = [lesson.id for lesson in _ordered(lib)]
    position = ids.index(lesson_id) + 1
    if position == len(ids):
        return None
    following = lib.lessons[ids[position]]
    return LessonLink(following.id, following.titel)


def _practice_skill(lang: str, lesson: Lesson) -> str | None:
    """The lesson's first skill that Övningar offers, for "Öva på färdigheten"."""
    offered = {skill.skill_id for skill in practice.available_skills(lang)}
    return next((skill for skill in lesson.kompetenser if skill in offered), None)


def correct_exercises(learner_id: uuid.UUID, exercise_ids: tuple[str, ...]) -> frozenset[str]:
    """The exercises among ``exercise_ids`` answered right at least once."""
    with new_session() as session:
        return frozenset(queries.correct_items(session, learner_id, list(exercise_ids)))


def modules(learner_id: uuid.UUID, lang: str) -> tuple[ModuleView, ...]:
    """Every module with lessons, in order, with each lesson's done flag."""
    lib = practice.library(lang)
    lessons = _ordered(lib)
    done = _done_lessons(learner_id, lessons)
    views = []
    for module in sorted(lib.modules.values(), key=lambda m: natural_key(m.id)):
        own = tuple(LessonSummary(lesson.id, lesson.titel, lesson.id in done)
                    for lesson in lessons if lesson.modul == module.id)
        if own:
            views.append(ModuleView(module.id, module.titel, module.beskrivning, own))
    return tuple(views)


def _effect_lines(lines: tuple[ReportLine, ...]) -> tuple[EffectLine, ...]:
    return tuple(EffectLine(line.label, _signed(line.amount)) for line in lines if line.amount.ore)


def _signed(amount: Money) -> str:
    text = format_ore(amount.ore)
    return text if amount.ore < 0 else f"+{text}"


def _reasons(chart: Chart, voucher: Voucher, motivering: dict[int, str]) -> tuple[RowReason, ...]:
    """One reason per row, in the verifikation's order; rows without a reason are left out."""
    return tuple(RowReason(line.account, chart[line.account].name, line.side.value,
                           motivering[line.account])
                 for line in voucher.lines if line.account in motivering)


def _example(chart: Chart, voucher: Voucher, text: str, document: DocumentView,
             motivering: dict[int, str]) -> ExampleView:
    journal = post(open_journal(chart), voucher)
    income = income_statement(chart, journal)
    balance = balance_sheet(chart, journal)
    return ExampleView(
        text=text,
        document=document,
        voucher=voucher_view(chart, voucher.lines),
        income_lines=_effect_lines(income.operating + income.financial + income.tax),
        balance_assets=_effect_lines(balance.assets),
        balance_equity_liabilities=_effect_lines(balance.equity_and_liabilities),
        total_assets=_signed(balance.total_assets),
        total_equity_liabilities=_signed(balance.total_equity_and_liabilities),
        reasons=_reasons(chart, voucher, motivering),
    )


def lesson(learner_id: uuid.UUID, lang: str, lesson_id: str) -> LessonView:
    lib = practice.library(lang)
    found = lib.lessons.get(lesson_id)
    if found is None:
        raise LessonError(f"Unknown lesson {lesson_id}")
    ctx = practice.recipe_context()
    example = found.exempel
    result = recipes.run(ctx, example.recept, example.datum, example.parametrar)
    document = document_view(documents.render(lib.templates[example.recept], result.figures,
                                              example.datum), lang)
    module = lib.modules.get(found.modul)
    exercise_ids = tuple(e.id for e in found.ovningar)
    check_ids = tuple(e.id for e in found.kontroll)
    correct = correct_exercises(learner_id, exercise_ids + check_ids)
    rules = tuple(RuleRef(r, rule_reference(lib.rules[r]), lib.rules[r].titel)
                  for r in found.regler if r in lib.rules)
    return LessonView(
        lesson_id=found.id, module_id=found.modul,
        module_title=module.titel if module else found.modul, title=found.titel,
        vad=found.vad, varfor=found.varfor, hur=found.hur, nar=found.nar,
        simplification=found.forenkling, key_points=found.sammanfattning, rules=rules,
        example=_example(ctx.chart, result.voucher, example.text, document, example.motivering),
        exercise_ids=exercise_ids, check_ids=check_ids,
        done=all(e in correct for e in check_ids), correct_ids=correct,
        next_lesson=_next_lesson(lib, found.id), practice_skill=_practice_skill(lang, found),
    )

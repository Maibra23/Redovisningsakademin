"""Återkoppling in five parts: vad som blev fel, varför, rätt hantering, regel, tips.

Parts 1 and 2 come from the most telling error code (texts in
content/feedback.yaml); without a matching code the general text is used,
so a wrong answer always gets all five parts. Part 3 is built from the
engine's key, part 4 from the exercise's rule entry and part 5 from its tip.
Accepted alternative accounts are named in part 3 for right and wrong answers,
and so are the calculation steps of a beräkning.
"""

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from ra.core.chart import Chart
from ra.core.formatting import format_ore
from ra.core.money import Money
from ra.core.voucher import VoucherLine
from ra.learning.grading import Grade
from ra.learning.recipes import CalcStep, Operation, RecipeResult, percent_text
from ra.learning.schemas import Exercise, FeedbackTexts, Rule


@dataclass(frozen=True)
class Treatment:
    """Rätt hantering: a sentence, the correct rows when there are any, and notes."""

    text: str
    lines: tuple[VoucherLine, ...] = ()
    notes: tuple[str, ...] = ()
    steps: tuple[tuple[str, tuple[VoucherLine, ...]], ...] = ()  # kedja: title and rows


@dataclass(frozen=True)
class RuleReference:
    """Regel med källa: law or norm, chapter and section, title, the official link,
    the rule's id and the date the source was last checked."""

    title: str
    reference: str
    source_url: str
    rule_id: str
    checked: dt.date


@dataclass(frozen=True)
class Feedback:
    """The five parts in fixed order, plus the heading and the codes behind them."""

    correct: bool
    heading: str
    what: str
    why: str
    treatment: Treatment
    rule: RuleReference
    tip: str
    codes: tuple[str, ...] = ()


def _account_label(chart: Chart, number: int) -> str:
    return f"{number} {chart[number].name}" if number in chart else str(number)


def kontering_treatment(texts: FeedbackTexts, chart: Chart, key: RecipeResult) -> Treatment:
    """The key verifikation and a note for every accepted alternative account."""
    notes = tuple(
        texts.texter.alternativt_konto.format(alternativ=_account_label(chart, alternative),
                                              konto=_account_label(chart, account))
        for account, accepted in key.alternatives.items() for alternative in sorted(accepted)
    )
    return Treatment(texts.texter.ratt_kontering, key.voucher.lines, notes)


def _step_value(value: Money | Fraction | int) -> str:
    if isinstance(value, Money):
        return format_ore(value.ore)
    if isinstance(value, Fraction):
        return percent_text(value)
    return str(value)


def _step_template(texts: FeedbackTexts, step: CalcStep) -> str:
    phrases = texts.texter
    if step.operation is Operation.MONTHS:
        rounded = isinstance(step.right, int) and step.left.ore % step.right != 0
        return phrases.steg_manader_avrundat if rounded else phrases.steg_manader
    return {Operation.PERCENT: phrases.steg_procent,
            Operation.VAT_IN_GROSS: phrases.steg_moms_i_brutto,
            Operation.MINUS: phrases.steg_minus, Operation.PLUS: phrases.steg_plus,
            Operation.TIMES: phrases.steg_ganger,
            Operation.ROUND_TENS: phrases.steg_tiotal,
            Operation.DAYS: phrases.steg_dagar}[step.operation]


def _named(texts: FeedbackTexts, name: str, value: str) -> str:
    """"bruttolön 52 800,00 kr"; a rate or a number of months has no name."""
    return f"{texts.berakningssteg.get(name, name)} {value}" if name else value


def calculation_lines(texts: FeedbackTexts, steps: tuple[CalcStep, ...]) -> tuple[str, ...]:
    """"Så räknas beloppet:" and one line per step, with the recipe's own values."""
    if not steps:
        return ()
    lines = [texts.texter.rakna_sa]
    for step in steps:
        name = texts.berakningssteg.get(step.name, step.name)
        base = percent_text(100 + step.right) if isinstance(step.right, Fraction) else ""
        lines.append(_step_template(texts, step).format(
            namn=name[:1].upper() + name[1:],
            belopp=_named(texts, step.left_name, format_ore(step.left.ore)),
            varde=_named(texts, step.right_name, _step_value(step.right)), bas=base,
            resultat=format_ore(step.result.ore)))
    return tuple(lines)


def amount_treatment(texts: FeedbackTexts, expected: Money,
                     steps: tuple[CalcStep, ...] = ()) -> Treatment:
    return Treatment(texts.texter.ratt_belopp.format(belopp=format_ore(expected.ore)),
                     notes=calculation_lines(texts, steps))


def choice_treatment(texts: FeedbackTexts, alternative: str) -> Treatment:
    return Treatment(texts.texter.ratt_val.format(svar=alternative))


def classification_treatment(texts: FeedbackTexts, expected: Mapping[str, str],
                             given: Mapping[str, str | None] | None = None) -> Treatment:
    """The right group per item; with the learner's answer, each item is marked right or
    wrong and the number placed right is counted. Grading stays all or nothing."""
    phrases = texts.texter
    if given is None:
        notes = tuple(f"{item}: {category}" for item, category in expected.items())
        return Treatment(phrases.ratt_klassificering, notes=notes)
    right = sum(given.get(item) == category for item, category in expected.items())
    notes = tuple(
        phrases.klass_ratt.format(post=item, grupp=category) if given.get(item) == category
        else phrases.klass_fel.format(post=item, vald=given.get(item) or phrases.klass_ingen,
                                      grupp=category)
        for item, category in expected.items())
    count = phrases.klass_antal.format(ratt=right, antal=len(expected))
    return Treatment(f"{count} {phrases.ratt_klassificering}", notes=notes)


def correction_treatment(texts: FeedbackTexts, lines: tuple[VoucherLine, ...]) -> Treatment:
    """Hitta felet: the smallest rättelse."""
    return Treatment(texts.texter.ratt_rattelse, lines)


def reconciliation_treatment(texts: FeedbackTexts, lines: tuple[VoucherLine, ...],
                             differing: tuple[str, ...]) -> Treatment:
    """Avstämning: the lines that differ and the verifikation that closes the difference."""
    return Treatment(texts.texter.ratt_avstamning, lines, differing)


def chain_treatment(texts: FeedbackTexts, chart: Chart, keys: tuple[RecipeResult, ...],
                    grades: tuple[Grade, ...] = ()) -> Treatment:
    """Kedja: the correct verifikation of every step; with the learner's grades, a line per
    step saying whether it was right, then the notes on accepted alternative accounts."""
    phrases = texts.texter
    status = tuple(
        (phrases.kedja_ratt if grade.correct else phrases.kedja_fel).format(nummer=number)
        for number, grade in enumerate(grades, start=1))
    alternatives = tuple(dict.fromkeys(note for key in keys
                                       for note in kontering_treatment(texts, chart, key).notes))
    steps = tuple((phrases.kedja_steg.format(nummer=number), key.voucher.lines)
                  for number, key in enumerate(keys, start=1))
    return Treatment(phrases.ratt_kedja, notes=status + alternatives, steps=steps)


def rule_reference(rule: Rule) -> RuleReference:
    return RuleReference(title=rule.titel, reference=f"{rule.namn} {rule.lagrum}",
                         source_url=rule.kalla,
                         rule_id=rule.id, checked=rule.kontrollerad)


def build(grade: Grade, exercise: Exercise, rule: Rule, texts: FeedbackTexts,
          treatment: Treatment, what: str | None = None) -> Feedback:
    """Assemble the feedback for one graded answer.

    ``what`` replaces part 1 when the answer itself says what was wrong, as the
    explanation of a chosen wrong alternative in a resonemang does.
    """
    reference = rule_reference(rule)
    codes = tuple(code.value for code in grade.codes)
    if grade.correct:
        return Feedback(True, texts.texter.ratt, "", "", treatment, reference, exercise.tips)
    main = texts.koder.get(codes[0]) if codes else None
    entry = main or texts.allmant
    what = what or entry.vad
    others = [texts.koder[c].rubrik for c in codes[1:] if c in texts.koder]
    if main is not None and others:
        what = f"{what} {texts.texter.fler_fel.format(fel=', '.join(others).lower())}"
    return Feedback(False, entry.rubrik, what, entry.varfor, treatment, reference,
                    exercise.tips, codes)

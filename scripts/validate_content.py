"""Validate everything under content/ and exit with status 1 on any problem.

Checks: schema errors, unknown skill, rule, recipe, template or account, a
lesson missing one of the four fields, fewer than three exercises, every
recipe executed on sampled parameters with its key validated against the
kontoplan, the simulator scenario (loader checks and the reference month
on sampled seeds), every English file under content/en against its Swedish
source, and the Swedish spelling guard from DEVELOPMENT.md section 8.

Usage: python scripts/validate_content.py [--root PATH]
"""

import argparse
import re
import string
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

from ra.core import reports
from ra.core.ledger import open_journal
from ra.core.money import Money
from ra.core.voucher import validate
from ra.learning import chains, recipes
from ra.learning.grading import ErrorCode
from ra.learning.loader import ENGLISH_DIR, ContentLibrary, read_content, resolve
from ra.learning.schemas import Exercise, Lesson
from ra.simulator import documents as sim_documents
from ra.simulator import year_end
from ra.simulator.scenario import (
    SCENARIO_DIR,
    ScenarioError,
    check_month,
    check_references,
    load_months,
    realise,
)

DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "content"
SAMPLED_SEEDS = range(5)
KEY_POINTS = 3
ACCOUNT_USES_FILE = "kontoanvandning.yaml"

# Common ASCII misspellings of Swedish words (å, ä, ö written as a or o, or as aa, ae, oe).
MISSPELLINGS = re.compile(
    r"\b(bokfor\w*|forsalj\w*|leverantor\w*|inkop\w*|utgaende|ingaende|tillgang\w*|"
    r"\w*rakning\w*|rabalans\w*|forutbetal\w*|avstamn\w*|foretag\w*|arsredovis\w*|"
    r"mervardes\w*|lon|loner|lonen|lonespec\w*|ranta|rantor|rantan|overfor\w*|"
    r"bokfoer\w*|foeretag\w*|foersaelj\w*|maanad\w*|loen\w*|raekning\w*)\b",
    re.IGNORECASE,
)
# The owner wants no dash characters as punctuation in running text.
DASH_PUNCTUATION = re.compile(r"[–—]| - ")
# Keys whose values are identifiers, codes or addresses, not learner facing text.
IDENTIFIER_KEYS = frozenset({
    "id", "recept", "dokument", "regel", "regler", "kompetens", "kompetenser", "typ",
    "niva", "status", "kalla", "svar", "belopp", "modul", "parametrar", "kategori",
    "kind", "normal_side", "report_line", "moms_role", "code", "url", "source", "key",
    "unit", "ovningar", "dolda", "figur", "fran", "avser", "motpart", "handelse", "lektion",
    "rader", "tecken", "falt",
})

# Keys whose values are learner facing text and may differ in an English file.
MIRROR_TEXT_KEYS = frozenset({
    "titel", "beskrivning", "namn", "vad", "varfor", "hur", "nar", "forenkling", "text",
    "uppgift", "tips", "fraga", "alternativ", "kategorier", "kategori", "forklaring",
    "exempel", "i_praktiken", "rubrik", "definition", "grupp", "sammanfattning",
})


def _text_values(node: Any, path: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(node, dict):
        for key, value in node.items():
            if key not in IDENTIFIER_KEYS:
                yield from _text_values(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _text_values(value, f"{path}[{index}]")
    elif isinstance(node, str):
        yield path, node


def check_spelling(root: Path) -> list[str]:
    """Swedish files only; English files under content/en are skipped."""
    errors: list[str] = []
    for path in sorted(root.rglob("*.yaml")):
        if ENGLISH_DIR in path.relative_to(root).parts[:1]:
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for where, text in _text_values(data):
            for match in MISSPELLINGS.finditer(text):
                errors.append(f"{path}: {where}: '{match.group(0)}' is missing å, ä or ö")
            if DASH_PUNCTUATION.search(text):
                errors.append(f"{path}: {where}: dash used as punctuation; rewrite the sentence")
    return errors


def _placeholders(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def _check_template(library: ContentLibrary, template_id: str, figures: dict[str, Any],
                    where: str) -> list[str]:
    template = library.templates.get(template_id)
    if template is None:
        return [f"{where}: no document template {template_id} in dokumentmallar.yaml"]
    errors = []
    texts = [template.text]
    for row in template.rader + template.summor:
        texts.append(row.text)
        if not isinstance(figures.get(row.belopp), Money):
            errors.append(f"{where}: template {template_id} shows unknown amount {row.belopp}")
    missing = set().union(*(_placeholders(text) for text in texts)) - set(figures)
    if missing:
        errors.append(f"{where}: template {template_id} uses unknown figures {sorted(missing)}")
    return errors


def _check_recipe_run(ctx: recipes.RecipeContext, library: ContentLibrary, name: str,
                      seed: int, exercise: Exercise | None = None) -> list[str]:
    where = f"exercise {exercise.id} (seed {seed})" if exercise else f"recipe {name} (seed {seed})"
    overrides = exercise.parametrar if exercise else None
    try:
        result = recipes.generate(ctx, name, seed, overrides).result
    except (recipes.RecipeError, ValueError) as error:
        return [f"{where}: recipe failed: {error}"]
    errors = [f"{where}: key {issue.code.value} {issue.account or ''}".rstrip()
              for issue in validate(ctx.chart, result.voucher)]
    for key_account, accepted in result.alternatives.items():
        errors += [f"{where}: unknown alternative account {a} for {key_account}"
                   for a in accepted if a not in ctx.chart]
    svar = exercise.svar if exercise else None
    if svar is not None and not isinstance(result.figures.get(svar), Money):
        errors.append(f"{where}: svar {svar} is not an amount the recipe produces")
    elif svar is not None:
        errors += _check_steps(library, result, svar, where)
    template_id = (exercise.dokument if exercise else None) or name
    return errors + _check_template(library, template_id, dict(result.figures), where)


def _check_steps(library: ContentLibrary, result: recipes.RecipeResult, svar: str,
                 where: str) -> list[str]:
    """A beräkning shows how its amount is reached: the recipe has steps for the figure,
    the last step gives the key, and every step has a name in feedback.yaml."""
    steps = result.steps.get(svar, ())
    if not steps:
        return [f"{where}: the recipe has no calculation steps for {svar}"]
    errors = []
    if steps[-1].result != result.figures[svar]:
        errors.append(f"{where}: the last calculation step for {svar} does not give the key")
    names = library.feedback.berakningssteg if library.feedback else {}
    used = {name for step in steps for name in (step.name, step.left_name, step.right_name)}
    errors += [f"{where}: feedback.yaml has no name for the calculation figure {name}"
               for name in sorted(used - set(names) - {""})]
    return errors


def check_recipes(ctx: recipes.RecipeContext, library: ContentLibrary) -> list[str]:
    """Every registered recipe on its default ranges: valid key and a working template."""
    return [error for name in recipes.recipe_names() for seed in SAMPLED_SEEDS
            for error in _check_recipe_run(ctx, library, name, seed)]


def check_exercise(ctx: recipes.RecipeContext, library: ContentLibrary,
                   exercise: Exercise) -> list[str]:
    errors = [f"exercise {exercise.id}: unknown account {item.konto}"
              for item in exercise.poster if item.konto is not None and item.konto not in ctx.chart]
    if exercise.typ == "resonemang":
        unexplained = (set(range(len(exercise.alternativ))) - {exercise.ratt}
                       - set(exercise.forklaringar))
        errors += [f"exercise {exercise.id}: alternativ {index} has no forklaring"
                   for index in sorted(unexplained)]
    if exercise.typ == "kedja":
        return errors + _check_chain(ctx, library, exercise)
    if exercise.recept is None:
        return errors
    if exercise.recept not in recipes.recipe_names():
        return errors + [f"exercise {exercise.id}: unknown recipe {exercise.recept}"]
    for seed in SAMPLED_SEEDS:
        errors += _check_recipe_run(ctx, library, exercise.recept, seed, exercise)
    return errors


def _check_chain(ctx: recipes.RecipeContext, library: ContentLibrary,
                 exercise: Exercise) -> list[str]:
    """Every step of a kedja on sampled seeds: a valid key and a working template."""
    unknown = [s.recept for s in exercise.steg if s.recept not in recipes.recipe_names()]
    if unknown:
        return [f"exercise {exercise.id}: unknown recipe {name}" for name in unknown]
    errors = []
    for seed in SAMPLED_SEEDS:
        where = f"exercise {exercise.id} (seed {seed})"
        try:
            generated = chains.generate(ctx, exercise.steg, seed)
        except (recipes.RecipeError, chains.ChainError, ValueError) as error:
            errors.append(f"{where}: kedja failed: {error}")
            continue
        for number, (step, gen) in enumerate(zip(exercise.steg, generated, strict=True), 1):
            errors += [f"{where} step {number}: key {issue.code.value}"
                       for issue in validate(ctx.chart, gen.result.voucher)]
            errors += _check_template(library, step.recept, dict(gen.result.figures),
                                      f"{where} step {number}")
        dates = [gen.on_date for gen in generated]
        if dates != sorted(dates):
            errors.append(f"{where}: the steps are not in date order")
    return errors


def check_example(ctx: recipes.RecipeContext, lesson: Lesson) -> list[str]:
    example = lesson.exempel
    where = f"lesson {lesson.id} exempel"
    if example.recept not in recipes.recipe_names():
        return [f"{where}: unknown recipe {example.recept}"]
    try:
        result = recipes.run(ctx, example.recept, example.datum, example.parametrar)
    except (recipes.RecipeError, ValueError) as error:
        return [f"{where}: recipe failed: {error}"]
    errors = [f"{where}: key {issue.code.value}" for issue in validate(ctx.chart, result.voucher)]
    accounts = {line.account for line in result.voucher.lines}
    if set(example.motivering) != accounts:
        errors.append(f"{where}: motivering must give a reason for exactly the accounts "
                      f"{sorted(accounts)}, not {sorted(example.motivering)}")
    errors += [f"{where}: the reason for {account} holds a figure; reasons name no amounts"
               for account, text in example.motivering.items()
               if any(char.isdigit() for char in text)]
    return errors


def check_guide(ctx: recipes.RecipeContext, library: ContentLibrary) -> list[str]:
    """Every Konteringsguide entry: its recipe runs on its parameters and gives a valid key."""
    errors = []
    for entry in library.guide:
        where = f"konteringsguide {entry.id}"
        if entry.recept not in recipes.recipe_names():
            errors.append(f"{where}: unknown recipe {entry.recept}")
            continue
        try:
            result = recipes.run(ctx, entry.recept, entry.datum, entry.parametrar)
        except (recipes.RecipeError, ValueError) as error:
            errors.append(f"{where}: recipe failed: {error}")
            continue
        errors += [f"{where}: key {issue.code.value}"
                   for issue in validate(ctx.chart, result.voucher)]
    return errors


def _mirror_diffs(english: Any, swedish: Any, where: str, text: bool) -> list[str]:
    if isinstance(swedish, dict):
        if not isinstance(english, dict) or set(english) != set(swedish):
            return [f"{where}: keys differ from the Swedish source"]
        return [diff for key, value in swedish.items()
                for diff in _mirror_diffs(english[key], value, f"{where}.{key}",
                                          key in MIRROR_TEXT_KEYS
                                          or where.endswith(("texter", "berakningssteg",
                                                             "forklaringar", "motivering",
                                                             "konton")))]
    if isinstance(swedish, list):
        if not isinstance(english, list) or len(english) != len(swedish):
            return [f"{where}: list length differs from the Swedish source"]
        return [diff for index, (ours, theirs) in enumerate(zip(english, swedish, strict=True))
                for diff in _mirror_diffs(ours, theirs, f"{where}[{index}]", text)]
    if text and isinstance(english, str) and isinstance(swedish, str):
        return []
    return [] if english == swedish else [f"{where}: differs from the Swedish source"]


def check_english_mirror(root: Path) -> list[str]:
    """Every English file keeps the structure, ids, recipes and parameters of its Swedish
    source; only the text fields may differ."""
    english_root = root / ENGLISH_DIR
    errors = []
    for path in sorted(english_root.rglob("*.yaml")):
        relative = path.relative_to(english_root)
        source = root / relative
        where = f"content/en/{relative.as_posix()}"
        if not source.exists():
            errors.append(f"{where}: has no Swedish source")
            continue
        english = yaml.safe_load(path.read_text(encoding="utf-8"))
        swedish = yaml.safe_load(source.read_text(encoding="utf-8"))
        errors += _mirror_diffs(english, swedish, where, False)
    return errors


def check_account_uses(root: Path, ctx: recipes.RecipeContext) -> list[str]:
    """kontoanvandning.yaml has one non-empty text for exactly the accounts in the kontoplan;
    the English file mirrors its keys (check_english_mirror)."""
    path = root / ACCOUNT_USES_FILE
    if not path.exists():
        return [f"{ACCOUNT_USES_FILE} is missing"]
    texts = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("konton") or {}
    accounts = set(ctx.chart)
    return ([f"{ACCOUNT_USES_FILE}: no text for account {n}" for n in sorted(accounts - set(texts))]
            + [f"{ACCOUNT_USES_FILE}: {n} is not in the kontoplan"
               for n in sorted(set(texts) - accounts)]
            + [f"{ACCOUNT_USES_FILE}: empty text for account {n}"
               for n, text in texts.items() if not str(text or "").strip()])


def check_feedback(library: ContentLibrary) -> list[str]:
    """feedback.yaml must exist and have texts for exactly the grader's error codes."""
    if library.feedback is None:
        return ["feedback.yaml is missing"]
    codes = {code.value for code in ErrorCode}
    written = set(library.feedback.koder)
    return ([f"feedback.yaml: no texts for {code}" for code in sorted(codes - written)]
            + [f"feedback.yaml: unknown code {code}" for code in sorted(written - codes)])


def check_simulator(root: Path, ctx: recipes.RecipeContext,
                    library: ContentLibrary) -> list[str]:
    """The scenario's own checks, its skills and rules, and for every month each seed's
    reference solution, ingående balanser and documents."""
    try:
        months = load_months(root / SCENARIO_DIR, ctx)
    except ScenarioError as error:
        return error.errors
    errors: list[str] = []
    for scenario in months:
        errors += check_references(scenario, set(library.skills), set(library.rules))
        for seed in SAMPLED_SEEDS:
            try:
                month = realise(scenario, ctx, seed)
            except ScenarioError as error:
                errors += error.errors
                continue
            errors += check_month(month, scenario)
            errors += sim_documents.check(scenario, library.templates, month)
    return errors


def check_year_end(root: Path, ctx: recipes.RecipeContext, library: ContentLibrary,
                   months: tuple) -> list[str]:
    """The bokslut scenario: its own checks, its skills and rules, and that last year's
    balansräkning is the simulator's ingående balanser on the first day of the year."""
    if not (root / year_end.YEAR_END_DIR / year_end.YEAR_END_FILE).exists():
        return []
    try:
        scenario = year_end.load(root)
    except year_end.YearEndError as error:
        return [str(error)]
    errors = year_end.check(scenario, ctx.chart, ctx)
    for task in scenario.uppgifter:
        if task.kompetens not in library.skills:
            errors.append(f"bokslut {task.id}: unknown skill {task.kompetens}")
        if task.regel not in library.rules:
            errors.append(f"bokslut {task.id}: unknown rule {task.regel}")
    if months:
        first = open_journal(ctx.chart, months[0].opening_balances())
        sheet = reports.balance_sheet(ctx.chart, first)
        last = scenario.jamforelsetal.balansrakning
        for line in sheet.assets:
            if line.amount.ore // 100 != last.get(line.code, 0):
                errors.append(f"bokslut: jämförelsetal {line.code} differs from the "
                              "simulator's ingående balanser")
    return errors


def validate_content(root: Path) -> tuple[list[str], str]:
    """All problems found under ``root`` and a one line summary."""
    errors: list[str] = []
    raw, schema_errors = read_content(root, "sv")
    errors += schema_errors
    errors += read_content(root, "en")[1] if (root / ENGLISH_DIR).is_dir() else []
    library, reference_errors = resolve(raw, include_drafts=True)
    errors += reference_errors
    ctx = recipes.load_context(root)
    errors += check_recipes(ctx, library)
    errors += check_feedback(library)
    errors += check_account_uses(root, ctx)
    errors += check_guide(ctx, library)
    errors += check_english_mirror(root)
    for lesson in library.lessons.values():
        errors += check_example(ctx, lesson)
        if len(lesson.sammanfattning) != KEY_POINTS:
            errors.append(f"lesson {lesson.id}: sammanfattning needs {KEY_POINTS} key points")
        for exercise in lesson.ovningar + lesson.kontroll:
            errors += check_exercise(ctx, library, exercise)
    errors += check_simulator(root, ctx, library)
    try:
        months = load_months(root / SCENARIO_DIR, ctx)
    except ScenarioError:
        months = ()
    errors += check_year_end(root, ctx, library, months)
    errors += check_spelling(root)
    summary = (f"{len(library.lessons)} lessons, {len(library.exercises)} exercises, "
               f"{len(library.rules)} rules, {len(recipes.recipe_names())} recipes")
    return list(dict.fromkeys(errors)), summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    errors, summary = validate_content(args.root)
    for error in errors:
        print(error)
    print(f"{'FAILED' if errors else 'OK'}: {summary}, {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

"""Reference use cases: the Regelbibliotek, the Kontoplan, the Ordlista and the
Konteringsguide.

Rules come from content/regler, accounts from content/kontoplan.yaml, the
subset of BAS-kontoplanen the app uses, terms from content/ordlista.yaml and
the guide from content/konteringsguide.yaml, whose example verifikationer
are computed by their recipes. The
source block of the kontoplan is read through core.chart so the page can credit the
BAS publication.
"""

import datetime as dt
from collections.abc import Collection
from dataclasses import dataclass
from functools import lru_cache

from ra.core.chart import load_chart_source
from ra.learning import recipes
from ra.learning.loader import natural_key
from ra.learning.schemas import Rule
from ra.paths import content_root
from ra.services import accounts as account_uses
from ra.services import practice
from ra.services.formatting import format_date
from ra.services.lessons import rule_reference
from ra.services.views import VoucherView, voucher_view

CHART_FILE = "kontoplan.yaml"


@dataclass(frozen=True)
class RuleView:
    rule_id: str
    name: str
    section: str
    reference: str
    norm_type: str
    title: str
    explanation: str
    example: str
    in_practice: str
    source_url: str
    checked_on: str


@dataclass(frozen=True)
class AccountView:
    number: int
    name: str
    kind: str
    normal_side: str
    use: str = ""  # what the account is used for (content/kontoanvandning.yaml)


@dataclass(frozen=True)
class AccountClassView:
    account_class: int
    accounts: tuple[AccountView, ...]


@dataclass(frozen=True)
class TermView:
    term: str
    definition: str
    english: str


@dataclass(frozen=True)
class LetterView:
    """The terms that start with one letter, in Swedish alphabetical order."""

    letter: str
    terms: tuple[TermView, ...]


@dataclass(frozen=True)
class GuideEntryView:
    entry_id: str
    title: str
    text: str
    on: str
    voucher: VoucherView
    lesson_id: str
    lesson_title: str
    rule_id: str
    rule_label: str


@dataclass(frozen=True)
class GuideGroupView:
    name: str
    entries: tuple[GuideEntryView, ...]


@dataclass(frozen=True)
class ChartSource:
    publication: str
    url: str
    checked_on: str


def _rule_view(rule: Rule, lang: str) -> RuleView:
    return RuleView(rule.id, rule.namn, rule.lagrum, rule_reference(rule), rule.normtyp,
                    rule.titel, rule.forklaring, rule.exempel, rule.i_praktiken, rule.kalla,
                    format_date(rule.kontrollerad, lang))


def _matches(query: str, *texts: str) -> bool:
    words = query.casefold().split()
    haystack = " ".join(texts).casefold()
    return all(word in haystack for word in words)


def norm_types(lang: str) -> tuple[str, ...]:
    """The types of norm that occur in the library, in a fixed order."""
    order = ("lag", "förordning", "allmänt råd", "vägledning", "myndighetsinformation")
    present = {r.normtyp for r in practice.library(lang).rules.values()}
    return tuple(n for n in order if n in present)


def rules(lang: str, query: str = "", types: Collection[str] = ()) -> tuple[RuleView, ...]:
    """Rule entries matching every word of ``query`` and one of ``types`` (all when empty)."""
    found = [r for r in practice.library(lang).rules.values()
             if (not types or r.normtyp in types)
             and _matches(query, r.id, r.namn, r.lagrum, r.titel, r.forklaring, r.exempel)]
    ordered = sorted(found, key=lambda r: (r.namn, natural_key(r.id)))
    return tuple(_rule_view(r, lang) for r in ordered)


def accounts(query: str = "", lang: str = "sv") -> tuple[AccountClassView, ...]:
    """Accounts grouped by kontoklass with what each is used for; ``query`` matches the
    number, the name or that text."""
    chart, uses = practice.recipe_context().chart, account_uses.uses(lang)
    groups: dict[int, list[AccountView]] = {}
    for number in chart:
        account = chart[number]
        if _matches(query, str(number), account.name, uses.get(number, "")):
            groups.setdefault(account.account_class, []).append(AccountView(
                number, account.name, account.kind.value, account.normal_side.value,
                uses.get(number, "")))
    return tuple(AccountClassView(c, tuple(a)) for c, a in sorted(groups.items()))


# Å, Ä and Ö come last in the Swedish alphabet, in that order.
_SWEDISH_ORDER = str.maketrans({"å": "z\u0001", "ä": "z\u0002", "ö": "z\u0003"})


def _swedish_key(text: str) -> str:
    return text.casefold().translate(_SWEDISH_ORDER)


def glossary(lang: str, query: str = "") -> tuple[LetterView, ...]:
    """Glossary terms matching every word of ``query`` (in the term, the definition or the
    English term), grouped by first letter in Swedish alphabetical order."""
    found = sorted((term for term in practice.library(lang).glossary
                    if _matches(query, term.term, term.definition, term.engelska)),
                   key=lambda term: _swedish_key(term.term))
    groups: dict[str, list[TermView]] = {}
    for term in found:
        groups.setdefault(term.term[:1].upper(), []).append(
            TermView(term.term, term.definition, term.engelska))
    return tuple(LetterView(letter, tuple(terms)) for letter, terms in groups.items())


def guide(lang: str, query: str = "") -> tuple[GuideGroupView, ...]:
    """Konteringsguide entries matching every word of ``query``, in the file's groups and
    order. Each example verifikation is run by its recipe, so it agrees with the engine."""
    lib, ctx = practice.library(lang), practice.recipe_context()
    groups: dict[str, list[GuideEntryView]] = {}
    for entry in lib.guide:
        lesson, rule = lib.lessons.get(entry.lektion), lib.rules.get(entry.regel)
        if lesson is None or rule is None or not _matches(query, entry.grupp, entry.titel,
                                                          entry.text):
            continue
        voucher = recipes.run(ctx, entry.recept, entry.datum, entry.parametrar).voucher
        groups.setdefault(entry.grupp, []).append(GuideEntryView(
            entry.id, entry.titel, entry.text, format_date(entry.datum, lang),
            voucher_view(ctx.chart, voucher.lines), lesson.id, lesson.titel, rule.id,
            f"{rule_reference(rule)}: {rule.titel}"))
    return tuple(GuideGroupView(name, tuple(entries)) for name, entries in groups.items())


@lru_cache(maxsize=2)
def chart_source(lang: str = "sv") -> ChartSource:
    """Publication, address and check date of the BAS file the kontoplan was copied from."""
    source = load_chart_source(content_root() / CHART_FILE)
    checked = dt.date.fromisoformat(source.checked_on) if source.checked_on else None
    return ChartSource(source.publication, source.url,
                       format_date(checked, lang) if checked else "")

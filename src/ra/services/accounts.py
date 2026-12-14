"""What each account is used for, and which accounts a learner mixed up in a kontering.

The texts are content (content/kontoanvandning.yaml, with an English version under
content/en), one sentence per account in the kontoplan. ``mixups`` compares a booked
answer with the recipe's key after grading: an account the key does not accept, on
the same side as a key account the answer left out, is named together with it, so the
feedback can say which account was chosen and which one fits. Grading itself is not
changed; this only explains a FEL_KONTO or FEL_KONTOKLASS the grader has already found.
"""

from collections.abc import Iterable, Sequence
from functools import lru_cache

import yaml

from ra.core.chart import Chart
from ra.core.voucher import Side, VoucherLine
from ra.learning.grading import ErrorCode
from ra.learning.loader import ENGLISH_DIR
from ra.learning.recipes import RecipeResult
from ra.paths import content_root
from ra.services.views import AccountMixView

USES_FILE = "kontoanvandning.yaml"
ACCOUNT_CODES = frozenset({ErrorCode.FEL_KONTO.value, ErrorCode.FEL_KONTOKLASS.value})


@lru_cache(maxsize=2)
def uses(lang: str = "sv") -> dict[int, str]:
    """Account number to what it is used for; the Swedish file when no English one exists."""
    english = content_root() / ENGLISH_DIR / USES_FILE
    path = english if lang == "en" and english.exists() else content_root() / USES_FILE
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {int(number): str(text) for number, text in (data.get("konton") or {}).items()}


def _sides(lines: Iterable[VoucherLine]) -> dict[int, Side]:
    """Each account's net side, in the order the accounts first appear; zero nets are left
    out."""
    net: dict[int, int] = {}
    for line in lines:
        signed = line.amount.ore if line.side is Side.DEBET else -line.amount.ore
        net[line.account] = net.get(line.account, 0) + signed
    return {account: Side.DEBET if ore > 0 else Side.KREDIT
            for account, ore in net.items() if ore}


def _label(chart: Chart, number: int) -> str:
    return f"{number} {chart[number].name}" if number in chart else str(number)


def mixups(chart: Chart, lines: Sequence[VoucherLine], key: RecipeResult,
           codes: Iterable[str], lang: str = "sv") -> tuple[AccountMixView, ...]:
    """The accounts chosen instead of a key account, each paired with that key account."""
    if not ACCOUNT_CODES & set(codes):
        return ()
    answer, expected = _sides(lines), _sides(key.voucher.lines)
    accepted = set(expected) | {a for alts in key.alternatives.values() for a in alts}
    missing = [(account, side) for account, side in expected.items()
               if account not in answer and not key.alternatives.get(account, set()) & set(answer)]
    texts, pairs = uses(lang), []
    for account, side in answer.items():
        if account in accepted:
            continue
        match = next((m for m in missing if m[1] is side), None)
        if match is None:
            continue
        missing.remove(match)
        pairs.append(AccountMixView(_label(chart, account), _label(chart, match[0]),
                                    texts.get(account, ""), texts.get(match[0], "")))
    return tuple(pairs)

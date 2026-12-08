"""Anonymous error statistics for the owner: share right and common error codes per exercise.

Reads every stored attempt from the database in DATABASE_URL (the local SQLite
file when it is not set) and prints one row per exercise: the number of
attempts, the share answered right and the most common error codes. Only the
exercise, the result and the codes are read; no learner id, sparkod or date is
read or printed, and an exercise with fewer attempts than --min is left out so
a single learner cannot be singled out. The hardest exercises come first.

Usage: python scripts/error_stats.py [--kontext ovning] [--min 5] [--koder 3]
"""

import argparse
import sys
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from ra.storage import queries
from ra.storage.db import new_session

CONTEXTS = ("ovning", "kontroll", "repetition", "utmaning", "prov", "simulator")


@dataclass(frozen=True)
class ItemStats:
    item_id: str
    attempts: int
    right: int
    codes: tuple[tuple[str, int], ...]

    @property
    def percent(self) -> int:
        return round(100 * self.right / self.attempts)


def aggregate(outcomes: Iterable[tuple[str, bool, list[str]]], minimum: int,
              top: int) -> list[ItemStats]:
    """Per exercise counts, hardest first; exercises below ``minimum`` attempts are left out."""
    attempts: Counter[str] = Counter()
    right: Counter[str] = Counter()
    codes: dict[str, Counter[str]] = {}
    for item_id, correct, item_codes in outcomes:
        attempts[item_id] += 1
        right[item_id] += correct
        codes.setdefault(item_id, Counter()).update(item_codes)
    stats = [ItemStats(i, n, right[i], tuple(codes[i].most_common(top)))
             for i, n in attempts.items() if n >= minimum]
    return sorted(stats, key=lambda s: (s.right / s.attempts, -s.attempts, s.item_id))


def table(stats: list[ItemStats]) -> str:
    head = f"{'Övning':<26} {'Försök':>7} {'Rätt':>6}  Vanligaste felkoder"
    lines = [head, "-" * len(head)]
    for s in stats:
        common = ", ".join(f"{code} ({count})" for code, count in s.codes) or "inga"
        lines.append(f"{s.item_id:<26} {s.attempts:>7} {s.percent:>5} %  {common}")
    return "\n".join(lines)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kontext", choices=CONTEXTS, default=None,
                        help="only attempts in this context (default: all)")
    parser.add_argument("--min", type=int, default=5,
                        help="leave out exercises with fewer attempts (default: 5)")
    parser.add_argument("--koder", type=int, default=3,
                        help="error codes shown per exercise (default: 3)")
    args = parser.parse_args()
    with new_session() as session:
        outcomes = queries.attempt_outcomes(session, args.kontext)
    stats = aggregate(outcomes, max(args.min, 1), args.koder)
    print(f"{len(outcomes)} försök, {len(stats)} övningar med minst {max(args.min, 1)} försök.")
    print(table(stats) if stats else "Inga övningar att visa.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

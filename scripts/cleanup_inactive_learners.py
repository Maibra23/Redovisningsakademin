"""Count, and with --apply remove, learners not seen for 18 months (or --months N).

Without --apply nothing is deleted. Removal deletes the learner and every row that belongs
to them (attempts, skill states, simulator verifikationer, exam results) and cannot be
undone. No identifiers are printed.

Usage: python scripts/cleanup_inactive_learners.py [--months N] [--apply]
"""

import argparse
import datetime as dt
import sys

from ra.services import maintenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--months", type=int, default=maintenance.INACTIVE_MONTHS)
    parser.add_argument("--apply", action="store_true", help="delete them")
    args = parser.parse_args()
    today = dt.datetime.now(dt.UTC).date()
    limit = maintenance.cutoff(today, args.months).date()
    if not args.apply:
        count = len(maintenance.inactive(today, args.months))
        print(f"{count} learners not seen since {limit}. Nothing deleted; use --apply.")
        return 0
    removed = maintenance.remove_inactive(today, args.months)
    print(f"Removed {removed} learners not seen since {limit}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

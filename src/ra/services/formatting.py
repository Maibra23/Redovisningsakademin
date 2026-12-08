"""Display formatting for the interface layer, which imports services only.

Dates follow the learner's language: "5 december 2026" in Swedish, "5 December 2026"
in English. Simulator documents and verifikation texts are bookkeeping content and
use the Swedish form from core in both languages.
"""

import datetime as dt

from ra.core.formatting import MONTHS, format_ore
from ra.core.formatting import format_date as swedish_date

__all__ = ["format_date", "format_ore", "month_label", "short_month"]

ENGLISH_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
                  "September", "October", "November", "December")


def _months(lang: str) -> tuple[str, ...]:
    return ENGLISH_MONTHS if lang == "en" else MONTHS


def format_date(day: dt.date, lang: str = "sv") -> str:
    """15 januari 2026, or 15 January 2026 in English."""
    if lang != "en":
        return swedish_date(day)
    return f"{day.day} {ENGLISH_MONTHS[day.month - 1]} {day.year}"


def month_label(day: dt.date, lang: str = "sv") -> str:
    """februari 2026, or February 2026 in English."""
    return f"{_months(lang)[day.month - 1]} {day.year}"


def short_month(day: dt.date, lang: str = "sv") -> str:
    """5 dec, or 5 Dec in English, for chart axes."""
    return f"{day.day} {_months(lang)[day.month - 1][:3]}"

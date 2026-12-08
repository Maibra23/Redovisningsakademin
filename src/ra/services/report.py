"""Rapportera fel by e-mail, for learners without a GitHub account.

The address is the owner's setting REPORT_EMAIL (environment or Streamlit
secrets); without it there is no e-mail way and the page shows only the GitHub
link. The message names the page and, from an exercise, its id and seed, so the
owner can open the same instance. Nothing is stored and no identifier, such as
the sparkod, is put in the message; the learner sends it from their own mail
program and can read and change it first.
"""

from urllib.parse import quote

from ra.llm.client import setting

EMAIL_SETTING = "REPORT_EMAIL"
SUBJECT = "Fel i Redovisningsakademin"


def email_available() -> bool:
    return setting(EMAIL_SETTING) is not None


def mailto(page: str, exercise_id: str | None = None, seed: int | None = None) -> str | None:
    """A mailto address with subject and body filled in, or None without REPORT_EMAIL."""
    address = setting(EMAIL_SETTING)
    if address is None:
        return None
    lines = [f"Sida: {page}"]
    if exercise_id is not None:
        lines.append(f"Övning: {exercise_id}, slumptal {seed}")
    lines += ["", "Beskriv felet här:", ""]
    subject = f"{SUBJECT}: {exercise_id or page}"
    return f"mailto:{address}?subject={quote(subject)}&body={quote(chr(10).join(lines))}"

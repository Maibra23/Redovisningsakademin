"""Interface labels used by more than one page or component.

Every value is a Swedish interface text, translated with t() where it is shown,
so each has its English in texts_en.py.
"""

from ra.services.views import InputProblem

# Skill states (methodology section 2.6), by SkillLevel value.
STATE_NAMES: dict[str, str] = {
    "ej_paborjad": "Ej påbörjad",
    "ovar": "Övar",
    "kompetent": "Kompetent",
    "befast": "Befäst",
}

# The status mark shape for each skill state (theme.status_mark_html kinds).
STATE_MARKS: dict[str, str] = {
    "ej_paborjad": "open",
    "ovar": "active",
    "kompetent": "done",
    "befast": "mastered",
}

# Answers the service refused to grade, and why (exercises, prov, placeringstest).
PROBLEM_TEXTS: dict[InputProblem, str] = {
    InputProblem.BELOPP_OLASLIGT:
        "Ett belopp kunde inte läsas. Skriv beloppet med siffror, till exempel 1 250,50.",
    InputProblem.KONTO_SAKNAS:
        "En rad har ett belopp men inget konto. Välj ett konto för varje rad med belopp.",
    InputProblem.BADA_SIDOR:
        "En rad har belopp i både debet och kredit. Skriv varje belopp på en egen rad.",
    InputProblem.TOMT_SVAR: "Du har inte skrivit något svar ännu.",
}

# The simulator refuses more: a verifikation needs a text, a date in the month, a
# document in the inkorg that is not booked yet, and room under the voucher limit.
SIM_PROBLEM_TEXTS: dict[InputProblem, str] = {
    **PROBLEM_TEXTS,
    InputProblem.TOMT_SVAR: "Verifikationen har inga rader ännu.",
    InputProblem.TEXT_SAKNAS:
        "Verifikationen saknar text. Skriv kort vad affärshändelsen gäller.",
    InputProblem.DATUM_UTANFOR: "Datumet ligger utanför månaden du bokför.",
    InputProblem.REDAN_BOKFORD:
        "Dokumentet är redan bokfört. Rätta verifikationen i stället för att bokföra igen.",
    InputProblem.INTE_I_INKORGEN: "Dokumentet finns inte i inkorgen ännu.",
    InputProblem.FOR_MANGA:
        "Du har nått gränsen för antalet verifikationer. Återställ simulatorn för att börja om.",
}

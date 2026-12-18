"""About the app and privacy, as a reading page: what the app is, what is stored, the
sparkod, the AI tutor, the notice that the material is educational, and how to report
an error."""

from html import escape

import streamlit as st

from ra.services import report
from ra.ui.i18n import t
from ra.ui.theme import notice, page_header, section_heading

ISSUES_URL = "https://github.com/Maibra23/Redovisningsakademin/issues"

SECTIONS: tuple[tuple[str, str], ...] = (
    (
        "Vad appen är",
        "Redovisningsakademin är en gratis övningsapp i extern redovisning. Du lär dig "
        "bokföra med BAS-kontoplanen och får återkoppling på varje svar.",
    ),
    (
        "Vad som sparas",
        "Appen sparar bara din progression: dina svar på övningar, dina verifikationer i "
        "simulatorn och dina provresultat. Du behöver inget konto och ingen inloggning. "
        "Appen sparar inga personuppgifter och använder ingen spårning.",
    ),
    (
        "Din sparkod",
        "Din progression sparas under en slumpmässig sparkod som står i sidans adress. Spara "
        "adressen som bokmärke för att komma tillbaka. Samma länk fungerar på en annan enhet. "
        "Den som får länken kan öppna din progression, så dela den bara med den du vill. "
        "Databasen sparar ett hashvärde av koden och aldrig själva koden.",
    ),
    (
        "AI-handledaren",
        "Frågor som du ställer till AI-handledaren behandlas av Hugging Face. Frågan skickas "
        "med fakta om övningen men utan din sparkod. Skriv inga personuppgifter i dina frågor. "
        "Facit och belopp kommer alltid från appen själv, aldrig från AI.",
    ),
)


def render() -> None:
    page_header(t("Om appen"), t("Om appen och integritet"))
    for title, body in SECTIONS:
        section_heading(t(title))
        st.html(f'<p class="ra-lesson-text">{escape(t(body))}</p>')
    notice("info", t("Materialet är avsett för utbildning och är inte professionell rådgivning. "
                     "Kontrollera alltid aktuella regler innan du tillämpar dem i ett företag."))
    notice("info", t("Appen är en utbildnings- och övningsplattform. Nivåer, rollmål och "
                     "märken är appens egen bedömning och ingen examen, certifiering eller "
                     "behörighet."))
    section_heading(t("Rapportera fel"))
    how = t("Har du hittat ett fel? Skriv ett ärende på GitHub. Har du inget konto där kan du "
            "skicka ett e-postmeddelande i stället. Meddelandet innehåller sidan men inte din "
            "sparkod.")
    st.html(f'<p class="ra-lesson-text">{escape(how)}</p>')
    st.link_button(t("Rapportera fel"), ISSUES_URL)
    email = report.mailto("om-appen")
    if email is not None:
        st.link_button(t("Rapportera fel via e-post"), email, icon=":material/mail:")

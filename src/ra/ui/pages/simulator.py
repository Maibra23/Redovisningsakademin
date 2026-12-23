"""Bokföringssimulatorn: keep the books of Nordvik Kontorsmiljö AB, one month at a time.

One bar holds the page's name, the view switch and the help. Four views follow, and the
page opens on the desk.

Inkorg, the desk: three panes. The tray on the left holds the documents that need work as
slips, the next ones to come and the series so far. The open document lies in the middle
with an area for the stamp. On the right stands the konteringsstämpel, the verifikation
with series, date, text and rows; a refused answer is explained beside the field or above
the rows, and the feedback on a wrong one is a rättelselapp. The stamp Bokförd or Rättad
needs a right answer. A booked verifikation is never edited: the form for a rättelse opens
on demand, and the original and its rättelser stand below the desk with their combined
effect. A table with every document of the month, filtered by status, closes the view.
Uppdrag: the next step in the month as the one primary action, an overview strip, the
missions in order with their status and an action each, the month's summary with the badge
once every mission is done, and Börja om behind a confirmation.
Bankavstämning: the closing balances and the difference as three figures, the
kontoutdrag beside the bank account in the huvudbok, the lines to mark and the form.
Rapporter: the six reports, recomputed from the stored verifikationer on every run,
with a sentence each and a chart for the resultaträkning and the moms.
Layout and widgets only; every decision is made in services.simulator.
"""

import datetime as dt
import re
import uuid
from functools import partial
from html import escape

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from ra.services import learner, practice, simulator
from ra.services.views import (
    CompanyView,
    CorrectionView,
    InboxItemView,
    InboxView,
    InputProblem,
    MissionView,
    SimOverviewView,
    SimSubmitResult,
    SimVoucherView,
)
from ra.ui.components import sim_reports
from ra.ui.components.charts import result_bridge
from ra.ui.components.document_viewer import (
    KIND_NAMES,
    STAMP_BOOKED,
    STAMP_CORRECTED,
    desk_document,
    stamp_html,
)
from ra.ui.components.feedback_panel import feedback_panel
from ra.ui.components.progress import progress_bar
from ra.ui.components.statement import statement_marker, statement_table
from ra.ui.components.states import confirm_dialog
from ra.ui.components.tutor import booking_explanation
from ra.ui.components.voucher import (
    COMPACT,
    NARROW,
    voucher_grid,
    voucher_table,
    voucher_table_html,
)
from ra.ui.i18n import get_lang, t
from ra.ui.labels import SIM_PROBLEM_TEXTS
from ra.ui.theme import (
    hero_text,
    kpi_row,
    notice,
    panel,
    region_label,
    section_heading,
    stat_strip,
    status_mark_html,
)

VIEW_KEY = "sim_vy"
LEDGER_KEY = "sim_huvudbok_konto"
MISSIONS_VIEW, INBOX_VIEW = "Uppdrag", "Inkorg"
RECONCILIATION_VIEW, REPORTS_VIEW = "Bankavstämning", "Rapporter"
VIEWS = (INBOX_VIEW, MISSIONS_VIEW, RECONCILIATION_VIEW, REPORTS_VIEW)
RECONCILIATION_RESULT = "avstamning"
MISSION_NAMES = {"klart": "Klart", "pagar": "Pågår", "vantar": "Väntar"}
MISSION_MARKS = {"klart": "done", "pagar": "active", "vantar": "open"}
BANK = 1930
SELECTED_KEY = "sim_dokument"
RESULT_KEY = "sim_resultat"
GRID_ROUND_KEY = "sim_omgang"
MONTH_KEY = "sim_manad_val"
FILTER_KEY = "sim_filter"
CORRECTING_KEY = "sim_rattar"
STAMP_KEY = "sim_stampel"  # the document just booked, until its stamp has been drawn
COMING_SHOWN = 4  # slips for documents that have not arrived; the rest are a count
ROW_HEIGHT, MAX_TABLE_ROWS = 35, 16  # the Inkorg table shows up to 16 rows before it scrolls
STATUS_NAMES = {"ny": "Ny", "bokford": "Bokförd", "rattad": "Rättad"}
ALL = "alla"
FILTERS = (ALL, "ny", "bokford", "rattad")
FILTER_NAMES = {ALL: "Alla ({0})", "ny": "Nya ({0})", "bokford": "Bokförda ({0})",
                "rattad": "Rättade ({0})"}
FIELD_PROBLEMS = (InputProblem.TEXT_SAKNAS, InputProblem.DATUM_UTANFOR)
HELP = (
    "I Inkorgen ligger dokumenten som väntar på dig. Välj en lapp för att lägga dokumentet på "
    "skrivbordet. Alla dokument i månaden finns i tabellen längst ned.",
    "Uppdrag visar månadens steg i ordning. Knappen överst leder alltid till nästa steg.",
    "Bokför dokumentet i konteringsstämpeln bredvid. En verifikation som inte balanserar tas "
    "inte emot, precis som i ett bokföringsprogram.",
    "En bokförd verifikation kan inte ändras. Du rättar den med en ny verifikation, en "
    "rättelse, som hänvisar till den gamla.",
    "Rapporterna räknas fram ur dina egna verifikationer och ändras så fort du bokför.",
)


def _round() -> int:
    return st.session_state.setdefault(GRID_ROUND_KEY, 0)


def _next_round() -> None:
    st.session_state[GRID_ROUND_KEY] = _round() + 1


def _goto(view: str, event_id: str | None = None, correcting: bool = False) -> None:
    st.session_state[VIEW_KEY] = view
    if event_id is not None:
        st.session_state[SELECTED_KEY] = event_id
        st.session_state[FILTER_KEY] = ALL
    if correcting and event_id is not None:
        st.session_state[CORRECTING_KEY] = event_id


# --- Overview strip and the next step ---


def _company(company: CompanyView) -> None:
    with st.expander(t("Om företaget och redovisningsvalen"), expanded=False):
        st.write(company.description)
        st.caption(t("Organisationsnummer {0}. Momsregistreringsnummer {1}. Du bokför {2}.",
                     company.orgnr, company.vat_number, company.month))
        for choice in company.choices:
            st.markdown(f"- {choice}")
        st.caption(t("Företaget, personerna och alla nummer är påhittade."))


def _switch_month(learner_id: uuid.UUID) -> None:
    simulator.choose_month(learner_id, st.session_state[MONTH_KEY])
    for key in (SELECTED_KEY, RESULT_KEY, CORRECTING_KEY):
        st.session_state.pop(key, None)
    _next_round()


def _month_choice(learner_id: uuid.UUID) -> None:
    choices = simulator.month_choices(learner_id, get_lang())
    if len(choices) > 1:
        labels = {c.key: c.label for c in choices}
        st.session_state[MONTH_KEY] = next(c.key for c in choices if c.current)
        st.radio(t("Månad"), list(labels), key=MONTH_KEY, horizontal=True,
                 format_func=lambda k: labels[k], on_change=_switch_month, args=(learner_id,))


def _from_previous(company: CompanyView) -> None:
    """Where the opening balances of a later month come from."""
    if company.from_previous:
        notice("info", t("{0} börjar där förra månaden slutade. De ingående balanserna är "
                         "appens facit för förra månaden i den här omgången, inte dina egna "
                         "verifikationer.", company.month.capitalize()))


def _overview(company: CompanyView, view: SimOverviewView) -> None:
    """Where the month stands, in one quiet strip and one bar."""
    with panel("ra-simhead"):
        stat_strip((
            (t("Företag"), company.name),
            (t("Period"), t("{0} till {1}", company.first_day, company.last_day)),
            (t("Simulatorns datum"), view.current_day),
            (t("Uppdrag klara"), t("{0} av {1}", view.missions_done, view.missions_total)),
            (t("Dokument kvar"), str(view.documents_total - view.documents_booked)),
            (t("Verifikationer"), str(view.vouchers)),
            (t("Rättelser"), str(view.corrections)),
        ))
        progress_bar(view.documents_right, view.documents_total, t("Dokument rätt bokförda"),
                     t("{0} av {1} dokument", view.documents_right, view.documents_total))


def _next_step(view: SimOverviewView) -> None:
    """The month's next step with the page's one primary button."""
    action = view.next_action
    with panel("ra-hero"):
        if action.kind == "dokument" and not action.booked:
            hero_text(t("Nästa steg"), action.title,
                      t("Dokumentet är daterat {0}. Öppna det och bokför det.", action.date))
            st.button(t("Öppna dokumentet"), type="primary", key="sim_nasta_steg",
                      on_click=_goto, args=(INBOX_VIEW, action.event_id))
        elif action.kind == "dokument":
            hero_text(t("Nästa steg"), action.title,
                      t("Verifikationen för dokumentet är inte rätt. Rätta den med en ny "
                        "verifikation."))
            st.button(t("Öppna och rätta"), type="primary", key="sim_nasta_steg",
                      on_click=_goto, args=(INBOX_VIEW, action.event_id, True))
        elif action.kind == "avstamning":
            hero_text(t("Nästa steg"), t("Stäm av banken"),
                      t("Alla dokument som rör företagskontot är bokförda. Jämför kontoutdraget "
                        "med bankkontot och bokför det som saknas."))
            st.button(t("Stäm av banken"), type="primary", key="sim_nasta_steg",
                      on_click=_goto, args=(RECONCILIATION_VIEW,))
        else:
            hero_text(t("Nästa steg"), t("Månaden är avslutad"),
                      t("Alla uppdrag är klara. Månadens resultat står nedanför, och "
                        "rapporterna visar hela bokföringen."))
            st.button(t("Visa rapporterna"), type="primary", key="sim_nasta_steg",
                      on_click=_goto, args=(REPORTS_VIEW,))


# --- Uppdrag ---


def _mission_row(number: int, mission: MissionView) -> None:
    text_col, action_col = st.columns([5, 2], vertical_alignment="center")
    with text_col:
        progress = (t("{0} av {1} dokument rätt bokförda.", mission.done, mission.total)
                    if not mission.reconciliation else "")
        mark = status_mark_html(MISSION_MARKS[mission.status],
                                t(MISSION_NAMES[mission.status]))
        st.html(f'<div class="ra-mission"><div class="ra-mission-head">'
                f'<span class="ra-mission-no">{number}</span>'
                f"<strong>{escape(mission.title)}</strong>{mark}</div>"
                f'<p class="ra-muted">{escape(mission.description)} {escape(progress)}</p>'
                f"</div>")
    with action_col:
        if mission.reconciliation and mission.status == "pagar":
            st.button(t("Stäm av banken"), key=f"sim_uppdrag_{mission.mission_id}",
                      on_click=_goto, args=(RECONCILIATION_VIEW,), width="stretch")
        elif mission.next_event is not None:
            st.button(t("Öppna nästa dokument"), key=f"sim_uppdrag_{mission.mission_id}",
                      on_click=_goto, args=(INBOX_VIEW, mission.next_event), width="stretch")


def _summary(learner_id: uuid.UUID, lang: str) -> None:
    summary = simulator.month_summary(learner_id, lang)
    if not summary.complete:
        return
    section_heading(t("Månadens resultat"))
    if summary.badge:
        notice("success", t("Märke: Månaden avslutad. Du har bokfört, stämt av och avslutat "
                            "hela månaden."))
    result_bridge(summary.income)
    income_col, balance_col = st.columns(2, gap="large")
    with income_col:
        sim_reports.income_table(summary.income)
    with balance_col:
        sim_reports.balance_table(summary.balance)
    section_heading(t("Träffsäkerhet per färdighet"))
    st.caption(t("Andelen dokument du bokförde rätt på första försöket, innan någon rättelse."))
    for skill in summary.skills:
        progress_bar(skill.correct, skill.total, f"{skill.skill_id} {skill.name}",
                     t("{0} % ({1} av {2})", skill.percent, skill.correct, skill.total))


def _restart(learner_id: uuid.UUID) -> None:
    simulator.reset(learner_id)
    for key in (SELECTED_KEY, RESULT_KEY, CORRECTING_KEY):
        st.session_state.pop(key, None)
    _next_round()


def _missions(learner_id: uuid.UUID, company: CompanyView, view: SimOverviewView,
              lang: str) -> None:
    _next_step(view)
    _overview(company, view)
    _from_previous(company)
    _company(company)
    group = None
    for number, mission in enumerate(simulator.missions(learner_id), start=1):
        if mission.group != group:
            group = mission.group
            section_heading(group)
        _mission_row(number, mission)
    _summary(learner_id, lang)
    section_heading(t("Börja om"))
    st.caption(t("Du får en ny månad för samma företag med nya belopp. Det du har bokfört "
                 "hittills sparas men visas inte längre."))
    if st.button(t("Börja om med nya siffror"), key="sim_borja_om"):
        confirm_dialog(t("Börja om med nya siffror?"),
                       t("Simulatorn börjar om med nya belopp. Det du har bokfört sparas men "
                         "visas inte längre."),
                       t("Börja om"), lambda: _restart(learner_id), "sim_borja_om_dialog")


# --- Inkorg: the desk ---


def _status(item: InboxItemView) -> str:
    status = t(STATUS_NAMES[item.status])
    if item.correct is None:
        return status
    return f"{status}, {t('✓ Rätt') if item.correct else t('✗ Fel')}"


def _choose_row(key: str, event_ids: list[str]) -> None:
    rows = st.session_state[key]["selection"]["rows"]
    if rows:
        st.session_state[SELECTED_KEY] = event_ids[rows[0]]
        st.session_state.pop(CORRECTING_KEY, None)


def _inbox_table(items: list[InboxItemView], selected: str) -> None:
    """The documents as a table with the open document's row selected; choosing another row
    lays that document on the desk. The key follows the open document, so the selection shown
    is always the open one."""
    key = f"sim_inkorg_{st.session_state.get(FILTER_KEY, ALL)}_{selected}_{_round()}"
    ids = [i.event_id for i in items]
    st.dataframe(
        [{"datum": i.date, "typ": t(KIND_NAMES.get(i.kind, i.kind)), "dokument": i.title,
          "motpart": i.counterparty, "belopp": i.amount or t("Att beräkna"),
          "status": _status(i), "ver": ", ".join(i.vouchers)} for i in items],
        key=key, hide_index=True, width="stretch", on_select=partial(_choose_row, key, ids),
        height=ROW_HEIGHT * (min(len(items), MAX_TABLE_ROWS) + 1) + 3,
        selection_mode="single-row",
        selection_default={"selection": {"rows": [ids.index(selected)] if selected in ids
                                         else []}},
        column_config={
            "datum": st.column_config.TextColumn(t("Datum")),
            "typ": st.column_config.TextColumn(t("Typ")),
            "dokument": st.column_config.TextColumn(t("Dokument")),
            "motpart": st.column_config.TextColumn(t("Motpart")),
            "belopp": st.column_config.TextColumn(t("Belopp"), alignment="right"),
            "status": st.column_config.TextColumn(t("Status")),
            "ver": st.column_config.TextColumn(t("Verifikation")),
        })
    st.caption(t("Välj en rad för att öppna dokumentet."))


def _month_table(inbox: InboxView, selected: str) -> None:
    """Every document that has arrived, filtered by status."""
    counts = {ALL: len(inbox.items)}
    for status in FILTERS[1:]:
        counts[status] = sum(i.status == status for i in inbox.items)
    st.session_state.setdefault(FILTER_KEY, ALL)
    chosen = st.segmented_control(t("Visa dokument"), FILTERS, key=FILTER_KEY, required=True,
                                  format_func=lambda f: t(FILTER_NAMES[f], counts[f]),
                                  label_visibility="collapsed")
    shown = [i for i in inbox.items if chosen == ALL or i.status == chosen]
    if shown:
        _inbox_table(shown, selected)
    else:
        st.caption(t("Inga dokument med den statusen ännu."))


def _open_document(event_id: str) -> None:
    st.session_state[SELECTED_KEY] = event_id
    st.session_state.pop(CORRECTING_KEY, None)


def _slip_label(item: InboxItemView, is_open: bool) -> str:
    """Date and status, then the title; signs that mean something in Markdown are escaped."""
    title = re.sub(r"([\\`*_\[\]$:~#<>])", r"\\\1", item.title)
    status = (f"{', '.join(item.vouchers)}, {t('✗ Fel')}"
              if item.vouchers and not item.correct else _status(item))
    if is_open:
        status += f" · {t('öppen')}"
    return f"`{item.on.isoformat()}` `{status}` **{title}**"


def _tray(inbox: InboxView, selected: str, overview: SimOverviewView,
          company: CompanyView) -> None:
    """The inbox tray: the documents that need work as slips, then the ones to come, which
    have a date and a title but cannot be opened, and how far the series has reached."""
    new = sum(i.status == "ny" for i in inbox.items)
    counts = (t("1 ny · {0} kommer", inbox.waiting) if new == 1 else
              t("{0} nya · {1} kommer", new, inbox.waiting))
    with st.container(key="ra-tray"):
        st.html(f'<div class="ra-tray-head"><h2>{escape(t("Inkorgen"))}</h2><span>'
                f'{escape(counts)}</span></div>')
        for item in inbox.items:
            is_open = item.event_id == selected
            if is_open or not item.correct:
                st.button(_slip_label(item, is_open), key=f"sim_lapp_{item.event_id}",
                          type="primary" if is_open else "secondary", width="stretch",
                          on_click=_open_document, args=(item.event_id,))
        slips = "".join(
            f'<li><span class="ra-slip-when">{escape(c.date)} <span>{escape(t("kommer"))}'
            f"</span></span>{escape(c.title)}</li>" for c in inbox.coming[:COMING_SHOWN])
        more = inbox.waiting - COMING_SHOWN
        rest = (f'<p class="ra-coming-more">{escape(t("och {0} till senare i månaden", more))}'
                f"</p>" if more > 0 else "")
        text = (t("Alla dokument för {0} är bokförda. Fortsätt med rapporterna och månadens "
                  "avslut.", company.month) if inbox.done else
                t("Nya dokument kommer när du har bokfört allt fram till simulatorns datum, "
                  "{0}.", inbox.current_day))
        squares = "".join(f'<i class="{"on" if n < overview.documents_booked else ""}"></i>'
                          for n in range(overview.documents_total))
        st.html((f'<ul class="ra-coming">{slips}</ul>{rest}' if slips else "")
                + f'<p class="ra-tray-text">{escape(text)}</p>'
                f'<h3 class="ra-tray-serie">{escape(t("Serie A"))}</h3>'
                f'<div class="ra-squares" aria-hidden="true">{squares}</div>'
                f'<p class="ra-tray-count">'
                + escape(t("{0} av {1} bokförda · {2} av {3} uppdrag", overview.documents_booked,
                           overview.documents_total, overview.missions_done,
                           overview.missions_total)) + "</p>")


def _desk(learner_id: uuid.UUID, company: CompanyView, overview: SimOverviewView,
          lang: str) -> None:
    inbox = simulator.inbox(learner_id, lang)
    items = {i.event_id: i for i in inbox.items}
    if st.session_state.get(SELECTED_KEY) not in items:
        first_new = next((i.event_id for i in inbox.items if i.status == "ny"),
                         inbox.items[-1].event_id)
        st.session_state[SELECTED_KEY] = first_new
    selected = st.session_state[SELECTED_KEY]
    next_new = next((i.event_id for i in inbox.items
                     if i.status == "ny" and i.event_id != selected), None)
    with st.container(key="ra-desk"):
        tray_col, work_col = st.columns([1, 4])
        with tray_col:
            _tray(inbox, selected, overview, company)
        with work_col:
            _workspace(learner_id, items[selected], next_new, inbox.next_label, company, lang)
    _from_previous(company)
    with st.expander(t("Alla dokument i månaden")):
        _month_table(inbox, selected)


# --- The konteringsstämpel ---


def _show_problems(result: SimSubmitResult, field_slot: DeltaGenerator,
                   rows_slot: DeltaGenerator) -> None:
    """Problems with the date or the text beside those fields; the rest above the rows."""
    for problem in result.problems:
        if problem in FIELD_PROBLEMS:
            field_slot.warning(t(SIM_PROBLEM_TEXTS[problem]), icon=":material/edit:")
        elif problem is not InputProblem.OBALANS:
            rows_slot.warning(t(SIM_PROBLEM_TEXTS[problem]), icon=":material/edit:")
    if InputProblem.OBALANS in result.problems and result.totals is not None:
        rows_slot.error(t("Verifikationen balanserar inte: summa debet {0} och summa kredit {1} "
                          "skiljer sig med {2}. Ett bokföringsprogram tar inte emot en "
                          "verifikation som inte balanserar, så ingenting har bokförts.",
                          result.totals.total_debet, result.totals.total_kredit,
                          result.totals.difference), icon=":material/block:")


def _show_result(result: SimSubmitResult, learner_id: uuid.UUID, lang: str) -> None:
    if result.feedback is None:
        return
    st.success(t("Bokfört som verifikation {0}.", result.voucher_label),
               icon=":material/check:")
    feedback_panel(result.feedback, result.attempt_no)
    booking_explanation(learner_id, result, lang)
    if result.attempt_no > 1:
        st.caption(t("Rättelser ger ingen XP. Totalt har du {0} XP.", result.total_xp))
    else:
        st.caption(t("Du fick {0} XP. Totalt har du {1} XP.", result.xp, result.total_xp))


def _entry_fields(prefix: str, default_date: dt.date, default_text: str,
                  company: CompanyView) -> tuple[dt.date, str, DeltaGenerator]:
    """Serie, datum and text, and a place right under them for problems with the fields."""
    series, day, text = st.columns([3, 5, 7], gap="small")
    series.text_input(t("Serie"), value="A", disabled=True, key=f"{prefix}_serie",
                      help=t("Nordvik bokför allt i en verifikationsserie, A."))
    on_date = day.date_input(t("Datum"), value=default_date, min_value=company.first_on,
                             max_value=company.last_on, format="YYYY-MM-DD",
                             key=f"{prefix}_datum")
    entry_text = text.text_input(t("Text"), value=default_text, key=f"{prefix}_text")
    field_slot = st.container()
    if not entry_text.strip():
        field_slot.caption(t("Skriv en text. En verifikation utan text tas inte emot."))
    return on_date, entry_text, field_slot


def _stamp_head(heading: str, date: str = "") -> None:
    st.html(f'<div class="ra-stampel-head"><h2>{escape(heading)}</h2>'
            f"<span>{escape(date)}</span></div>")


def _entry(prefix: str, default_date: dt.date, default_text: str, company: CompanyView,
           widths: tuple[int, int]) -> tuple[dt.date, str, list, DeltaGenerator,
                                             DeltaGenerator]:
    """The verifikation inside the stamp: fields, a place for row problems above the rows,
    and the rows with their totals and balance. The page adds the one primary button."""
    on_date, text, field_slot = _entry_fields(prefix, default_date, default_text, company)
    rows_slot = st.container()
    rows = voucher_grid(f"{prefix}_grid", practice.account_options(), widths)
    return on_date, text, rows, field_slot, rows_slot


def _store(result: SimSubmitResult, slot: str) -> None:
    st.session_state.setdefault(RESULT_KEY, {})[slot] = result
    st.session_state[STAMP_KEY] = slot
    st.session_state.pop(CORRECTING_KEY, None)
    _next_round()
    st.rerun()


def _book(learner_id: uuid.UUID, item: InboxItemView, next_label: str, company: CompanyView,
          lang: str) -> None:
    prefix = f"sim_{item.event_id}_{_round()}"
    with panel("ra-stampel"):
        _stamp_head(t("Konteringsstämpel · {0}", next_label), item.date)
        on_date, text, rows, field_slot, rows_slot = _entry(prefix, item.on, item.title,
                                                            company, NARROW)
    if st.button(t("Bokför"), type="primary", key=f"{prefix}_bokfor", width="stretch"):
        result = simulator.submit(learner_id, item.event_id, rows, on_date, text, lang)
        if result.problems:
            _show_problems(result, field_slot, rows_slot)
            return
        _store(result, item.event_id)


# --- Rättelse ---


def _voucher_card(view: SimVoucherView) -> None:
    """A booked verifikation; its text was typed by the learner, so it is escaped."""
    links = []
    if view.corrects:
        links.append(t("Rättar verifikation {0}.", view.corrects))
    if view.corrected_by:
        links.append(t("Rättas av verifikation {0}.", ", ".join(view.corrected_by)))
    link_html = "".join(f'<p class="ra-voucher-link">{escape(link)}</p>' for link in links)
    st.html(f'<div class="ra-voucher-head"><strong>{escape(t("Verifikation {0}", view.label))}'
            f"</strong> <span class=\"ra-muted\">{escape(view.date)}</span>"
            f"<p>{escape(view.text)}</p>{link_html}</div>")
    voucher_table(view.voucher)


def _correction_panel(view: CorrectionView) -> None:
    """The original and its rättelser side by side, then what they do together."""
    section_heading(t("Verifikationerna för dokumentet"))
    st.caption(t("En bokförd verifikation får inte ändras. En rättelse är en ny verifikation "
                 "som hänvisar till den gamla. Dokumentet bedöms på vad verifikationerna gör "
                 "tillsammans."))
    original_col, corrections_col = st.columns(2, gap="large")
    with original_col:
        region_label(t("Ursprunglig verifikation"))
        _voucher_card(view.original)
    with corrections_col:
        region_label(t("Rättelse") if len(view.corrections) == 1 else t("Rättelser"))
        for correction in view.corrections:
            _voucher_card(correction)
    region_label(t("Samlad effekt på kontona"))
    if view.combined.rows:
        voucher_table(view.combined)
    else:
        notice("info", t("Verifikationerna tar ut varandra helt, så de påverkar inget konto."))


def _correct_form(learner_id: uuid.UUID, item: InboxItemView, booked: list[SimVoucherView],
                  next_label: str, company: CompanyView, lang: str) -> None:
    prefix = f"sim_{item.event_id}_ratt_{_round()}"
    with panel("ra-stampel-ratt"):
        _stamp_head(t("Ny rättelse · {0}", next_label), item.date)
        st.caption(t("Du kan vända den felaktiga verifikationen och bokföra rätt, eller bokföra "
                     "bara skillnaden. Båda sätten godtas."))
        labels = {v.voucher_id: v.label for v in booked if v.voucher_id is not None}
        target = st.selectbox(t("Verifikation att rätta"), list(labels),
                              format_func=lambda i: labels[i], key=f"sim_{item.event_id}_mal")
        on_date, text, rows, field_slot, rows_slot = _entry(
            prefix, item.on, t("Rättelse av {0}", labels[target]), company, NARROW)
    if st.button(t("Bokför rättelsen"), type="primary", key=f"{prefix}_bokfor",
                 width="stretch"):
        result = simulator.correct(learner_id, target, rows, on_date, text, lang)
        if result.problems:
            _show_problems(result, field_slot, rows_slot)
            return
        _store(result, item.event_id)


def _set_correcting(event_id: str | None) -> None:
    if event_id is None:
        st.session_state.pop(CORRECTING_KEY, None)
    else:
        st.session_state[CORRECTING_KEY] = event_id


def _next_document(item: InboxItemView, next_new: str, kind: str = "secondary") -> None:
    """Lays the next new document on the desk. The tray stands outside the fragment, so the
    whole page runs again."""
    if st.button(t("Nästa dokument"), type=kind, width="stretch",
                 key=f"sim_nasta_{item.event_id}"):
        _open_document(next_new)
        st.rerun()


def _booked_stamp(item: InboxItemView, booked: list[SimVoucherView]) -> None:
    """The verifikation of a booked document, to read. With rättelser there are several,
    and they stand below the desk."""
    with panel("ra-stampel"):
        _stamp_head(t("Konteringsstämpel · {0}", ", ".join(item.vouchers)), booked[0].date)
        mark = (status_mark_html("done", t("Rätt bokfört")) if item.correct
                else status_mark_html("error", t("Inte rätt ännu")))
        if len(booked) == 1:
            st.html(f'<p class="ra-stampel-text">{escape(booked[0].text)}</p>'
                    f"{voucher_table_html(booked[0].voucher, with_balance=True)}{mark}")
        else:
            st.html(f'{mark}<p class="ra-stampel-text">'
                    f'{escape(t("Verifikationerna står under dokumentet."))}</p>')


def _booked(learner_id: uuid.UUID, item: InboxItemView, next_new: str | None, next_label: str,
            company: CompanyView, lang: str) -> None:
    """A booked document: its verifikation, the latest feedback and one primary action."""
    booked = [v for v in simulator.vouchers(learner_id, lang) if v.event_id == item.event_id]
    _booked_stamp(item, booked)
    result = st.session_state.get(RESULT_KEY, {}).get(item.event_id)
    if result is not None:
        _show_result(result, learner_id, lang)
    if st.session_state.get(CORRECTING_KEY) == item.event_id:
        _correct_form(learner_id, item, booked, next_label, company, lang)
        st.button(t("Stäng rättelsen"), key=f"sim_stang_{item.event_id}",
                  on_click=_set_correcting, args=(None,))
        return
    if item.correct and next_new is not None:
        _next_document(item, next_new, "primary")
    st.button(t("Bokför en rättelse") if item.correct else t("Rätta med en ny verifikation"),
              type="secondary" if item.correct else "primary", width="stretch",
              key=f"sim_ratta_{item.event_id}", on_click=_set_correcting, args=(item.event_id,))
    if not item.correct and next_new is not None:
        _next_document(item, next_new)


def _stamp(item: InboxItemView) -> str:
    """What the document's stamp area shows. A stamp needs a right answer; a verifikation
    that is booked but wrong is only named."""
    fresh = st.session_state.get(STAMP_KEY) == item.event_id
    st.session_state.pop(STAMP_KEY, None)
    label = ", ".join(item.vouchers)
    if item.status == "ny":
        return f"<p>{escape(t('Stämpeln hamnar här när verifikationen är bokförd och rätt'))}</p>"
    if not item.correct:
        return f"<p>{escape(t('Bokförd som {0}, men inte rätt ännu', label))}</p>"
    if item.status == "rattad":
        return stamp_html(STAMP_CORRECTED, label, t("Rätt efter rättelsen"), fresh)
    return stamp_html(STAMP_BOOKED, label, t("Rätt bokfört"), fresh)


@st.fragment
def _workspace(learner_id: uuid.UUID, item: InboxItemView, next_new: str | None,
               next_label: str, company: CompanyView, lang: str) -> None:
    """The document and the konteringsstämpel beside it; on a narrower screen the stämpel
    stands under the document."""
    with st.container(key="ra-work"):
        document_col, entry_col = st.columns([4, 3])
        with document_col:
            desk_document(simulator.document(learner_id, item.event_id), item.title,
                          _stamp(item))
        with entry_col:
            if item.status == "ny":
                _book(learner_id, item, next_label, company, lang)
            else:
                _booked(learner_id, item, next_new, next_label, company, lang)
        if item.status == "rattad":
            correction = simulator.correction_view(learner_id, item.event_id, lang)
            if correction is not None:
                with panel("ra-panel-rattelser"):
                    _correction_panel(correction)


# --- Bankavstämning ---


def _reconciliation(learner_id: uuid.UUID, company: CompanyView, lang: str) -> None:
    view = simulator.reconciliation(learner_id, lang)
    if not view.ready:
        notice("info", t("Bokför först alla dokument som rör företagskontot. Sedan kan du "
                         "jämföra kontoutdraget med bankkontot."))
        return
    kpi_row(((t("Kontoutdraget, utgående saldo"), view.statement_closing, "default"),
             (t("Bankkontot 1930 i huvudboken"), view.ledger_closing, "default"),
             (t("Skillnad"), view.difference, "success" if view.complete else "warning")),
            amounts=True, columns=3)
    statement_col, ledger_col = st.columns(2, gap="large")
    with statement_col:
        region_label(t("Kontoutdrag"))
        st.caption(t("Ingående saldo {0}. Utgående saldo {1}. Markera raderna som saknas i "
                     "bokföringen.", view.statement_opening, view.statement_closing))
        marked = statement_marker(f"sim_avst_markera_{_round()}", view.statement)
    with ledger_col:
        region_label(t("Bankkontot i huvudboken"))
        st.caption(t("1930 Företagskonto, utgående balans {0}.", view.ledger_closing))
        statement_table(view.ledger)
    if view.complete:
        notice("success", t("Banken är avstämd: bankkontot och kontoutdraget har samma saldo, "
                            "{0}.", view.ledger_closing))
    else:
        notice("warning", t("Skillnad mellan kontoutdraget och bankkontot: {0}. Markera "
                            "raderna som skiljer sig och bokför det som saknas.",
                            view.difference))
    for booked in view.booked:
        _voucher_card(booked)
    result = st.session_state.get(RESULT_KEY, {}).get(RECONCILIATION_RESULT)
    if result is not None:
        _show_result(result, learner_id, lang)
    if view.complete:
        return
    section_heading(t("Bokför avstämningen"))
    prefix = f"sim_avst_{_round()}"
    with panel("ra-stampel"):
        _stamp_head(t("Konteringsstämpel"))
        on_date, text, rows, field_slot, rows_slot = _entry(
            prefix, view.last_on, t("Bankavstämning"), company, COMPACT)
    if st.button(t("Bokför avstämningen"), type="primary", key=f"{prefix}_bokfor"):
        result = simulator.reconcile(learner_id, marked, rows, on_date, text, lang)
        if result.problems:
            _show_problems(result, field_slot, rows_slot)
            return
        _store(result, RECONCILIATION_RESULT)


# --- Rapporter ---


def _reports(learner_id: uuid.UUID) -> None:
    reports = simulator.reports(learner_id, get_lang())
    tabs = st.tabs([t("Verifikationslista"), t("Huvudbok"), t("Råbalans"),
                    t("Resultaträkning"), t("Balansräkning"), t("Momsrapport"),
                    t("Mot facit"), t("Reskontra"), t("Arbetsgivardeklaration")])
    with tabs[0]:
        sim_reports.voucher_list(reports.vouchers)
        name, data = simulator.sie_file(learner_id)
        st.download_button(t("Ladda ner bokföringen som SIE-fil"), data, file_name=name,
                           mime="text/plain", key="sim_sie")
        st.caption(t("SIE typ 4 med verifikationer, saldon och kontoplan, som kan läsas in "
                     "i de flesta bokföringsprogram."))
    with tabs[1]:
        accounts = {a.number: a for a in reports.ledger}
        default = list(accounts).index(BANK) if BANK in accounts else 0
        number = st.selectbox(t("Konto"), list(accounts), index=default, key=LEDGER_KEY,
                              format_func=lambda n: f"{n} {accounts[n].name}")
        sim_reports.ledger_account(accounts[number])
    with tabs[2]:
        sim_reports.trial_balance(reports.trial_balance)
    with tabs[3]:
        sim_reports.income_statement(reports.income)
    with tabs[4]:
        sim_reports.balance_sheet(reports.balance)
        sim_reports.balance_changes(reports.balance_changes)
    with tabs[5]:
        sim_reports.vat_report(reports.vat)
    with tabs[6]:
        if reports.comparison is not None:
            sim_reports.comparison(reports.comparison)
    with tabs[7]:
        customers, suppliers = simulator.reskontra(learner_id, get_lang())
        sim_reports.subledger(customers)
        sim_reports.subledger(suppliers)
    with tabs[8]:
        sim_reports.employer_declaration(simulator.employer_declaration(learner_id, get_lang()))


def _view_name(view: str, overview: SimOverviewView) -> str:
    """The toolbar labels, with the count of new documents on Inkorg."""
    if view == INBOX_VIEW and overview.documents_new:
        return t("Inkorg ({0} nya)", overview.documents_new)
    return t(view)


def _head(overview: SimOverviewView) -> str:
    """One bar above every view: the page's name, the view switch and the help."""
    st.session_state.setdefault(VIEW_KEY, INBOX_VIEW)
    with st.container(key="ra-simbar", horizontal=True, vertical_alignment="center"):
        st.html(f"<h1>{escape(t('Bokföringssimulatorn'))}</h1>", width="content")
        view = st.segmented_control(t("Visa"), VIEWS, key=VIEW_KEY, required=True,
                                    format_func=lambda v: _view_name(v, overview),
                                    label_visibility="collapsed", width="content")
        with st.popover(t("Så använder du sidan"), type="tertiary"):
            st.write(t("Du är redovisningsansvarig på Nordvik Kontorsmiljö AB och bokför en hel "
                       "månad."))
            st.html('<ul class="ra-help">'
                    + "".join(f"<li>{escape(t(point))}</li>" for point in HELP) + "</ul>")
    return view


def render() -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    company = simulator.start(learner_id, lang)
    _month_choice(learner_id)
    overview = simulator.overview(learner_id, lang)
    view = _head(overview)
    if view == MISSIONS_VIEW:
        _missions(learner_id, company, overview, lang)
    elif view == RECONCILIATION_VIEW:
        _reconciliation(learner_id, company, lang)
    elif view == REPORTS_VIEW:
        _reports(learner_id)
    else:
        _desk(learner_id, company, overview, lang)

"""Bokslut och årsredovisning: Nordvik's bokslut for 2026 in five steps, from the avstämning
of the råbalans to the bokslutsposter, the årsredovisning, Inkomstdeklaration 2 and next
year's ingående balanser.

Layout only: every figure, key, grade and check comes from services.bokslut.
"""

import uuid
from html import escape

import streamlit as st

from ra.services import bokslut, learner, practice
from ra.services.views import (
    AnnualReportLineView,
    AnnualReportView,
    BokslutTaskView,
    InputProblem,
    SimSubmitResult,
)
from ra.ui.components.document_viewer import document_viewer
from ra.ui.components.feedback_panel import feedback_panel
from ra.ui.components.progress import progress_bar
from ra.ui.components.states import confirm_dialog
from ra.ui.components.voucher import voucher_grid, voucher_table
from ra.ui.i18n import get_lang, t
from ra.ui.labels import SIM_PROBLEM_TEXTS
from ra.ui.theme import notice, page_header, section_heading, status_mark_html

RESULT_KEY = "bokslut_resultat"
TASK_KEY = "bokslut_uppgift"
ROUND_KEY = "bokslut_omgang"
STATUS_MARKS = {"last": ("open", "Låst"), "ny": ("active", "Att bokföra"),
                "ratt": ("done", "Rätt"), "fel": ("error", "Behöver rättas")}
CHECK_TEXTS = {
    "bokslutsposter": "Alla bokslutsposter är bokförda.",
    "balanserar": "Balansräkningen balanserar: summa tillgångar är lika med summa eget "
                  "kapital och skulder.",
    "resultatkonton": "Resultatkontona är avslutade mot 2099 Årets resultat.",
    "arets_resultat": "Årets resultat är samma belopp i resultaträkningen och "
                      "balansräkningen.",
    "jamforelsetal": "Jämförelsetalen är förra årets fastställda belopp och balanserar.",
    "not_inventarier": "Noten om inventarier stämmer med balansräkningen.",
    "upplysningar": "Medelantalet anställda är rätt angivet i noterna.",
    "underskrifter": "Alla styrelseledamöter och den verkställande direktören skriver under.",
    "resultatdisposition": "Resultatdispositionen fördelar summan av fritt eget kapital.",
    "ink2s": "De skattemässiga justeringarna i INK2S stämmer med bokföringen.",
}
HELP = (
    "Börja med avstämningen. Varje skillnad mellan bokföringen och underlaget är en "
    "bokslutspost.",
    "Bokför bokslutsposterna i ordning. En senare post öppnas när den före är bokförd, "
    "eftersom periodiseringsfonden, skatten och årets resultat räknas fram ur din "
    "bokföring.",
    "Ett fel rättas med en rättelse, som i simulatorn. Den första verifikationen står kvar.",
    "Årsredovisningen och deklarationen räknas fram ur din bokföring. Kontrollerna visar "
    "vad som saknas eller inte stämmer.",
)


def _round() -> int:
    return int(st.session_state.get(ROUND_KEY, 0))


def _table(head: list[str], rows: list[list[str]], amounts: set[int]) -> str:
    def cell(index: int, value: str, tag: str = "td") -> str:
        css = ' class="ra-amount"' if index in amounts else ""
        return f"<{tag}{css}>{value}</{tag}>"
    header = "".join(cell(i, escape(h), "th") for i, h in enumerate(head))
    body = "".join("<tr>" + "".join(cell(i, v) for i, v in enumerate(r)) + "</tr>"
                   for r in rows)
    return f'<table class="ra-table ra-report"><tr>{header}</tr>{body}</table>'


# --- Startpunkt -------------------------------------------------------------------------

def _restart_from(learner_id: uuid.UUID, own_books: bool) -> None:
    if own_books:
        bokslut.start_from_own_books(learner_id)
    else:
        bokslut.start_from_scenario(learner_id)
    st.session_state.pop(RESULT_KEY, None)
    st.session_state[ROUND_KEY] = _round() + 1


def _start(learner_id: uuid.UUID) -> None:
    view = bokslut.start_view(learner_id)
    label = (t("Startpunkt: din egen bokföring från simulatorn") if view.own_books
             else t("Startpunkt: scenariots råbalans"))
    with st.expander(label):
        st.html(f'<p class="ra-lesson-text">{escape(t(
            "Bokslutet kan börja från scenariots råbalans eller från din egen bokföring. Med "
            "din egen bokföring är januari, februari och december det du har bokfört i "
            "simulatorn, och mars till november är ett givet underlag. Ett fel som står kvar "
            "i simulatorn följer med in i bokslutet."))}</p>')
        if view.own_books:
            st.html(_table([t("Konto"), t("Egen bokföring i simulatorn"),
                            t("Givet underlag mars–november"), t("Råbalans 31 december")],
                           [[f"{r.number} {escape(r.name)}", r.own, r.given, r.raabalans]
                            for r in view.rows], {1, 2, 3}))
            st.caption(t("Debet är positivt och kredit negativt."))
            if st.button(t("Börja från scenariots råbalans"), key="bokslut_fran_scenario"):
                confirm_dialog(t("Börja från scenariots råbalans?"),
                               t("Dina verifikationer i bokslutet lämnas och du börjar om "
                                 "från scenariots råbalans."), t("Börja om"),
                               lambda: _restart_from(learner_id, False), "bokslut_scenario")
        elif view.available:
            if st.button(t("Börja från min egen bokföring"), key="bokslut_fran_egen"):
                confirm_dialog(t("Börja från din egen bokföring?"),
                               t("Dina verifikationer i bokslutet lämnas och du börjar om från "
                                 "din egen bokföring i simulatorn. Senare ändringar i "
                                 "simulatorn påverkar inte bokslutet."), t("Börja om"),
                               lambda: _restart_from(learner_id, True), "bokslut_egen")
        else:
            notice("info", t("Bokför alla dokument och bankavstämningen i simulatorns månader "
                             "först. Då kan bokslutet börja från din egen bokföring."))


# --- 1 Avstämning -----------------------------------------------------------------------

def _reconciliation(learner_id: uuid.UUID, lang: str) -> None:
    view = bokslut.overview(learner_id, lang)
    st.html(f'<p class="ra-lesson-text">{escape(t(
        "Stäm av balanskontona mot underlagen utanför bokföringen. En skillnad visar en "
        "bokslutspost som saknas."))}</p>')
    rows = [[f"{o.account} {escape(o.name)}", escape(o.text), o.document_amount, o.book_amount,
             o.difference, status_mark_html("done" if o.agrees else "error",
                                            t("Stämmer") if o.agrees else t("Skillnad"))]
            for o in view.outside]
    st.html(_table([t("Konto"), t("Underlag"), t("Enligt underlaget"), t("Enligt bokföringen"),
                    t("Skillnad"), t("Status")], rows, {2, 3, 4}))
    with st.expander(t("Råbalans som den är bokförd nu")):
        balance = view.trial_balance
        st.html(_table([t("Konto"), t("Debet"), t("Kredit")],
                       [[f"{r.number} {escape(r.name)}", r.debet, r.kredit]
                        for r in balance.rows]
                       + [[f"<strong>{escape(t('Summa'))}</strong>", balance.total_debet,
                           balance.total_kredit]], {1, 2}))


# --- 2 Bokslutsposter -------------------------------------------------------------------

def _show_problems(result: SimSubmitResult) -> None:
    for problem in result.problems:
        if problem is InputProblem.OBALANS and result.totals is not None:
            st.error(t("Verifikationen balanserar inte: summa debet {0} och summa kredit {1} "
                       "skiljer sig med {2}. Ingenting har bokförts.",
                       result.totals.total_debet, result.totals.total_kredit,
                       result.totals.difference), icon=":material/block:")
        else:
            st.warning(t(SIM_PROBLEM_TEXTS[problem]), icon=":material/edit:")


def _book(learner_id: uuid.UUID, task: BokslutTaskView, lang: str, correcting: bool) -> None:
    key = f"bokslut_{task.task_id}_{'r' if correcting else 'b'}_{_round()}"
    rows = voucher_grid(f"{key}_grid", practice.account_options(), compact=True)
    label = t("Bokför rättelse") if correcting else t("Bokför")
    if st.button(label, type="primary", key=f"{key}_knapp"):
        action = bokslut.correct if correcting else bokslut.submit
        result = action(learner_id, task.task_id, rows, lang)
        if result.problems:
            _show_problems(result)
            return
        st.session_state.setdefault(RESULT_KEY, {})[task.task_id] = result
        st.session_state[ROUND_KEY] = _round() + 1
        st.rerun()


def _task(learner_id: uuid.UUID, task: BokslutTaskView, lang: str) -> None:
    if task.document is None:
        notice("info", t("Bokför posterna före den här först. Beloppen räknas fram ur din "
                         "bokföring."))
        return
    document_viewer(task.document)
    with st.expander(t("Tips")):
        st.write(task.tip)
    for number, booked in enumerate(task.booked, start=1):
        section_heading(t("Bokförd verifikation") if number == 1 else t("Rättelse"))
        voucher_table(booked)
    result = st.session_state.get(RESULT_KEY, {}).get(task.task_id)
    if result is not None and result.feedback is not None:
        st.success(t("Bokfört som verifikation {0}.", result.voucher_label),
                   icon=":material/check:")
        feedback_panel(result.feedback)
    if task.status == "ny":
        section_heading(t("Din verifikation"))
        _book(learner_id, task, lang, correcting=False)
    elif task.status == "fel":
        section_heading(t("Rättelse"))
        st.caption(t("Bokför det som behövs för att verifikationerna tillsammans ska bli rätt. "
                     "Den första verifikationen står kvar."))
        _book(learner_id, task, lang, correcting=True)


def _entries(learner_id: uuid.UUID, lang: str) -> None:
    view = bokslut.overview(learner_id, lang)
    progress_bar(view.done, view.total, t("Bokslutsposter"),
                 t("{0} av {1} rätt bokförda", view.done, view.total))
    rows = [[escape(task.title), escape(task.skill_name),
             status_mark_html(*_mark(task.status))] for task in view.tasks]
    st.html(_table([t("Bokslutspost"), t("Färdighet"), t("Status")], rows, set()))
    selectable = [task for task in view.tasks if task.status != "last"]
    default = next((i for i, task in enumerate(selectable)
                    if task.task_id == view.next_task_id), 0)
    chosen = st.selectbox(t("Välj bokslutspost"), selectable, index=default,
                          format_func=lambda task: task.title, key=TASK_KEY)
    if chosen is not None:
        _task(learner_id, chosen, lang)


def _mark(status: str) -> tuple[str, str]:
    kind, text = STATUS_MARKS[status]
    return kind, t(text)


# --- 3 Årsredovisning -------------------------------------------------------------------

def _report_rows(lines: tuple[AnnualReportLineView, ...]) -> list[list[str]]:
    return [[escape(ln.label), ln.this_year, ln.last_year] for ln in lines]


def _inputs(learner_id: uuid.UUID, report: AnnualReportView) -> None:
    with st.form("bokslut_arsredovisning"):
        st.caption(t("Fyll i det som årsredovisningen behöver utöver bokföringen."))
        employees = st.number_input(t("Medelantalet anställda"), min_value=0, step=1,
                                    value=report.average_employees)
        names = [name for name, _ in report.board]
        signers = st.multiselect(t("Vilka ska skriva under årsredovisningen?"), names,
                                 default=[s for s in report.signers if s in names],
                                 format_func=lambda name: f"{name}, "
                                 f"{dict(report.board)[name]}")
        carried = st.number_input(
            t("Balanseras i ny räkning, i hela kronor"), min_value=0, step=1,
            value=report.carried_value,
            help=t("Styrelsen föreslår en utdelning på {0} kronor.", report.dividend))
        if st.form_submit_button(t("Spara uppgifterna"), type="primary"):
            bokslut.save_report_inputs(learner_id, employees, signers, carried)
            st.rerun()


def _document(report: AnnualReportView) -> None:
    year, last = str(report.year), str(report.year - 1)
    st.html(f'<div class="ra-report-doc"><h2>{escape(t("Årsredovisning för"))} '
            f'{escape(report.company)}</h2><p class="ra-muted">{escape(t("Org.nr"))} '
            f'{escape(report.orgnr)} · {escape(t("Räkenskapsåret"))} {escape(report.period)} · '
            f'{escape(t("Belopp i hela kronor"))}</p></div>')
    section_heading(t("Förvaltningsberättelse"))
    st.html(f'<p class="ra-lesson-text">{escape(report.activity)}</p>'
            f'<p class="ra-lesson-text"><strong>{escape(t("Väsentliga händelser under "
            "räkenskapsåret"))}.</strong> {escape(report.events)}</p>')
    st.html(_table([t("Flerårsöversikt"), t("Nettoomsättning"),
                    t("Resultat efter finansiella poster"), t("Soliditet")],
                   [list(row) for row in report.multi_year], {1, 2, 3}))
    st.html(_table([t("Förändringar i eget kapital"), t("Aktiekapital"),
                    t("Balanserat resultat"), t("Årets resultat")],
                   [[escape(row[0]), row[1], row[2], row[3]] for row in report.equity_changes],
                   {1, 2, 3}))
    disposition = [[escape(t("Balanserat resultat")), report.retained],
                   [escape(t("Årets resultat")), report.net_result],
                   [f"<strong>{escape(t('Summa fritt eget kapital'))}</strong>",
                    report.free_equity],
                   [escape(t("Utdelning till aktieägarna")), report.dividend],
                   [escape(t("Balanseras i ny räkning")), report.carried_forward or "–"]]
    st.html(_table([t("Förslag till resultatdisposition"), t("Kronor")], disposition, {1}))
    section_heading(t("Resultaträkning"))
    totals = [[f"<strong>{escape(t('Rörelseresultat'))}</strong>", report.operating_result, ""],
              [f"<strong>{escape(t('Resultat efter finansiella poster'))}</strong>",
               report.result_after_financial, ""],
              [f"<strong>{escape(t('Resultat före skatt'))}</strong>", report.result_before_tax,
               ""],
              [f"<strong>{escape(t('Årets resultat'))}</strong>", report.net_result, ""]]
    st.html(_table([t("Post"), year, last], _report_rows(report.income) + totals, {1, 2}))
    section_heading(t("Balansräkning"))
    st.html(_table([t("Tillgångar"), year, last], _report_rows(report.assets)
                   + [[f"<strong>{escape(t('Summa tillgångar'))}</strong>", report.total_assets,
                       report.last_total]], {1, 2}))
    st.html(_table([t("Eget kapital och skulder"), year, last],
                   _report_rows(report.equity_and_liabilities)
                   + [[f"<strong>{escape(t('Summa eget kapital och skulder'))}</strong>",
                       report.total_equity_and_liabilities, report.last_total]], {1, 2}))
    section_heading(t("Noter"))
    employees = (str(report.average_employees) if report.average_employees is not None
                 else t("Inte ifyllt"))
    st.html(f'<p class="ra-lesson-text"><strong>{escape(t("Not 1 Redovisningsprinciper"))}'
            f'</strong><br>{escape(report.principles)}</p>'
            f'<p class="ra-lesson-text"><strong>{escape(t("Not 2 Medelantalet anställda"))}'
            f'</strong><br>{escape(employees)}</p>')
    st.html(_table([t("Not 3 Inventarier, verktyg och installationer"), t("Kronor")],
                   [[escape(label), amount] for label, amount in report.equipment], {1}))
    section_heading(t("Underskrifter"))
    signed = ", ".join(report.signers) if report.signers else t("Inga valda ännu")
    st.html(f'<p class="ra-lesson-text">{escape(t("Sundsvall"))} {escape(report.signature_date)}'
            f'<br>{escape(signed)}</p>')


def _checks(report: AnnualReportView) -> None:
    section_heading(t("Kontroller"), t("{0} av {1} stämmer",
                                        sum(c.passed for c in report.checks),
                                        len(report.checks)))
    items = "".join(f"<li>{_passed(c.passed)} {escape(t(CHECK_TEXTS[c.check_id]))}</li>"
                    for c in report.checks)
    st.html(f'<ul class="ra-checklist">{items}</ul>')


def _passed(passed: bool) -> str:
    return status_mark_html("done" if passed else "error",
                            t("Stämmer") if passed else t("Stämmer inte"))


def _annual_report(learner_id: uuid.UUID, lang: str) -> None:
    report = bokslut.annual_report(learner_id, lang)
    _checks(report)
    _inputs(learner_id, report)
    _document(report)


# --- 4 Skatt och INK2 -------------------------------------------------------------------

def _ink2(learner_id: uuid.UUID) -> None:
    view = bokslut.ink2(learner_id)
    st.caption(t("Fältnummer och fälttexter från Skatteverkets {0}. Beloppen i hela kronor.",
                 view.version))
    section_heading(t("INK2R Räkenskapsschema"), t("Ifyllt från din bokföring"))
    st.html(_table([t("Fält"), t("Text"), t("Belopp")],
                   [[f.number, escape(f.text), f.amount or ""] for f in view.statement], {2}))
    section_heading(t("INK2S Skattemässiga justeringar"), t("Fyll i själv"))
    with st.form("bokslut_ink2s"):
        values = {}
        for field in view.adjustments:
            values[field.number] = st.number_input(
                f"{field.number} {field.text}", min_value=0, step=1, value=field.entered,
                key=f"ink2s_{field.number}")
        if st.form_submit_button(t("Kontrollera deklarationen"), type="primary"):
            bokslut.save_ink2s(learner_id, values)
            st.rerun()
    if view.checked:
        rows = [[f.number, escape(f.text), str(f.entered or ""), _passed(bool(f.ok))]
                for f in view.adjustments]
        st.html(_table([t("Fält"), t("Text"), t("Ditt belopp"), t("Status")], rows, {2}))
        if view.all_right:
            notice("info", t("Överskottet i 4.15 flyttas till punkt 1.1 på huvudblanketten."))


# --- Nyckeltal och kassaflöde -------------------------------------------------------------

def _key_figures(learner_id: uuid.UUID) -> None:
    view = bokslut.key_figures(learner_id)
    if not view.ratios:
        notice("info", t("Nyckeltalen och kassaflödesanalysen visas när årets resultat är "
                         "bokfört."))
        return
    section_heading(t("Nyckeltal"))
    st.html(_table([t("Nyckeltal"), t("I år"), t("Förra året"), t("Så räknas det")],
                   [[escape(t(r.label)), r.value, r.last_year, escape(t(r.formula))]
                    for r in view.ratios], {1, 2}))
    st.caption(t("Definitionerna följer SCB:s Nyckeltalshandbok. Justerat eget kapital är eget "
                 "kapital plus periodiseringsfonder efter uppskjuten skatt."))
    section_heading(t("Kassaflödesanalys"))
    if not view.reconciles:
        notice("warning", t("Kassaflödet stämmer inte med förändringen av likvida medel."))
        return
    st.html(_table([t("Post"), t("Belopp")],
                   [[f"<strong>{escape(t(r.label))}</strong>" if r.total else escape(t(r.label)),
                     f"<strong>{r.value}</strong>" if r.total else r.value]
                    for r in view.cash_flow], {1}))
    st.caption(t("Indirekt metod enligt K3 kapitel 7. Ett mindre företag som följer K2 behöver "
                 "ingen kassaflödesanalys, men den visar var pengarna kom ifrån och tog vägen."))


# --- 5 Nästa år -------------------------------------------------------------------------

def _next_year(learner_id: uuid.UUID) -> None:
    name, data = bokslut.sie_file(learner_id)
    st.download_button(t("Ladda ner bokslutet som SIE-fil"), data, file_name=name,
                       mime="text/plain", key="bokslut_sie")
    rows = bokslut.next_year(learner_id)
    if not rows:
        notice("info", t("Nästa års ingående balanser visas när årets resultat är bokfört."))
        return
    st.html(f'<p class="ra-lesson-text">{escape(t(
        "Balanskontonas utgående balanser blir ingående balanser för 2027. Resultatkontona "
        "börjar om från noll. Årets resultat står på 2099 tills årsstämman har beslutat om "
        "det."))}</p>')
    st.html(_table([t("Konto"), t("Debet"), t("Kredit")],
                   [[f"{r.number} {escape(r.name)}", r.debet, r.kredit] for r in rows],
                   {1, 2}))


def render() -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    page_header(t("Öva"), t("Bokslut och årsredovisning"),
                t("Gör bokslutet för Nordvik Kontorsmiljö AB 2026, från råbalansen till "
                  "årsredovisningen och deklarationen."), [t(p) for p in HELP])
    notice("info", t("Bokslutet och dess regler är kontrollerade mot källorna men inte "
                     "granskade av en kvalificerad redovisningskonsult."))
    _start(learner_id)
    tabs = st.tabs([t("Avstämning"), t("Bokslutsposter"), t("Årsredovisning"),
                    t("Skatt och INK2"), t("Nästa år"), t("Nyckeltal och kassaflöde")])
    with tabs[0]:
        _reconciliation(learner_id, lang)
    with tabs[1]:
        _entries(learner_id, lang)
    with tabs[2]:
        _annual_report(learner_id, lang)
    with tabs[3]:
        _ink2(learner_id)
    with tabs[4]:
        _next_year(learner_id)
    with tabs[5]:
        _key_figures(learner_id)
    if st.button(t("Börja om bokslutet"), key="bokslut_borja_om"):
        confirm_dialog(t("Börja om bokslutet?"),
                       t("Dina verifikationer och uppgifter i bokslutet lämnas och du börjar "
                         "om från samma startpunkt."), t("Börja om"),
                       lambda: bokslut.restart(learner_id), "bokslut_omstart")

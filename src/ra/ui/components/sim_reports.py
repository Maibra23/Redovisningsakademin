"""The simulator's reports as tables: verifikationslista, huvudbok per konto, råbalans,
resultaträkning, balansräkning and momsrapport.

Every report starts with one sentence on what it is for, and the rows say what they
are: a section row names a group, a subtotal row closes it and the total row ends the
report. Negative amounts carry a real minus sign. Every figure comes formatted from
services.simulator, computed by core from the learner's stored verifikationer. Account
names, report line names and the momsdeklaration fält stay in Swedish, as in Swedish
bookkeeping and on Skatteverket's form. Verifikation texts were typed by the learner,
so everything is escaped.
"""

from html import escape

import streamlit as st

from ra.services.views import (
    AgiView,
    BalanceSheetView,
    FacitComparisonView,
    IncomeStatementView,
    LedgerAccountView,
    ReportChangeView,
    ReportLineView,
    SimVoucherView,
    SubledgerView,
    TrialBalanceView,
    VatReportView,
)
from ra.ui.components.charts import change_table_html, result_bridge, signed, vat_balance
from ra.ui.components.equation import equation_html
from ra.ui.i18n import t

VAT_FIELDS = {
    "10": "Utgående moms 25 %",
    "11": "Utgående moms 12 %",
    "12": "Utgående moms 6 %",
    "20": "Inköp av varor från ett annat EU-land",
    "21": "Inköp av tjänster från ett annat EU-land",
    "24": "Övriga inköp av tjänster i Sverige som köparen är betalningsskyldig för",
    "30": "Utgående moms 25 % på inköp i fält 20–24",
    "35": "Försäljning av varor till ett annat EU-land",
    "36": "Försäljning av varor utanför EU",
    "39": "Försäljning av tjänster till ett annat EU-land enligt huvudregeln",
    "41": "Försäljning när köparen är betalningsskyldig i Sverige",
    "48": "Ingående moms att dra av",
    "50": "Beskattningsunderlag vid import",
    "60": "Utgående moms 25 % på import",
}
# The momsdeklaration's own sections, in the order of the form
VAT_SECTIONS = (
    ("Utgående moms på försäljning", ("10", "11", "12")),
    ("Inköp med omvänd betalningsskyldighet", ("20", "21", "24")),
    ("Utgående moms på inköp", ("30",)),
    ("Försäljning som är undantagen från moms", ("35", "36", "39", "41")),
    ("Import", ("50", "60")),
    ("Ingående moms", ("48",)),
)
def _cell(text: str, amount: bool = False, css: str = "", colspan: int = 1) -> str:
    classes = " ".join(c for c in ("ra-amount" if amount else "", css) if c)
    attribute = f' class="{classes}"' if classes else ""
    span = f' colspan="{colspan}"' if colspan > 1 else ""
    return f"<td{attribute}{span}>{escape(signed(text) if amount else text)}</td>"


def _head(*labels: str, amounts: int = 0) -> str:
    plain = len(labels) - amounts
    cells = "".join(f"<th>{escape(t(label))}</th>" for label in labels[:plain])
    cells += "".join(f'<th class="ra-amount">{escape(t(label))}</th>'
                     for label in labels[plain:])
    return f"<tr>{cells}</tr>"


def _section(label: str, columns: int) -> str:
    return f'<tr class="ra-row-section"><td colspan="{columns}">{escape(label)}</td></tr>'


def _table(rows: str) -> None:
    st.html(f'<table class="ra-table ra-report">{rows}</table>')


def _about(text: str) -> None:
    st.html(f'<p class="ra-report-about">{escape(text)}</p>')


def _check(ok: bool, good: str, bad: str) -> None:
    """Indicator with colour, a sign and a sentence, so colour is never the only signal."""
    css, text = ("ok", f"✓ {good}") if ok else ("off", f"✗ {bad}")
    st.html(f'<div class="ra-balance {css}">{escape(text)}</div>')


def voucher_list(vouchers: tuple[SimVoucherView, ...]) -> None:
    """Verifikationslista: each verifikation with its rows and its rättelse links."""
    _about(t("Alla verifikationer i nummerordning, med sina rader. En rättelse visar vilken "
             "verifikation den rättar."))
    rows = _head("Ver", "Datum", "Konto", "Debet", "Kredit", amounts=2)
    for view in vouchers:
        links = []
        if view.corrects:
            links.append(t("Rättar verifikation {0}.", view.corrects))
        if view.corrected_by:
            links.append(t("Rättas av verifikation {0}.", ", ".join(view.corrected_by)))
        title = " ".join([view.text, *links])
        rows += (f'<tr class="ra-row-head">{_cell(view.label)}{_cell(view.date)}'
                 f'{_cell(title, colspan=3)}</tr>')
        rows += "".join(
            f"<tr>{_cell('')}{_cell('')}{_cell(f'{r.account} {r.name}')}"
            f"{_cell(r.debet, True)}{_cell(r.kredit, True)}</tr>" for r in view.voucher.rows)
    _table(rows)


def ledger_account(account: LedgerAccountView) -> None:
    """Huvudbok for one konto: ingående balans, each entry, the movements and utgående balans."""
    _about(t("Ett konto i taget: ingående balans, varje bokning på kontot och utgående "
             "balans."))
    rows = _head("Datum", "Ver", "Text", "Debet", "Kredit", amounts=2)
    rows += (f'<tr class="ra-row-section">{_cell("")}{_cell("")}{_cell(t("Ingående balans"))}'
             f"{_cell(account.opening, True, colspan=2)}</tr>")
    rows += "".join(f"<tr>{_cell(e.date)}{_cell(e.label)}{_cell(e.text)}"
                    f"{_cell(e.debet, True)}{_cell(e.kredit, True)}</tr>"
                    for e in account.entries)
    rows += (f'<tr class="ra-row-subtotal">{_cell("")}{_cell("")}{_cell(t("Summa rörelser"))}'
             f"{_cell(account.debet, True)}{_cell(account.kredit, True)}</tr>")
    rows += (f'<tr class="ra-row-total">{_cell("")}{_cell("")}{_cell(t("Utgående balans"))}'
             f"{_cell(account.closing, True, colspan=2)}</tr>")
    _table(rows)
    st.caption(t("Balanser med minustecken är kreditsaldon."))


def trial_balance(view: TrialBalanceView) -> None:
    """Råbalans: every account's utgående balans in the debet or the kredit column."""
    _about(t("Varje kontos utgående balans i debet eller kredit. Summa debet och summa "
             "kredit ska vara lika stora."))
    rows = _head("Konto", "Kontonamn", "Debet", "Kredit", amounts=2)
    rows += "".join(f"<tr>{_cell(str(r.number))}{_cell(r.name)}{_cell(r.debet, True)}"
                    f"{_cell(r.kredit, True)}</tr>" for r in view.rows)
    rows += (f'<tr class="ra-row-total">{_cell("")}{_cell(t("Summa"))}'
             f"{_cell(view.total_debet, True)}{_cell(view.total_kredit, True)}</tr>")
    _table(rows)
    _check(view.balanced, t("Summa debet är lika med summa kredit."),
           t("Summa debet och summa kredit skiljer sig åt."))


def _lines(lines: tuple[ReportLineView, ...]) -> str:
    return "".join(f"<tr>{_cell(ln.label)}{_cell(ln.amount, True)}</tr>" for ln in lines)


def _subtotal(label: str, amount: str, css: str = "ra-row-subtotal") -> str:
    return f'<tr class="{css}">{_cell(label)}{_cell(amount, True)}</tr>'


def income_table(view: IncomeStatementView) -> None:
    """Resultaträkning as a table, kostnadsslagsindelad, with a section per group."""
    rows = _head("Post", "Belopp", amounts=1)
    rows += _section(t("Rörelsens intäkter och kostnader"), 2) + _lines(view.operating)
    rows += _subtotal(t("Rörelseresultat"), view.operating_result)
    rows += _section(t("Finansiella poster"), 2) + _lines(view.financial)
    rows += _subtotal(t("Resultat efter finansiella poster"), view.result_after_financial)
    if view.tax:
        rows += _section(t("Skatt"), 2) + _lines(view.tax)
    rows += _subtotal(t("Periodens resultat"), view.net_result, "ra-row-total")
    _table(rows)
    st.caption(t("Intäkter visas med plustecken och kostnader med minustecken."))


def income_statement(view: IncomeStatementView, chart: bool = True) -> None:
    """Resultaträkning for the period: what it shows, the bridge chart and the table."""
    _about(t("Periodens intäkter minus kostnader, steg för steg ned till periodens "
             "resultat."))
    if chart:
        result_bridge(view)
    income_table(view)


def balance_table(view: BalanceSheetView) -> None:
    """Balansräkning as one table: tillgångar, then eget kapital och skulder."""
    rows = _head("Post", "Belopp", amounts=1)
    rows += _section(t("Tillgångar"), 2) + _lines(view.assets)
    rows += _subtotal(t("Summa tillgångar"), view.total_assets, "ra-row-total")
    rows += _section(t("Eget kapital och skulder"), 2) + _lines(view.equity_and_liabilities)
    rows += _subtotal(t("Summa eget kapital och skulder"), view.total_equity_and_liabilities,
                      "ra-row-total")
    _table(rows)


def balance_sheet(view: BalanceSheetView) -> None:
    """Balansräkning with the period's result in Årets resultat, before the bokslut."""
    _about(t("Vad företaget äger och hur det är finansierat, med eget kapital och skulder, "
             "när perioden slutar."))
    st.html(equation_html(view.total_assets, view.total_equity_and_liabilities))
    balance_table(view)
    _check(view.balanced, t("Balansräkningen balanserar: tillgångarna är lika stora som eget "
                            "kapital och skulder."),
           t("Balansräkningen balanserar inte."))
    st.caption(t("Årets resultat är resultatet hittills i år, alla bokförda månader. Det står "
                 "kvar på resultatkontona tills bokslutet är gjort."))


def balance_changes(rows: tuple[ReportChangeView, ...]) -> None:
    """Every balansräkning line at the start of the month and now, with the change."""
    moved = tuple(row for row in rows if row.first_ore or row.second_ore)
    if not moved:
        return
    st.html(f'<h3 class="ra-subheading">{escape(t("Från ingående till utgående balans"))}</h3>')
    _about(t("Varje post när månaden började och nu. Den ljusa stapeln är ingående balans och "
             "den mörka balansen nu."))
    st.html(change_table_html(moved, (t("Post"), t("Ingående"), t("Nu"), t("Förändring"))))


def comparison(view: FacitComparisonView) -> None:
    """The learner's reports and accounts against facit for the same documents."""
    _about(t("Dina rapporter jämförda med vad rätt bokföring av samma {0} dokument ger. En "
             "skillnad visar var ett fel i bokföringen syns.", view.documents))
    if not view.documents:
        st.caption(t("Bokför ett dokument först. Jämförelsen gäller bara det du har bokfört."))
        return
    differing = [row for row in (*view.income, *view.balance) if row.difference_ore]
    if not differing and not view.accounts:
        st.html(f'<div class="ra-balance ok">{escape(t("✓ Dina rapporter och alla konton "
                                                         "stämmer med facit."))}</div>')
        return
    headings = (t("Post"), t("Facit"), t("Din bokföring"), t("Skillnad"))
    if view.accounts:
        st.html(f'<h3 class="ra-subheading">{escape(t("Konton som skiljer sig"))}</h3>')
        _about(t("Kontots utgående balans enligt facit och enligt din bokföring. Ett fel konto "
                 "inom samma post syns bara här, inte i rapporterna."))
        st.html(change_table_html(view.accounts, (t("Konto"), *headings[1:]), paired=False))
        st.caption(t("Balanser med minustecken är kreditsaldon."))
    if differing:
        st.html(f'<h3 class="ra-subheading">{escape(t("Poster som skiljer sig"))}</h3>')
        st.html(change_table_html(differing, headings, paired=False))
    else:
        st.caption(t("Rapporterna stämmer med facit trots att kontona skiljer sig: felen ligger "
                     "inom samma post."))
    if view.net_result.difference_ore:
        st.caption(t("Periodens resultat: facit {0}, din bokföring {1}.", signed(
            view.net_result.first), signed(view.net_result.second)))
    st.caption(t("Ett konto som godtas i stället för facits konto syns också här, fast "
                 "bokningen är rätt."))
    if not view.reconciled:
        st.caption(t("Bankavstämningen är inte bokförd ännu och ingår inte."))


def vat_report(view: VatReportView) -> None:
    """Momsrapport by momsdeklaration fält, grouped as on the form."""
    _about(t("Momsen som månadens verifikationer ger, i momsdeklarationens fält."))
    vat_balance(view)
    amounts = dict(view.rows)
    rows = _head("Fält", "Post", "Belopp", amounts=1)
    for title, codes in VAT_SECTIONS:
        present = [code for code in codes if code in amounts]
        if present:
            rows += _section(title, 3)  # the form's own words, in Swedish like the fält
            rows += "".join(f"<tr>{_cell(code)}{_cell(VAT_FIELDS[code])}"
                            f"{_cell(amounts[code], True)}</tr>" for code in present)
    net = t("Moms att betala") if view.to_pay else t("Moms att få tillbaka")
    rows += f'<tr class="ra-row-total">{_cell("49")}{_cell(net)}{_cell(view.net, True)}</tr>'
    _table(rows)
    st.caption(t("Momsrapporten gäller månadens verifikationer utom momsomföringen."))


SUBLEDGER_STATES = {"betald": "Betald", "delvis_betald": "Delvis betald eller krediterad",
                    "forfallen": "Förfallen", "ej_forfallen": "Inte förfallen"}


def subledger(view: SubledgerView) -> None:
    """A reskontra: every invoice with its due date and what remains, the open total, and
    the avstämning against the huvudbok's account."""
    title = t("Kundreskontra") if view.kind == "kund" else t("Leverantörsreskontra")
    st.html(f'<h3 class="ra-report-title">{escape(title)}</h3>')
    _about(t("Fakturorna enligt underlagen du har bokfört, med det som är betalt eller "
             "krediterat och det som återstår den {0}.", view.as_of))
    rows = _head("Faktura", "Motpart", "Förfallodag", "Status", "Belopp", "Reglerat", "Kvar",
                 amounts=3)
    for row in view.rows:
        state = t(SUBLEDGER_STATES[row.state])
        if row.state == "forfallen":
            state = t("{0}, {1} dagar", state, row.days_overdue)
        rows += ("<tr>" + _cell(row.reference) + _cell(row.party) + _cell(row.due_date)
                 + _cell(state) + _cell(row.amount, True) + _cell(row.settled, True)
                 + _cell(row.remaining, True) + "</tr>")
    rows += ('<tr class="ra-row-total">' + _cell(t("Summa i reskontran"), colspan=6)
             + _cell(view.open_total, True) + "</tr>")
    _table(rows)
    _check(view.agrees,
           t("Reskontran stämmer med {0} {1}: {2}.", view.account, view.account_name,
             view.ledger_balance),
           t("Reskontran och {0} {1} skiljer sig med {2}. Huvudboken visar {3}. Leta efter "
             "en bokning som inte följer underlaget.", view.account, view.account_name,
             view.difference, view.ledger_balance))

def employer_declaration(view: AgiView) -> None:
    """The month's arbetsgivardeklaration: an individuppgift per employee and the totals,
    checked against the bookings on 2710 and 2731."""
    st.html(f'<h3 class="ra-report-title">{escape(t("Arbetsgivardeklaration"))}</h3>')
    if not view.has_salaries:
        _about(t("Månaden har ingen löneutbetalning, så arbetsgivardeklarationen har inga "
                 "individuppgifter."))
        return
    _about(t("Individuppgifter för {0}: ruta 011 kontant bruttolön, 012 förmåner och 001 "
             "avdragen skatt. Avgifterna räknas per person med {1} procent på 011 och 012. "
             "Deklarationen ska vara inlämnad och betald senast den 12 i månaden efter.",
             view.period, view.rate))
    rows = _head("Anställd", "Ruta 011", "Ruta 012", "Ruta 001", "Arbetsgivaravgifter",
                 amounts=4)
    for row in view.rows:
        rows += ("<tr>" + _cell(row.name) + _cell(row.ruta_011, True)
                 + _cell(row.ruta_012, True) + _cell(row.ruta_001, True)
                 + _cell(row.fees, True) + "</tr>")
    rows += ('<tr class="ra-row-total">' + _cell(t("Summa skatteavdrag, ruta 497"), colspan=4)
             + _cell(view.total_tax, True) + "</tr>")
    rows += ('<tr class="ra-row-total">' + _cell(t("Summa arbetsgivaravgifter, ruta 487"),
                                                  colspan=4)
             + _cell(view.total_fees, True) + "</tr>")
    _table(rows)
    if view.booked_tax:
        _check(view.tax_agrees,
               t("Skatteavdraget på 2710 stämmer med deklarationen: {0}.", view.booked_tax),
               t("Löneverifikationen har {0} på 2710 men deklarationen {1}.", view.booked_tax,
                 view.total_tax))
    else:
        _about(t("Bokför lönerna för att jämföra skatteavdraget med deklarationen."))
    if view.booked_fees:
        _check(view.fees_agrees,
               t("Arbetsgivaravgifterna på 2731 stämmer med deklarationen: {0}.",
                 view.booked_fees),
               t("Verifikationen har {0} på 2731 men deklarationen {1}.", view.booked_fees,
                 view.total_fees))
    else:
        _about(t("Bokför arbetsgivaravgifterna för att jämföra dem med deklarationen."))


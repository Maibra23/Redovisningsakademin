"""Resultaträkning (income statement) and balansräkning (balance sheet).

Every account belongs to one report line through its ``report_line`` in the
kontoplan. Line names follow the kostnadsslagsindelad resultaträkning in
K2 (BFNAR 2016:10, punkt 4.4) and the balansräkning in årsredovisningslagen
(1995:1554) bilaga 1. The resultaträkning uses the period's movements; the
balansräkning uses utgående balanser. Before the bokslut the year's result
still sits in the result accounts, so their utgående balanser are added to Årets
resultat in eget kapital; then summa tillgångar equals summa eget kapital och
skulder. In the first month of the year that is the period's result; in a later
month the result accounts also hold the earlier months as ingående balanser.

At the bokslut the year's result is booked from 8999 Årets resultat to 2099
(``core.closing``). 8999 has the report line ``rr.arets_resultat``, which is no line
of the resultaträkning, so the resultaträkning still shows the year's result while
the result accounts sum to zero and the balansräkning reads Årets resultat from 2099.
Lines that only a bokslut uses (övriga rörelseintäkter and rörelsekostnader,
bokslutsdispositioner, periodiseringsfonder) are left out while they are zero,
unless ``all_lines`` asks for every line, as an årsredovisning with jämförelsetal does.
"""

from dataclasses import dataclass

from ra.core.chart import Chart
from ra.core.ledger import Journal, ledger
from ra.core.money import Money, total

# (report line code, label). Amounts: intäkter positive, kostnader negative.
OPERATING_LINES: tuple[tuple[str, str], ...] = (
    ("rr.nettoomsattning", "Nettoomsättning"),
    ("rr.aktiverat_arbete", "Aktiverat arbete för egen räkning"),
    ("rr.ovriga_rorelseintakter", "Övriga rörelseintäkter"),
    ("rr.ravaror_fornodenheter", "Råvaror och förnödenheter"),
    ("rr.handelsvaror", "Handelsvaror"),
    ("rr.ovriga_externa_kostnader", "Övriga externa kostnader"),
    ("rr.personalkostnader", "Personalkostnader"),
    ("rr.avskrivningar",
     "Av- och nedskrivningar av materiella och immateriella anläggningstillgångar"),
    ("rr.ovriga_rorelsekostnader", "Övriga rörelsekostnader"),
)
FINANCIAL_LINES: tuple[tuple[str, str], ...] = (
    ("rr.ranteintakter", "Övriga ränteintäkter och liknande resultatposter"),
    ("rr.rantekostnader", "Räntekostnader och liknande resultatposter"),
)
APPROPRIATION_LINES: tuple[tuple[str, str], ...] = (
    ("rr.bokslutsdispositioner", "Bokslutsdispositioner"),
)
TAX_LINES: tuple[tuple[str, str], ...] = (("rr.skatt", "Skatt på årets resultat"),)
# 8999 Årets resultat: the bokslut entry against 2099, not a line of the resultaträkning.
CLOSING_LINE = "rr.arets_resultat"

ASSET_LINES: tuple[tuple[str, str], ...] = (
    ("br.utvecklingsutgifter", "Balanserade utgifter för utvecklingsarbeten och liknande arbeten"),
    ("br.byggnader_mark", "Byggnader och mark"),
    ("br.inventarier", "Inventarier, verktyg och installationer"),
    ("br.uppskjuten_skattefordran", "Uppskjuten skattefordran"),
    ("br.varulager", "Färdiga varor och handelsvaror"),
    ("br.kundfordringar", "Kundfordringar"),
    ("br.ovriga_fordringar", "Övriga fordringar"),
    ("br.forutbetalda_upplupna", "Förutbetalda kostnader och upplupna intäkter"),
    ("br.kassa_bank", "Kassa och bank"),
)
EQUITY_LIABILITY_LINES: tuple[tuple[str, str], ...] = (
    ("br.aktiekapital", "Aktiekapital"),
    ("br.fond_utvecklingsutgifter", "Fond för utvecklingsutgifter"),
    ("br.balanserat_resultat", "Balanserad vinst eller förlust"),
    ("br.arets_resultat", "Årets resultat"),
    ("br.periodiseringsfonder", "Periodiseringsfonder"),
    ("br.langfristiga_skulder", "Skulder till kreditinstitut"),
    ("br.leverantorsskulder", "Leverantörsskulder"),
    ("br.skatteskulder", "Skatteskulder"),
    ("br.ovriga_kortfristiga_skulder", "Övriga skulder"),
    ("br.upplupna_forutbetalda", "Upplupna kostnader och förutbetalda intäkter"),
)
RESULT_LINE = "br.arets_resultat"
# Shown only when they hold an amount, unless every line is asked for.
BOKSLUT_LINES = frozenset({
    "rr.ovriga_rorelseintakter", "rr.ovriga_rorelsekostnader", "rr.bokslutsdispositioner",
    "br.periodiseringsfonder", "br.byggnader_mark",
    # K3 lines (version 2.0, phase 3), shown only when they hold an amount
    "rr.aktiverat_arbete", "br.utvecklingsutgifter", "br.uppskjuten_skattefordran",
    "br.fond_utvecklingsutgifter",
})


class ReportError(ValueError):
    """An account has a report line the reports do not know."""


@dataclass(frozen=True)
class ReportLine:
    code: str
    label: str
    amount: Money


@dataclass(frozen=True)
class IncomeStatement:
    """Resultaträkning: rörelseresultat, resultat efter finansiella poster, årets resultat."""

    operating: tuple[ReportLine, ...]
    financial: tuple[ReportLine, ...]
    tax: tuple[ReportLine, ...]
    appropriations: tuple[ReportLine, ...] = ()

    @property
    def operating_result(self) -> Money:
        """Rörelseresultat."""
        return total([line.amount for line in self.operating])

    @property
    def result_after_financial_items(self) -> Money:
        """Resultat efter finansiella poster."""
        return self.operating_result + total([line.amount for line in self.financial])

    @property
    def result_before_tax(self) -> Money:
        """Resultat före skatt: after bokslutsdispositioner."""
        return (self.result_after_financial_items
                + total([line.amount for line in self.appropriations]))

    @property
    def net_result(self) -> Money:
        """Årets resultat (here: the period's result)."""
        return self.result_before_tax + total([line.amount for line in self.tax])


@dataclass(frozen=True)
class BalanceSheet:
    """Balansräkning with summa tillgångar and summa eget kapital och skulder."""

    assets: tuple[ReportLine, ...]
    equity_and_liabilities: tuple[ReportLine, ...]

    @property
    def total_assets(self) -> Money:
        return total([line.amount for line in self.assets])

    @property
    def total_equity_and_liabilities(self) -> Money:
        return total([line.amount for line in self.equity_and_liabilities])


def _check_lines(chart: Chart) -> None:
    known = {code for group in (OPERATING_LINES, FINANCIAL_LINES, APPROPRIATION_LINES,
                                TAX_LINES, ASSET_LINES, EQUITY_LIABILITY_LINES)
             for code, _ in group} | {CLOSING_LINE}
    unknown = sorted({chart[n].report_line for n in chart} - known)
    if unknown:
        raise ReportError(f"Report lines without a place in the reports: {unknown}")


def _sum_by_line(chart: Chart, amounts: dict[int, Money]) -> dict[str, Money]:
    by_line: dict[str, list[Money]] = {}
    for number, amount in amounts.items():
        by_line.setdefault(chart[number].report_line, []).append(amount)
    return {code: total(values) for code, values in by_line.items()}


def _lines(spec: tuple[tuple[str, str], ...], sums: dict[str, Money],
           sign: int, all_lines: bool = False) -> tuple[ReportLine, ...]:
    zero = Money(0)
    lines = (ReportLine(code, label, sums.get(code, zero) if sign > 0
                        else -sums.get(code, zero)) for code, label in spec)
    return tuple(line for line in lines
                 if all_lines or line.amount.ore or line.code not in BOKSLUT_LINES)


def income_statement(chart: Chart, journal: Journal, all_lines: bool = False,
                     year_to_date: bool = False) -> IncomeStatement:
    """Resultaträkning from the period's movements (kredit minus debet per line).

    ``year_to_date`` reads the result accounts' utgående balanser instead, for a journal
    that opens with the year so far on the result accounts, as a råbalans before the
    bokslut does; the resultaträkning then covers the whole räkenskapsår."""
    _check_lines(chart)
    movements = {n: -a.closing if year_to_date else a.kredit - a.debet
                 for n, a in ledger(journal).items()
                 if chart[n].report_line.startswith("rr.")
                 and chart[n].report_line != CLOSING_LINE}
    sums = _sum_by_line(chart, movements)
    return IncomeStatement(
        operating=_lines(OPERATING_LINES, sums, 1, all_lines),
        financial=_lines(FINANCIAL_LINES, sums, 1, all_lines),
        tax=_lines(TAX_LINES, sums, 1, all_lines),
        appropriations=_lines(APPROPRIATION_LINES, sums, 1, all_lines),
    )


def result_to_date(chart: Chart, journal: Journal) -> Money:
    """Årets resultat so far: the result accounts' utgående balanser, a profit positive.

    Without ingående balanser on the result accounts this is the period's net_result.
    """
    return -total([a.closing for n, a in ledger(journal).items()
                   if chart[n].report_line.startswith("rr.")])


def balance_sheet(chart: Chart, journal: Journal, all_lines: bool = False) -> BalanceSheet:
    """Balansräkning from utgående balanser, with the year's result so far in Årets resultat."""
    _check_lines(chart)
    closing = {n: a.closing for n, a in ledger(journal).items()
               if chart[n].report_line.startswith("br.")}
    sums = _sum_by_line(chart, closing)
    result = result_to_date(chart, journal)
    sums[RESULT_LINE] = sums.get(RESULT_LINE, Money(0)) - result
    return BalanceSheet(
        assets=_lines(ASSET_LINES, sums, 1, all_lines),
        equity_and_liabilities=_lines(EQUITY_LIABILITY_LINES, sums, -1, all_lines),
    )

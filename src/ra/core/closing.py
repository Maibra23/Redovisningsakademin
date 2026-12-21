"""Bokslut: the year's result booked, the next year opened and the result disposed of.

At the end of the räkenskapsår the result accounts (kontoklass 3 to 8) are closed
by one verifikation against 2099 Årets resultat, through 8999 Årets resultat: a
profit is debet 8999 and kredit 2099, a loss the other way round. The result
accounts then sum to zero, and the utgående balanser of the balance accounts are
the ingående balanser of the next year. The ordinarie bolagsstämma (årsstämma)
decides what happens to the result (aktiebolagslagen 7 kap. 11 § 2); the
disposition moves it from 2099 to 2091 Balanserad vinst eller förlust and books
any utdelning as a skuld on 2898 Outtagen vinstutdelning until it is paid.
"""

import datetime as dt

from ra.core.chart import Chart
from ra.core.ledger import Journal, ledger
from ra.core.money import Money
from ra.core.reports import result_to_date
from ra.core.voucher import Side, Voucher, VoucherLine

RESULT_ACCOUNT = 8999  # Årets resultat (resultaträkningen)
YEAR_RESULT = 2099  # Årets resultat (eget kapital)
RETAINED_EARNINGS = 2091  # Balanserad vinst eller förlust
DIVIDEND_PAYABLE = 2898  # Outtagen vinstutdelning
NO_DIVIDEND = Money(0)


class ClosingError(ValueError):
    """The journal cannot be closed or carried forward as asked."""


def result_voucher(chart: Chart, journal: Journal, on_date: dt.date, series: str) -> Voucher:
    """The bokslut entry for the year's result, read from the result accounts."""
    result = result_to_date(chart, journal)
    if result.ore == 0:
        raise ClosingError("The result accounts already sum to zero")
    profit = result.ore > 0
    amount = result if profit else -result
    debet, kredit = ((RESULT_ACCOUNT, YEAR_RESULT) if profit
                     else (YEAR_RESULT, RESULT_ACCOUNT))
    return Voucher(series, on_date, "Årets resultat", (
        VoucherLine(debet, Side.DEBET, amount), VoucherLine(kredit, Side.KREDIT, amount)))


def carry_forward(chart: Chart, journal: Journal) -> dict[int, Money]:
    """Ingående balanser for the next räkenskapsår: every balance account with an utgående
    balans. The year's result must be booked first, so that the result accounts sum to zero."""
    if result_to_date(chart, journal).ore != 0:
        raise ClosingError("Book the year's result on 2099 before the year is carried forward")
    return {number: account.closing for number, account in ledger(journal).items()
            if chart[number].report_line.startswith("br.") and account.closing.ore}


def disposition_voucher(on_date: dt.date, series: str, result: Money,
                        dividend: Money = NO_DIVIDEND) -> Voucher:
    """Bolagsstämmans beslut om årets resultat: 2099 emptied into 2091, with any utdelning
    taken from 2091 and booked on 2898. ``result`` is a profit as positive, a loss negative."""
    if result.ore == 0:
        raise ClosingError("There is no result to dispose of")
    if dividend.ore < 0:
        raise ClosingError("An utdelning cannot be negative")
    lines = [VoucherLine(YEAR_RESULT, Side.DEBET, result) if result.ore > 0
             else VoucherLine(YEAR_RESULT, Side.KREDIT, -result)]
    if dividend.ore:
        lines.append(VoucherLine(DIVIDEND_PAYABLE, Side.KREDIT, dividend))
    retained = result - dividend
    if retained.ore > 0:
        lines.append(VoucherLine(RETAINED_EARNINGS, Side.KREDIT, retained))
    elif retained.ore < 0:
        lines.append(VoucherLine(RETAINED_EARNINGS, Side.DEBET, -retained))
    return Voucher(series, on_date, "Disposition av årets resultat", tuple(lines))

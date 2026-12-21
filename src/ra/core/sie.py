"""SIE export, type 4E, from a journal (SIE-Gruppen, "SIE file format, version 4B").

The file holds the compulsory items for type 4E: #FLAGGA, #PROGRAM, #FORMAT PC8, #GEN,
#SIETYP 4, #FNAMN, #RAR, #KONTO with #KTYP for every account used, #IB and #UB for the
balance accounts and #RES for the result accounts, then every verifikation as #VER with its
#TRANS items. Fields are separated by spaces and quoted when they hold spaces, with a
backslash before a quotation mark; amounts use a point and at most two decimals, credit
negative; dates are YYYYMMDD; the character set is IBM PC 8 (codepage 437).

A journal that opens during the year, as the simulator's later months and the bokslut do,
holds the year's result so far on its result accounts. #IB is for balance accounts only, so
that result is put on 2099 Årets resultat in #IB and moved to the result accounts by a first
verifikation, series O. #IB then balances, and #IB plus the verifikationer give #UB and #RES.
"""

import datetime as dt
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from ra.core.chart import Chart
from ra.core.money import Money
from ra.core.voucher import Side, Voucher

RESULT_FROM = 3000  # result accounts are kontoklass 3 to 8
YEAR_RESULT = 2099
OPENING_SERIES = "O"
OPENING_TEXT = "Resultat tidigare under året enligt ingående balanser"
KINDS = {"tillgang": "T", "skuld": "S", "eget_kapital": "S", "obeskattad_reserv": "S",
         "kostnad": "K", "intakt": "I"}


@dataclass(frozen=True)
class SieCompany:
    name: str
    year_start: dt.date
    year_end: dt.date


def _amount(ore: int) -> str:
    sign = "-" if ore < 0 else ""
    kronor, rest = divmod(abs(ore), 100)
    return f"{sign}{kronor}" if rest == 0 else f"{sign}{kronor}.{rest:02d}"


def _text(value: str) -> str:
    clean = "".join(c for c in value if ord(c) >= 32 and ord(c) != 127).replace('"', '\\"')
    return f'"{clean}"'


def _date(day: dt.date) -> str:
    return day.strftime("%Y%m%d")


def export(chart: Chart, company: SieCompany, opening: Mapping[int, Money],
           vouchers: Sequence[Voucher], closing: Mapping[int, Money],
           generated: dt.date, program: str = "Redovisningsakademin",
           version: str = "2.0") -> bytes:
    """The SIE 4E file as bytes in codepage 437 with CRLF line ends."""
    result_so_far = {n: m for n, m in opening.items() if n >= RESULT_FROM and m.ore}
    ib = {n: m.ore for n, m in opening.items() if n < RESULT_FROM and m.ore}
    carried = sum(m.ore for m in result_so_far.values())
    if carried:
        ib[YEAR_RESULT] = ib.get(YEAR_RESULT, 0) + carried
    used = set(ib) | set(result_so_far) | {n for n, m in closing.items() if m.ore}
    used |= {ln.account for v in vouchers for ln in v.lines}
    lines = ["#FLAGGA 0", f"#PROGRAM {_text(program)} {version}", "#FORMAT PC8",
             f"#GEN {_date(generated)}", "#SIETYP 4", f"#FNAMN {_text(company.name)}",
             f"#RAR 0 {_date(company.year_start)} {_date(company.year_end)}"]
    for number in sorted(used):
        account = chart[number]
        lines.append(f"#KONTO {number} {_text(account.name)}")
        lines.append(f"#KTYP {number} {KINDS[getattr(account.kind, "value", account.kind)]}")
    lines += [f"#IB 0 {n} {_amount(ore)}" for n, ore in sorted(ib.items())]
    lines += [f"#UB 0 {n} {_amount(m.ore)}" for n, m in sorted(closing.items())
              if n < RESULT_FROM and m.ore]
    lines += [f"#RES 0 {n} {_amount(m.ore)}" for n, m in sorted(closing.items())
              if n >= RESULT_FROM and m.ore]
    if carried:
        lines.append(f"#VER {OPENING_SERIES} 1 {_date(company.year_start)} "
                     f"{_text(OPENING_TEXT)}")
        lines.append("{")
        lines += [f"#TRANS {n} {{}} {_amount(m.ore)}" for n, m in sorted(result_so_far.items())]
        lines.append(f"#TRANS {YEAR_RESULT} {{}} {_amount(-carried)}")
        lines.append("}")
    for voucher in vouchers:
        lines.append(f"#VER {voucher.series} {voucher.number or ''} {_date(voucher.date)} "
                     f"{_text(voucher.text)}")
        lines.append("{")
        lines += [f"#TRANS {ln.account} {{}} "
                  f"{_amount(ln.amount.ore if ln.side is Side.DEBET else -ln.amount.ore)}"
                  for ln in voucher.lines]
        lines.append("}")
    return ("\r\n".join(lines) + "\r\n").encode("cp437", errors="replace")

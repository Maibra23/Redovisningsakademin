"""SIE 4E export (version 1.1 roadmap): the compulsory items, the format rules and that the
file is consistent: #IB balances and #IB plus the verifikationer give #UB and #RES."""

import datetime as dt
from pathlib import Path

from ra.core import sie
from ra.core.ledger import ledger, post
from ra.learning import recipes
from ra.simulator import evaluate
from ra.simulator.scenario import load_months, realise

CONTENT = Path(__file__).resolve().parents[1] / "content"
COMPANY = sie.SieCompany("Nordvik Kontorsmiljö AB", dt.date(2026, 1, 1), dt.date(2026, 12, 31))


def _parse(data: bytes) -> tuple[list[str], dict[int, int], dict[int, int], dict[int, int]]:
    text = data.decode("cp437")
    lines = text.split("\r\n")
    ib, end, moves = {}, {}, {}
    for line in lines:
        parts = line.split()
        if line.startswith("#IB "):
            ib[int(parts[2])] = round(float(parts[3]) * 100)
        elif line.startswith(("#UB ", "#RES ")):
            end[int(parts[2])] = round(float(parts[3]) * 100)
        elif line.startswith("#TRANS "):
            account, amount = int(parts[1]), round(float(parts[3]) * 100)
            moves[account] = moves.get(account, 0) + amount
    return lines, ib, end, moves


def _month_file(index: int) -> bytes:
    ctx = recipes.load_context(CONTENT)
    scenario = load_months(CONTENT / "scenario_nordvik", ctx)[index]
    month = realise(scenario, ctx, 3)
    journal = post(month.journal, evaluate.reconciliation_key(scenario, month).voucher)
    closing = {n: a.closing for n, a in ledger(journal).items()}
    return sie.export(ctx.chart, COMPANY, journal.opening, journal.vouchers, closing,
                      dt.date(2026, 12, 21))


def test_january_has_the_compulsory_items_and_is_consistent() -> None:
    lines, ib, end, moves = _parse(_month_file(0))
    assert lines[:5] == ["#FLAGGA 0", '#PROGRAM "Redovisningsakademin" 2.0', "#FORMAT PC8",
                         "#GEN 20261221", "#SIETYP 4"]
    assert '#FNAMN "Nordvik Kontorsmiljö AB"' in lines
    assert "#RAR 0 20260101 20261231" in lines
    assert "#KTYP 1930 T" in lines and "#KTYP 3001 I" in lines
    assert sum(ib.values()) == 0 and sum(moves.values()) == 0
    for account in set(ib) | set(end) | set(moves):
        assert ib.get(account, 0) + moves.get(account, 0) == end.get(account, 0), account


def test_a_later_month_moves_the_result_so_far_from_2099() -> None:
    lines, ib, end, moves = _parse(_month_file(1))
    # February opens with January's result on the result accounts: it is on 2099 in #IB
    # and a first verifikation, series O, moves it out, so 2099 ends at zero.
    assert any(line.startswith("#VER O 1 20260101") for line in lines)
    assert sum(ib.values()) == 0 and ib.get(2099)
    assert end.get(2099, 0) == 0
    for account in set(ib) | set(end) | set(moves):
        assert ib.get(account, 0) + moves.get(account, 0) == end.get(account, 0), account


def test_amounts_and_texts_follow_the_format() -> None:
    assert sie._amount(1_234_550) == "12345.50" and sie._amount(-100) == "-1"
    assert sie._text('Säg "hej"') == '"Säg \\"hej\\""'

"""The momsrapport's fält for export, import and the byggsektor (version 2.0, phase 3).
Expected figures are calculated by hand in the comments."""

import datetime as dt
from pathlib import Path

from ra.core import vat
from ra.core.ledger import ledger, open_journal, post
from ra.core.money import Money
from ra.learning import recipes

CONTENT = Path(__file__).resolve().parents[1] / "content"
ON = dt.date(2026, 10, 12)


def test_new_fields_and_the_momsomforing() -> None:
    ctx = recipes.load_context(CONTENT)
    journal = open_journal(ctx.chart)
    for name, net in (("export_varor", 5_000_000), ("import_varor", 4_000_000),
                      ("byggtjanst_kop_omvand", 2_000_000),
                      ("byggtjanst_forsaljning_omvand", 3_000_000)):
        journal = post(journal, recipes.run(ctx, name, ON, {"netto_ore": net}).voucher)
    month = vat.report(ctx.chart, journal)
    # Fält 36 export 50 000; 50 import 40 000 and 60 its moms 10 000; 24 bygg 20 000 and
    # its moms 5 000 in fält 30; 41 bygg sold 30 000; 48 = 10 000 + 5 000 = 15 000.
    assert (month.export_sales, month.import_base, month.import_output) == (
        Money(5_000_000), Money(4_000_000), Money(1_000_000))
    assert (month.domestic_reverse_purchases, month.reverse_charge_output,
            month.domestic_reverse_sales) == (Money(2_000_000), Money(500_000),
                                              Money(3_000_000))
    assert month.input_vat == Money(1_500_000)
    # Fält 49: 10 000 + 5 000 - 15 000 = 0, nothing to pay.
    assert month.net == Money(0)
    # The momsomföring clears 2615, 2614, 2645 and 2647.
    cleared = post(journal, vat.settlement(ctx.chart, journal, ON))
    balances = ledger(cleared)
    assert all(balances[n].closing == Money(0) for n in (2615, 2614, 2645, 2647))

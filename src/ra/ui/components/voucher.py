"""The shared verifikation component: konto, kontonamn, debet, kredit, totals, balance.

``voucher_grid`` is the editable grid (st.data_editor), or for narrow screens a
form with one row at a time; the account field offers every account as
"1930 Företagskonto", so the learner can search by number or by name. Amounts
are typed as text and read by the service.
``stamp_head`` is the heading of the konteringsstämpel, the frame around a grid; the frame
itself is a panel with a key that starts with ra-stampel.
``voucher_table_html`` renders a verifikation read only. All text is escaped.
"""

from collections.abc import Sequence
from html import escape
from typing import Any

import streamlit as st

from ra.services import practice
from ra.services.views import AccountOption, RowInput, VoucherView
from ra.ui.i18n import get_lang, t

EMPTY_ROWS = 1
COLUMNS = ("konto", "debet", "kredit")
ROW_MARKER = 34  # pixels the grid gives its row marker column
WIDE = (400, 200)  # konto and each amount column, in pixels
COMPACT = (260, 130)  # beside a document or a list, as in the bokslut
NARROW = (196, 104)  # in the konteringsstämpel
NARROW_EN = (152, 126)  # the same room; the English headings give both terms
MODE_KEY = "radinmatning"  # grid or form, chosen once for every grid in the session
GRID, FORM = "tabell", "formular"
MODE_LABELS = {GRID: "Tabell", FORM: "Formulär, en rad i taget"}


def balance_html(view: VoucherView) -> str:
    """Balance indicator: colour, a sign and a sentence, so colour is never the only signal."""
    if not view.rows:
        text = t("Skriv in verifikationens rader. Summorna visas här.")
        return f'<div class="ra-balance">{escape(text)}</div>'
    if view.balanced:
        text = t("✓ Verifikationen balanserar. Summa debet {0}, summa kredit {1}.",
                 view.total_debet, view.total_kredit)
        return f'<div class="ra-balance ok">{escape(text)}</div>'
    text = t("✗ Verifikationen balanserar inte. Summa debet {0}, summa kredit {1}, "
             "differens {2}.", view.total_debet, view.total_kredit, view.difference)
    return f'<div class="ra-balance off">{escape(text)}</div>'


def voucher_table_html(view: VoucherView, with_balance: bool = False) -> str:
    """Read only verifikation as an HTML table built from escaped app data."""
    head = (f"<tr><th>{escape(t('Konto'))}</th><th>{escape(t('Kontonamn'))}</th>"
            f'<th class="ra-amount">{escape(t("Debet"))}</th>'
            f'<th class="ra-amount">{escape(t("Kredit"))}</th></tr>')
    body = "".join(
        f"<tr><td>{row.account}</td><td>{escape(row.name)}</td>"
        f'<td class="ra-amount">{escape(row.debet)}</td>'
        f'<td class="ra-amount">{escape(row.kredit)}</td></tr>'
        for row in view.rows
    )
    totals = (f'<tr class="ra-total"><td></td><td>{escape(t("Summa"))}</td>'
              f'<td class="ra-amount">{escape(view.total_debet)}</td>'
              f'<td class="ra-amount">{escape(view.total_kredit)}</td></tr>')
    table = f'<table class="ra-table">{head}{body}{totals}</table>'
    return table + (balance_html(view) if with_balance else "")


def grid_totals_html(view: VoucherView, widths: tuple[int, int] = WIDE) -> str:
    """Summa debet and summa kredit as a footer row in the grid's column proportions: the
    grid gives each column its width and shares the extra width equally between them."""
    if not view.rows:
        return ""
    konto, amount = widths
    fixed = ROW_MARKER + konto + 2 * amount
    columns = (f"{ROW_MARKER}px calc({konto}px + (100% - {fixed}px) / 3) 1fr 1fr")
    return (f'<div class="ra-grid-totals" style="grid-template-columns: {columns}"><span></span>'
            f'<span class="ra-grid-totals-label">{escape(t("Summa"))}</span>'
            f'<span class="ra-amount">{escape(view.total_debet)}</span>'
            f'<span class="ra-amount">{escape(view.total_kredit)}</span></div>')


def voucher_table(view: VoucherView, with_balance: bool = False) -> None:
    st.html(voucher_table_html(view, with_balance))


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _remember_mode(mode_key: str) -> None:
    st.session_state[MODE_KEY] = st.session_state[mode_key]


def stamp_head(heading: str, date: str = "") -> None:
    """The heading of the konteringsstämpel, with the date at the right where there is one."""
    st.html(f'<div class="ra-stampel-head"><h2>{escape(heading)}</h2>'
            f"<span>{escape(date)}</span></div>")


def voucher_grid(key: str, options: Sequence[AccountOption],
                 widths: tuple[int, int] = WIDE) -> list[RowInput]:
    """Editable verifikation with running totals; returns the rows as typed.

    The learner writes the rows in a grid or, on a narrow screen, in a form with one row
    at a time. Both give the same rows; the choice holds for every grid in the session.
    ``widths`` is WIDE, COMPACT or NARROW, for the room the grid stands in.
    """
    if widths == NARROW and get_lang() == "en":
        widths = NARROW_EN
    mode_key = f"{key}_inmatning"
    st.session_state[mode_key] = st.session_state.get(MODE_KEY, GRID)
    mode = st.radio(t("Skriv raderna i"), (GRID, FORM), key=mode_key, horizontal=True,
                    format_func=lambda m: t(MODE_LABELS[m]), on_change=_remember_mode,
                    args=(mode_key,))
    rows = _form_rows(key, options) if mode == FORM else _grid_rows(key, options, widths)
    totals = practice.totals(rows)
    footer = grid_totals_html(totals, widths) if mode == GRID else ""
    st.html(footer + balance_html(totals))
    if mode == GRID:
        st.caption(t("Markera en cell och tryck Enter för att skriva. Skriv kontonumret för att "
                     "hitta kontot. Lägg till rader med plustecknet."))
    return rows


def _row_html(number: int, row: RowInput) -> str:
    """One added row as escaped text: the amounts are shown as the learner typed them."""
    parts = [row.account or t("inget konto")]
    if row.debet:
        parts.append(t("debet {0}", row.debet))
    if row.kredit:
        parts.append(t("kredit {0}", row.kredit))
    return f'<div class="ra-form-row">{escape(t("Rad {0}: {1}", number, ", ".join(parts)))}</div>'


def _add_row(key: str) -> None:
    state = st.session_state
    row = RowInput(state.get(f"{key}_konto"), _text(state.get(f"{key}_debet")),
                   _text(state.get(f"{key}_kredit")))
    if row.account or row.debet or row.kredit:
        state.setdefault(f"{key}_rader", []).append(row)
    state[f"{key}_konto"] = None
    state[f"{key}_debet"] = ""
    state[f"{key}_kredit"] = ""


def _remove_row(key: str, index: int) -> None:
    st.session_state[f"{key}_rader"].pop(index)


def _form_rows(key: str, options: Sequence[AccountOption]) -> list[RowInput]:
    """One row at a time: konto, debet and kredit, then "Lägg till rad". The row being
    written counts too, so a learner who answers without adding it is graded on it."""
    added: list[RowInput] = st.session_state.setdefault(f"{key}_rader", [])
    for index, row in enumerate(added):
        text, remove = st.columns([7, 3], vertical_alignment="center")
        with text:
            st.html(_row_html(index + 1, row))
        remove.button(t("Ta bort"), key=f"{key}_bort_{index}", on_click=_remove_row,
                      args=(key, index), icon=":material/delete:")
    account = st.selectbox(t("Konto och kontonamn"), [o.label for o in options], index=None,
                           key=f"{key}_konto", placeholder=t("Skriv kontonummer eller kontonamn"))
    debet_column, kredit_column = st.columns(2)
    debet = debet_column.text_input(t("Debet"), key=f"{key}_debet",
                                    placeholder=t("Till exempel 1 250,50"))
    kredit = kredit_column.text_input(t("Kredit"), key=f"{key}_kredit",
                                      placeholder=t("Till exempel 1 250,50"))
    st.button(t("Lägg till rad"), key=f"{key}_lagg_till", on_click=_add_row, args=(key,),
              icon=":material/add:")
    st.caption(t("Skriv en rad i taget och tryck Lägg till rad. Raden du skriver på räknas "
                 "med när du svarar, även om du inte har lagt till den."))
    pending = RowInput(account, debet.strip(), kredit.strip())
    return [*added, pending] if pending.account or pending.debet or pending.kredit else [*added]


def _grid_rows(key: str, options: Sequence[AccountOption],
               widths: tuple[int, int] = WIDE) -> list[RowInput]:
    initial = [{"konto": "", "debet": "", "kredit": ""} for _ in range(EMPTY_ROWS)]
    edited = st.data_editor(
        initial,
        key=key,
        num_rows="dynamic",
        hide_index=True,
        width="stretch",
        placeholder="",
        column_order=COLUMNS,
        column_config={
            "konto": st.column_config.SelectboxColumn(
                t("Konto och kontonamn"), options=[o.label for o in options], width=widths[0],
                help=t("Skriv kontonummer eller kontonamn för att söka.")),
            "debet": st.column_config.TextColumn(
                t("Debet"), help=t("Belopp i kronor, till exempel 1 250,50."),
                alignment="right", width=widths[1]),
            "kredit": st.column_config.TextColumn(
                t("Kredit"), help=t("Belopp i kronor, till exempel 1 250,50."),
                alignment="right", width=widths[1]),
        },
    )
    return [RowInput(_text(r.get("konto")) or None, _text(r.get("debet")), _text(r.get("kredit")))
            for r in edited]

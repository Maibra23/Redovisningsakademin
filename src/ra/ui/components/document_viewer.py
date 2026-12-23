"""Underlag as clean HTML: kundfaktura, leverantörsfaktura, kvitto, kontoutdrag and more.

Built only from app data and escaped. Document contents stay in Swedish in
both languages, as in Swedish bookkeeping; only the frame is translated.
"""

from html import escape

import streamlit as st

from ra.services.views import DocumentView
from ra.ui.i18n import t

STAMP_BOOKED, STAMP_CORRECTED = "Bokförd", "Rättad"

KIND_NAMES: dict[str, str] = {
    "kundfaktura": "Kundfaktura",
    "kreditfaktura": "Kreditfaktura",
    "leverantorsfaktura": "Leverantörsfaktura",
    "kvitto": "Kvitto",
    "kontoutdrag": "Kontoutdrag",
    "lonespecifikation": "Lönespecifikation",
    "hyresavi": "Hyresavi",
    "internt_underlag": "Internt underlag",
    "resultatrakning": "Resultaträkning",
    "balansrakning": "Balansräkning",
}


def _amount_cell(amount: str | None) -> str:
    if amount is None:
        return f'<td class="ra-amount ra-hidden-amount">{escape(t("Att beräkna"))}</td>'
    return f'<td class="ra-amount">{escape(amount)}</td>'


def _rows(rows: tuple[tuple[str, str | None], ...], total: bool = False) -> str:
    css = ' class="ra-total"' if total else ""
    return "".join(f"<tr{css}><td>{escape(text)}</td>{_amount_cell(amount)}</tr>"
                   for text, amount in rows)


def document_viewer(view: DocumentView) -> None:
    kind = KIND_NAMES.get(view.kind, view.kind)
    text = f'<p class="ra-doc-text">{escape(view.text)}</p>' if view.text else ""
    st.html(
        f'<div class="ra-doc">'
        f'<div class="ra-doc-head"><div>'
        f'<div class="ra-doc-kind">{escape(t("Underlag"))}: {escape(kind)}</div>'
        f'<div class="ra-doc-title">{escape(view.title)}</div></div>'
        f'<div class="ra-doc-meta">{escape(view.counterparty)}<br>{escape(view.date)}</div>'
        f"</div>"
        f'<table class="ra-table">{_rows(view.rows)}{_rows(view.totals, total=True)}</table>'
        f"{text}</div>"
    )


def stamp_html(word: str, label: str, detail: str, fresh: bool = False) -> str:
    """The stamp on a booked document: a word, the verifikation's number and what it means.
    ``fresh`` is set only on the run after a booking, so the stamp lands once."""
    css = "ra-stamp fresh" if fresh else "ra-stamp"
    kind = "corrected" if word == STAMP_CORRECTED else "booked"
    return (f'<div class="{css} {kind}"><strong>{escape(t(word))}</strong>'
            f"<span>{escape(label)}</span></div>"
            f'<p class="ra-stamp-text">{escape(detail)}</p>')


def desk_document(view: DocumentView, title: str, stamp: str) -> None:
    """The open document on the desk: a sheet with a perforated top edge under the same
    ``title`` as its slip in the tray, the rows, the counterparty and the type, and the area
    where the stamp lands. ``stamp`` is HTML from stamp_html or an escaped sentence."""
    kind = KIND_NAMES.get(view.kind, view.kind)
    head = t(kind) if view.title == kind else f"{t(kind)} · {view.title}"
    text = f'<p class="ra-paper-text">{escape(view.text)}</p>' if view.text else ""
    st.html(
        f'<section class="ra-paper" aria-label="{escape(t("Underlag"), quote=True)}">'
        f'<div class="ra-paper-head"><span class="ra-paper-kind">{escape(head)}</span>'
        f'<span class="ra-paper-date">{escape(view.date)}</span></div>'
        f"<h2>{escape(title)}</h2>"
        f'<table class="ra-paper-rows">{_rows(view.rows)}{_rows(view.totals, total=True)}'
        f"</table>{text}"
        f"<dl><dt>{escape(t('Motpart'))}</dt><dd>{escape(view.counterparty)}</dd>"
        f"<dt>{escape(t('Typ'))}</dt><dd>{escape(t(kind))}</dd></dl>"
        f'<div class="ra-stamp-area">{stamp}</div></section>'
    )

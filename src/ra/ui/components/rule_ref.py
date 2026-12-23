"""Rule reference: the law or norm in bold, its title, the date it was last checked and a
link to the official source, and the link to the same rule in the regelbibliotek."""

from html import escape

import streamlit as st

from ra.ui.i18n import t

RULE_PARAM = "regel"  # the regelbibliotek opens the rule named in the address
PAGE_KEY = "regelbibliotek_sida"  # the page itself, set by the navigation


def rule_reference_html(reference: str, title: str, url: str = "", checked: str = "") -> str:
    """The reference as HTML, for example "BFL 5 kap. 7 §" followed by the rule's title."""
    date = (f'<span class="ra-rule-date">{escape(t("kontrollerad {0}", checked))}</span>'
            if checked else "")
    link = ""
    if url:
        link = (f'<a href="{escape(url, quote=True)}" target="_blank" '
                f'rel="noopener noreferrer">{escape(t("Läs regeln hos källan"))}</a>')
    return (f'<div class="ra-rule"><span class="ra-rule-ref">{escape(reference)}</span>'
            f'<span class="ra-rule-title">{escape(title)}</span>{date}{link}</div>')


def rule_page_link(rule_id: str) -> None:
    """A link that opens the rule in the regelbibliotek and keeps the session."""
    page = st.session_state.get(PAGE_KEY)
    if page is not None:
        st.page_link(page, label=t("Regeln i regelbiblioteket"),
                     icon=":material/gavel:", query_params={RULE_PARAM: rule_id})

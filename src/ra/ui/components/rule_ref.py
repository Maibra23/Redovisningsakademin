"""Rule reference: the law or norm in gold, its title and a link to the official source.

Gold has one meaning in the app, a rule or legal reference (methodology section 2.8).
"""

from html import escape

from ra.ui.i18n import t


def rule_reference_html(reference: str, title: str, url: str = "") -> str:
    """The reference as HTML, for example "BFL 5 kap. 7 §" followed by the rule's title."""
    link = ""
    if url:
        link = (f'<a href="{escape(url, quote=True)}" target="_blank" '
                f'rel="noopener noreferrer">{escape(t("Läs regeln hos källan"))}</a>')
    return (f'<div class="ra-rule"><span class="ra-rule-ref">{escape(reference)}</span>'
            f'<span class="ra-rule-title">{escape(title)}</span>{link}</div>')

"""The reference pages' shared entry layout: a row of short facts, label and text pairs as
a definition list, and an index of letters that jumps to each group. All text is escaped."""

from collections.abc import Sequence
from html import escape

from ra.ui.i18n import t


def meta_html(items: Sequence[tuple[str, str]]) -> str:
    """A row of short facts about an entry, such as its source and check date."""
    cells = "".join(f'<span><span class="ra-meta-label">{escape(label)}</span> '
                    f"{escape(value)}</span>" for label, value in items if value)
    return f'<p class="ra-meta">{cells}</p>'


def fields_html(fields: Sequence[tuple[str, str]]) -> str:
    """Label and text pairs as a definition list; empty texts are left out."""
    items = "".join(f"<dt>{escape(label)}</dt><dd>{escape(text)}</dd>"
                    for label, text in fields if text)
    return f'<dl class="ra-fields">{items}</dl>'


def anchor(prefix: str, number: int) -> str:
    """The id of group ``number`` on a page, ASCII so it works in any address."""
    return f"{prefix}-{number}"


def index_html(prefix: str, labels: Sequence[str], name: str) -> str:
    """A row of links, one per group, that jump to the group's heading."""
    links = "".join(f'<a href="#{anchor(prefix, n)}">{escape(label)}</a>'
                    for n, label in enumerate(labels))
    return (f'<nav class="ra-qnav ra-index" aria-label="{escape(name)}">'
            f'<span class="ra-qnav-label">{escape(t("Gå till"))}</span>{links}</nav>')

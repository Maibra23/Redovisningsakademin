"""The top bar (methodology section 2.8) and the footer below every page.

Översikt, the simulator and the lessons are links in the bar; every other page stands
in one of three menus. On a phone Streamlit turns the bar into a drawer.

Page titles and group headers are translated on every run, so the menu
follows the language switch. URL paths are fixed ASCII and do not change
with the language. Översikt is the default page and is served at the root
address; Streamlit still reserves the default page's own path without serving
it, so a hidden page answers the address /oversikt and passes on to the root.
"""

from collections.abc import Callable
from functools import partial
from html import escape

import streamlit as st

from ra.services import bokslut as bokslut_service
from ra.services import report
from ra.ui.components.rule_ref import PAGE_KEY as RULES_PAGE_KEY
from ra.ui.i18n import render_language_switch, t
from ra.ui.pages import (
    bokslut,
    installningar,
    kompetensprofil,
    konteringsguide,
    kontoplan,
    lektioner,
    om_appen,
    ordlista,
    oversikt,
    ovningar,
    placeringstest,
    prestationer,
    prov,
    regelbibliotek,
    repetition,
    simulator,
)

HOME = ""  # links straight in the bar, without a menu
LEARN = "Lär"
PRACTICE = "Praktik"
PROGRESS = "Min utveckling"

# Pages that are links in the bar, in order; the rest stand in the menu of their group
BAR = ("oversikt", "simulator", "lektioner")
# (group, url path, title) in menu order
MENU: tuple[tuple[str, str, str], ...] = (
    (LEARN, "lektioner", "Lektioner"),
    (LEARN, "ovningar", "Övningar"),
    (LEARN, "repetition", "Repetition"),
    (LEARN, "prov", "Prov"),
    (LEARN, "placeringstest", "Placeringstest"),
    (PRACTICE, "simulator", "Bokföringssimulatorn"),
    (PRACTICE, "regelbibliotek", "Regelbibliotek"),
    (PRACTICE, "konteringsguide", "Konteringsguide"),
    (PRACTICE, "kontoplan", "Kontoplan"),
    (PRACTICE, "ordlista", "Ordlista"),
    (PROGRESS, "kompetensprofil", "Kompetensprofil"),
    (PROGRESS, "prestationer", "Prestationer"),
    (PROGRESS, "installningar", "Inställningar"),
)

Render = Callable[[], None]

# Pages that draw themselves; pages that link to other pages are built in build_pages.
RENDERS: dict[str, Render] = {
    "ovningar": ovningar.render, "repetition": repetition.render, "prov": prov.render,
    "simulator": simulator.render, "regelbibliotek": regelbibliotek.render,
    "kontoplan": kontoplan.render, "ordlista": ordlista.render,
    "kompetensprofil": kompetensprofil.render, "prestationer": prestationer.render,
    "installningar": installningar.render, "bokslut": bokslut.render,
}
# Shown after the simulator while the bokslut workspace is available: when its scenario is
# published, or with drafts shown.
YEAR_END_ENTRY = (PRACTICE, "bokslut", "Bokslut och årsredovisning")


def _menu() -> tuple[tuple[str, str, str], ...]:
    if not bokslut_service.available():
        return MENU
    at = next(i for i, (_, path, _) in enumerate(MENU) if path == "simulator") + 1
    return (*MENU[:at], YEAR_END_ENTRY, *MENU[at:])


def _about_page() -> st.Page:
    return st.Page(om_appen.render, title=t("Om appen och integritet"), url_path="om-appen",
                   visibility="hidden")


def build_pages() -> dict[str, tuple[str, st.Page, Render]]:
    """Every page by url path: its section, the st.Page and the function that draws it."""
    pages: dict[str, tuple[str, st.Page, Render]] = {}
    linked: dict[str, Render] = {
        "lektioner": lambda: lektioner.render(pages["regelbibliotek"][1], pages["ovningar"][1]),
        "konteringsguide": lambda: konteringsguide.render(pages["lektioner"][1],
                                                          pages["regelbibliotek"][1]),
        "placeringstest": lambda: placeringstest.render(pages["lektioner"][1]),
    }
    for group, path, title in _menu():
        render = linked.get(path) or RENDERS[path]
        pages[path] = (group, st.Page(render, title=t(title), url_path=path), render)
    home = partial(oversikt.render, {path: entry[1] for path, entry in pages.items()})
    home_page = st.Page(home, title=t("Översikt"), url_path="hem", default=True)
    pages["oversikt"] = (HOME, home_page, home)
    pages["om-appen"] = (HOME, _about_page(), om_appen.render)
    to_home = partial(st.switch_page, home_page)
    pages["oversikt-adress"] = (HOME, st.Page(to_home, title=t("Översikt"), url_path="oversikt",
                                              visibility="hidden"), to_home)
    return pages


def _footer_links(selected: st.Page) -> None:
    """Rapportera fel, and by e-mail when the owner has set an address, as one text row."""
    links = [(t("Rapportera fel"), om_appen.ISSUES_URL)]
    email = report.mailto(selected.url_path or "oversikt")
    if email is not None:
        links.append((t("Rapportera fel via e-post"), email))
    new_tab = ' target="_blank" rel="noopener"'
    row = " · ".join(
        f'<a href="{escape(url)}"{new_tab if url.startswith("https:") else ""}>{escape(label)}</a>'
        for label, url in links)
    st.html(f'<p class="ra-footer-links">{row}</p>')


def build_navigation() -> st.Page:
    """Register all pages, draw the top bar and return the selected page."""
    pages = build_pages()
    st.session_state[RULES_PAGE_KEY] = pages["regelbibliotek"][1]
    sections: dict[str, list[st.Page]] = {HOME: [pages[path][1] for path in BAR]}
    for name in (LEARN, PRACTICE, PROGRESS):
        sections[t(name)] = []
    for path, (group, page, _) in pages.items():
        if path not in BAR:
            sections[t(group) if group else HOME].append(page)
    selected = st.navigation(sections, position="top")
    # Only the root address, opened as the first page of a session, is a landing
    st.session_state.setdefault(oversikt.LANDING_KEY, selected == pages["oversikt"][1])
    return selected


def render_footer(selected: st.Page) -> None:
    """The footer below every page: the language switch, Om appen and the report links."""
    with st.container(key="ra-footer", horizontal=True, vertical_alignment="center"):
        render_language_switch()
        st.page_link(_about_page())
        _footer_links(selected)

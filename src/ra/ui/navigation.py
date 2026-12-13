"""Grouped navigation (methodology section 2.8) and the sidebar links below it.

Page titles and group headers are translated on every run, so the menu
follows the language switch. URL paths are fixed ASCII and do not change
with the language.
"""

from collections.abc import Callable
from functools import partial

import streamlit as st

from ra.services import report
from ra.ui.i18n import t
from ra.ui.pages import (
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

LEARN = "Lär"
PRACTICE = "Praktik"
PROGRESS = "Min utveckling"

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
    "installningar": installningar.render,
}


def build_pages() -> dict[str, tuple[str, st.Page, Render]]:
    """Every page by url path: its section, the st.Page and the function that draws it."""
    pages: dict[str, tuple[str, st.Page, Render]] = {}
    linked: dict[str, Render] = {
        "lektioner": lambda: lektioner.render(pages["regelbibliotek"][1], pages["ovningar"][1]),
        "konteringsguide": lambda: konteringsguide.render(pages["lektioner"][1],
                                                          pages["regelbibliotek"][1]),
        "placeringstest": lambda: placeringstest.render(pages["lektioner"][1]),
    }
    for group, path, title in MENU:
        render = linked.get(path) or RENDERS[path]
        pages[path] = (group, st.Page(render, title=t(title), url_path=path), render)
    home = partial(oversikt.render, {path: entry[1] for path, entry in pages.items()})
    pages["oversikt"] = ("Hem", st.Page(home, title=t("Översikt"), url_path="oversikt",
                                        default=True), home)
    pages["om-appen"] = ("Hem", st.Page(om_appen.render, title=t("Om appen och integritet"),
                                        url_path="om-appen", visibility="hidden"),
                         om_appen.render)
    return pages


def build_navigation() -> st.Page:
    """Register all pages, draw the sidebar menu and return the selected page."""
    pages = build_pages()
    sections: dict[str, list[st.Page]] = {t("Hem"): []}
    for name in (LEARN, PRACTICE, PROGRESS):
        sections[t(name)] = []
    for group, page, _ in pages.values():
        sections[t(group)].append(page)
    selected = st.navigation(sections, expanded=True)
    about = pages["om-appen"][1]
    with st.sidebar:
        st.page_link(about, label=t("Om appen och integritet"))
        st.link_button(t("Rapportera fel"), om_appen.ISSUES_URL)
        email = report.mailto(selected.url_path or "oversikt")
        if email is not None:
            st.link_button(t("Rapportera fel via e-post"), email, icon=":material/mail:")
    return selected

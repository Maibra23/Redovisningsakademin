"""Översikt: the desk in the simulator as the only primary action, then the ways in. A new
learner sees three of them side by side; a returning learner sees the recommended next step
beside the desk and the ways as a row of links, then repetitions, svit, nivå and XP,
progress per module, the last 30 days of activity, the weakest skills with an action each
and Dagens utmaning as an optional row. A returning learner who opens the root address is
passed on to the desk; the link in the bar and a direct address show this page. Layout
only; every figure comes from services.profile and services.lessons.
"""

import uuid
from collections.abc import Mapping

import streamlit as st

from ra.services import learner, lessons, placement, practice, profile
from ra.services.lessons import ModuleView
from ra.services.views import ChallengeView, NextStep, NextStepView, OverviewView, SkillView
from ra.ui.components.activity import activity_heatmap
from ra.ui.components.exercise import exercise_body, forget_instance, stored_result
from ra.ui.components.progress import progress_bar, progress_bar_html
from ra.ui.i18n import get_lang, t
from ra.ui.labels import STATE_NAMES
from ra.ui.pages.lektioner import SELECTED_KEY as LESSON_KEY
from ra.ui.pages.ovningar import SKILL_KEY
from ra.ui.theme import hero_text, kpi_row, page_header, panel, section_heading

LANDING_KEY = "startadress"  # True until the root address has been shown once
CHALLENGE_KEY = "utmaning_aktuell"
CHALLENGE_CONTEXT = "utmaning"


def _go(page: st.Page, key: str | None = None, value: str | None = None) -> None:
    if key is not None:
        st.session_state[key] = value
    st.switch_page(page)


def _count(number: int, one: str, many: str) -> str:
    """Singular or plural; both forms are separate texts so each has its English."""
    return t(one, number) if number == 1 else t(many, number)


def _desk(pages: Mapping[str, st.Page], text: str) -> None:
    """The way to the desk, with the page's only primary button."""
    with panel("ra-hero", "stretch"):
        hero_text(t("Bokföringssimulatorn"), t("Skrivbordet"), text)
        if st.button(t("Till skrivbordet"), type="primary", key="till_skrivbordet"):
            _go(pages["simulator"])


def _way_in(title: str, text: str, target: st.Page, link_label: str) -> None:
    st.markdown(f"**{t(title)}**")
    st.write(t(text))
    st.page_link(target, label=t(link_label), icon=":material/arrow_forward:")


def _beginner(pages: Mapping[str, st.Page], modules: tuple[ModuleView, ...],
              start: tuple[str, str] | None) -> None:
    """The way in for a beginner: the placeringstest's lesson, or the first lesson."""
    if start is not None:
        st.markdown(f"**{t('Din startpunkt')}**")
        st.write(t("Placeringstestet föreslår att du börjar med lektionen {0}.", start[1]))
        if st.button(t("Öppna lektionen"), key="startpunkt_oppna"):
            _go(pages["lektioner"], LESSON_KEY, start[0])
        return
    first = modules[0].lessons[0] if modules and modules[0].lessons else None
    if first is None:
        _way_in("Jag är ny", "Börja med grunderna. Lektionerna förklarar varje moment med ett "
                "exempel.", pages["lektioner"], "Till lektionerna")
        return
    st.markdown(f"**{t('Jag är ny')}**")
    st.write(t("Lektionerna förklarar varje moment med ett exempel. Den första lektionen "
               "heter ”{0}”.", first.title))
    if st.button(t("Börja med första lektionen"), key="forsta_lektion"):
        _go(pages["lektioner"], LESSON_KEY, first.lesson_id)


def _welcome(pages: Mapping[str, st.Page], learner_id: uuid.UUID, lang: str) -> None:
    start = placement.start_lesson(learner_id, lang)
    _desk(pages, t("Bokför Nordviks dokument ett i taget och få en rättelselapp när något blir "
                   "fel. Är du ny på bokföring är det lättare att börja med en lektion."))
    section_heading(t("Andra vägar in"))
    beginner_col, experienced_col, unsure_col = st.columns(3)
    with beginner_col, panel("ra-panel-way-1", "stretch"):
        _beginner(pages, lessons.modules(learner_id, lang), start)
    with experienced_col, panel("ra-panel-way-2", "stretch"):
        _way_in("Jag har erfarenhet", "Gå direkt till övningarna och träna det du behöver.",
                pages["ovningar"], "Till övningarna")
    with unsure_col, panel("ra-panel-way-3", "stretch"):
        if start is None:
            _way_in("Osäker på var du ska börja?",
                    "Gör placeringstestet. Tio uppgifter visar vilken lektion du ska börja med.",
                    pages["placeringstest"], "Till placeringstestet")
        else:
            _way_in("Jag är ny",
                    "Börja med grunderna. Lektionerna förklarar varje moment med ett exempel.",
                    pages["lektioner"], "Till lektionerna")
    st.caption(t("Här ser du snart ditt nästa steg, dina repetitioner och hur det går. Allt "
                 "fylls i när du svarar på dina första övningar."))


def _lead(view: OverviewView, pages: Mapping[str, st.Page]) -> None:
    """A returning learner: the desk, the recommended next step beside it and the ways in."""
    desk_col, step_col = st.columns(2)
    with desk_col:
        _desk(pages, t("Bokför Nordviks dokument ett i taget och få en rättelselapp när något "
                       "blir fel."))
    with step_col:
        _next_step(view.next_step, view.due_count, pages)
    with st.container(horizontal=True, gap="medium", key="ra-ways"):
        for page, label in (("lektioner", "Till lektionerna"), ("ovningar", "Till övningarna"),
                            ("placeringstest", "Till placeringstestet")):
            st.page_link(pages[page], label=t(label), icon=":material/arrow_forward:")


def _next_step(step: NextStepView, due_count: int, pages: Mapping[str, st.Page]) -> None:
    """Fortsätt där du slutade: the recommended next step."""
    with panel("ra-panel-step", "stretch"):
        label = t("Fortsätt där du slutade")
        if step.kind is NextStep.REPETITION:
            hero_text(label, step.title,
                      t("Du har en färdighet att repetera i dag: {0}.", step.title)
                      if due_count == 1 else
                      t("Du har {0} färdigheter att repetera i dag. Börja med {1}.", due_count,
                        step.title))
            if st.button(t("Till repetitionen")):
                _go(pages["repetition"])
        elif step.kind is NextStep.SKILL:
            hero_text(label, step.title,
                      t("Din svagaste färdighet just nu är {0}. Öva på den med nya siffror.",
                        step.title))
            if st.button(t("Öva på {0}", step.title)):
                _go(pages["ovningar"], SKILL_KEY, step.target_id)
        elif step.kind is NextStep.LESSON:
            hero_text(label, step.title, t("Nästa lektion är {0}.", step.title))
            if st.button(t("Till lektionen")):
                _go(pages["lektioner"], LESSON_KEY, step.target_id)
        else:
            hero_text(label, t("Bokföringssimulatorn"),
                      t("Du har gått igenom lektionerna. Bokför en hel månad i simulatorn."))
            if st.button(t("Till simulatorn")):
                _go(pages["simulator"])


def _trend(view: OverviewView) -> str:
    """This week's right answers against last week's, with an arrow and in words, so the
    direction never rests on colour. Fewer answers is not an error, so there is no red."""
    change = view.right_this_week - view.right_last_week
    if change > 0:
        return t("▲ {0} fler än veckan innan", change)
    if change < 0:
        return t("▼ {0} färre än veckan innan", -change)
    return t("Lika många som veckan innan")


def _tiles(view: OverviewView) -> None:
    kpi_row((
        (t("Dagens repetition"), _count(view.due_count, "{0} färdighet", "{0} färdigheter"),
         "warning" if view.due_count else "default"),
        (t("Svit"), _count(view.streak, "{0} dag", "{0} dagar"), "default"),
        (t("Rätt svar, 7 dagar"), str(view.right_this_week), "default", _trend(view)),
        (t("Nivå"), t(view.level.name), "default", t("{0} XP", view.level.xp)),
    ))
    if view.level.next_needs_role:
        st.caption(t("Nästa nivå, {0}, kräver också att alla färdigheter för {1} är Kompetent.",
                     t(view.level.next_name), view.level.next_needs_role))
    elif view.level.next_name:
        st.caption(t("{0} XP kvar till nivån {1}. Längsta svit: {2}.", view.level.xp_to_next,
                     t(view.level.next_name),
                     _count(view.longest_streak, "{0} dag", "{0} dagar")))


def _modules(modules: tuple[ModuleView, ...]) -> None:
    section_heading(t("Moduler"))
    for module in modules:
        total = len(module.lessons)
        progress_bar(module.done_count, total, f"{module.module_id.upper()} {module.title}",
                     t("{0} av {1} lektioner klara", module.done_count, total))


def _weak_skill(skill: SkillView, practisable: bool, pages: Mapping[str, st.Page]) -> None:
    label = f"{skill.skill_id} {skill.name} · {t(STATE_NAMES[skill.state.value])}"
    bar_col, action_col = st.columns([5, 1], vertical_alignment="center")
    with bar_col:
        if skill.recent_percent is None:
            st.html(progress_bar_html(0, 100, label, t("Inga försök ännu")))
        else:
            st.html(progress_bar_html(skill.recent_percent, 100, label,
                                      t("{0} % rätt bland de senaste", skill.recent_percent)))
    if practisable:
        with action_col:
            if st.button(t("Öva"), key=f"oversikt_ova_{skill.skill_id}"):
                _go(pages["ovningar"], SKILL_KEY, skill.skill_id)


def _weakest(view: OverviewView, lang: str, pages: Mapping[str, st.Page]) -> None:
    section_heading(t("Svagaste färdigheterna"))
    if not view.weakest:
        st.caption(t("Inga färdigheter övade ännu."))
        return
    practisable = {choice.skill_id for choice in practice.available_skills(lang)}
    for skill in view.weakest:
        _weak_skill(skill, skill.skill_id in practisable, pages)


def _open_challenge(index: int | None) -> None:
    st.session_state[CHALLENGE_KEY] = index


def _leave_challenge_item(view: ChallengeView, index: int) -> None:
    item = view.items[index]
    forget_instance(item.exercise_id, item.seed)
    following = index + 1
    st.session_state[CHALLENGE_KEY] = following if following < len(view.items) else None


@st.fragment
def _challenge(learner_id: uuid.UUID, lang: str) -> None:
    """Dagens utmaning: optional, so its start button is secondary."""
    section_heading(t("Dagens utmaning"))
    view = profile.challenge(learner_id, lang)
    if not view.items:
        st.caption(t("Dagens utmaning kommer när övningarna är publicerade."))
        return
    st.caption(t("Fem uppgifter från olika färdigheter, samma för alla den {0}. {1} av {2} "
                 "gjorda, {3} rätt.", view.on, view.done, len(view.items), view.right))
    index = st.session_state.get(CHALLENGE_KEY)
    if index is None:
        first_open = next((i for i, item in enumerate(view.items) if item.right is None), None)
        if first_open is None:
            st.success(t("Du har gjort dagens utmaning. Kom tillbaka i morgon för fem nya."),
                       icon=":material/flag:")
            return
        st.button(t("Starta dagens utmaning") if view.done == 0 else t("Fortsätt utmaningen"),
                  on_click=_open_challenge, args=(first_open,))
        return
    item = view.items[index]
    exercise = practice.exercise_view(lang, item.exercise_id, item.seed)
    st.markdown(f"**{t('Uppgift {0} av {1}', index + 1, len(view.items))}: {item.skill_name}**")
    exercise_body(learner_id, exercise, lang, context=CHALLENGE_CONTEXT)
    if stored_result(exercise) is not None:
        last = index + 1 == len(view.items)
        st.button(t("Avsluta utmaningen") if last else t("Nästa uppgift"), type="primary",
                  key=f"utmaning_nasta_{index}", on_click=_leave_challenge_item,
                  args=(view, index))


def render(pages: Mapping[str, st.Page]) -> None:
    lang = get_lang()
    learner_id = learner.get_or_create()
    view = profile.overview(learner_id, lang)
    landing = st.session_state.get(LANDING_KEY, False)
    st.session_state[LANDING_KEY] = False
    if landing and view.has_history:
        st.switch_page(pages["simulator"])
    if not view.has_history:
        page_header(t("Översikt"), t("Välkommen till Redovisningsakademin"),
                    t("Öva svensk bokföring med BAS-kontoplanen och få veta exakt vad som blev "
                      "fel och varför."))
        _welcome(pages, learner_id, lang)
        _challenge(learner_id, lang)
        return
    page_header(t("Översikt"), t("Välkommen tillbaka"),
                t("Här ser du ditt nästa steg, dina repetitioner och hur det går."))
    _lead(view, pages)
    _tiles(view)
    modules_col, activity_col = st.columns([3, 2], gap="large")
    with modules_col:
        _modules(lessons.modules(learner_id, lang))
    with activity_col:
        section_heading(t("Aktivitet de senaste 30 dagarna"))
        activity_heatmap(view.activity)
    _weakest(view, lang, pages)
    _challenge(learner_id, lang)

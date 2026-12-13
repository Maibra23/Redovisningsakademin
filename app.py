"""Entry point for Redovisningsakademin: page config, sparkod, navigation, bookmark notice."""

import streamlit as st

from ra.services import learner
from ra.ui.components.bookmark import bookmark_notice
from ra.ui.i18n import render_language_switch
from ra.ui.navigation import build_navigation
from ra.ui.theme import apply_theme

APP_NAME = "Redovisningsakademin"

st.set_page_config(page_title=APP_NAME, layout="wide")
apply_theme()
learner_id = learner.get_or_create()
page = build_navigation(before_footer=render_language_switch)
bookmark_notice(learner_id)
page.run()

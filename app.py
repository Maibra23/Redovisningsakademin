"""Entry point for Redovisningsakademin: page config, sparkod, navigation, bookmark notice."""

import logging

import streamlit as st
from sqlalchemy.exc import OperationalError

from ra.services import learner
from ra.storage.db import DatabaseUrlError
from ra.ui.components.bookmark import bookmark_notice
from ra.ui.i18n import render_language_switch, t
from ra.ui.navigation import build_navigation
from ra.ui.theme import apply_theme

APP_NAME = "Redovisningsakademin"
# Shown instead of a stack trace when the database cannot be reached: every page
# needs the learner row, so nothing else can run.
DATABASE_DOWN = ("Appen kan inte nå sin databas just nu. Om Supabase-projektet är pausat "
                 "återställs det under Supabase, Project, Restore. Prova sedan igen.")

st.set_page_config(page_title=APP_NAME, layout="wide")
apply_theme()
try:
    learner_id = learner.get_or_create()
except DatabaseUrlError as error:
    logging.getLogger(__name__).error("Bad DATABASE_URL: %s", error)
    st.error(t("Databasadressen i appens secrets är ogiltig. {0}", error))
    st.stop()
except OperationalError as error:
    logging.getLogger(__name__).error("Database unreachable: %s", error)
    st.error(t(DATABASE_DOWN))
    st.stop()
page = build_navigation(before_footer=render_language_switch)
bookmark_notice(learner_id)
page.run()

"""Notice at the top of every page after the first answer: the progress lives in the
address, so the learner should bookmark it. Hidden for good with one button."""

import uuid

import streamlit as st

from ra.services import learner
from ra.ui.i18n import t
from ra.ui.theme import panel


def bookmark_notice(learner_id: uuid.UUID) -> None:
    if not learner.show_bookmark_notice(learner_id):
        return
    with panel("ra-panel-bookmark"):
        st.markdown(f":material/bookmark: **{t('Spara din progression')}**")
        st.write(t("Det du gör sparas i adressen till den här sidan. Spara sidan som bokmärke "
                   "nu, annars hittar du inte tillbaka till din progression. Länken finns också "
                   "under Inställningar."))
        if st.button(t("Jag har sparat länken"), key="bokmarke_dolj"):
            learner.hide_bookmark_notice(learner_id)
            st.rerun()

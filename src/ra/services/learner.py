"""Anonymous learner identified by a sparkod in the page address.

The sparkod is a random 128 bit code. Only its SHA 256 hash is stored, so
the database alone cannot be used to open anyone's progress.
"""

import hashlib
import re
import secrets
import uuid

import streamlit as st

from ra.storage import queries
from ra.storage.db import new_session

CODE_PARAM = "kod"
CODE_BYTES = 16  # 128 bits
CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{22}$")  # token_urlsafe(16) is 22 characters
SESSION_LEARNER_KEY = "learner_id"
SESSION_CODE_KEY = "sparkod"
BOOKMARK_SETTING = "bokmarke_dolt"


def hash_code(code: str) -> str:
    return hashlib.sha256(code.encode("ascii")).hexdigest()


def _code_from_address() -> str | None:
    code = st.query_params.get(CODE_PARAM)
    return code if code and CODE_PATTERN.fullmatch(code) else None


def _load_or_create(code: str | None) -> tuple[uuid.UUID, str]:
    """Learner for ``code``; a new code and learner when it is missing or unknown."""
    with new_session() as session, session.begin():
        if code is not None:
            learner = queries.find_learner_by_hash(session, hash_code(code))
            if learner is not None:
                queries.touch_learner(session, learner.id)
                return learner.id, code
        new_code = secrets.token_urlsafe(CODE_BYTES)
        learner = queries.create_learner(session, hash_code(new_code))
        return learner.id, new_code


def get_or_create() -> uuid.UUID:
    """Learner id for this visit; writes the sparkod into the address.

    The database is read once per browser session. Later reruns use the id
    kept in session state, and put the code back into the address if a page
    switch removed it. A different valid code in the address loads that learner.
    """
    address_code = _code_from_address()
    session_code = st.session_state.get(SESSION_CODE_KEY)
    if session_code is not None and address_code in (None, session_code):
        _write_code_to_address(session_code)
        return st.session_state[SESSION_LEARNER_KEY]
    learner_id, code = _load_or_create(address_code)
    st.session_state[SESSION_LEARNER_KEY] = learner_id
    st.session_state[SESSION_CODE_KEY] = code
    _write_code_to_address(code)
    return learner_id


def _write_code_to_address(code: str) -> None:
    if st.query_params.get(CODE_PARAM) != code:
        st.query_params[CODE_PARAM] = code


def current_code() -> str | None:
    """This browser session's sparkod, for the Inställningar page."""
    return st.session_state.get(SESSION_CODE_KEY)


def show_bookmark_notice(learner_id: uuid.UUID) -> bool:
    """True after the learner's first graded answer until they hide the notice.

    Every graded answer counts toward the svit, so a set ``last_active_on``
    means the learner has answered at least once.
    """
    with new_session() as session:
        learner = queries.get_learner(session, learner_id)
        return (learner is not None and learner.last_active_on is not None
                and not (learner.settings or {}).get(BOOKMARK_SETTING))


def hide_bookmark_notice(learner_id: uuid.UUID) -> None:
    with new_session() as session, session.begin():
        queries.save_setting(session, learner_id, BOOKMARK_SETTING, True)


def reset_simulator(learner_id: uuid.UUID) -> None:
    """Remove the learner's simulator verifikationer so the simulator starts over."""
    with new_session() as session, session.begin():
        queries.delete_sim_vouchers(session, learner_id)


def delete_all(learner_id: uuid.UUID) -> None:
    """Delete the learner and all progress; the next run creates a new learner."""
    with new_session() as session, session.begin():
        queries.delete_learner(session, learner_id)
    for key in (SESSION_LEARNER_KEY, SESSION_CODE_KEY):
        st.session_state.pop(key, None)
    st.query_params.pop(CODE_PARAM, None)

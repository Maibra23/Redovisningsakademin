"""DATABASE_URL: a real address passes, a pasted placeholder gives a readable error."""

import pytest

from ra.storage import db

REAL = ("postgresql://postgres.hcmosyxnbzhiebvwodkz:s3cret-pass@"
        "aws-1-eu-west-1.pooler.supabase.com:6543/postgres")


def test_a_real_supabase_address_passes(monkeypatch):
    monkeypatch.setenv(db.URL_KEY, REAL)
    assert db.database_url().startswith(db.POSTGRES_DRIVER_PREFIX)


def test_surrounding_spaces_are_ignored(monkeypatch):
    monkeypatch.setenv(db.URL_KEY, f"  {REAL}\n")
    assert db.database_url().endswith("/postgres")


@pytest.mark.parametrize("placeholder", [
    "postgresql+psycopg://...your existing value...",
    "postgresql+psycopg://postgres.<project-ref>:<password>@<region>.pooler.supabase.com:6543/postgres",
    "postgresql://postgres.abc:pw@.pooler.supabase.com:6543/postgres",
    "postgresql://aws-1-eu-west-1.pooler.supabase.com:6543/postgres",
    "not a url",
])
def test_a_placeholder_is_refused_with_a_readable_error(monkeypatch, placeholder):
    monkeypatch.setenv(db.URL_KEY, placeholder)
    with pytest.raises(db.DatabaseUrlError) as caught:
        db.database_url()
    assert db.URL_KEY in str(caught.value)


def test_the_error_never_shows_the_password():
    with pytest.raises(db.DatabaseUrlError) as caught:
        db.check_url("postgresql+psycopg://postgres.abc:topsecret@<region>.pooler.supabase.com/x")
    assert "topsecret" not in str(caught.value)


def test_no_address_means_the_local_sqlite_file(monkeypatch):
    monkeypatch.delenv(db.URL_KEY, raising=False)
    monkeypatch.setattr(db.st, "secrets", {})
    assert db.database_url().startswith("sqlite:///")

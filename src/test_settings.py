"""Tests for settings.py: the sample dates are committed constants, never read from .env.

Two people with different .env files who build the same commit must get the same
results. So the sample dates (every *_DATE) come only from src/settings.py, while
secrets and machine facts such as DATA_DIR may still come from .env.
"""

import pytest

import settings
from settings import config


def test_sample_dates_ignore_environment_variables(monkeypatch):
    """An END_DATE exported in the shell does not change the sample."""
    committed = settings.defaults["END_DATE"]
    monkeypatch.setenv("END_DATE", "2015-12-31")
    with pytest.warns(UserWarning, match="END_DATE"):
        assert config("END_DATE") == committed


def test_sample_dates_ignore_dotenv(monkeypatch):
    """A .env file that sets every sample date changes none of them.

    python-decouple reads .env through ``settings._config``; replacing it with a
    reader that finds a value for every name stands in for such a .env file.
    """

    def dotenv_with_every_name(name, default=None, cast=None):
        return "2015-12-31"

    monkeypatch.setattr(settings, "_config", dotenv_with_every_name)
    assert settings.COMMITTED_SETTINGS >= {"START_DATE", "END_DATE", "UPDATE_END_DATE"}
    for name in sorted(settings.COMMITTED_SETTINGS):
        with pytest.warns(UserWarning, match=name):
            assert config(name) == settings.defaults[name]


def test_sample_dates_ignore_command_line_flags(monkeypatch):
    """``--START_DATE=...`` on the command line does not change the sample either."""
    monkeypatch.setitem(settings.cli_vars, "START_DATE", "2000-01-01")
    with pytest.warns(UserWarning, match="START_DATE"):
        assert config("START_DATE") == settings.defaults["START_DATE"]


def test_machine_facts_still_come_from_the_environment(monkeypatch, tmp_path):
    """DATA_DIR is a machine fact: .env or the environment may move it."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    assert config("DATA_DIR") == tmp_path.resolve()

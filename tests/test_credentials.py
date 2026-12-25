"""Tests for where the myAir login is read from and how login.py saves it."""

import keyring
import pytest
from keyring.backends.fail import Keyring as NoKeyring

import credentials
import login


@pytest.fixture
def typed(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: "user@example.com")
    monkeypatch.setattr("getpass.getpass", lambda prompt: "p# w")
    monkeypatch.setattr("login.load_dotenv", lambda path: None)


def test_login_saves_to_password_store_and_remove_deletes_it(typed, capsys):
    assert login.main([]) == 0
    assert credentials.load() == ("user@example.com", "p# w")
    assert "p# w" not in capsys.readouterr().out

    assert login.main(["--remove"]) == 0
    with pytest.raises(credentials.CredentialsError, match="login.py"):
        credentials.load()


def test_environment_variables_take_priority(typed, monkeypatch, capsys):
    monkeypatch.setenv("MYAIR_USERNAME", "env@example.com")
    monkeypatch.setenv("MYAIR_PASSWORD", "env-pw")

    assert login.main([]) == 0

    assert credentials.load() == ("env@example.com", "env-pw")
    assert "take priority" in capsys.readouterr().out


def test_computer_without_a_password_store_is_pointed_to_env_file(typed, capsys):
    keyring.set_keyring(NoKeyring())

    assert login.main([]) == 1

    assert ".env" in capsys.readouterr().err
    with pytest.raises(credentials.CredentialsError, match=".env"):
        credentials.load()

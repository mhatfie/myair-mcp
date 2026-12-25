"""Where the myAir email and password come from.

The system password store (Keychain on macOS, Credential Manager on Windows,
Secret Service on Linux) is the normal place. MYAIR_USERNAME and MYAIR_PASSWORD
override it, for computers without a password store.
"""

import os

import keyring
from keyring.errors import KeyringError, PasswordDeleteError

SERVICE = "myair-mcp"
_KEYS = ("username", "password")


class CredentialsError(Exception):
    """Raised when there is no usable myAir login."""


def from_environment() -> tuple[str, str] | None:
    username = os.environ.get("MYAIR_USERNAME")
    password = os.environ.get("MYAIR_PASSWORD")
    return (username, password) if username and password else None


def load() -> tuple[str, str]:
    pair = from_environment()
    if pair:
        return pair
    try:
        username, password = (keyring.get_password(SERVICE, key) for key in _KEYS)
    except KeyringError as err:
        raise CredentialsError(
            "Could not read the system password store. Unlock it, or set "
            "MYAIR_USERNAME and MYAIR_PASSWORD in .env"
        ) from err
    if not username or not password:
        raise CredentialsError("No myAir login is saved. Run login.py in the myair-mcp folder")
    return username, password


def save(username: str, password: str) -> None:
    for key, value in zip(_KEYS, (username, password)):
        keyring.set_password(SERVICE, key, value)


def delete() -> None:
    for key in _KEYS:
        try:
            keyring.delete_password(SERVICE, key)
        except PasswordDeleteError:
            pass  # Nothing was saved under this key.

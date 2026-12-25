#!/usr/bin/env python3
"""Save the myAir login in the system password store, or remove it with --remove."""

import getpass
import sys
from pathlib import Path

from dotenv import load_dotenv
from keyring.errors import KeyringError

import credentials


def main(args: list[str]) -> int:
    if args not in ([], ["--remove"]):
        print("Usage: login.py [--remove]", file=sys.stderr)
        return 2
    try:
        if args:
            credentials.delete()
            print("Removed the saved myAir login.")
            return 0
        username = input("myAir email: ").strip()
        password = getpass.getpass("myAir password (nothing shows as you type): ")
        if not username or not password:
            print("Nothing saved: both the email and the password are needed.", file=sys.stderr)
            return 1
        credentials.save(username, password)
    except KeyringError as err:
        print(
            f"Could not use the system password store: {err}\n"
            "Put the login in a .env file instead (see the README).",
            file=sys.stderr,
        )
        return 1
    print("Saved in your system password store.")
    load_dotenv(Path(__file__).with_name(".env"))
    if credentials.from_environment():
        print(
            "Note: MYAIR_USERNAME and MYAIR_PASSWORD are also set, in .env or your "
            "environment, and they take priority. Remove them to use the saved login."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

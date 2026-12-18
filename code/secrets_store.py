"""Keep passwords and API keys in your computer's own safe, never in a file.

    python secrets_store.py set SMTP_PASSWORD      # asks for the value (hidden while you type)
    python secrets_store.py get SMTP_PASSWORD      # shows only the first and last 2 characters
    python secrets_store.py delete SMTP_PASSWORD
    python secrets_store.py --check                # where each known secret lives (no values shown)

Where they go: Windows Credential Manager on Windows, Keychain on macOS
(through the "keyring" package). The full value is never printed.

In code:  from secrets_store import get_secret;  key = get_secret("BREVO_API_KEY")
get_secret also accepts an environment variable of the same name, which is
handy on a server or in a scheduled cloud task where no keychain exists.
"""

from __future__ import annotations

import argparse
import getpass
import os

SERVICE = "csm-toolkit"  # the name the secrets are filed under in the keychain

# Secrets the adapters may ask for. Add yours here so --check lists them.
KNOWN_SECRETS = ["SMTP_PASSWORD", "HUBSPOT_TOKEN", "SALESFORCE_CLIENT_ID", "SALESFORCE_CLIENT_SECRET",
                 "BREVO_API_KEY", "MANDRILL_API_KEY", "MIXPANEL_SECRET", "POSTHOG_API_KEY"]


def _keyring():
    try:
        import keyring
        return keyring
    except ImportError:
        return None


def mask(value: str) -> str:
    """'abcd1234wxyz' -> 'ab********yz'. Short values are fully hidden."""
    if not value:
        return "(empty)"
    if len(value) < 8:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


def get_secret(name: str) -> str | None:
    """The secret from the keychain, else from an environment variable, else None."""
    kr = _keyring()
    if kr is not None:
        try:
            value = kr.get_password(SERVICE, name)
            if value:
                return value
        except Exception:  # no keychain backend on this machine
            pass
    return os.environ.get(name) or None


def set_secret(name: str, value: str) -> None:
    kr = _keyring()
    if kr is None:
        raise RuntimeError("The 'keyring' package is missing. Run: pip install -r requirements.txt")
    kr.set_password(SERVICE, name, value)


def delete_secret(name: str) -> bool:
    kr = _keyring()
    if kr is None:
        return False
    try:
        kr.delete_password(SERVICE, name)
        return True
    except Exception:
        return False


def check() -> int:
    """Say where each known secret lives. Never shows a value."""
    kr = _keyring()
    for name in KNOWN_SECRETS:
        where = []
        try:
            if kr is not None and kr.get_password(SERVICE, name):
                where.append("keychain")
        except Exception:
            pass
        if os.environ.get(name):
            where.append("environment variable")
        print(f"{name:<26} {' + '.join(where) if where else 'missing'}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Store and read secrets in the system keychain.")
    parser.add_argument("action", nargs="?", choices=["set", "get", "delete", "check"])
    parser.add_argument("name", nargs="?", help="e.g. SMTP_PASSWORD, HUBSPOT_TOKEN, BREVO_API_KEY")
    parser.add_argument("--check", action="store_true", help="list where each known secret lives")
    args = parser.parse_args(argv)
    if args.check or args.action == "check":
        return check()
    if not args.action or not args.name:
        parser.error("say what to do, e.g.: python secrets_store.py set SMTP_PASSWORD")
    if args.action == "set":
        value = getpass.getpass(f"Value for {args.name} (hidden): ").strip()
        if not value:
            print("Nothing typed: nothing saved.")
            return 1
        set_secret(args.name, value)
        ok = get_secret(args.name) == value
        print(f"{args.name}: saved ({mask(value)})." if ok else f"{args.name}: could NOT be read back. Check your keychain.")
        return 0 if ok else 1
    if args.action == "get":
        value = get_secret(args.name)
        print(f"{args.name}: {mask(value) if value else 'not found'}")
        return 0 if value else 1
    print(f"{args.name}: {'deleted' if delete_secret(args.name) else 'not found'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""
scripts/reset_password.py — local admin recovery for a forgotten password.

WHY THIS EXISTS (CLAUDE_V2.md Step 23 makes it mandatory, not optional):
the account is local-only and the password is properly hashed, which together
mean a forgotten password is UNRECOVERABLE by design. Without this script a
library employee who forgets their password is permanently locked out of their
own records. There is deliberately no in-app "forgot password" flow and no email
recovery — this script, run on the machine itself, IS the recovery path.

It does not reveal the old password (that is mathematically impossible with a
scrypt hash, which is exactly the point); it replaces it with a new one.

USAGE — run from the project root, on the machine that holds the database:

    python scripts/reset_password.py            # prompts for the new password
    python scripts/reset_password.py --show     # just print the account username

The new password is typed twice and never echoed to the terminal (getpass), and
is stored only as a fresh scrypt hash.
"""

from __future__ import annotations

import argparse
import sys
from getpass import getpass
from pathlib import Path

# This script lives in scripts/, so the project root is one directory up. Adding
# it to sys.path lets `import config` / `from core import ...` work no matter
# which directory the script is launched from (same approach as tests/conftest.py).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import config  # noqa: E402
from core import auth, database  # noqa: E402


def _print_account(account: dict) -> None:
    """Show the non-secret account details so the admin can confirm the target."""
    print(f"  Account username : {account['username']}")
    print(f"  Display name     : {account['display_name']}")
    print(f"  Created at       : {account['created_at']}")


def _prompt_new_password() -> str | None:
    """Ask for the new password twice (never echoed). None if the input is bad."""
    new = getpass("New password: ")
    if not auth.is_valid_password(new):
        print(f"\n✗ Password must be at least {auth.MIN_PASSWORD_LENGTH} characters.")
        return None
    if getpass("Confirm new password: ") != new:
        print("\n✗ The two passwords do not match. Nothing was changed.")
        return None
    return new


def main() -> int:
    """Reset the local account's password. Returns a process exit code."""
    parser = argparse.ArgumentParser(
        description="Reset the local account password for the library cataloging tool."
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Only display the account's username/display name, then exit.",
    )
    args = parser.parse_args()

    print(f"Database: {config.DB_PATH}")

    # Make sure the schema exists before reading (safe/idempotent on a fresh box).
    try:
        database.init_db()
        account = database.get_account()
    except database.DatabaseError as exc:
        print(f"\n✗ Could not open the database: {exc}")
        return 1

    # Nothing to reset if the device has never had its account created.
    if account is None:
        print(
            "\n✗ No account exists on this device yet.\n"
            "  Start the app (streamlit run app.py) — it will show the account-creation screen."
        )
        return 1

    print("\nAccount found:")
    _print_account(account)
    if args.show:
        return 0

    print("\nSet a new password for this account.")
    print("(The old password cannot be shown — it is stored only as a hash.)\n")

    new_password = _prompt_new_password()
    if new_password is None:
        return 1

    try:
        # set_password() skips the current-password check on purpose: this path is
        # for someone with physical access to the machine, who by definition
        # cannot supply the forgotten password.
        database.set_password(account["id"], new_password)
    except database.DatabaseError as exc:
        print(f"\n✗ Could not update the password: {exc}")
        return 1

    print("\n✓ Password updated. Sign in with the new password on the next launch.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

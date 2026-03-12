import time

from evoting.data.store import store
from evoting.ui.login_ui import show_login
from evoting.ui.admin_ui import admin_dashboard
from evoting.ui.voter_ui import voter_dashboard
from evoting.utils.console import THEME_LOGIN, RESET


def main() -> None:
    print(f"\n  {THEME_LOGIN}Loading E-Voting System...{RESET}")
    store.load()
    time.sleep(1)

    while True:
        user, role = show_login()
        if user is None:
            continue
        if role == "admin":
            admin_dashboard(user)
        elif role == "voter":
            voter_dashboard(user)


if __name__ == "__main__":
    main()
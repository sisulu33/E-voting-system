from __future__ import annotations

from evoting.data.store import store
from evoting.services.services import AuthService, VoterService
from evoting.utils.console import (
    clear_screen, pause, header, subheader, menu_item, prompt, masked_input,
    error, success, warning, info,
    THEME_LOGIN, THEME_ADMIN, THEME_VOTER,
    BOLD, DIM, RESET, BRIGHT_BLUE, BRIGHT_YELLOW,
)


def show_login() -> tuple[object, str] | tuple[None, None]:
    """
    Display the main login menu.
    Returns (user_object, role_string) on success, or (None, None) otherwise.
    """
    clear_screen()
    header("E-VOTING SYSTEM", THEME_LOGIN)
    print()
    menu_item(1, "Login as Admin",    THEME_LOGIN)
    menu_item(2, "Login as Voter",    THEME_LOGIN)
    menu_item(3, "Register as Voter", THEME_LOGIN)
    menu_item(4, "Exit",              THEME_LOGIN)
    print()
    choice = prompt("Enter choice: ")

    if choice == "1":
        return _admin_login()
    if choice == "2":
        return _voter_login()
    if choice == "3":
        _register_voter()
        return None, None
    if choice == "4":
        print()
        info("Goodbye!")
        store.save()
        raise SystemExit
    error("Invalid choice.")
    pause()
    return None, None


def _admin_login() -> tuple[object, str] | tuple[None, None]:
    clear_screen()
    header("ADMIN LOGIN", THEME_ADMIN)
    print()
    username = prompt("Username: ")
    password = masked_input("Password: ").strip()
    try:
        admin = AuthService.login_admin(username, password)
        print()
        success(f"Welcome, {admin.full_name}!")
        pause()
        return admin, "admin"
    except ValueError as exc:
        error(str(exc))
        pause()
        return None, None


def _voter_login() -> tuple[object, str] | tuple[None, None]:
    clear_screen()
    header("VOTER LOGIN", THEME_VOTER)
    print()
    voter_card = prompt("Voter Card Number: ")
    password   = masked_input("Password: ").strip()
    try:
        voter = AuthService.login_voter(voter_card, password)
        print()
        success(f"Welcome, {voter.full_name}!")
        pause()
        return voter, "voter"
    except PermissionError as exc:
        warning(str(exc).split("\n")[0])
        if "\n" in str(exc):
            info(str(exc).split("\n")[1].strip())
        pause()
        return None, None
    except ValueError as exc:
        error(str(exc))
        pause()
        return None, None


def _register_voter() -> None:
    clear_screen()
    header("VOTER REGISTRATION", THEME_VOTER)
    print()
    full_name  = prompt("Full Name: ")
    national_id = prompt("National ID Number: ")
    dob_str    = prompt("Date of Birth (YYYY-MM-DD): ")
    gender     = prompt("Gender (M/F/Other): ").upper()
    address    = prompt("Residential Address: ")
    phone      = prompt("Phone Number: ")
    email      = prompt("Email Address: ")
    password   = masked_input("Create Password: ").strip()
    confirm    = masked_input("Confirm Password: ").strip()

    if not store.voting_stations:
        error("No voting stations available. Contact admin.")
        pause()
        return

    subheader("Available Voting Stations", THEME_VOTER)
    for s in store.voting_stations.values():
        if s.is_active:
            print(f"    {BRIGHT_BLUE}{s.id}.{RESET} {s.name} {DIM}- {s.location}{RESET}")

    try:
        station_id = int(prompt("\nSelect your voting station ID: "))
    except ValueError:
        error("Invalid input.")
        pause()
        return

    try:
        voter = VoterService.register(
            full_name, national_id, dob_str, gender,
            address, phone, email, password, confirm, station_id,
        )
        print()
        success("Registration successful!")
        print(f"  {BOLD}Your Voter Card Number: {BRIGHT_YELLOW}{voter.voter_card_number}{RESET}")
        warning("IMPORTANT: Save this number! You need it to login.")
        info("Your registration is pending admin verification.")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()
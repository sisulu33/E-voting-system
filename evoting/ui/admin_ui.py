from __future__ import annotations

from evoting.data.store import store
from evoting.services.services import (
    AuditService, CandidateService, StationService, PositionService,
    PollService, VoterService, AdminService, ResultsService,
    MIN_CANDIDATE_AGE, MAX_CANDIDATE_AGE, REQUIRED_EDUCATION_LEVELS,
)
from evoting.models.models import Admin
from evoting.utils.console import (
    clear_screen, pause, header, subheader, table_header, table_divider,
    menu_item, status_badge, prompt, masked_input, error, success, warning, info,
    THEME_ADMIN, THEME_ADMIN_ACCENT, THEME_VOTER,
    BOLD, DIM, RESET, GREEN, YELLOW, RED, GRAY,
    BRIGHT_YELLOW, BRIGHT_GREEN, BLACK, BG_GREEN, ITALIC,
)


#  Dashboard 

def admin_dashboard(current_user: Admin) -> None:
    while True:
        clear_screen()
        header("ADMIN DASHBOARD", THEME_ADMIN)
        print(f"  {THEME_ADMIN}  ● {RESET}{BOLD}{current_user.full_name}{RESET}"
              f"  {DIM}│  Role: {current_user.role}{RESET}")

        subheader("Candidate Management", THEME_ADMIN_ACCENT)
        menu_item(1,  "Create Candidate",          THEME_ADMIN)
        menu_item(2,  "View All Candidates",        THEME_ADMIN)
        menu_item(3,  "Update Candidate",           THEME_ADMIN)
        menu_item(4,  "Delete Candidate",           THEME_ADMIN)
        menu_item(5,  "Search Candidates",          THEME_ADMIN)

        subheader("Voting Station Management", THEME_ADMIN_ACCENT)
        menu_item(6,  "Create Voting Station",      THEME_ADMIN)
        menu_item(7,  "View All Stations",          THEME_ADMIN)
        menu_item(8,  "Update Station",             THEME_ADMIN)
        menu_item(9,  "Delete Station",             THEME_ADMIN)

        subheader("Polls & Positions", THEME_ADMIN_ACCENT)
        menu_item(10, "Create Position",            THEME_ADMIN)
        menu_item(11, "View Positions",             THEME_ADMIN)
        menu_item(12, "Update Position",            THEME_ADMIN)
        menu_item(13, "Delete Position",            THEME_ADMIN)
        menu_item(14, "Create Poll",                THEME_ADMIN)
        menu_item(15, "View All Polls",             THEME_ADMIN)
        menu_item(16, "Update Poll",                THEME_ADMIN)
        menu_item(17, "Delete Poll",                THEME_ADMIN)
        menu_item(18, "Open/Close Poll",            THEME_ADMIN)
        menu_item(19, "Assign Candidates to Poll",  THEME_ADMIN)

        subheader("Voter Management", THEME_ADMIN_ACCENT)
        menu_item(20, "View All Voters",            THEME_ADMIN)
        menu_item(21, "Verify Voter",               THEME_ADMIN)
        menu_item(22, "Deactivate Voter",           THEME_ADMIN)
        menu_item(23, "Search Voters",              THEME_ADMIN)

        subheader("Admin Management", THEME_ADMIN_ACCENT)
        menu_item(24, "Create Admin Account",       THEME_ADMIN)
        menu_item(25, "View Admins",                THEME_ADMIN)
        menu_item(26, "Deactivate Admin",           THEME_ADMIN)

        subheader("Results & Reports", THEME_ADMIN_ACCENT)
        menu_item(27, "View Poll Results",          THEME_ADMIN)
        menu_item(28, "View Detailed Statistics",   THEME_ADMIN)
        menu_item(29, "View Audit Log",             THEME_ADMIN)
        menu_item(30, "Station-wise Results",       THEME_ADMIN)

        subheader("System", THEME_ADMIN_ACCENT)
        menu_item(31, "Save Data",                  THEME_ADMIN)
        menu_item(32, "Logout",                     THEME_ADMIN)
        print()

        choice = prompt("Enter choice: ")
        actions = {
            "1":  lambda: _create_candidate(current_user),
            "2":  _view_all_candidates,
            "3":  lambda: _update_candidate(current_user),
            "4":  lambda: _delete_candidate(current_user),
            "5":  _search_candidates,
            "6":  lambda: _create_station(current_user),
            "7":  _view_all_stations,
            "8":  lambda: _update_station(current_user),
            "9":  lambda: _delete_station(current_user),
            "10": lambda: _create_position(current_user),
            "11": _view_positions,
            "12": lambda: _update_position(current_user),
            "13": lambda: _delete_position(current_user),
            "14": lambda: _create_poll(current_user),
            "15": _view_all_polls,
            "16": lambda: _update_poll(current_user),
            "17": lambda: _delete_poll(current_user),
            "18": lambda: _open_close_poll(current_user),
            "19": lambda: _assign_candidates(current_user),
            "20": _view_all_voters,
            "21": lambda: _verify_voter(current_user),
            "22": lambda: _deactivate_voter(current_user),
            "23": _search_voters,
            "24": lambda: _create_admin(current_user),
            "25": _view_admins,
            "26": lambda: _deactivate_admin(current_user),
            "27": _view_poll_results,
            "28": _view_detailed_statistics,
            "29": _view_audit_log,
            "30": _station_wise_results,
            "31": lambda: (store.save(), pause()),
            "32": lambda: None,  # handled below
        }

        if choice == "32":
            AuditService.log("LOGOUT", current_user.username, "Admin logged out")
            store.save()
            break
        elif choice in actions:
            actions[choice]()
        else:
            error("Invalid choice.")
            pause()


# Candidate screens 

def _create_candidate(current_user: Admin) -> None:
    clear_screen()
    header("CREATE NEW CANDIDATE", THEME_ADMIN)
    print()
    full_name  = prompt("Full Name: ")
    national_id = prompt("National ID: ")
    dob_str    = prompt("Date of Birth (YYYY-MM-DD): ")
    gender     = prompt("Gender (M/F/Other): ").upper()

    subheader("Education Levels", THEME_ADMIN_ACCENT)
    for i, level in enumerate(REQUIRED_EDUCATION_LEVELS, 1):
        print(f"    {THEME_ADMIN}{i}.{RESET} {level}")
    try:
        edu_choice = int(prompt("Select education level: "))
        if edu_choice < 1 or edu_choice > len(REQUIRED_EDUCATION_LEVELS):
            error("Invalid choice."); pause(); return
        education = REQUIRED_EDUCATION_LEVELS[edu_choice - 1]
    except ValueError:
        error("Invalid input."); pause(); return

    party             = prompt("Political Party/Affiliation: ")
    manifesto         = prompt("Brief Manifesto/Bio: ")
    address           = prompt("Address: ")
    phone             = prompt("Phone: ")
    email             = prompt("Email: ")
    criminal_record   = prompt("Has Criminal Record? (yes/no): ").lower() == "yes"
    try:
        years_exp = int(prompt("Years of Public Service/Political Experience: "))
    except ValueError:
        years_exp = 0

    try:
        candidate = CandidateService.create(
            full_name, national_id, dob_str, gender, education,
            party, manifesto, address, phone, email,
            years_exp, criminal_record, current_user.username,
        )
        print()
        success(f"Candidate '{candidate.full_name}' created successfully! ID: {candidate.id}")
        store.save()
    except (ValueError, KeyError) as exc:
        error(str(exc))
    pause()


def _view_all_candidates() -> None:
    clear_screen()
    header("ALL CANDIDATES", THEME_ADMIN)
    if not store.candidates:
        print(); info("No candidates found."); pause(); return
    print()
    table_header(
        f"{'ID':<5} {'Name':<25} {'Party':<20} {'Age':<5} {'Education':<20} {'Status':<10}",
        THEME_ADMIN,
    )
    table_divider(85, THEME_ADMIN)
    for c in store.candidates.values():
        status = status_badge("Active", True) if c.is_active else status_badge("Inactive", False)
        print(f"  {c.id:<5} {c.full_name:<25} {c.party:<20} {c.age:<5} {c.education:<20} {status}")
    print(f"\n  {DIM}Total Candidates: {len(store.candidates)}{RESET}")
    pause()


def _update_candidate(current_user: Admin) -> None:
    clear_screen()
    header("UPDATE CANDIDATE", THEME_ADMIN)
    if not store.candidates:
        print(); info("No candidates found."); pause(); return
    print()
    for c in store.candidates.values():
        print(f"  {THEME_ADMIN}{c.id}.{RESET} {c.full_name} {DIM}({c.party}){RESET}")
    try:
        cid = int(prompt("\nEnter Candidate ID to update: "))
    except ValueError:
        error("Invalid input."); pause(); return

    c = store.candidates.get(cid)
    if not c:
        error("Candidate not found."); pause(); return

    print(f"\n  {BOLD}Updating: {c.full_name}{RESET}")
    info("Press Enter to keep current value\n")
    updates = {}
    for field, label in [
        ("full_name",        f"Full Name [{c.full_name}]"),
        ("party",            f"Party [{c.party}]"),
        ("manifesto",        f"Manifesto [{c.manifesto[:50]}...]"),
        ("phone",            f"Phone [{c.phone}]"),
        ("email",            f"Email [{c.email}]"),
        ("address",          f"Address [{c.address}]"),
        ("years_experience", f"Years Experience [{c.years_experience}]"),
    ]:
        val = prompt(f"{label}: ")
        if val:
            updates[field] = val

    try:
        CandidateService.update(cid, current_user.username, **updates)
        print(); success(f"Candidate '{c.full_name}' updated successfully!")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _delete_candidate(current_user: Admin) -> None:
    clear_screen()
    header("DELETE CANDIDATE", THEME_ADMIN)
    if not store.candidates:
        print(); info("No candidates found."); pause(); return
    print()
    for c in store.candidates.values():
        badge = status_badge("Active", True) if c.is_active else status_badge("Inactive", False)
        print(f"  {THEME_ADMIN}{c.id}.{RESET} {c.full_name} {DIM}({c.party}){RESET} {badge}")
    try:
        cid = int(prompt("\nEnter Candidate ID to delete: "))
    except ValueError:
        error("Invalid input."); pause(); return

    c = store.candidates.get(cid)
    if not c:
        error("Candidate not found."); pause(); return

    confirm = prompt(f"Are you sure you want to delete '{c.full_name}'? (yes/no): ").lower()
    if confirm == "yes":
        try:
            name = CandidateService.delete(cid, current_user.username)
            print(); success(f"Candidate '{name}' has been deactivated.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    else:
        info("Deletion cancelled.")
    pause()


def _search_candidates() -> None:
    clear_screen()
    header("SEARCH CANDIDATES", THEME_ADMIN)
    subheader("Search by", THEME_ADMIN_ACCENT)
    menu_item(1, "Name",            THEME_ADMIN)
    menu_item(2, "Party",           THEME_ADMIN)
    menu_item(3, "Education Level", THEME_ADMIN)
    menu_item(4, "Age Range",       THEME_ADMIN)
    choice = prompt("\nChoice: ")

    results = []
    if choice == "1":
        term    = prompt("Enter name to search: ")
        results = CandidateService.search("name", term)
    elif choice == "2":
        term    = prompt("Enter party name: ")
        results = CandidateService.search("party", term)
    elif choice == "3":
        subheader("Education Levels", THEME_ADMIN_ACCENT)
        for i, level in enumerate(REQUIRED_EDUCATION_LEVELS, 1):
            print(f"    {THEME_ADMIN}{i}.{RESET} {level}")
        try:
            edu_choice = int(prompt("Select: "))
            edu        = REQUIRED_EDUCATION_LEVELS[edu_choice - 1]
            results    = CandidateService.search("education", edu)
        except (ValueError, IndexError):
            error("Invalid choice."); pause(); return
    elif choice == "4":
        try:
            min_age = int(prompt("Min age: "))
            max_age = int(prompt("Max age: "))
            results = CandidateService.search("age_range", f"{min_age},{max_age}")
        except ValueError:
            error("Invalid input."); pause(); return
    else:
        error("Invalid choice."); pause(); return

    if not results:
        print(); info("No candidates found matching your criteria.")
    else:
        print(f"\n  {BOLD}Found {len(results)} candidate(s):{RESET}")
        table_header(
            f"{'ID':<5} {'Name':<25} {'Party':<20} {'Age':<5} {'Education':<20}",
            THEME_ADMIN,
        )
        table_divider(75, THEME_ADMIN)
        for c in results:
            print(f"  {c.id:<5} {c.full_name:<25} {c.party:<20} {c.age:<5} {c.education:<20}")
    pause()


#  Station screens 

def _create_station(current_user: Admin) -> None:
    clear_screen()
    header("CREATE VOTING STATION", THEME_ADMIN)
    print()
    name     = prompt("Station Name: ")
    location = prompt("Location/Address: ")
    region   = prompt("Region/District: ")
    try:
        capacity = int(prompt("Voter Capacity: "))
    except ValueError:
        error("Invalid capacity."); pause(); return
    supervisor   = prompt("Station Supervisor Name: ")
    contact      = prompt("Contact Phone: ")
    opening_time = prompt("Opening Time (e.g. 08:00): ")
    closing_time = prompt("Closing Time (e.g. 17:00): ")

    try:
        station = StationService.create(
            name, location, region, capacity,
            supervisor, contact, opening_time, closing_time,
            current_user.username,
        )
        print(); success(f"Voting Station '{station.name}' created! ID: {station.id}")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _view_all_stations() -> None:
    clear_screen()
    header("ALL VOTING STATIONS", THEME_ADMIN)
    if not store.voting_stations:
        print(); info("No voting stations found."); pause(); return
    print()
    table_header(
        f"{'ID':<5} {'Name':<25} {'Location':<25} {'Region':<15} "
        f"{'Cap.':<8} {'Reg.':<8} {'Status':<10}",
        THEME_ADMIN,
    )
    table_divider(96, THEME_ADMIN)
    for s in store.voting_stations.values():
        reg_count = StationService.registered_count(s.id)
        badge     = status_badge("Active", True) if s.is_active else status_badge("Inactive", False)
        print(
            f"  {s.id:<5} {s.name:<25} {s.location:<25} "
            f"{s.region:<15} {s.capacity:<8} {reg_count:<8} {badge}"
        )
    print(f"\n  {DIM}Total Stations: {len(store.voting_stations)}{RESET}")
    pause()


def _update_station(current_user: Admin) -> None:
    clear_screen()
    header("UPDATE VOTING STATION", THEME_ADMIN)
    if not store.voting_stations:
        print(); info("No stations found."); pause(); return
    print()
    for s in store.voting_stations.values():
        print(f"  {THEME_ADMIN}{s.id}.{RESET} {s.name} {DIM}- {s.location}{RESET}")
    try:
        sid = int(prompt("\nEnter Station ID to update: "))
    except ValueError:
        error("Invalid input."); pause(); return

    s = store.voting_stations.get(sid)
    if not s:
        error("Station not found."); pause(); return

    print(f"\n  {BOLD}Updating: {s.name}{RESET}")
    info("Press Enter to keep current value\n")
    updates = {}
    for field, label in [
        ("name",       f"Name [{s.name}]"),
        ("location",   f"Location [{s.location}]"),
        ("region",     f"Region [{s.region}]"),
        ("capacity",   f"Capacity [{s.capacity}]"),
        ("supervisor", f"Supervisor [{s.supervisor}]"),
        ("contact",    f"Contact [{s.contact}]"),
    ]:
        val = prompt(f"{label}: ")
        if val:
            updates[field] = val

    try:
        StationService.update(sid, current_user.username, **updates)
        print(); success(f"Station '{s.name}' updated successfully!")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _delete_station(current_user: Admin) -> None:
    clear_screen()
    header("DELETE VOTING STATION", THEME_ADMIN)
    if not store.voting_stations:
        print(); info("No stations found."); pause(); return
    print()
    for s in store.voting_stations.values():
        badge = status_badge("Active", True) if s.is_active else status_badge("Inactive", False)
        print(f"  {THEME_ADMIN}{s.id}.{RESET} {s.name} {DIM}({s.location}){RESET} {badge}")
    try:
        sid = int(prompt("\nEnter Station ID to delete: "))
    except ValueError:
        error("Invalid input."); pause(); return

    s = store.voting_stations.get(sid)
    if not s:
        error("Station not found."); pause(); return

    voter_count = StationService.registered_count(sid)
    if voter_count > 0:
        warning(f"{voter_count} voters are registered at this station.")
        if prompt("Proceed with deactivation? (yes/no): ").lower() != "yes":
            info("Cancelled."); pause(); return

    if prompt(f"Confirm deactivation of '{s.name}'? (yes/no): ").lower() == "yes":
        try:
            name, _ = StationService.delete(sid, current_user.username)
            print(); success(f"Station '{name}' deactivated.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    else:
        info("Cancelled.")
    pause()


#  Position screens 

def _create_position(current_user: Admin) -> None:
    clear_screen()
    header("CREATE POSITION", THEME_ADMIN)
    print()
    title       = prompt("Position Title (e.g. President, Governor, Senator): ")
    description = prompt("Description: ")
    level       = prompt("Level (National/Regional/Local): ")
    try:
        max_winners = int(prompt("Number of winners/seats: "))
    except ValueError:
        error("Invalid number."); pause(); return
    min_age_raw  = prompt(f"Minimum candidate age [{MIN_CANDIDATE_AGE}]: ")
    min_cand_age = int(min_age_raw) if min_age_raw.isdigit() else MIN_CANDIDATE_AGE

    try:
        position = PositionService.create(
            title, description, level, max_winners, min_cand_age,
            current_user.username,
        )
        print(); success(f"Position '{position.title}' created! ID: {position.id}")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _view_positions() -> None:
    clear_screen()
    header("ALL POSITIONS", THEME_ADMIN)
    if not store.positions:
        print(); info("No positions found."); pause(); return
    print()
    table_header(
        f"{'ID':<5} {'Title':<25} {'Level':<12} {'Seats':<8} {'Min Age':<10} {'Status':<10}",
        THEME_ADMIN,
    )
    table_divider(70, THEME_ADMIN)
    for p in store.positions.values():
        badge = status_badge("Active", True) if p.is_active else status_badge("Inactive", False)
        print(
            f"  {p.id:<5} {p.title:<25} {p.level:<12} "
            f"{p.max_winners:<8} {p.min_candidate_age:<10} {badge}"
        )
    print(f"\n  {DIM}Total Positions: {len(store.positions)}{RESET}")
    pause()


def _update_position(current_user: Admin) -> None:
    clear_screen()
    header("UPDATE POSITION", THEME_ADMIN)
    if not store.positions:
        print(); info("No positions found."); pause(); return
    print()
    for p in store.positions.values():
        print(f"  {THEME_ADMIN}{p.id}.{RESET} {p.title} {DIM}({p.level}){RESET}")
    try:
        pid = int(prompt("\nEnter Position ID to update: "))
    except ValueError:
        error("Invalid input."); pause(); return

    p = store.positions.get(pid)
    if not p:
        error("Position not found."); pause(); return

    print(f"\n  {BOLD}Updating: {p.title}{RESET}")
    info("Press Enter to keep current value\n")
    updates = {}
    for field, label in [
        ("title",       f"Title [{p.title}]"),
        ("description", f"Description [{p.description[:50]}]"),
        ("level",       f"Level [{p.level}]"),
        ("max_winners", f"Seats [{p.max_winners}]"),
    ]:
        val = prompt(f"{label}: ")
        if val:
            updates[field] = val

    try:
        PositionService.update(pid, current_user.username, **updates)
        print(); success("Position updated!")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _delete_position(current_user: Admin) -> None:
    clear_screen()
    header("DELETE POSITION", THEME_ADMIN)
    if not store.positions:
        print(); info("No positions found."); pause(); return
    print()
    for p in store.positions.values():
        print(f"  {THEME_ADMIN}{p.id}.{RESET} {p.title} {DIM}({p.level}){RESET}")
    try:
        pid = int(prompt("\nEnter Position ID to delete: "))
    except ValueError:
        error("Invalid input."); pause(); return

    if prompt(f"Confirm deactivation of '{store.positions[pid].title}'? (yes/no): ").lower() == "yes":
        try:
            title = PositionService.delete(pid, current_user.username)
            print(); success(f"Position '{title}' deactivated.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    pause()


#  Poll screens 

def _create_poll(current_user: Admin) -> None:
    clear_screen()
    header("CREATE POLL / ELECTION", THEME_ADMIN)
    print()
    title         = prompt("Poll/Election Title: ")
    description   = prompt("Description: ")
    election_type = prompt("Election Type (General/Primary/By-election/Referendum): ")
    start_date    = prompt("Start Date (YYYY-MM-DD): ")
    end_date      = prompt("End Date (YYYY-MM-DD): ")

    if not store.positions:
        error("No positions available. Create positions first."); pause(); return

    subheader("Available Positions", THEME_ADMIN_ACCENT)
    active_positions = {pid: p for pid, p in store.positions.items() if p.is_active}
    if not active_positions:
        error("No active positions."); pause(); return
    for p in active_positions.values():
        print(f"    {THEME_ADMIN}{p.id}.{RESET} {p.title} "
              f"{DIM}({p.level}) - {p.max_winners} seat(s){RESET}")

    try:
        selected_position_ids = [
            int(x.strip())
            for x in prompt("\nEnter Position IDs (comma-separated): ").split(",")
        ]
    except ValueError:
        error("Invalid input."); pause(); return

    if not store.voting_stations:
        error("No voting stations. Create stations first."); pause(); return

    subheader("Available Voting Stations", THEME_ADMIN_ACCENT)
    active_stations = {sid: s for sid, s in store.voting_stations.items() if s.is_active}
    for s in active_stations.values():
        print(f"    {THEME_ADMIN}{s.id}.{RESET} {s.name} {DIM}({s.location}){RESET}")

    if prompt("\nUse all active stations? (yes/no): ").lower() == "yes":
        selected_station_ids = list(active_stations.keys())
    else:
        try:
            selected_station_ids = [
                int(x.strip())
                for x in prompt("Enter Station IDs (comma-separated): ").split(",")
            ]
        except ValueError:
            error("Invalid input."); pause(); return

    try:
        poll = PollService.create(
            title, description, election_type, start_date, end_date,
            selected_position_ids, selected_station_ids, current_user.username,
        )
        print(); success(f"Poll '{poll.title}' created! ID: {poll.id}")
        warning("Status: DRAFT - Assign candidates and then open the poll.")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _view_all_polls() -> None:
    clear_screen()
    header("ALL POLLS / ELECTIONS", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    for poll in store.polls.values():
        sc = GREEN if poll.status == "open" else (YELLOW if poll.status == "draft" else RED)
        print(f"\n  {BOLD}{THEME_ADMIN}Poll #{poll.id}: {poll.title}{RESET}")
        print(f"  {DIM}Type:{RESET} {poll.election_type}  "
              f"{DIM}│  Status:{RESET} {sc}{BOLD}{poll.status.upper()}{RESET}")
        print(f"  {DIM}Period:{RESET} {poll.start_date} to {poll.end_date}  "
              f"{DIM}│  Votes:{RESET} {poll.total_votes_cast}")
        for pos in poll.positions:
            cand_names = [
                store.candidates[cid].full_name
                for cid in pos["candidate_ids"]
                if cid in store.candidates
            ]
            cand_display = (
                ", ".join(cand_names) if cand_names
                else f"{DIM}None assigned{RESET}"
            )
            print(f"    {THEME_ADMIN_ACCENT}▸{RESET} {pos['position_title']}: {cand_display}")
    print(f"\n  {DIM}Total Polls: {len(store.polls)}{RESET}")
    pause()


def _update_poll(current_user: Admin) -> None:
    clear_screen()
    header("UPDATE POLL", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    print()
    for poll in store.polls.values():
        sc = GREEN if poll.status == "open" else (YELLOW if poll.status == "draft" else RED)
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title} {sc}({poll.status}){RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID to update: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return

    print(f"\n  {BOLD}Updating: {poll.title}{RESET}")
    info("Press Enter to keep current value\n")
    updates = {}
    for field, label in [
        ("title",         f"Title [{poll.title}]"),
        ("description",   f"Description [{poll.description[:50]}]"),
        ("election_type", f"Election Type [{poll.election_type}]"),
        ("start_date",    f"Start Date [{poll.start_date}]"),
        ("end_date",      f"End Date [{poll.end_date}]"),
    ]:
        val = prompt(f"{label}: ")
        if val:
            updates[field] = val

    try:
        PollService.update(pid, current_user.username, **updates)
        print(); success("Poll updated!")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _delete_poll(current_user: Admin) -> None:
    clear_screen()
    header("DELETE POLL", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    print()
    for poll in store.polls.values():
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title} {DIM}({poll.status}){RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID to delete: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return

    if poll.total_votes_cast > 0:
        warning(f"This poll has {poll.total_votes_cast} votes recorded.")

    if prompt(f"Confirm deletion of '{poll.title}'? (yes/no): ").lower() == "yes":
        try:
            title = PollService.delete(pid, current_user.username)
            print(); success(f"Poll '{title}' deleted.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    pause()


def _open_close_poll(current_user: Admin) -> None:
    clear_screen()
    header("OPEN / CLOSE POLL", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    print()
    for poll in store.polls.values():
        sc = GREEN if poll.status == "open" else (YELLOW if poll.status == "draft" else RED)
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title}  {sc}{BOLD}{poll.status.upper()}{RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return

    if poll.status == "draft":
        if prompt(f"Open poll '{poll.title}'? Voting will begin. (yes/no): ").lower() == "yes":
            try:
                PollService.open_poll(pid, current_user.username)
                print(); success(f"Poll '{poll.title}' is now OPEN for voting!")
                store.save()
            except ValueError as exc:
                error(str(exc))
    elif poll.status == "open":
        if prompt(f"Close poll '{poll.title}'? No more votes accepted. (yes/no): ").lower() == "yes":
            PollService.close_poll(pid, current_user.username)
            print(); success(f"Poll '{poll.title}' is now CLOSED.")
            store.save()
    elif poll.status == "closed":
        info("This poll is already closed.")
        if prompt("Reopen it? (yes/no): ").lower() == "yes":
            PollService.reopen_poll(pid, current_user.username)
            print(); success("Poll reopened!")
            store.save()
    pause()


def _assign_candidates(current_user: Admin) -> None:
    clear_screen()
    header("ASSIGN CANDIDATES TO POLL", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    if not store.candidates:
        print(); info("No candidates found."); pause(); return
    print()
    for poll in store.polls.values():
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title} {DIM}({poll.status}){RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return
    if poll.status == "open":
        error("Cannot modify candidates of an open poll."); pause(); return

    for i, pos in enumerate(poll.positions):
        subheader(f"Position: {pos['position_title']}", THEME_ADMIN_ACCENT)
        current_cands = [
            f"{cid}: {store.candidates[cid].full_name}"
            for cid in pos["candidate_ids"]
            if cid in store.candidates
        ]
        if current_cands:
            print(f"  {DIM}Current:{RESET} {', '.join(current_cands)}")
        else:
            info("No candidates assigned yet.")

        min_age = store.positions.get(
            pos["position_id"], type("_", (), {"min_candidate_age": 25})()
        ).min_candidate_age

        eligible = {
            cid: c for cid, c in store.candidates.items()
            if c.is_active and c.is_approved and c.age >= min_age
        }
        if not eligible:
            info("No eligible candidates found."); continue

        subheader("Available Candidates", THEME_ADMIN)
        for cid, c in eligible.items():
            marker = f" {GREEN}[ASSIGNED]{RESET}" if cid in pos["candidate_ids"] else ""
            print(
                f"    {THEME_ADMIN}{c.id}.{RESET} {c.full_name} "
                f"{DIM}({c.party}) - Age: {c.age}, Edu: {c.education}{RESET}{marker}"
            )

        if prompt(f"\nModify candidates for {pos['position_title']}? (yes/no): ").lower() == "yes":
            try:
                new_ids = [
                    int(x.strip())
                    for x in prompt("Enter Candidate IDs (comma-separated): ").split(",")
                ]
                count = PollService.assign_candidates(pid, i, new_ids, current_user.username)
                success(f"{count} candidate(s) assigned.")
            except ValueError:
                error("Invalid input. Skipping this position.")

    store.save()
    pause()


#  Voter management screens 

def _view_all_voters() -> None:
    clear_screen()
    header("ALL REGISTERED VOTERS", THEME_ADMIN)
    if not store.voters:
        print(); info("No voters registered."); pause(); return
    print()
    table_header(
        f"{'ID':<5} {'Name':<25} {'Card Number':<15} {'Stn':<6} {'Verified':<10} {'Active':<8}",
        THEME_ADMIN,
    )
    table_divider(70, THEME_ADMIN)
    for v in store.voters.values():
        verified = status_badge("Yes", True) if v.is_verified else status_badge("No", False)
        active   = status_badge("Yes", True) if v.is_active   else status_badge("No", False)
        print(
            f"  {v.id:<5} {v.full_name:<25} {v.voter_card_number:<15} "
            f"{v.station_id:<6} {verified:<19} {active}"
        )
    verified_count   = sum(1 for v in store.voters.values() if v.is_verified)
    unverified_count = sum(1 for v in store.voters.values() if not v.is_verified)
    print(
        f"\n  {DIM}Total: {len(store.voters)}  │  "
        f"Verified: {verified_count}  │  Unverified: {unverified_count}{RESET}"
    )
    pause()


def _verify_voter(current_user: Admin) -> None:
    clear_screen()
    header("VERIFY VOTER", THEME_ADMIN)
    unverified = {vid: v for vid, v in store.voters.items() if not v.is_verified}
    if not unverified:
        print(); info("No unverified voters."); pause(); return

    subheader("Unverified Voters", THEME_ADMIN_ACCENT)
    for v in unverified.values():
        print(f"  {THEME_ADMIN}{v.id}.{RESET} {v.full_name} "
              f"{DIM}│ NID: {v.national_id} │ Card: {v.voter_card_number}{RESET}")
    print()
    menu_item(1, "Verify a single voter",    THEME_ADMIN)
    menu_item(2, "Verify all pending voters", THEME_ADMIN)
    choice = prompt("\nChoice: ")

    if choice == "1":
        try:
            vid = int(prompt("Enter Voter ID: "))
        except ValueError:
            error("Invalid input."); pause(); return
        if store.voters.get(vid) and store.voters[vid].is_verified:
            info("Already verified."); pause(); return
        try:
            name = VoterService.verify(vid, current_user.username)
            print(); success(f"Voter '{name}' verified!")
            store.save()
        except ValueError as exc:
            error(str(exc))
    elif choice == "2":
        count = VoterService.verify_all_pending(current_user.username)
        print(); success(f"{count} voters verified!")
        store.save()
    pause()


def _deactivate_voter(current_user: Admin) -> None:
    clear_screen()
    header("DEACTIVATE VOTER", THEME_ADMIN)
    if not store.voters:
        print(); info("No voters found."); pause(); return
    print()
    try:
        vid = int(prompt("Enter Voter ID to deactivate: "))
    except ValueError:
        error("Invalid input."); pause(); return

    voter = store.voters.get(vid)
    if not voter:
        error("Voter not found."); pause(); return

    if prompt(f"Deactivate '{voter.full_name}'? (yes/no): ").lower() == "yes":
        try:
            VoterService.deactivate(vid, current_user.username)
            print(); success("Voter deactivated.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    pause()


def _search_voters() -> None:
    clear_screen()
    header("SEARCH VOTERS", THEME_ADMIN)
    subheader("Search by", THEME_ADMIN_ACCENT)
    menu_item(1, "Name",              THEME_ADMIN)
    menu_item(2, "Voter Card Number", THEME_ADMIN)
    menu_item(3, "National ID",       THEME_ADMIN)
    menu_item(4, "Station",           THEME_ADMIN)
    choice = prompt("\nChoice: ")

    results = []
    if choice == "1":
        results = VoterService.search("name",       prompt("Name: "))
    elif choice == "2":
        results = VoterService.search("card",       prompt("Card Number: "))
    elif choice == "3":
        results = VoterService.search("national_id", prompt("National ID: "))
    elif choice == "4":
        try:
            results = VoterService.search("station", prompt("Station ID: "))
        except ValueError:
            error("Invalid input."); pause(); return
    else:
        error("Invalid choice."); pause(); return

    if not results:
        print(); info("No voters found.")
    else:
        print(f"\n  {BOLD}Found {len(results)} voter(s):{RESET}")
        for v in results:
            badge = (
                status_badge("Verified", True) if v.is_verified
                else status_badge("Unverified", False)
            )
            print(
                f"  {THEME_ADMIN}ID:{RESET} {v.id}  {DIM}│{RESET}  "
                f"{v.full_name}  {DIM}│  Card:{RESET} {v.voter_card_number}  "
                f"{DIM}│{RESET}  {badge}"
            )
    pause()


# Admin management screens 

def _create_admin(current_user: Admin) -> None:
    clear_screen()
    header("CREATE ADMIN ACCOUNT", THEME_ADMIN)
    if current_user.role != "super_admin":
        print(); error("Only super admins can create admin accounts."); pause(); return
    print()
    username  = prompt("Username: ")
    full_name = prompt("Full Name: ")
    email     = prompt("Email: ")
    password  = masked_input("Password: ").strip()

    subheader("Available Roles", THEME_ADMIN_ACCENT)
    menu_item(1, f"super_admin {DIM}─ Full access{RESET}",                         THEME_ADMIN)
    menu_item(2, f"election_officer {DIM}─ Manage polls and candidates{RESET}",    THEME_ADMIN)
    menu_item(3, f"station_manager {DIM}─ Manage stations and verify voters{RESET}", THEME_ADMIN)
    menu_item(4, f"auditor {DIM}─ Read-only access{RESET}",                        THEME_ADMIN)
    role_choice = prompt("\nSelect role (1-4): ")
    role = Admin.ROLES.get(role_choice)
    if not role:
        error("Invalid role."); pause(); return

    try:
        admin = AdminService.create(
            username, full_name, email, password, role, current_user.username,
        )
        print(); success(f"Admin '{admin.username}' created with role: {admin.role}")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _view_admins() -> None:
    clear_screen()
    header("ALL ADMIN ACCOUNTS", THEME_ADMIN)
    print()
    table_header(
        f"{'ID':<5} {'Username':<20} {'Full Name':<25} {'Role':<20} {'Active':<8}",
        THEME_ADMIN,
    )
    table_divider(78, THEME_ADMIN)
    for a in store.admins.values():
        badge = status_badge("Yes", True) if a.is_active else status_badge("No", False)
        print(f"  {a.id:<5} {a.username:<20} {a.full_name:<25} {a.role:<20} {badge}")
    print(f"\n  {DIM}Total Admins: {len(store.admins)}{RESET}")
    pause()


def _deactivate_admin(current_user: Admin) -> None:
    clear_screen()
    header("DEACTIVATE ADMIN", THEME_ADMIN)
    if current_user.role != "super_admin":
        print(); error("Only super admins can deactivate admins."); pause(); return
    print()
    for a in store.admins.values():
        badge = status_badge("Active", True) if a.is_active else status_badge("Inactive", False)
        print(f"  {THEME_ADMIN}{a.id}.{RESET} {a.username} {DIM}({a.role}){RESET} {badge}")
    try:
        aid = int(prompt("\nEnter Admin ID to deactivate: "))
    except ValueError:
        error("Invalid input."); pause(); return

    if prompt(f"Deactivate '{store.admins.get(aid, type('', (), {'username': '?'})()).username}'? (yes/no): ").lower() == "yes":
        try:
            username = AdminService.deactivate(aid, current_user.id, current_user.username)
            print(); success(f"Admin '{username}' deactivated.")
            store.save()
        except ValueError as exc:
            error(str(exc))
    pause()


# Results screens 

def _view_poll_results() -> None:
    clear_screen()
    header("POLL RESULTS", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    print()
    for poll in store.polls.values():
        sc = GREEN if poll.status == "open" else (YELLOW if poll.status == "draft" else RED)
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title} {sc}({poll.status}){RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return

    print()
    header(f"RESULTS: {poll.title}", THEME_ADMIN)
    sc = GREEN if poll.status == "open" else RED
    print(f"  {DIM}Status:{RESET} {sc}{BOLD}{poll.status.upper()}{RESET}  "
          f"{DIM}│  Votes:{RESET} {BOLD}{poll.total_votes_cast}{RESET}")

    eligible, turnout = ResultsService.turnout(poll)
    tc = GREEN if turnout > 50 else (YELLOW if turnout > 25 else RED)
    print(f"  {DIM}Eligible:{RESET} {eligible}  {DIM}│  Turnout:{RESET} {tc}{BOLD}{turnout:.1f}%{RESET}")

    for pos in poll.positions:
        subheader(f"{pos['position_title']} (Seats: {pos['max_winners']})", THEME_ADMIN_ACCENT)
        tally = ResultsService.tally_position(pid, pos["position_id"])
        vote_counts   = tally["vote_counts"]
        abstain_count = tally["abstain_count"]
        total_pos     = sum(vote_counts.values()) + abstain_count

        for rank, (cid, count) in enumerate(
            sorted(vote_counts.items(), key=lambda x: x[1], reverse=True), 1
        ):
            cand  = store.candidates.get(cid)
            name  = cand.full_name if cand else "?"
            party = cand.party     if cand else "?"
            pct   = (count / total_pos * 100) if total_pos > 0 else 0
            bl    = int(pct / 2)
            bar   = f"{THEME_ADMIN}{'█' * bl}{GRAY}{'░' * (50 - bl)}{RESET}"
            winner = (
                f" {BG_GREEN}{BLACK}{BOLD} ★ WINNER {RESET}"
                if rank <= pos["max_winners"] else ""
            )
            print(f"    {BOLD}{rank}. {name}{RESET} {DIM}({party}){RESET}")
            print(f"       {bar} {BOLD}{count}{RESET} ({pct:.1f}%){winner}")

        if abstain_count > 0:
            pct = (abstain_count / total_pos * 100) if total_pos > 0 else 0
            print(f"    {GRAY}Abstained: {abstain_count} ({pct:.1f}%){RESET}")
        if not vote_counts:
            info("    No votes recorded for this position.")
    pause()


def _view_detailed_statistics() -> None:
    clear_screen()
    header("DETAILED STATISTICS", THEME_ADMIN)

    ov = ResultsService.system_overview()
    subheader("SYSTEM OVERVIEW", THEME_ADMIN_ACCENT)
    print(f"  {THEME_ADMIN}Candidates:{RESET}  {ov['total_candidates']} "
          f"{DIM}(Active: {ov['active_candidates']}){RESET}")
    print(f"  {THEME_ADMIN}Voters:{RESET}      {ov['total_voters']} "
          f"{DIM}(Verified: {ov['verified_voters']}, Active: {ov['active_voters']}){RESET}")
    print(f"  {THEME_ADMIN}Stations:{RESET}    {ov['total_stations']} "
          f"{DIM}(Active: {ov['active_stations']}){RESET}")
    print(
        f"  {THEME_ADMIN}Polls:{RESET}       {ov['total_polls']} "
        f"{DIM}({GREEN}Open: {ov['open_polls']}{RESET}{DIM}, "
        f"{RED}Closed: {ov['closed_polls']}{RESET}{DIM}, "
        f"{YELLOW}Draft: {ov['draft_polls']}{RESET}{DIM}){RESET}"
    )
    print(f"  {THEME_ADMIN}Total Votes:{RESET} {ov['total_votes']}")

    demo = ResultsService.voter_demographics()
    tv   = demo["total"]
    subheader("VOTER DEMOGRAPHICS", THEME_ADMIN_ACCENT)
    for g, count in demo["gender"].items():
        pct = (count / tv * 100) if tv > 0 else 0
        print(f"    {g}: {count} ({pct:.1f}%)")
    print(f"  {BOLD}Age Distribution:{RESET}")
    for group, count in demo["age_groups"].items():
        pct = (count / tv * 100) if tv > 0 else 0
        print(f"    {group:>5}: {count:>3} ({pct:>5.1f}%) {THEME_ADMIN}{'█' * int(pct / 2)}{RESET}")

    subheader("STATION LOAD", THEME_ADMIN_ACCENT)
    for row in ResultsService.station_load():
        pct = row["load_pct"]
        lc  = RED if pct > 100 else (YELLOW if pct > 75 else GREEN)
        st  = f"{RED}{BOLD}OVERLOADED{RESET}" if pct > 100 else f"{GREEN}OK{RESET}"
        print(f"    {row['name']}: {row['registered']}/{row['capacity']} "
              f"{lc}({pct:.0f}%){RESET} {st}")

    subheader("CANDIDATE PARTY DISTRIBUTION", THEME_ADMIN_ACCENT)
    for party, count in sorted(
        ResultsService.party_distribution().items(), key=lambda x: x[1], reverse=True
    ):
        print(f"    {party}: {BOLD}{count}{RESET} candidate(s)")

    subheader("CANDIDATE EDUCATION LEVELS", THEME_ADMIN_ACCENT)
    for edu, count in ResultsService.education_distribution().items():
        print(f"    {edu}: {BOLD}{count}{RESET}")
    pause()


def _station_wise_results() -> None:
    clear_screen()
    header("STATION-WISE RESULTS", THEME_ADMIN)
    if not store.polls:
        print(); info("No polls found."); pause(); return
    print()
    for poll in store.polls.values():
        sc = GREEN if poll.status == "open" else (YELLOW if poll.status == "draft" else RED)
        print(f"  {THEME_ADMIN}{poll.id}.{RESET} {poll.title} {sc}({poll.status}){RESET}")
    try:
        pid = int(prompt("\nEnter Poll ID: "))
    except ValueError:
        error("Invalid input."); pause(); return

    poll = store.polls.get(pid)
    if not poll:
        error("Poll not found."); pause(); return

    print()
    header(f"STATION RESULTS: {poll.title}", THEME_ADMIN)
    for sid in poll.station_ids:
        station = store.voting_stations.get(sid)
        if not station:
            continue
        subheader(f"{station.name}  ({station.location})", BRIGHT_YELLOW)
        data = ResultsService.station_tally(pid, sid)
        tc   = GREEN if data["turnout"] > 50 else (YELLOW if data["turnout"] > 25 else RED)
        print(
            f"  {DIM}Registered:{RESET} {data['registered']}  "
            f"{DIM}│  Voted:{RESET} {data['unique_voters']}  "
            f"{DIM}│  Turnout:{RESET} {tc}{BOLD}{data['turnout']:.1f}%{RESET}"
        )
        for pos in poll.positions:
            print(f"    {THEME_ADMIN_ACCENT}▸ {pos['position_title']}:{RESET}")
            sv = [v for v in data["station_votes"] if v["position_id"] == pos["position_id"]]
            vc: dict[int, int] = {}
            ac = 0
            for v in sv:
                if v["abstained"]:
                    ac += 1
                else:
                    vc[v["candidate_id"]] = vc.get(v["candidate_id"], 0) + 1
            total = sum(vc.values()) + ac
            for cid, count in sorted(vc.items(), key=lambda x: x[1], reverse=True):
                cand  = store.candidates.get(cid)
                name  = cand.full_name if cand else "?"
                party = cand.party     if cand else "?"
                pct   = (count / total * 100) if total > 0 else 0
                print(f"      {name} {DIM}({party}){RESET}: {BOLD}{count}{RESET} ({pct:.1f}%)")
            if ac > 0:
                pct = (ac / total * 100) if total > 0 else 0
                print(f"      {GRAY}Abstained: {ac} ({pct:.1f}%){RESET}")
    pause()


def _view_audit_log() -> None:
    clear_screen()
    header("AUDIT LOG", THEME_ADMIN)
    if not store.audit_log:
        print(); info("No audit records."); pause(); return

    print(f"\n  {DIM}Total Records: {len(store.audit_log)}{RESET}")
    subheader("Filter", THEME_ADMIN_ACCENT)
    menu_item(1, "Last 20 entries",      THEME_ADMIN)
    menu_item(2, "All entries",          THEME_ADMIN)
    menu_item(3, "Filter by action type", THEME_ADMIN)
    menu_item(4, "Filter by user",        THEME_ADMIN)
    choice = prompt("\nChoice: ")

    entries = store.audit_log
    if choice == "1":
        entries = store.audit_log[-20:]
    elif choice == "3":
        action_types = list({e["action"] for e in store.audit_log})
        for i, at in enumerate(action_types, 1):
            print(f"    {THEME_ADMIN}{i}.{RESET} {at}")
        try:
            at_choice = int(prompt("Select action type: "))
            entries = [e for e in store.audit_log if e["action"] == action_types[at_choice - 1]]
        except (ValueError, IndexError):
            error("Invalid choice."); pause(); return
    elif choice == "4":
        uf = prompt("Enter username/card number: ").lower()
        entries = [e for e in store.audit_log if uf in e["user"].lower()]

    print()
    table_header(
        f"{'Timestamp':<22} {'Action':<25} {'User':<20} {'Details'}",
        THEME_ADMIN,
    )
    table_divider(100, THEME_ADMIN)
    for entry in entries:
        if "CREATE" in entry["action"] or entry["action"] == "LOGIN":
            ac = GREEN
        elif "DELETE" in entry["action"] or "DEACTIVATE" in entry["action"]:
            ac = RED
        elif "UPDATE" in entry["action"]:
            ac = YELLOW
        else:
            ac = RESET
        print(
            f"  {DIM}{entry['timestamp'][:19]}{RESET}  "
            f"{ac}{entry['action']:<25}{RESET} "
            f"{entry['user']:<20} {DIM}{entry['details'][:50]}{RESET}"
        )
    pause()
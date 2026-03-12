from __future__ import annotations

from evoting.data.store import store
from evoting.models.models import Voter
from evoting.services.services import (
    AuditService, VoterService, VotingService, ResultsService,
)
from evoting.utils.console import (
    clear_screen, pause, header, subheader, menu_item, status_badge,
    prompt, masked_input, error, success, warning, info,
    THEME_VOTER, THEME_VOTER_ACCENT, THEME_ADMIN,
    BOLD, DIM, RESET, GREEN, YELLOW, RED, GRAY,
    BRIGHT_YELLOW, BRIGHT_GREEN, BRIGHT_CYAN, ITALIC,
    BG_GREEN, BLACK,
)


# Dashboard 

def voter_dashboard(current_user: Voter) -> None:
    while True:
        clear_screen()
        header("VOTER DASHBOARD", THEME_VOTER)
        station_name = store.voting_stations.get(
            current_user.station_id, type("_", (), {"name": "Unknown"})()
        ).name
        print(f"  {THEME_VOTER}  ● {RESET}{BOLD}{current_user.full_name}{RESET}")
        print(f"  {DIM}    Card: {current_user.voter_card_number}  "
              f"│  Station: {station_name}{RESET}")
        print()
        menu_item(1, "View Open Polls",             THEME_VOTER)
        menu_item(2, "Cast Vote",                   THEME_VOTER)
        menu_item(3, "View My Voting History",      THEME_VOTER)
        menu_item(4, "View Results (Closed Polls)", THEME_VOTER)
        menu_item(5, "View My Profile",             THEME_VOTER)
        menu_item(6, "Change Password",             THEME_VOTER)
        menu_item(7, "Logout",                      THEME_VOTER)
        print()
        choice = prompt("Enter choice: ")

        if choice == "1":
            _view_open_polls(current_user)
        elif choice == "2":
            _cast_vote(current_user)
        elif choice == "3":
            _view_voting_history(current_user)
        elif choice == "4":
            _view_closed_results()
        elif choice == "5":
            _view_profile(current_user)
        elif choice == "6":
            _change_password(current_user)
        elif choice == "7":
            AuditService.log("LOGOUT", current_user.voter_card_number, "Voter logged out")
            store.save()
            break
        else:
            error("Invalid choice.")
            pause()


#  Voter screens 

def _view_open_polls(current_user: Voter) -> None:
    clear_screen()
    header("OPEN POLLS", THEME_VOTER)
    open_polls = {pid: p for pid, p in store.polls.items() if p.status == "open"}
    if not open_polls:
        print(); info("No open polls at this time."); pause(); return

    for poll in open_polls.values():
        already_voted = poll.id in current_user.has_voted_in
        vs = (
            f" {GREEN}[VOTED]{RESET}"
            if already_voted
            else f" {YELLOW}[NOT YET VOTED]{RESET}"
        )
        print(f"\n  {BOLD}{THEME_VOTER}Poll #{poll.id}: {poll.title}{RESET}{vs}")
        print(f"  {DIM}Type:{RESET} {poll.election_type}  "
              f"{DIM}│  Period:{RESET} {poll.start_date} to {poll.end_date}")
        for pos in poll.positions:
            print(f"    {THEME_VOTER_ACCENT}▸{RESET} {BOLD}{pos['position_title']}{RESET}")
            for cid in pos["candidate_ids"]:
                c = store.candidates.get(cid)
                if c:
                    print(
                        f"      {DIM}•{RESET} {c.full_name} "
                        f"{DIM}({c.party}) │ Age: {c.age} │ Edu: {c.education}{RESET}"
                    )
    pause()


def _cast_vote(current_user: Voter) -> None:
    clear_screen()
    header("CAST YOUR VOTE", THEME_VOTER)
    open_polls = {pid: p for pid, p in store.polls.items() if p.status == "open"}
    if not open_polls:
        print(); info("No open polls at this time."); pause(); return

    available = {
        pid: p for pid, p in open_polls.items()
        if pid not in current_user.has_voted_in
        and current_user.station_id in p.station_ids
    }
    if not available:
        print(); info("No available polls to vote in."); pause(); return

    subheader("Available Polls", THEME_VOTER_ACCENT)
    for poll in available.values():
        print(f"  {THEME_VOTER}{poll.id}.{RESET} {poll.title} {DIM}({poll.election_type}){RESET}")
    try:
        pid = int(prompt("\nSelect Poll ID to vote: "))
    except ValueError:
        error("Invalid input."); pause(); return

    if pid not in available:
        error("Invalid poll selection."); pause(); return

    poll = store.polls[pid]
    print()
    header(f"Voting: {poll.title}", THEME_VOTER)
    info("Please select ONE candidate for each position.\n")

    ballot: list[dict] = []
    for pos in poll.positions:
        subheader(pos["position_title"], THEME_VOTER_ACCENT)
        if not pos["candidate_ids"]:
            info("No candidates for this position.")
            continue

        for idx, cid in enumerate(pos["candidate_ids"], 1):
            c = store.candidates.get(cid)
            if c:
                print(f"    {THEME_VOTER}{BOLD}{idx}.{RESET} {c.full_name} "
                      f"{DIM}({c.party}){RESET}")
                print(f"       {DIM}Age: {c.age} │ Edu: {c.education} "
                      f"│ Exp: {c.years_experience} yrs{RESET}")
                if c.manifesto:
                    print(f"       {ITALIC}{DIM}{c.manifesto[:80]}...{RESET}")
        print(f"    {GRAY}{BOLD}0.{RESET} {GRAY}Abstain / Skip{RESET}")

        try:
            vote_choice = int(prompt(f"\nYour choice for {pos['position_title']}: "))
        except ValueError:
            warning("Invalid input. Skipping.")
            vote_choice = 0

        if vote_choice == 0:
            ballot.append({
                "position_id":    pos["position_id"],
                "position_title": pos["position_title"],
                "candidate_id":   None,
                "abstained":      True,
            })
        elif 1 <= vote_choice <= len(pos["candidate_ids"]):
            selected_cid = pos["candidate_ids"][vote_choice - 1]
            ballot.append({
                "position_id":    pos["position_id"],
                "position_title": pos["position_title"],
                "candidate_id":   selected_cid,
                "candidate_name": store.candidates[selected_cid].full_name,
                "abstained":      False,
            })
        else:
            warning("Invalid choice. Marking as abstain.")
            ballot.append({
                "position_id":    pos["position_id"],
                "position_title": pos["position_title"],
                "candidate_id":   None,
                "abstained":      True,
            })

    subheader("VOTE SUMMARY", BRIGHT_CYAN)
    for entry in ballot:
        if entry["abstained"]:
            print(f"  {entry['position_title']}: {GRAY}ABSTAINED{RESET}")
        else:
            print(f"  {entry['position_title']}: {BRIGHT_GREEN}{BOLD}{entry['candidate_name']}{RESET}")
    print()

    if prompt("Confirm your votes? This cannot be undone. (yes/no): ").lower() != "yes":
        info("Vote cancelled."); pause(); return

    try:
        vote_hash = VotingService.cast_ballot(current_user, pid, ballot)
        print()
        success("Your vote has been recorded successfully!")
        print(f"  {DIM}Vote Reference:{RESET} {BRIGHT_YELLOW}{vote_hash}{RESET}")
        print(f"  {BRIGHT_CYAN}Thank you for participating in the democratic process!{RESET}")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()


def _view_voting_history(current_user: Voter) -> None:
    clear_screen()
    header("MY VOTING HISTORY", THEME_VOTER)
    voted_polls = current_user.has_voted_in
    if not voted_polls:
        print(); info("You have not voted in any polls yet."); pause(); return

    print(f"\n  {DIM}You have voted in {len(voted_polls)} poll(s):{RESET}\n")
    for pid in voted_polls:
        poll = store.polls.get(pid)
        if not poll:
            continue
        sc = GREEN if poll.status == "open" else RED
        print(f"  {BOLD}{THEME_VOTER}Poll #{pid}: {poll.title}{RESET}")
        print(f"  {DIM}Type:{RESET} {poll.election_type}  "
              f"{DIM}│  Status:{RESET} {sc}{poll.status.upper()}{RESET}")
        for vr in [v for v in store.votes
                   if v["poll_id"] == pid and v["voter_id"] == current_user.id]:
            pos_title = next(
                (pos["position_title"] for pos in poll.positions
                 if pos["position_id"] == vr["position_id"]),
                "Unknown",
            )
            if vr["abstained"]:
                print(f"    {THEME_VOTER_ACCENT}▸{RESET} {pos_title}: {GRAY}ABSTAINED{RESET}")
            else:
                cand_name = (
                    store.candidates.get(vr["candidate_id"]).full_name
                    if store.candidates.get(vr["candidate_id"])
                    else "Unknown"
                )
                print(f"    {THEME_VOTER_ACCENT}▸{RESET} {pos_title}: {BRIGHT_GREEN}{cand_name}{RESET}")
        print()
    pause()


def _view_closed_results() -> None:
    clear_screen()
    header("ELECTION RESULTS", THEME_VOTER)
    closed_polls = {pid: p for pid, p in store.polls.items() if p.status == "closed"}
    if not closed_polls:
        print(); info("No closed polls with results."); pause(); return

    for poll in closed_polls.values():
        print(f"\n  {BOLD}{THEME_VOTER}{poll.title}{RESET}")
        print(f"  {DIM}Type:{RESET} {poll.election_type}  "
              f"{DIM}│  Votes:{RESET} {poll.total_votes_cast}")
        for pos in poll.positions:
            subheader(pos["position_title"], THEME_VOTER_ACCENT)
            tally         = ResultsService.tally_position(poll.id, pos["position_id"])
            vote_counts   = tally["vote_counts"]
            abstain_count = tally["abstain_count"]
            total         = sum(vote_counts.values()) + abstain_count

            for rank, (cid, count) in enumerate(
                sorted(vote_counts.items(), key=lambda x: x[1], reverse=True), 1
            ):
                cand   = store.candidates.get(cid, {})
                name   = cand.full_name if cand else "?"
                party  = cand.party     if cand else "?"
                pct    = (count / total * 100) if total > 0 else 0
                bar    = f"{THEME_VOTER}{'█' * int(pct / 2)}{GRAY}{'░' * (50 - int(pct / 2))}{RESET}"
                winner = (
                    f" {BG_GREEN}{BLACK}{BOLD} WINNER {RESET}"
                    if rank <= pos["max_winners"] else ""
                )
                print(f"    {BOLD}{rank}. {name}{RESET} {DIM}({party}){RESET}")
                print(f"       {bar} {BOLD}{count}{RESET} ({pct:.1f}%){winner}")

            if abstain_count > 0:
                pct = (abstain_count / total * 100) if total > 0 else 0
                print(f"    {GRAY}Abstained: {abstain_count} ({pct:.1f}%){RESET}")
    pause()


def _view_profile(current_user: Voter) -> None:
    clear_screen()
    header("MY PROFILE", THEME_VOTER)
    station_name = store.voting_stations.get(
        current_user.station_id,
        type("_", (), {"name": "Unknown"})(),
    ).name
    print()
    for label, value in [
        ("Name",         current_user.full_name),
        ("National ID",  current_user.national_id),
        ("Voter Card",   f"{BRIGHT_YELLOW}{current_user.voter_card_number}{RESET}"),
        ("Date of Birth", current_user.date_of_birth),
        ("Age",          current_user.age),
        ("Gender",       current_user.gender),
        ("Address",      current_user.address),
        ("Phone",        current_user.phone),
        ("Email",        current_user.email),
        ("Station",      station_name),
        ("Verified",     status_badge("Yes", True) if current_user.is_verified
                         else status_badge("No", False)),
        ("Registered",   current_user.registered_at),
        ("Polls Voted",  len(current_user.has_voted_in)),
    ]:
        print(f"  {THEME_VOTER}{label + ':':<16}{RESET} {value}")
    pause()


def _change_password(current_user: Voter) -> None:
    clear_screen()
    header("CHANGE PASSWORD", THEME_VOTER)
    print()
    old_pass  = masked_input("Current Password: ").strip()
    new_pass  = masked_input("New Password: ").strip()
    confirm   = masked_input("Confirm New Password: ").strip()

    try:
        VoterService.change_password(current_user, old_pass, new_pass, confirm)
        print(); success("Password changed successfully!")
        store.save()
    except ValueError as exc:
        error(str(exc))
    pause()
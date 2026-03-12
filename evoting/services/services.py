from __future__ import annotations
import datetime
from typing import Optional

from evoting.data.store import store
from evoting.models.models import Admin, Candidate, VotingStation, Position, Poll, Voter
from evoting.utils.security import (
    hash_password, generate_voter_card_number, generate_vote_hash,
)

# Eligibility constants 
MIN_CANDIDATE_AGE = 25
MAX_CANDIDATE_AGE = 75
REQUIRED_EDUCATION_LEVELS = [
    "Bachelor's Degree", "Master's Degree", "PhD", "Doctorate"
]
MIN_VOTER_AGE = 18


# Audit 

class AuditService:
    @staticmethod
    def log(action: str, user: str, details: str) -> None:
        store.audit_log.append({
            "timestamp": str(datetime.datetime.now()),
            "action":    action,
            "user":      user,
            "details":   details,
        })


#  Authentication 

class AuthService:
    @staticmethod
    def login_admin(username: str, password: str) -> Admin:
        hashed = hash_password(password)
        for admin in store.admins.values():
            if admin.username == username and admin.password == hashed:
                if not admin.is_active:
                    AuditService.log("LOGIN_FAILED", username, "Account deactivated")
                    raise ValueError("This account has been deactivated.")
                AuditService.log("LOGIN", username, "Admin login successful")
                return admin
        AuditService.log("LOGIN_FAILED", username, "Invalid admin credentials")
        raise ValueError("Invalid credentials.")

    @staticmethod
    def login_voter(voter_card: str, password: str) -> Voter:
        hashed = hash_password(password)
        for voter in store.voters.values():
            if voter.voter_card_number == voter_card and voter.password == hashed:
                if not voter.is_active:
                    AuditService.log("LOGIN_FAILED", voter_card, "Voter account deactivated")
                    raise ValueError("This voter account has been deactivated.")
                if not voter.is_verified:
                    AuditService.log("LOGIN_FAILED", voter_card, "Voter not verified")
                    raise PermissionError(
                        "Your voter registration has not been verified yet.\n"
                        "  Please contact an admin to verify your registration."
                    )
                AuditService.log("LOGIN", voter_card, "Voter login successful")
                return voter
        AuditService.log("LOGIN_FAILED", voter_card, "Invalid voter credentials")
        raise ValueError("Invalid voter card number or password.")


# Candidate 

class CandidateService:
    @staticmethod
    def _parse_age(dob_str: str) -> int:
        dob = datetime.datetime.strptime(dob_str, "%Y-%m-%d")
        return (datetime.datetime.now() - dob).days // 365

    @staticmethod
    def create(
        full_name: str, national_id: str, dob_str: str, gender: str,
        education: str, party: str, manifesto: str, address: str,
        phone: str, email: str, years_experience: int,
        criminal_record: bool, created_by: str,
    ) -> Candidate:
        if not full_name:
            raise ValueError("Name cannot be empty.")
        if not national_id:
            raise ValueError("National ID cannot be empty.")
        if any(c.national_id == national_id for c in store.candidates.values()):
            raise ValueError("A candidate with this National ID already exists.")

        age = CandidateService._parse_age(dob_str)

        if age < MIN_CANDIDATE_AGE:
            raise ValueError(
                f"Candidate must be at least {MIN_CANDIDATE_AGE} years old. "
                f"Current age: {age}"
            )
        if age > MAX_CANDIDATE_AGE:
            raise ValueError(
                f"Candidate must not be older than {MAX_CANDIDATE_AGE}. "
                f"Current age: {age}"
            )
        if criminal_record:
            AuditService.log(
                "CANDIDATE_REJECTED", created_by,
                f"Candidate {full_name} rejected - criminal record",
            )
            raise ValueError("Candidates with criminal records are not eligible.")
        if education not in REQUIRED_EDUCATION_LEVELS:
            raise ValueError("Invalid education level.")

        cid = store.candidate_id_counter
        candidate = Candidate.create(
            cid, full_name, national_id, dob_str, age, gender,
            education, party, manifesto, address, phone, email,
            years_experience, created_by,
        )
        store.candidates[cid] = candidate
        store.candidate_id_counter += 1
        AuditService.log(
            "CREATE_CANDIDATE", created_by,
            f"Created candidate: {full_name} (ID: {cid})",
        )
        return candidate

    @staticmethod
    def update(cid: int, updated_by: str, **kwargs) -> Candidate:
        candidate = store.candidates.get(cid)
        if not candidate:
            raise ValueError("Candidate not found.")
        if "years_experience" in kwargs:
            try:
                kwargs["years_experience"] = int(kwargs["years_experience"])
            except (ValueError, TypeError):
                kwargs.pop("years_experience")
        candidate.update(**kwargs)
        AuditService.log(
            "UPDATE_CANDIDATE", updated_by,
            f"Updated candidate: {candidate.full_name} (ID: {cid})",
        )
        return candidate

    @staticmethod
    def delete(cid: int, deleted_by: str) -> str:
        candidate = store.candidates.get(cid)
        if not candidate:
            raise ValueError("Candidate not found.")
        for poll in store.polls.values():
            if poll.status == "open":
                for pos in poll.positions:
                    if cid in pos.get("candidate_ids", []):
                        raise ValueError(
                            f"Cannot delete - candidate is in active poll: {poll.title}"
                        )
        candidate.deactivate()
        AuditService.log(
            "DELETE_CANDIDATE", deleted_by,
            f"Deactivated candidate: {candidate.full_name} (ID: {cid})",
        )
        return candidate.full_name

    @staticmethod
    def search(by: str, term: str) -> list[Candidate]:
        if by == "name":
            return [c for c in store.candidates.values()
                    if term.lower() in c.full_name.lower()]
        if by == "party":
            return [c for c in store.candidates.values()
                    if term.lower() in c.party.lower()]
        if by == "education":
            return [c for c in store.candidates.values()
                    if c.education == term]
        if by == "age_range":
            min_a, max_a = (int(x) for x in term.split(","))
            return [c for c in store.candidates.values()
                    if min_a <= c.age <= max_a]
        return []


#  VotingStation 

class StationService:
    @staticmethod
    def create(
        name: str, location: str, region: str, capacity: int,
        supervisor: str, contact: str, opening_time: str,
        closing_time: str, created_by: str,
    ) -> VotingStation:
        if not name:
            raise ValueError("Name cannot be empty.")
        if not location:
            raise ValueError("Location cannot be empty.")
        if capacity <= 0:
            raise ValueError("Capacity must be positive.")

        sid = store.station_id_counter
        station = VotingStation.create(
            sid, name, location, region, capacity,
            supervisor, contact, opening_time, closing_time, created_by,
        )
        store.voting_stations[sid] = station
        store.station_id_counter += 1
        AuditService.log(
            "CREATE_STATION", created_by,
            f"Created station: {name} (ID: {sid})",
        )
        return station

    @staticmethod
    def update(sid: int, updated_by: str, **kwargs) -> VotingStation:
        station = store.voting_stations.get(sid)
        if not station:
            raise ValueError("Station not found.")
        if "capacity" in kwargs:
            try:
                kwargs["capacity"] = int(kwargs["capacity"])
            except (ValueError, TypeError):
                kwargs.pop("capacity")
        station.update(**kwargs)
        AuditService.log(
            "UPDATE_STATION", updated_by,
            f"Updated station: {station.name} (ID: {sid})",
        )
        return station

    @staticmethod
    def delete(sid: int, deleted_by: str) -> str:
        station = store.voting_stations.get(sid)
        if not station:
            raise ValueError("Station not found.")
        voter_count = sum(1 for v in store.voters.values() if v.station_id == sid)
        station.deactivate()
        AuditService.log(
            "DELETE_STATION", deleted_by,
            f"Deactivated station: {station.name}",
        )
        return station.name, voter_count

    @staticmethod
    def registered_count(sid: int) -> int:
        return sum(1 for v in store.voters.values() if v.station_id == sid)


#  Position 

class PositionService:
    @staticmethod
    def create(
        title: str, description: str, level: str,
        max_winners: int, min_candidate_age: int, created_by: str,
    ) -> Position:
        if not title:
            raise ValueError("Title cannot be empty.")
        if level.lower() not in ("national", "regional", "local"):
            raise ValueError("Invalid level.")
        if max_winners <= 0:
            raise ValueError("Must be at least 1 seat.")

        pid = store.position_id_counter
        position = Position.create(
            pid, title, description, level,
            max_winners, min_candidate_age, created_by,
        )
        store.positions[pid] = position
        store.position_id_counter += 1
        AuditService.log(
            "CREATE_POSITION", created_by,
            f"Created position: {title} (ID: {pid})",
        )
        return position

    @staticmethod
    def update(pid: int, updated_by: str, **kwargs) -> Position:
        position = store.positions.get(pid)
        if not position:
            raise ValueError("Position not found.")
        if "max_winners" in kwargs:
            try:
                kwargs["max_winners"] = int(kwargs["max_winners"])
            except (ValueError, TypeError):
                kwargs.pop("max_winners")
        if "level" in kwargs and kwargs["level"].lower() in ("national", "regional", "local"):
            kwargs["level"] = kwargs["level"].capitalize()
        elif "level" in kwargs:
            kwargs.pop("level")
        position.update(**kwargs)
        AuditService.log("UPDATE_POSITION", updated_by, f"Updated position: {position.title}")
        return position

    @staticmethod
    def delete(pid: int, deleted_by: str) -> str:
        position = store.positions.get(pid)
        if not position:
            raise ValueError("Position not found.")
        for poll in store.polls.values():
            for pp in poll.positions:
                if pp["position_id"] == pid and poll.status == "open":
                    raise ValueError(
                        f"Cannot delete - in active poll: {poll.title}"
                    )
        position.deactivate()
        AuditService.log(
            "DELETE_POSITION", deleted_by,
            f"Deactivated position: {position.title}",
        )
        return position.title


# ── Poll ──────────────────────────────────────────────────────

class PollService:
    @staticmethod
    def create(
        title: str, description: str, election_type: str,
        start_date: str, end_date: str, position_ids: list[int],
        station_ids: list[int], created_by: str,
    ) -> Poll:
        if not title:
            raise ValueError("Title cannot be empty.")
        sd = datetime.datetime.strptime(start_date, "%Y-%m-%d")
        ed = datetime.datetime.strptime(end_date, "%Y-%m-%d")
        if ed <= sd:
            raise ValueError("End date must be after start date.")

        active_positions = {pid: p for pid, p in store.positions.items() if p.is_active}
        poll_positions = []
        for spid in position_ids:
            pos = active_positions.get(spid)
            if not pos:
                continue
            poll_positions.append({
                "position_id":    spid,
                "position_title": pos.title,
                "candidate_ids":  [],
                "max_winners":    pos.max_winners,
            })
        if not poll_positions:
            raise ValueError("No valid positions selected.")

        pid = store.poll_id_counter
        poll = Poll.create(
            pid, title, description, election_type,
            start_date, end_date, poll_positions, station_ids, created_by,
        )
        store.polls[pid] = poll
        store.poll_id_counter += 1
        AuditService.log("CREATE_POLL", created_by, f"Created poll: {title} (ID: {pid})")
        return poll

    @staticmethod
    def update(pid: int, updated_by: str, **kwargs) -> Poll:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        if poll.status == "open":
            raise ValueError("Cannot update an open poll. Close it first.")
        if poll.status == "closed" and poll.total_votes_cast > 0:
            raise ValueError("Cannot update a poll with votes.")
        for key in ("start_date", "end_date"):
            if key in kwargs:
                try:
                    datetime.datetime.strptime(kwargs[key], "%Y-%m-%d")
                except ValueError:
                    kwargs.pop(key)
        poll.update(**kwargs)
        AuditService.log("UPDATE_POLL", updated_by, f"Updated poll: {poll.title}")
        return poll

    @staticmethod
    def delete(pid: int, deleted_by: str) -> str:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        if poll.status == "open":
            raise ValueError("Cannot delete an open poll. Close it first.")
        title = poll.title
        del store.polls[pid]
        store.votes = [v for v in store.votes if v["poll_id"] != pid]
        AuditService.log("DELETE_POLL", deleted_by, f"Deleted poll: {title}")
        return title

    @staticmethod
    def open_poll(pid: int, opened_by: str) -> None:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        if not any(pos["candidate_ids"] for pos in poll.positions):
            raise ValueError("Cannot open - no candidates assigned.")
        poll.open()
        AuditService.log("OPEN_POLL", opened_by, f"Opened poll: {poll.title}")

    @staticmethod
    def close_poll(pid: int, closed_by: str) -> None:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        poll.close()
        AuditService.log("CLOSE_POLL", closed_by, f"Closed poll: {poll.title}")

    @staticmethod
    def reopen_poll(pid: int, reopened_by: str) -> None:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        poll.open()
        AuditService.log("REOPEN_POLL", reopened_by, f"Reopened poll: {poll.title}")

    @staticmethod
    def assign_candidates(
        pid: int, position_index: int, candidate_ids: list[int], assigned_by: str,
    ) -> int:
        poll = store.polls.get(pid)
        if not poll:
            raise ValueError("Poll not found.")
        if poll.status == "open":
            raise ValueError("Cannot modify candidates of an open poll.")
        pos = poll.positions[position_index]
        min_age = store.positions.get(
            pos["position_id"], Position({"min_candidate_age": MIN_CANDIDATE_AGE})
        ).min_candidate_age
        eligible_ids = {
            cid for cid, c in store.candidates.items()
            if c.is_active and c.is_approved and c.age >= min_age
        }
        valid = [cid for cid in candidate_ids if cid in eligible_ids]
        pos["candidate_ids"] = valid
        AuditService.log(
            "ASSIGN_CANDIDATES", assigned_by,
            f"Updated candidates for poll: {poll.title}",
        )
        return len(valid)


#  Voter 

class VoterService:
    @staticmethod
    def register(
        full_name: str, national_id: str, dob_str: str, gender: str,
        address: str, phone: str, email: str,
        password: str, confirm_password: str, station_id: int,
    ) -> Voter:
        if not full_name:
            raise ValueError("Name cannot be empty.")
        if not national_id:
            raise ValueError("National ID cannot be empty.")
        if any(v.national_id == national_id for v in store.voters.values()):
            raise ValueError("A voter with this National ID already exists.")

        dob = datetime.datetime.strptime(dob_str, "%Y-%m-%d")
        age = (datetime.datetime.now() - dob).days // 365
        if age < MIN_VOTER_AGE:
            raise ValueError(f"You must be at least {MIN_VOTER_AGE} years old to register.")

        if gender not in ("M", "F", "OTHER"):
            raise ValueError("Invalid gender selection.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        if password != confirm_password:
            raise ValueError("Passwords do not match.")

        station = store.voting_stations.get(station_id)
        if not station or not station.is_active:
            raise ValueError("Invalid station selection.")

        voter_card = generate_voter_card_number()
        vid = store.voter_id_counter
        voter = Voter.create(
            vid, full_name, national_id, dob_str, age, gender,
            address, phone, email, hash_password(password),
            voter_card, station_id,
        )
        store.voters[vid] = voter
        store.voter_id_counter += 1
        AuditService.log("REGISTER", full_name, f"New voter registered with card: {voter_card}")
        return voter

    @staticmethod
    def verify(vid: int, verified_by: str) -> str:
        voter = store.voters.get(vid)
        if not voter:
            raise ValueError("Voter not found.")
        voter.verify()
        AuditService.log("VERIFY_VOTER", verified_by, f"Verified voter: {voter.full_name}")
        return voter.full_name

    @staticmethod
    def verify_all_pending(verified_by: str) -> int:
        count = 0
        for voter in store.voters.values():
            if not voter.is_verified:
                voter.verify()
                count += 1
        AuditService.log("VERIFY_ALL_VOTERS", verified_by, f"Verified {count} voters")
        return count

    @staticmethod
    def deactivate(vid: int, deactivated_by: str) -> str:
        voter = store.voters.get(vid)
        if not voter:
            raise ValueError("Voter not found.")
        if not voter.is_active:
            raise ValueError("Already deactivated.")
        voter.deactivate()
        AuditService.log(
            "DEACTIVATE_VOTER", deactivated_by,
            f"Deactivated voter: {voter.full_name}",
        )
        return voter.full_name

    @staticmethod
    def search(by: str, term: str) -> list[Voter]:
        if by == "name":
            return [v for v in store.voters.values()
                    if term.lower() in v.full_name.lower()]
        if by == "card":
            return [v for v in store.voters.values()
                    if term == v.voter_card_number]
        if by == "national_id":
            return [v for v in store.voters.values()
                    if term == v.national_id]
        if by == "station":
            sid = int(term)
            return [v for v in store.voters.values() if v.station_id == sid]
        return []

    @staticmethod
    def change_password(voter: Voter, old_pass: str, new_pass: str, confirm: str) -> None:
        if hash_password(old_pass) != voter.password:
            raise ValueError("Incorrect current password.")
        if len(new_pass) < 6:
            raise ValueError("Password must be at least 6 characters.")
        if new_pass != confirm:
            raise ValueError("Passwords do not match.")
        hashed = hash_password(new_pass)
        voter.set_password(hashed)
        # keep the persisted voter dict in sync
        stored = store.voters.get(voter.id)
        if stored:
            stored.set_password(hashed)
        AuditService.log("CHANGE_PASSWORD", voter.voter_card_number, "Password changed")


#  Admin Management 

class AdminService:
    @staticmethod
    def create(
        username: str, full_name: str, email: str,
        password: str, role: str, created_by: str,
    ) -> Admin:
        if not username:
            raise ValueError("Username cannot be empty.")
        if any(a.username == username for a in store.admins.values()):
            raise ValueError("Username already exists.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        if role not in Admin.ROLES.values():
            raise ValueError("Invalid role.")

        aid = store.admin_id_counter
        admin = Admin.create(aid, username, hash_password(password), full_name, email, role)
        store.admins[aid] = admin
        store.admin_id_counter += 1
        AuditService.log("CREATE_ADMIN", created_by, f"Created admin: {username} (Role: {role})")
        return admin

    @staticmethod
    def deactivate(aid: int, deactivated_by_id: int, deactivated_by: str) -> str:
        admin = store.admins.get(aid)
        if not admin:
            raise ValueError("Admin not found.")
        if aid == deactivated_by_id:
            raise ValueError("Cannot deactivate your own account.")
        admin.deactivate()
        AuditService.log(
            "DEACTIVATE_ADMIN", deactivated_by,
            f"Deactivated admin: {admin.username}",
        )
        return admin.username


#  Voting 

class VotingService:
    @staticmethod
    def cast_ballot(voter: Voter, poll_id: int, ballot: list[dict]) -> str:
        """
        ballot is a list of:
          { position_id, position_title, candidate_id (or None), abstained (bool) }
        Returns a vote-reference hash.
        """
        poll = store.polls.get(poll_id)
        if not poll or poll.status != "open":
            raise ValueError("Poll is not open.")
        if poll_id in voter.has_voted_in:
            raise ValueError("You have already voted in this poll.")
        if voter.station_id not in poll.station_ids:
            raise ValueError("Your station is not assigned to this poll.")

        timestamp  = str(datetime.datetime.now())
        vote_hash  = generate_vote_hash(voter.id, poll_id, timestamp)

        for entry in ballot:
            store.votes.append({
                "vote_id":      vote_hash + str(entry["position_id"]),
                "poll_id":      poll_id,
                "position_id":  entry["position_id"],
                "candidate_id": entry.get("candidate_id"),
                "voter_id":     voter.id,
                "station_id":   voter.station_id,
                "timestamp":    timestamp,
                "abstained":    entry.get("abstained", False),
            })

        voter.record_vote(poll_id)
        stored_voter = store.voters.get(voter.id)
        if stored_voter and stored_voter is not voter:
            stored_voter.record_vote(poll_id)

        poll.increment_votes()
        AuditService.log(
            "CAST_VOTE", voter.voter_card_number,
            f"Voted in poll: {poll.title} (Hash: {vote_hash})",
        )
        return vote_hash


#  Results 

class ResultsService:
    @staticmethod
    def tally_position(poll_id: int, position_id: int) -> dict:
        """Return vote counts and abstain count for one position."""
        vote_counts: dict[int, int] = {}
        abstain_count = 0
        for v in store.votes:
            if v["poll_id"] == poll_id and v["position_id"] == position_id:
                if v["abstained"]:
                    abstain_count += 1
                else:
                    cid = v["candidate_id"]
                    vote_counts[cid] = vote_counts.get(cid, 0) + 1
        return {"vote_counts": vote_counts, "abstain_count": abstain_count}

    @staticmethod
    def turnout(poll: Poll) -> tuple[int, float]:
        eligible = sum(
            1 for v in store.voters.values()
            if v.is_verified and v.is_active
            and v.station_id in poll.station_ids
        )
        pct = (poll.total_votes_cast / eligible * 100) if eligible > 0 else 0.0
        return eligible, pct

    @staticmethod
    def station_tally(poll_id: int, station_id: int) -> dict:
        station_votes = [
            v for v in store.votes
            if v["poll_id"] == poll_id and v["station_id"] == station_id
        ]
        unique_voters = len({v["voter_id"] for v in station_votes})
        registered = sum(
            1 for v in store.voters.values()
            if v.station_id == station_id and v.is_verified and v.is_active
        )
        turnout = (unique_voters / registered * 100) if registered > 0 else 0.0
        return {
            "station_votes": station_votes,
            "unique_voters": unique_voters,
            "registered":    registered,
            "turnout":       turnout,
        }

    @staticmethod
    def system_overview() -> dict:
        candidates = store.candidates
        voters     = store.voters
        stations   = store.voting_stations
        polls      = store.polls

        return {
            "total_candidates":  len(candidates),
            "active_candidates": sum(1 for c in candidates.values() if c.is_active),
            "total_voters":      len(voters),
            "verified_voters":   sum(1 for v in voters.values() if v.is_verified),
            "active_voters":     sum(1 for v in voters.values() if v.is_active),
            "total_stations":    len(stations),
            "active_stations":   sum(1 for s in stations.values() if s.is_active),
            "total_polls":       len(polls),
            "open_polls":        sum(1 for p in polls.values() if p.status == "open"),
            "closed_polls":      sum(1 for p in polls.values() if p.status == "closed"),
            "draft_polls":       sum(1 for p in polls.values() if p.status == "draft"),
            "total_votes":       len(store.votes),
        }

    @staticmethod
    def voter_demographics() -> dict:
        voters = store.voters.values()
        total  = len(store.voters)
        gender_counts: dict[str, int] = {}
        age_groups = {"18-25": 0, "26-35": 0, "36-45": 0,
                      "46-55": 0, "56-65": 0, "65+": 0}
        for v in voters:
            g = v.gender if v.gender else "?"
            gender_counts[g] = gender_counts.get(g, 0) + 1
            age = v.age
            if age <= 25:   age_groups["18-25"] += 1
            elif age <= 35: age_groups["26-35"] += 1
            elif age <= 45: age_groups["36-45"] += 1
            elif age <= 55: age_groups["46-55"] += 1
            elif age <= 65: age_groups["56-65"] += 1
            else:           age_groups["65+"]   += 1
        return {"total": total, "gender": gender_counts, "age_groups": age_groups}

    @staticmethod
    def station_load() -> list[dict]:
        result = []
        for sid, s in store.voting_stations.items():
            vc  = StationService.registered_count(sid)
            pct = (vc / s.capacity * 100) if s.capacity > 0 else 0.0
            result.append({
                "name": s.name, "registered": vc,
                "capacity": s.capacity, "load_pct": pct,
            })
        return result

    @staticmethod
    def party_distribution() -> dict[str, int]:
        counts: dict[str, int] = {}
        for c in store.candidates.values():
            if c.is_active:
                counts[c.party] = counts.get(c.party, 0) + 1
        return counts

    @staticmethod
    def education_distribution() -> dict[str, int]:
        counts: dict[str, int] = {}
        for c in store.candidates.values():
            if c.is_active:
                counts[c.education] = counts.get(c.education, 0) + 1
        return counts
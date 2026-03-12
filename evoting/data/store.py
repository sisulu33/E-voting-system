from __future__ import annotations
import json
import os
from typing import Optional

from evoting.models.models import Admin, Candidate, VotingStation, Position, Poll, Voter
from evoting.utils.security import hash_password

DATA_FILE = "evoting_data.json"


class DataStore:
    """Holds every collection and the auto-increment counters."""

    def __init__(self) -> None:
        # ---- entity collections (int id → model) ----
        self.candidates:      dict[int, Candidate]      = {}
        self.voting_stations: dict[int, VotingStation]  = {}
        self.polls:           dict[int, Poll]           = {}
        self.positions:       dict[int, Position]       = {}
        self.voters:          dict[int, Voter]          = {}
        self.admins:          dict[int, Admin]          = {}

        # ---- flat vote & audit lists ----
        self.votes:     list[dict] = []
        self.audit_log: list[dict] = []

        # ---- auto-increment counters ----
        self.candidate_id_counter = 1
        self.station_id_counter   = 1
        self.poll_id_counter      = 1
        self.position_id_counter  = 1
        self.voter_id_counter     = 1
        self.admin_id_counter     = 2   # 1 reserved for seed admin

        self._seed_default_admin()

    # Seeding 

    def _seed_default_admin(self) -> None:
        self.admins[1] = Admin.create(
            aid=1,
            username="admin",
            hashed_password=hash_password("admin123"),
            full_name="System Administrator",
            email="admin@evote.com",
            role="super_admin",
        )

    # Persistence 

    def save(self) -> None:
        data = {
            "candidates":            {k: v.to_dict() for k, v in self.candidates.items()},
            "candidate_id_counter":  self.candidate_id_counter,
            "voting_stations":       {k: v.to_dict() for k, v in self.voting_stations.items()},
            "station_id_counter":    self.station_id_counter,
            "polls":                 {k: v.to_dict() for k, v in self.polls.items()},
            "poll_id_counter":       self.poll_id_counter,
            "positions":             {k: v.to_dict() for k, v in self.positions.items()},
            "position_id_counter":   self.position_id_counter,
            "voters":                {k: v.to_dict() for k, v in self.voters.items()},
            "voter_id_counter":      self.voter_id_counter,
            "admins":                {k: v.to_dict() for k, v in self.admins.items()},
            "admin_id_counter":      self.admin_id_counter,
            "votes":                 self.votes,
            "audit_log":             self.audit_log,
        }
        try:
            with open(DATA_FILE, "w") as fh:
                json.dump(data, fh, indent=2)
            from evoting.utils.console import info
            info("Data saved successfully")
        except Exception as exc:
            from evoting.utils.console import error
            error(f"Error saving data: {exc}")

    def load(self) -> None:
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE) as fh:
                raw = json.load(fh)

            self.candidates = {
                int(k): Candidate(v) for k, v in raw.get("candidates", {}).items()
            }
            self.candidate_id_counter = raw.get("candidate_id_counter", 1)

            self.voting_stations = {
                int(k): VotingStation(v) for k, v in raw.get("voting_stations", {}).items()
            }
            self.station_id_counter = raw.get("station_id_counter", 1)

            self.polls = {
                int(k): Poll(v) for k, v in raw.get("polls", {}).items()
            }
            self.poll_id_counter = raw.get("poll_id_counter", 1)

            self.positions = {
                int(k): Position(v) for k, v in raw.get("positions", {}).items()
            }
            self.position_id_counter = raw.get("position_id_counter", 1)

            self.voters = {
                int(k): Voter(v) for k, v in raw.get("voters", {}).items()
            }
            self.voter_id_counter = raw.get("voter_id_counter", 1)

            self.admins = {
                int(k): Admin(v) for k, v in raw.get("admins", {}).items()
            }
            self.admin_id_counter = raw.get("admin_id_counter", 2)

            self.votes     = raw.get("votes", [])
            self.audit_log = raw.get("audit_log", [])

            from evoting.utils.console import info
            info("Data loaded successfully")
        except Exception as exc:
            from evoting.utils.console import error
            error(f"Error loading data: {exc}")


#  Singleton 
store = DataStore()
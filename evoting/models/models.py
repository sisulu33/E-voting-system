from __future__ import annotations
import datetime
from typing import Any


#  Candidate 

class Candidate:
    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    # ---- read-only identity ----
    @property
    def id(self) -> int:         return self._d["id"]
    @property
    def full_name(self) -> str:  return self._d["full_name"]
    @property
    def national_id(self) -> str: return self._d["national_id"]
    @property
    def age(self) -> int:        return self._d["age"]
    @property
    def gender(self) -> str:     return self._d["gender"]
    @property
    def education(self) -> str:  return self._d["education"]
    @property
    def party(self) -> str:      return self._d["party"]
    @property
    def manifesto(self) -> str:  return self._d["manifesto"]
    @property
    def address(self) -> str:    return self._d["address"]
    @property
    def phone(self) -> str:      return self._d["phone"]
    @property
    def email(self) -> str:      return self._d["email"]
    @property
    def years_experience(self) -> int: return self._d["years_experience"]
    @property
    def is_active(self) -> bool: return self._d["is_active"]
    @property
    def is_approved(self) -> bool: return self._d["is_approved"]
    @property
    def created_by(self) -> str: return self._d["created_by"]

    # ---- mutations ----
    def deactivate(self) -> None:      self._d["is_active"] = False
    def update(self, **kwargs) -> None:
        allowed = {"full_name", "party", "manifesto", "phone", "email",
                   "address", "years_experience"}
        for k, v in kwargs.items():
            if k in allowed:
                self._d[k] = v

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        cid: int, full_name: str, national_id: str, dob_str: str, age: int,
        gender: str, education: str, party: str, manifesto: str, address: str,
        phone: str, email: str, years_experience: int, created_by: str,
    ) -> "Candidate":
        return Candidate({
            "id": cid, "full_name": full_name, "national_id": national_id,
            "date_of_birth": dob_str, "age": age, "gender": gender,
            "education": education, "party": party, "manifesto": manifesto,
            "address": address, "phone": phone, "email": email,
            "has_criminal_record": False, "years_experience": years_experience,
            "is_active": True, "is_approved": True,
            "created_at": str(datetime.datetime.now()), "created_by": created_by,
        })


#  VotingStation 

class VotingStation:
    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    @property
    def id(self) -> int:           return self._d["id"]
    @property
    def name(self) -> str:         return self._d["name"]
    @property
    def location(self) -> str:     return self._d["location"]
    @property
    def region(self) -> str:       return self._d["region"]
    @property
    def capacity(self) -> int:     return self._d["capacity"]
    @property
    def supervisor(self) -> str:   return self._d["supervisor"]
    @property
    def contact(self) -> str:      return self._d["contact"]
    @property
    def opening_time(self) -> str: return self._d["opening_time"]
    @property
    def closing_time(self) -> str: return self._d["closing_time"]
    @property
    def is_active(self) -> bool:   return self._d["is_active"]

    def deactivate(self) -> None:      self._d["is_active"] = False
    def update(self, **kwargs) -> None:
        allowed = {"name", "location", "region", "capacity", "supervisor", "contact"}
        for k, v in kwargs.items():
            if k in allowed:
                self._d[k] = v

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        sid: int, name: str, location: str, region: str, capacity: int,
        supervisor: str, contact: str, opening_time: str, closing_time: str,
        created_by: str,
    ) -> "VotingStation":
        return VotingStation({
            "id": sid, "name": name, "location": location, "region": region,
            "capacity": capacity, "registered_voters": 0, "supervisor": supervisor,
            "contact": contact, "opening_time": opening_time,
            "closing_time": closing_time, "is_active": True,
            "created_at": str(datetime.datetime.now()), "created_by": created_by,
        })


#  Position 

class Position:
    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    @property
    def id(self) -> int:               return self._d["id"]
    @property
    def title(self) -> str:            return self._d["title"]
    @property
    def description(self) -> str:      return self._d["description"]
    @property
    def level(self) -> str:            return self._d["level"]
    @property
    def max_winners(self) -> int:      return self._d["max_winners"]
    @property
    def min_candidate_age(self) -> int: return self._d["min_candidate_age"]
    @property
    def is_active(self) -> bool:       return self._d["is_active"]

    def deactivate(self) -> None:      self._d["is_active"] = False
    def update(self, **kwargs) -> None:
        allowed = {"title", "description", "level", "max_winners"}
        for k, v in kwargs.items():
            if k in allowed:
                self._d[k] = v

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        pid: int, title: str, description: str, level: str,
        max_winners: int, min_candidate_age: int, created_by: str,
    ) -> "Position":
        return Position({
            "id": pid, "title": title, "description": description,
            "level": level.capitalize(), "max_winners": max_winners,
            "min_candidate_age": min_candidate_age, "is_active": True,
            "created_at": str(datetime.datetime.now()), "created_by": created_by,
        })


#  Poll 

class Poll:
    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    @property
    def id(self) -> int:               return self._d["id"]
    @property
    def title(self) -> str:            return self._d["title"]
    @property
    def description(self) -> str:      return self._d["description"]
    @property
    def election_type(self) -> str:    return self._d["election_type"]
    @property
    def start_date(self) -> str:       return self._d["start_date"]
    @property
    def end_date(self) -> str:         return self._d["end_date"]
    @property
    def positions(self) -> list:       return self._d["positions"]
    @property
    def station_ids(self) -> list:     return self._d["station_ids"]
    @property
    def status(self) -> str:           return self._d["status"]
    @property
    def total_votes_cast(self) -> int: return self._d["total_votes_cast"]

    def open(self) -> None:            self._d["status"] = "open"
    def close(self) -> None:           self._d["status"] = "closed"
    def increment_votes(self) -> None: self._d["total_votes_cast"] += 1

    def update(self, **kwargs) -> None:
        allowed = {"title", "description", "election_type", "start_date", "end_date"}
        for k, v in kwargs.items():
            if k in allowed:
                self._d[k] = v

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        pid: int, title: str, description: str, election_type: str,
        start_date: str, end_date: str, poll_positions: list,
        station_ids: list, created_by: str,
    ) -> "Poll":
        return Poll({
            "id": pid, "title": title, "description": description,
            "election_type": election_type, "start_date": start_date,
            "end_date": end_date, "positions": poll_positions,
            "station_ids": station_ids, "status": "draft",
            "total_votes_cast": 0,
            "created_at": str(datetime.datetime.now()), "created_by": created_by,
        })


#  Voter 

class Voter:
    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    @property
    def id(self) -> int:                   return self._d["id"]
    @property
    def full_name(self) -> str:            return self._d["full_name"]
    @property
    def national_id(self) -> str:          return self._d["national_id"]
    @property
    def date_of_birth(self) -> str:        return self._d["date_of_birth"]
    @property
    def age(self) -> int:                  return self._d["age"]
    @property
    def gender(self) -> str:               return self._d["gender"]
    @property
    def address(self) -> str:              return self._d["address"]
    @property
    def phone(self) -> str:                return self._d["phone"]
    @property
    def email(self) -> str:                return self._d["email"]
    @property
    def password(self) -> str:             return self._d["password"]
    @property
    def voter_card_number(self) -> str:    return self._d["voter_card_number"]
    @property
    def station_id(self) -> int:           return self._d["station_id"]
    @property
    def is_verified(self) -> bool:         return self._d["is_verified"]
    @property
    def is_active(self) -> bool:           return self._d["is_active"]
    @property
    def has_voted_in(self) -> list:        return self._d["has_voted_in"]
    @property
    def registered_at(self) -> str:        return self._d["registered_at"]

    def verify(self) -> None:              self._d["is_verified"] = True
    def deactivate(self) -> None:          self._d["is_active"] = False
    def record_vote(self, poll_id: int) -> None:
        self._d["has_voted_in"].append(poll_id)
    def set_password(self, hashed: str) -> None:
        self._d["password"] = hashed

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        vid: int, full_name: str, national_id: str, dob_str: str, age: int,
        gender: str, address: str, phone: str, email: str,
        hashed_password: str, voter_card: str, station_id: int,
    ) -> "Voter":
        return Voter({
            "id": vid, "full_name": full_name, "national_id": national_id,
            "date_of_birth": dob_str, "age": age, "gender": gender,
            "address": address, "phone": phone, "email": email,
            "password": hashed_password, "voter_card_number": voter_card,
            "station_id": station_id, "is_verified": False, "is_active": True,
            "has_voted_in": [], "registered_at": str(datetime.datetime.now()),
            "role": "voter",
        })


#  Admin 

class Admin:
    ROLES = {
        "1": "super_admin",
        "2": "election_officer",
        "3": "station_manager",
        "4": "auditor",
    }

    def __init__(self, data: dict[str, Any]) -> None:
        self._d = data

    @property
    def id(self) -> int:           return self._d["id"]
    @property
    def username(self) -> str:     return self._d["username"]
    @property
    def password(self) -> str:     return self._d["password"]
    @property
    def full_name(self) -> str:    return self._d["full_name"]
    @property
    def email(self) -> str:        return self._d["email"]
    @property
    def role(self) -> str:         return self._d["role"]
    @property
    def is_active(self) -> bool:   return self._d["is_active"]

    def deactivate(self) -> None:  self._d["is_active"] = False

    def to_dict(self) -> dict: return self._d

    @staticmethod
    def create(
        aid: int, username: str, hashed_password: str,
        full_name: str, email: str, role: str,
    ) -> "Admin":
        return Admin({
            "id": aid, "username": username, "password": hashed_password,
            "full_name": full_name, "email": email, "role": role,
            "created_at": str(datetime.datetime.now()), "is_active": True,
        })
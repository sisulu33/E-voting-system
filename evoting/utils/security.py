import hashlib
import random
import string


def hash_password(password: str) -> str:
    """Return SHA-256 hex digest of *password*."""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_vote_hash(voter_id: int, poll_id: int, timestamp: str) -> str:
    """Produce a short, unique reference hash for a ballot."""
    raw = f"{voter_id}{poll_id}{timestamp}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def generate_voter_card_number() -> str:
    """Return a random 12-character alphanumeric voter card number."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=12))
"""Shared fake data + login logic for the BOLA/IDOR lab.

Everything is in memory. No real system is involved.
"""
import secrets

# Demo users (passwords are plain text ONLY because this is a throwaway lab).
USERS = {
    "alice": {"id": 1, "password": "alice123"},
    "bob": {"id": 2, "password": "bob123"},
}

# Orders. Each order belongs to exactly one user (owner_id).
ORDERS = {
    1: {"id": 1, "owner_id": 1, "item": "Laptop", "address": "12 Nile St, Alexandria", "card_last4": "4417"},
    2: {"id": 2, "owner_id": 1, "item": "Headphones", "address": "12 Nile St, Alexandria", "card_last4": "4417"},
    3: {"id": 3, "owner_id": 2, "item": "Phone", "address": "5 Corniche Rd, Cairo", "card_last4": "9021"},
    4: {"id": 4, "owner_id": 2, "item": "Keyboard", "address": "5 Corniche Rd, Cairo", "card_last4": "9021"},
}

# token -> user_id
TOKENS = {}


def login(username, password):
    """Return a new random token if credentials are valid, else None."""
    user = USERS.get(username)
    if not user or user["password"] != password:
        return None
    token = secrets.token_hex(16)
    TOKENS[token] = user["id"]
    return token


def current_user_id(request):
    """Read 'Authorization: Bearer <token>' and return the user id (or None).

    This is AUTHENTICATION: it answers "who are you?".
    It does NOT answer "are you allowed to touch this object?" (authorization).
    """
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return TOKENS.get(header[len("Bearer "):])

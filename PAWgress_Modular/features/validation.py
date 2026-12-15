"""Shared input validation and password hashing."""
import hashlib

def digest(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def required(value):
    ensure(value, 'Please complete all required fields.')
    return value

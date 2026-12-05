"""Opaque sessions; passwords use salted scrypt, never reversible encryption."""
import hashlib
import hmac
import secrets
from threading import BoundedSemaphore

HASH_SLOT = BoundedSemaphore(1)


class HashBusy(Exception):
    pass


def derive(password: str, salt: bytes) -> bytes:
    # scrypt uses ~128 MiB. Reject concurrent hashes rather than exhausting a pod.
    if not HASH_SLOT.acquire(blocking=False):
        raise HashBusy()
    try:
        return hashlib.scrypt(password.encode(), salt=salt, n=2**17,
                              r=8, p=1, maxmem=256*1024*1024, dklen=32)
    finally:
        HASH_SLOT.release()


def password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    key = derive(password, bytes.fromhex(salt))
    return f"scrypt$131072$8$1${salt}${key.hex()}"


def password_matches(password: str, encoded: str) -> bool:
    try:
        algorithm, n, r, p, salt, expected = encoded.split("$")
        if (algorithm, n, r, p) != ("scrypt", "131072", "8", "1"):
            return False
        actual = derive(password, bytes.fromhex(salt))
        return hmac.compare_digest(actual.hex(), expected)
    except (ValueError, TypeError):
        return False


def token() -> str:
    return secrets.token_urlsafe(32)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

"""High-entropy opaque token generation and storage hashing."""

import base64
import hashlib
import secrets


def generate_opaque_token(nbytes: int = 32) -> str:
    """Generate a URL-safe opaque token with 256 bits of entropy by default."""

    if nbytes < 32:
        raise ValueError("opaque tokens require at least 32 random bytes")
    return base64.urlsafe_b64encode(secrets.token_bytes(nbytes)).rstrip(b"=").decode("ascii")


def hash_opaque_token(token: str) -> str:
    """Hash a high-entropy token before persistence.

    A plain SHA-256 digest is appropriate here because the token already has enough entropy
    to make offline guessing infeasible. Passwords use Argon2id instead.
    """

    return hashlib.sha256(token.encode("utf-8")).hexdigest()

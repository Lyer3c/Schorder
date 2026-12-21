"""Security primitive tests."""

from schorder.platform.security import (
    generate_opaque_token,
    hash_opaque_token,
    hash_password,
    password_needs_rehash,
    verify_password,
)


def test_opaque_tokens_have_entropy_and_stable_hash() -> None:
    first = generate_opaque_token()
    second = generate_opaque_token()

    assert len(first) >= 43
    assert first != second
    assert hash_opaque_token(first) == hash_opaque_token(first)
    assert hash_opaque_token(first) != hash_opaque_token(second)


def test_opaque_tokens_reject_weak_lengths() -> None:
    try:
        generate_opaque_token(16)
    except ValueError as exc:
        assert "32 random bytes" in str(exc)
    else:
        raise AssertionError("weak token length was accepted")


def test_passwords_use_argon2id() -> None:
    password_hash = hash_password("correct horse battery staple")

    assert password_hash.startswith("$argon2id$")
    assert verify_password(password_hash, "correct horse battery staple")
    assert not verify_password(password_hash, "wrong password")
    assert not password_needs_rehash(password_hash)

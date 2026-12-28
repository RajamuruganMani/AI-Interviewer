import sqlite3

import pytest

from services.auth_service import AuthError, AuthService


def test_account_authentication_is_persistent_and_email_case_insensitive(tmp_path):
    database_path = tmp_path / "accounts.sqlite3"
    AuthService(database_path).create_account("Taylor Candidate", "Taylor@example.com", "correct-horse")

    account = AuthService(database_path).authenticate("  TAYLOR@EXAMPLE.COM ", "correct-horse")

    assert account == {"email": "taylor@example.com", "name": "Taylor Candidate"}
    with sqlite3.connect(database_path) as connection:
        salt, password_hash = connection.execute(
            "SELECT password_salt, password_hash FROM accounts"
        ).fetchone()
    assert salt != b"correct-horse"
    assert password_hash != b"correct-horse"


def test_only_matching_email_and_password_authenticate(tmp_path):
    auth = AuthService(tmp_path / "accounts.sqlite3")
    auth.create_account("Taylor Candidate", "taylor@example.com", "correct-horse")

    assert auth.authenticate("taylor@example.com", "incorrect-horse") is None
    assert auth.authenticate("other@example.com", "correct-horse") is None
    assert auth.authenticate("taylor@example.com", "short") is None


def test_duplicate_email_and_invalid_account_fields_are_rejected(tmp_path):
    auth = AuthService(tmp_path / "accounts.sqlite3")
    auth.create_account("Taylor Candidate", "taylor@example.com", "correct-horse")

    with pytest.raises(AuthError, match="already exists"):
        auth.create_account("Another Candidate", "TAYLOR@example.com", "another-password")
    with pytest.raises(AuthError, match="valid email"):
        auth.create_account("Candidate", "not-an-email", "another-password")
    with pytest.raises(AuthError, match="8 and 128"):
        auth.create_account("Candidate", "new@example.com", "short")

import hashlib
import hmac
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path


PASSWORD_ITERATIONS = 600_000
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DEFAULT_DATABASE = Path(__file__).resolve().parent.parent / "data" / "accounts.sqlite3"


class AuthError(ValueError):
    pass


class AuthService:
    def __init__(self, database_path: Path | str = DEFAULT_DATABASE) -> None:
        self.database_path = Path(database_path)

    @staticmethod
    def normalize_email(email: str) -> str:
        normalized = email.strip().lower()
        if len(normalized) > 254 or not EMAIL_PATTERN.fullmatch(normalized):
            raise AuthError("Enter a valid email address.")
        return normalized

    @staticmethod
    def _password_hash(password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
        )

    @staticmethod
    def _ensure_schema(connection: sqlite3.Connection) -> None:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                email TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def create_account(self, name: str, email: str, password: str) -> None:
        clean_name = name.strip()
        normalized_email = self.normalize_email(email)
        if not clean_name or len(clean_name) > 100:
            raise AuthError("Enter your name (up to 100 characters).")
        if len(password) < 8 or len(password) > 128:
            raise AuthError("Choose a password between 8 and 128 characters.")

        salt = secrets.token_bytes(16)
        password_hash = self._password_hash(password, salt)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with closing(sqlite3.connect(self.database_path)) as connection:
                with connection:
                    self._ensure_schema(connection)
                    connection.execute(
                        """
                        INSERT INTO accounts (email, name, password_salt, password_hash)
                        VALUES (?, ?, ?, ?)
                        """,
                        (normalized_email, clean_name, salt, password_hash),
                    )
        except sqlite3.IntegrityError as exc:
            raise AuthError("An account with this email already exists.") from exc

    def authenticate(self, email: str, password: str) -> dict[str, str] | None:
        try:
            normalized_email = self.normalize_email(email)
        except AuthError:
            return None
        if len(password) < 8 or len(password) > 128:
            return None

        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database_path)) as connection:
            self._ensure_schema(connection)
            account = connection.execute(
                "SELECT name, password_salt, password_hash FROM accounts WHERE email = ?",
                (normalized_email,),
            ).fetchone()

        if account is None:
            self._password_hash(password, bytes(16))
            return None
        name, salt, stored_hash = account
        candidate_hash = self._password_hash(password, salt)
        if not hmac.compare_digest(candidate_hash, stored_hash):
            return None
        return {"email": normalized_email, "name": name}

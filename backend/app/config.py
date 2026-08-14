"""
Application configuration.

Everything here can be overridden with environment variables so you never
have to hard-code secrets in the source code.

Example:
    export SECRET_KEY="a-very-secret-key"
"""
import os


class Settings:
    # Used to sign JWT auth tokens. CHANGE THIS IN PRODUCTION!
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    # Algorithm used to sign JWT tokens.
    ALGORITHM: str = "HS256"

    # How long a login token stays valid.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )

    # Where the SQLite database file lives.
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./url_shortener.db")

    # Base URL used to build the full short link shown to users, e.g.
    # http://localhost:8000/abc123
    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")

    # Length of randomly-generated short codes (not custom aliases).
    SHORT_CODE_LENGTH: int = 6


settings = Settings()

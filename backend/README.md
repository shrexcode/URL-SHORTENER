# URL Shortener — Backend (FastAPI)

A REST API for shortening URLs, with user accounts, custom aliases, visit
tracking, and link expiration.

## Tech stack
- **FastAPI** — web framework
- **SQLAlchemy** — ORM
- **SQLite** — database (a single file, `url_shortener.db`, created automatically)
- **passlib (bcrypt)** — password hashing
- **python-jose** — JWT tokens for authentication
- **pytest** — tests

## 1. Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now running at http://localhost:8000

Interactive, auto-generated API docs (Swagger UI) are at:
**http://localhost:8000/docs**

You can try every endpoint directly from that page, including logging in
and clicking "Authorize" to test protected endpoints.

The database file `url_shortener.db` is created automatically the first
time you run the app, and **data persists across restarts** — it's not
in-memory.

## 3. Run the tests

```bash
pytest -v
```

Tests use a separate in-memory SQLite database, so they never touch your
real `url_shortener.db` file.

## 4. Configuration

All configuration is done through environment variables (see `app/config.py`):

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key-change-me` | Used to sign JWT tokens. **Change this in production.** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | How long a login session lasts. |
| `DATABASE_URL` | `sqlite:///./url_shortener.db` | Database connection string. |
| `BASE_URL` | `http://localhost:8000` | Used to build the full short link returned to users. |

Example:
```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export BASE_URL="https://short.example.com"
```

## 5. Project structure

```
backend/
  app/
    main.py        # API routes
    models.py       # Database tables (User, URL)
    schemas.py      # Request/response validation (Pydantic)
    auth.py         # Password hashing + JWT logic
    crud.py         # Database queries
    database.py     # DB engine/session setup
    config.py       # Settings
  tests/
    test_auth.py    # Registration/login tests
    test_urls.py    # URL shortening/auth/expiry tests
  requirements.txt
```

See [`../docs/API.md`](../docs/API.md) for full endpoint documentation.

# URL Shortener

A full-stack URL shortener with user accounts, custom aliases, visit
tracking, and link expiration.

- **Backend**: FastAPI + SQLAlchemy + SQLite ([backend/README.md](backend/README.md))
- **Frontend**: React ([frontend/README.md](frontend/README.md))
- **API docs**: [docs/API.md](docs/API.md)

## Features

- 🔗 Shorten any URL, with an auto-generated or custom short code
- 👤 User registration & secure login (passwords hashed with bcrypt, JWT auth)
- 🔒 Only the owner of a link can view its stats or delete it
- 🔁 Redirect endpoint that tracks the number of visits
- ⏰ Optional expiration date for links
- ✅ Input validation (invalid URLs, duplicate aliases, bad credentials, etc.)
- 💾 Data persists in a SQLite file — restarting the app doesn't lose data
- 🧪 26 automated backend tests covering auth, ownership, and edge cases

## Quick start

You need two terminals — one for the backend, one for the frontend.

**Terminal 1 — backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Backend running at http://localhost:8000 (docs at http://localhost:8000/docs)

**Terminal 2 — frontend**
```bash
cd frontend
npm install
npm start
```
Frontend running at http://localhost:3000

Open http://localhost:3000, create an account, and start shortening URLs!

## Project layout

```
url-shortener/
├── backend/          # FastAPI application
│   ├── app/
│   ├── tests/
│   └── README.md
├── frontend/         # React application
│   ├── src/
│   └── README.md
├── docs/
│   └── API.md        # Full API reference
└── README.md          # (this file)
```

## How it works (for beginners)

1. **`POST /urls`** takes a long URL and creates a random 6-character (or
   custom) short code, saving `{short_code -> original_url}` in the
   database.
2. **`GET /{short_code}`** looks up that code in the database and issues
   an HTTP redirect to the original URL, incrementing a visit counter
   each time.
3. Passwords are never stored as-is — `passlib`/`bcrypt` turns them into
   a one-way hash at registration, and login compares hashes, not
   plaintext.
4. After logging in, the backend gives the frontend a **JWT token** —
   a signed piece of text proving who you are. The frontend stores it in
   `localStorage` and attaches it as an `Authorization: Bearer <token>`
   header on every request that needs to know who you are (e.g. "list my
   URLs").
5. On protected endpoints, the backend checks `url.owner_id == current_user.id`
   before allowing a delete or stats view — this is the "authorization"
   layer that stops one user from touching another user's links.

## Running tests

```bash
cd backend
pytest -v
```

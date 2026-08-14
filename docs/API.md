# API Documentation

Base URL (local dev): `http://localhost:8000`

Interactive docs are also available at `/docs` (Swagger UI) once the
server is running.

All request/response bodies are JSON. Protected endpoints require an
`Authorization: Bearer <token>` header, obtained from `POST /auth/login`.

---

## Auth

### `POST /auth/register`
Create a new account.

**Request body**
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "supersecret123"
}
```
- `username`: 3–50 characters, letters/numbers/underscore only.
- `password`: minimum 8 characters. Stored using bcrypt hashing — never in plaintext.

**Responses**
- `201 Created` → the created user (no password field).
- `400 Bad Request` → username or email already taken.
- `422 Unprocessable Entity` → invalid input (e.g. bad email format, short password).

---

### `POST /auth/login`
Log in and receive a JWT access token.

**Request body**
```json
{ "username": "alice", "password": "supersecret123" }
```

**Responses**
- `200 OK`
  ```json
  { "access_token": "eyJhbGciOi...", "token_type": "bearer" }
  ```
- `401 Unauthorized` → incorrect username or password.

Use the token on subsequent requests:
```
Authorization: Bearer eyJhbGciOi...
```
Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default 60 minutes).

---

### `GET /auth/me` 🔒
Return the logged-in user's profile.

**Responses**
- `200 OK` → `{ "id": 1, "username": "alice", "email": "...", "created_at": "..." }`
- `401 Unauthorized` → missing/invalid/expired token.

---

## URLs

### `POST /urls`
Create a short URL. Works whether or not you're logged in — if you
include a valid `Authorization` header, the link is associated with your
account so you can manage it later; otherwise it's created anonymously.

**Request body**
```json
{
  "original_url": "https://example.com/some/very/long/path",
  "custom_alias": "my-link",
  "expires_at": "2026-12-31T23:59:59Z"
}
```
- `original_url`: required, must be a valid URL.
- `custom_alias`: optional, 3–30 characters (letters, numbers, `-`, `_`). Must be unique.
- `expires_at`: optional ISO-8601 timestamp. Omit for a link that never expires.

**Responses**
- `201 Created`
  ```json
  {
    "id": 12,
    "short_code": "my-link",
    "short_url": "http://localhost:8000/my-link",
    "original_url": "https://example.com/some/very/long/path",
    "visit_count": 0,
    "is_custom_alias": true,
    "created_at": "2026-08-14T10:00:00Z",
    "expires_at": "2026-12-31T23:59:59Z",
    "is_expired": false
  }
  ```
- `409 Conflict` → the requested `custom_alias` is already taken.
- `422 Unprocessable Entity` → invalid URL or invalid alias format.

---

### `GET /urls` 🔒
List the logged-in user's own URLs (paginated, most recent first).

**Query params**: `skip` (default 0), `limit` (default 50, max recommended 100).

**Responses**
- `200 OK` → array of URL objects (same shape as above).
- `401 Unauthorized` → not logged in.

---

### `GET /urls/{short_code}/stats` 🔒
Get details (including visit count) for one of your own links.

**Responses**
- `200 OK` → URL object.
- `403 Forbidden` → the link exists but belongs to another user.
- `404 Not Found` → no link with that short code.

---

### `DELETE /urls/{short_code}` 🔒
Delete one of your own links.

**Responses**
- `204 No Content` → deleted successfully.
- `403 Forbidden` → the link belongs to another user.
- `404 Not Found` → no link with that short code.

---

## Redirect

### `GET /{short_code}`
Redirects to the original URL and increments the visit counter.

**Responses**
- `302 Found` → redirects to `original_url`.
- `404 Not Found` → unknown short code.
- `410 Gone` → the link has expired.

---

## Error format

All errors follow FastAPI's standard shape:
```json
{ "detail": "Human readable error message" }
```
Validation errors (`422`) include field-level detail:
```json
{
  "detail": [
    { "loc": ["body", "original_url"], "msg": "Input should be a valid URL", "type": "..." }
  ]
}
```

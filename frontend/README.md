# URL Shortener — Frontend (React)

A simple React UI for the URL Shortener API: register/log in, shorten
URLs (with optional custom aliases), and manage your links from a
dashboard.

## 1. Setup

Make sure the backend is running first (see `../backend/README.md`),
then:

```bash
cd frontend
npm install
```

## 2. Run the app

```bash
npm start
```

This opens http://localhost:3000 in your browser. By default it talks to
a backend running at `http://localhost:8000`. To point it somewhere
else, create a `.env` file in `frontend/`:

```
REACT_APP_API_URL=https://your-backend-url.com
```

## 3. What's included

- `src/api.js` — a small wrapper around `fetch()` for talking to the backend.
- `src/AuthContext.js` — React Context that tracks whether a user is logged in
  and exposes `login()`, `register()`, `logout()` to the rest of the app.
- `src/components/Home.js` — public page to shorten a URL (works even if
  you're not logged in).
- `src/components/Login.js` / `Register.js` — auth forms.
- `src/components/Dashboard.js` — logged-in users' list of URLs, with
  create/delete and visit counts. Protected by `PrivateRoute.js`, which
  redirects to `/login` if you're not authenticated.

## 4. Build for production

```bash
npm run build
```

This creates an optimized static build in `build/` that you can deploy to
any static host (Netlify, Vercel, S3, nginx, etc.).

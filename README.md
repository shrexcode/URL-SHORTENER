# URL-SHORTENER

A full-stack URL shortening platform built with **FastAPI, React, SQLAlchemy, and SQLite**, featuring user authentication, custom aliases, URL management, visit tracking, and link expiration.

## Overview

URL-SHORTENER provides a simple and secure way to create, manage, and share shortened URLs.

The application supports both **anonymous and authenticated users**. Authenticated users can manage their own shortened links, choose custom aliases, track visits, and delete URLs from their dashboard.

### Key Features

* 🔐 User registration and JWT-based authentication
* 🔑 Secure password hashing with Argon2
* 🔗 Automatic short URL generation
* ✏️ Custom URL aliases
* 👤 User-specific URL management
* 📊 URL visit tracking
* ⏳ Link expiration support
* 🗑️ Delete shortened URLs
* 🌐 RESTful FastAPI backend
* ⚛️ React-based frontend
* 🗄️ SQLAlchemy ORM with SQLite
* 🧪 Automated backend tests with pytest
* 📚 Interactive Swagger API documentation
* 🔒 Protected API endpoints using JWT authentication
* 🌍 CORS support for frontend-backend communication

---

## Tech Stack

### Backend

| Technology          | Purpose                           |
| ------------------- | --------------------------------- |
| **Python**          | Backend programming language      |
| **FastAPI**         | REST API framework                |
| **SQLAlchemy**      | ORM and database interaction      |
| **SQLite**          | Relational database               |
| **Pydantic**        | Data validation and serialization |
| **python-jose**     | JWT authentication                |
| **pwdlib + Argon2** | Secure password hashing           |
| **pytest**          | Automated testing                 |
| **Uvicorn**         | ASGI application server           |

### Frontend

| Technology            | Purpose                         |
| --------------------- | ------------------------------- |
| **React**             | Frontend framework              |
| **JavaScript**        | Application logic               |
| **CSS**               | Styling                         |
| **Fetch API**         | Backend API communication       |
| **React Context API** | Authentication state management |

---

## Architecture

```text
                    ┌─────────────────────┐
                    │       Browser       │
                    │   React Frontend    │
                    │   localhost:3000    │
                    └──────────┬──────────┘
                               │
                         HTTP / REST API
                               │
                               ▼
                    ┌─────────────────────┐
                    │      FastAPI        │
                    │      Backend        │
                    │   localhost:8000    │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │     SQLAlchemy      │
                    │        ORM          │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │       SQLite        │
                    │   url_shortener.db  │
                    └─────────────────────┘
```

---

# Project Structure

```text
URL-SHORTENER/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── auth.py
│   │   ├── crud.py
│   │   ├── database.py
│   │   └── config.py
│   │
│   ├── tests/
│   │   ├── test_auth.py
│   │   └── test_urls.py
│   │
│   ├── requirements.txt
│   └── README.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.js
│   │   │   ├── Home.js
│   │   │   ├── Login.js
│   │   │   ├── Navbar.js
│   │   │   ├── PrivateRoute.js
│   │   │   ├── Register.js
│   │   │   └── UrlRow.js
│   │   │
│   │   ├── App.js
│   │   ├── App.css
│   │   ├── api.js
│   │   ├── AuthContext.js
│   │   └── index.js
│   │
│   ├── package.json
│   └── README.md
│
├── docs/
│   └── API.md
│
├── .gitignore
└── README.md
```

---

# Getting Started

## Prerequisites

Make sure the following are installed:

* **Python 3.10+**
* **Node.js 18+**
* **npm**
* **Git**

Verify your installations:

```bash
python --version
node --version
npm --version
git --version
```

---

# Backend Setup

### 1. Navigate to the backend

```bash
cd backend
```

### 2. Create a virtual environment

Using standard Python:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If you use `uv`:

```bash
uv pip install -r requirements.txt
```

### 4. Start the backend

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

### API Documentation

FastAPI automatically provides interactive API documentation.

**Swagger UI**

```text
http://localhost:8000/docs
```

**ReDoc**

```text
http://localhost:8000/redoc
```

---

# Frontend Setup

Open another terminal.

### 1. Navigate to the frontend

```bash
cd frontend
```

### 2. Install dependencies

```bash
npm install
```

### 3. Start the development server

```bash
npm start
```

The frontend will be available at:

```text
http://localhost:3000
```

By default, the React application communicates with the backend at:

```text
http://localhost:8000
```

---

# Environment Configuration

The backend supports configuration through environment variables.

Create a `.env` file inside `backend/` if you want to override the default configuration.

Example:

```env
SECRET_KEY=replace-with-a-secure-secret
ACCESS_TOKEN_EXPIRE_MINUTES=60
DATABASE_URL=sqlite:///./url_shortener.db
BASE_URL=http://localhost:8000
```

For production, always use a strong randomly generated `SECRET_KEY`.

### Frontend Environment Variables

To configure a different backend URL, create:

```text
frontend/.env
```

Example:

```env
REACT_APP_API_URL=https://your-backend-url.com
```

Do not commit `.env` files or secrets to GitHub.

---

# Authentication

The application uses **JWT-based authentication**.

### Registration

Users can create an account using:

```text
POST /auth/register
```

Passwords are hashed before being stored in the database.

### Login

Users authenticate using:

```text
POST /auth/login
```

A JWT access token is returned after successful authentication.

Protected endpoints require the token using:

```text
Authorization: Bearer <access_token>
```

The FastAPI Swagger interface can also be used to authenticate through the **Authorize** button.

---

# URL Shortening

The application supports two methods of generating short URLs.

### Automatic Short Codes

Users can provide a destination URL and the application automatically generates a unique short code.

Example:

```text
https://example.com/very/long/url
```

becomes:

```text
http://localhost:8000/abc123
```

### Custom Aliases

Users can optionally choose their own alias.

Example:

```text
http://localhost:8000/my-link
```

Custom aliases must be unique.

---

# URL Management

Authenticated users can manage URLs associated with their account.

The dashboard provides functionality to:

* Create shortened URLs
* Use custom aliases
* View created URLs
* Track visit counts
* Delete URLs
* View link information

---

# Link Expiration

URLs can optionally have an expiration time.

Once a link expires, it can no longer be used normally.

This provides basic lifecycle management for temporary links.

---

# Visit Tracking

Each successful visit to a shortened URL can be tracked.

The dashboard exposes visit information so users can monitor how frequently their links are accessed.

---

# API Endpoints

The backend exposes RESTful endpoints for authentication and URL management.

A detailed API reference is available in:

```text
docs/API.md
```

Interactive documentation is also available while the backend is running:

```text
http://localhost:8000/docs
```

---

# Testing

Backend tests are written using **pytest**.

From the `backend` directory:

```bash
pytest -v
```

The test suite uses a separate in-memory SQLite database so tests do not modify the development database.

---

# Database

The application uses SQLite for local development.

The database is created automatically when the backend starts.

Default database:

```text
url_shortener.db
```

The database is intentionally excluded from version control because it contains local application data.

For production deployments, a production-grade database such as **PostgreSQL** is recommended.

---

# Development Workflow

Run the backend:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

In another terminal, run the frontend:

```bash
cd frontend
npm start
```

Then open:

```text
http://localhost:3000
```

---

# Production Considerations

Before deploying this application to production, consider:

* Use PostgreSQL or another production-grade database.
* Store secrets using environment variables or a secret manager.
* Use HTTPS.
* Configure production CORS origins instead of allowing development origins.
* Use a strong `SECRET_KEY`.
* Disable development-only settings.
* Configure proper logging and monitoring.
* Add rate limiting to URL creation and authentication endpoints.
* Validate and sanitize user-provided URLs.
* Configure a production ASGI server and reverse proxy.
* Deploy the React frontend separately or serve its production build through a web server.

---

# Future Improvements

Potential improvements include:

* 📈 Advanced analytics and click statistics
* 🌍 Geographic visit analytics
* 📱 Responsive mobile-first UI
* 🌓 Dark mode
* 📧 Email verification
* 🔄 Password reset functionality
* 🛡️ Rate limiting
* 🚦 API throttling
* 🐘 PostgreSQL support
* 🐳 Docker and Docker Compose
* ☁️ Cloud deployment
* 🔎 QR code generation
* 📊 Advanced dashboard analytics

---

# Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/your-feature
```

3. Make your changes.
4. Run the test suite:

```bash
pytest -v
```

5. Commit your changes:

```bash
git commit -m "Add your feature"
```

6. Push the branch:

```bash
git push origin feature/your-feature
```

7. Open a Pull Request.

---

# License

This project is intended for educational and development purposes.

Add an appropriate open-source license before distributing the project publicly.

---

## Author

**Shreeman Mishra**

Built as a full-stack backend and frontend project demonstrating:

* REST API development
* Authentication and authorization
* Database management
* React frontend development
* API integration
* Automated testing
* Full-stack application architecture

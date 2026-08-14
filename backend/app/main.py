"""
URL Shortener API.

Run locally with:
    uvicorn app.main:app --reload

Interactive API docs will be available at http://localhost:8000/docs
"""
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from . import crud, models, schemas
from .auth import (
    create_access_token,
    get_current_user,
    get_current_user_optional,
)
from .database import Base, engine, get_db

# Creates the SQLite tables on first run. Safe to call every startup --
# it only creates tables that don't already exist, it never wipes data.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener API",
    description="A simple URL shortener with user accounts and custom aliases.",
    version="1.0.0",
)

# Allow the React frontend (running on a different port) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Auth endpoints ====================

@app.post(
    "/auth/register",
    response_model=schemas.UserOut,
    status_code=status.HTTP_201_CREATED,
    tags=["auth"],
)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    """Create a new user account."""
    if crud.get_user_by_username(db, user_in.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    if crud.get_user_by_email(db, user_in.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    try:
        return crud.create_user(db, user_in)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username or email already exists")


@app.post("/auth/login", response_model=schemas.Token, tags=["auth"])
def login(credentials: schemas.LoginRequest, db: Session = Depends(get_db)):
    """Log in with username + password and receive a JWT access token."""
    user = crud.authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(data={"sub": user.username})
    return schemas.Token(access_token=token)


@app.get("/auth/me", response_model=schemas.UserOut, tags=["auth"])
def read_current_user(current_user: models.User = Depends(get_current_user)):
    """Return the profile of the currently logged-in user."""
    return current_user


# ==================== URL endpoints ====================

@app.post(
    "/urls",
    response_model=schemas.URLOut,
    status_code=status.HTTP_201_CREATED,
    tags=["urls"],
)
def shorten_url(
    url_in: schemas.URLCreate,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user_optional),
):
    """
    Create a short URL.

    - Works for both logged-in and anonymous visitors.
    - `custom_alias` is optional. Anonymous users may still request a
      custom alias; only logged-in users can later manage/delete it,
      so a custom alias is recommended for logged-in users.
    - Pydantic validates that `original_url` is a well-formed URL and
      returns a 422 error automatically if it isn't.
    """
    if url_in.custom_alias:
        if crud.get_url_by_short_code(db, url_in.custom_alias):
            raise HTTPException(status_code=409, detail="This custom alias is already taken")

    try:
        db_url = crud.create_url(db, url_in, owner=current_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This custom alias is already taken")

    return crud.url_to_out(db_url)


@app.get("/urls", response_model=list[schemas.URLOut], tags=["urls"])
def list_my_urls(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """List the URLs belonging to the logged-in user (paginated)."""
    urls = crud.get_urls_for_owner(db, current_user.id, skip=skip, limit=limit)
    return [crud.url_to_out(u) for u in urls]


@app.get("/urls/{short_code}/stats", response_model=schemas.URLOut, tags=["urls"])
def get_url_stats(
    short_code: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Get details/visit-count for one of the logged-in user's URLs."""
    db_url = crud.get_url_by_short_code(db, short_code)
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    if db_url.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this URL")
    return crud.url_to_out(db_url)


@app.delete("/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT, tags=["urls"])
def delete_url(
    short_code: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Delete one of your own short URLs. Cannot delete other users' URLs."""
    db_url = crud.get_url_by_short_code(db, short_code)
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    if db_url.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="You do not own this URL")
    crud.delete_url(db, db_url)
    return None


# ==================== Redirect endpoint ====================

@app.get("/{short_code}", tags=["redirect"])
def redirect_to_original(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect a short URL to its original destination and count the visit.
    Returns 404 if the code doesn't exist, or 410 Gone if it has expired.
    """
    db_url = crud.get_url_by_short_code(db, short_code)
    if not db_url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    if crud.is_expired(db_url):
        raise HTTPException(status_code=410, detail="This short URL has expired")

    crud.register_visit(db, db_url)
    return RedirectResponse(url=db_url.original_url)

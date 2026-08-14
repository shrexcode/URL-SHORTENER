"""
Database access functions ("CRUD" = Create, Read, Update, Delete).

Keeping these separate from main.py keeps the API route functions short
and makes the data-access logic easy to unit test.

Note: every function here queries only what it needs (e.g. `.filter(...).first()`)
instead of pulling whole tables into memory.
"""
import random
import string
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from . import models, schemas
from .auth import hash_password, verify_password
from .config import settings

ALPHABET = string.ascii_letters + string.digits


# ---------- Users ----------

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    user = models.User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[models.User]:
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


# ---------- URLs ----------

def _generate_unique_short_code(db: Session) -> str:
    """Generate a random short code, retrying on the rare collision."""
    for _ in range(10):
        code = "".join(random.choices(ALPHABET, k=settings.SHORT_CODE_LENGTH))
        if not get_url_by_short_code(db, code):
            return code
    raise RuntimeError("Could not generate a unique short code, please try again")


def get_url_by_short_code(db: Session, short_code: str) -> Optional[models.URL]:
    return db.query(models.URL).filter(models.URL.short_code == short_code).first()


def create_url(
    db: Session,
    url_in: schemas.URLCreate,
    owner: Optional[models.User],
) -> models.URL:
    is_custom = bool(url_in.custom_alias)
    short_code = url_in.custom_alias if is_custom else _generate_unique_short_code(db)

    db_url = models.URL(
        short_code=short_code,
        original_url=str(url_in.original_url),
        is_custom_alias=is_custom,
        expires_at=url_in.expires_at,
        owner_id=owner.id if owner else None,
    )
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    return db_url


def get_urls_for_owner(db: Session, owner_id: int, skip: int = 0, limit: int = 50):
    """Paginated query -- never loads the whole urls table into memory."""
    return (
        db.query(models.URL)
        .filter(models.URL.owner_id == owner_id)
        .order_by(models.URL.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def delete_url(db: Session, db_url: models.URL) -> None:
    db.delete(db_url)
    db.commit()


def register_visit(db: Session, db_url: models.URL) -> None:
    db_url.visit_count += 1
    db.commit()


def is_expired(db_url: models.URL) -> bool:
    if db_url.expires_at is None:
        return False
    expires_at = db_url.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at < datetime.now(timezone.utc)


def url_to_out(db_url: models.URL) -> schemas.URLOut:
    return schemas.URLOut(
        id=db_url.id,
        short_code=db_url.short_code,
        short_url=f"{settings.BASE_URL}/{db_url.short_code}",
        original_url=db_url.original_url,
        visit_count=db_url.visit_count,
        is_custom_alias=db_url.is_custom_alias,
        created_at=db_url.created_at,
        expires_at=db_url.expires_at,
        is_expired=is_expired(db_url),
    )

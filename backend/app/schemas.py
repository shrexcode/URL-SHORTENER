"""
Pydantic schemas used for request validation and response formatting.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, HttpUrl, field_validator


# ---------- User / Auth schemas ----------

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

    @field_validator("username")
    @classmethod
    def username_valid(cls, v):
        v = v.strip()
        if len(v) < 3 or len(v) > 50:
            raise ValueError("username must be between 3 and 50 characters")
        if not v.replace("_", "").isalnum():
            raise ValueError("username may only contain letters, numbers and underscores")
        return v

    @field_validator("password")
    @classmethod
    def password_valid(cls, v):
        if len(v) < 8:
            raise ValueError("password must be at least 8 characters long")
        return v


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


# ---------- URL schemas ----------

class URLCreate(BaseModel):
    # Pydantic's HttpUrl validates that the string is actually a well-formed
    # URL. This gives us "handle invalid URLs appropriately" for free.
    original_url: HttpUrl
    custom_alias: Optional[str] = None
    expires_at: Optional[datetime] = None

    @field_validator("custom_alias")
    @classmethod
    def alias_valid(cls, v):
        if v is None:
            return v
        v = v.strip()
        if not (3 <= len(v) <= 30):
            raise ValueError("custom_alias must be between 3 and 30 characters")
        if not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError("custom_alias may only contain letters, numbers, - and _")
        return v


class URLOut(BaseModel):
    id: int
    short_code: str
    short_url: str
    original_url: str
    visit_count: int
    is_custom_alias: bool
    created_at: datetime
    expires_at: Optional[datetime] = None
    is_expired: bool

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    detail: str

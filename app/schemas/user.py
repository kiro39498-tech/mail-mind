"""
Pydantic schemas for User-related data validation.
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    name: str | None = None


class UserCreate(UserBase):
    picture_url: str | None = None


class UserResponse(UserBase):
    id: int
    picture_url: str | None = None
    is_active: bool
    created_at: datetime
    has_telegram: bool = False
    has_oauth: bool = False

    class Config:
        from_attributes = True


class UserPreferenceUpdate(BaseModel):
    instant_alerts_enabled: bool | None = None
    daily_digest_enabled: bool | None = None
    digest_hour_utc: int | None = None
    priority_threshold_instant: int | None = None
    priority_threshold_digest: int | None = None
    muted_senders: list[str] | None = None
    important_senders: list[str] | None = None

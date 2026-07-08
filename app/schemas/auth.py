"""
Pydantic schemas for authentication flows.
"""

from pydantic import BaseModel


class OAuthCallbackRequest(BaseModel):
    code: str
    state: str | None = None


class AuthURLResponse(BaseModel):
    auth_url: str
    state: str


class AuthTokenResponse(BaseModel):
    user_id: int
    email: str
    name: str | None = None
    message: str = "Authentication successful"


class TelegramLinkRequest(BaseModel):
    """Request to link a Telegram chat to a user via a linking code."""
    linking_code: str

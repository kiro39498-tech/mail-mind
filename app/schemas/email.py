"""
Pydantic schemas for Email data.
"""

from datetime import datetime
from pydantic import BaseModel


class EmailResponse(BaseModel):
    id: int
    gmail_message_id: str
    subject: str | None = None
    sender: str | None = None
    sender_email: str | None = None
    snippet: str | None = None
    is_unread: bool
    has_attachments: bool
    received_at: datetime | None = None
    primary_category: str | None = None
    priority_score: int | None = None
    summary: str | None = None

    class Config:
        from_attributes = True


class EmailClassificationResponse(BaseModel):
    primary_category: str
    secondary_tags: list[str] | None = None
    confidence: float | None = None
    priority_score: int
    summary: str | None = None
    action_items: list[str] | None = None
    deadlines: list[str] | None = None
    classified_by: str

    class Config:
        from_attributes = True

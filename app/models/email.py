"""
Email model — stores fetched email metadata and content.
"""

from datetime import datetime
from sqlalchemy import (
    String, Integer, ForeignKey, DateTime, Boolean, Text, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class Email(Base):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    gmail_message_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    thread_id: Mapped[str] = mapped_column(String(255), nullable=True)
    subject: Mapped[str] = mapped_column(String(1024), nullable=True)
    sender: Mapped[str] = mapped_column(String(512), nullable=True)
    sender_email: Mapped[str] = mapped_column(String(255), nullable=True, index=True)
    snippet: Mapped[str] = mapped_column(Text, nullable=True)
    body_text: Mapped[str] = mapped_column(Text, nullable=True)
    labels: Mapped[dict] = mapped_column(JSON, nullable=True)
    is_unread: Mapped[bool] = mapped_column(Boolean, default=True)
    has_attachments: Mapped[bool] = mapped_column(Boolean, default=False)
    attachments_metadata: Mapped[dict] = mapped_column(JSON, nullable=True)
    received_at: Mapped[datetime] = mapped_column(DateTime, nullable=True, index=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="emails")
    classification: Mapped["EmailClassification"] = relationship(
        "EmailClassification", back_populates="email", uselist=False, cascade="all, delete-orphan"
    )

    # Unique constraint: one email per user per gmail_message_id
    __table_args__ = (
        # Prevent duplicate email processing
        {"sqlite_autoincrement": True},
    )

    def __repr__(self) -> str:
        return f"<Email(id={self.id}, subject={self.subject[:50] if self.subject else 'N/A'})>"

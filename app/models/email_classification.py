"""
Email Classification model — stores AI classification results.
"""

from datetime import datetime
from sqlalchemy import (
    String, Integer, Float, ForeignKey, DateTime, Text, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class EmailClassification(Base):
    __tablename__ = "email_classifications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("emails.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    primary_category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    secondary_tags: Mapped[list] = mapped_column(JSON, nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    priority_score: Mapped[int] = mapped_column(Integer, default=50)
    summary: Mapped[str] = mapped_column(Text, nullable=True)
    action_items: Mapped[list] = mapped_column(JSON, nullable=True)
    deadlines: Mapped[list] = mapped_column(JSON, nullable=True)
    classified_by: Mapped[str] = mapped_column(
        String(50), default="rule_engine"  # "rule_engine" or "llm"
    )
    processing_time_ms: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    email: Mapped["Email"] = relationship("Email", back_populates="classification")

    def __repr__(self) -> str:
        return f"<EmailClassification(email_id={self.email_id}, category={self.primary_category})>"

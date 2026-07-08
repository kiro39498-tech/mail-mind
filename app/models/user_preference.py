"""
User Preference model — stores per-user notification and processing settings.
"""

from datetime import datetime
from sqlalchemy import Integer, ForeignKey, DateTime, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    instant_alerts_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    daily_digest_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    digest_hour_utc: Mapped[int] = mapped_column(Integer, default=8)
    priority_threshold_instant: Mapped[int] = mapped_column(Integer, default=85)
    priority_threshold_digest: Mapped[int] = mapped_column(Integer, default=50)
    muted_senders: Mapped[list] = mapped_column(JSON, default=list)
    important_senders: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="preferences")

    def __repr__(self) -> str:
        return f"<UserPreference(user_id={self.user_id})>"

"""
Email repository — data access layer for email operations.
"""

from datetime import datetime, timedelta
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.email import Email
from app.models.email_classification import EmailClassification


class EmailRepository:
    """Handles all database operations for Email entity."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, email_id: int) -> Email | None:
        """Get email by ID with classification."""
        result = await self.db.execute(
            select(Email)
            .options(selectinload(Email.classification))
            .where(Email.id == email_id)
        )
        return result.scalar_one_or_none()

    async def get_by_gmail_id(self, user_id: int, gmail_message_id: str) -> Email | None:
        """Check if an email has already been processed (duplicate prevention)."""
        result = await self.db.execute(
            select(Email).where(
                and_(
                    Email.user_id == user_id,
                    Email.gmail_message_id == gmail_message_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: int, **kwargs) -> Email:
        """Create a new email record."""
        email = Email(user_id=user_id, **kwargs)
        self.db.add(email)
        await self.db.flush()
        return email

    async def add_classification(self, email_id: int, **kwargs) -> EmailClassification:
        """Add classification to an email."""
        classification = EmailClassification(email_id=email_id, **kwargs)
        self.db.add(classification)
        await self.db.flush()
        return classification

    async def get_user_emails(
        self,
        user_id: int,
        limit: int = 50,
        offset: int = 0,
        category: str | None = None,
        unread_only: bool = False,
        since: datetime | None = None,
    ) -> list[Email]:
        """Get emails for a user with optional filters."""
        query = (
            select(Email)
            .options(selectinload(Email.classification))
            .where(Email.user_id == user_id)
        )

        if category:
            query = query.join(EmailClassification).where(
                EmailClassification.primary_category == category
            )

        if unread_only:
            query = query.where(Email.is_unread == True)

        if since:
            query = query.where(Email.received_at >= since)

        query = query.order_by(Email.received_at.desc()).limit(limit).offset(offset)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_unprocessed_emails(self, user_id: int) -> list[Email]:
        """Get emails that haven't been classified yet."""
        result = await self.db.execute(
            select(Email)
            .outerjoin(EmailClassification)
            .where(
                and_(
                    Email.user_id == user_id,
                    EmailClassification.id == None,
                )
            )
            .order_by(Email.received_at.desc())
        )
        return list(result.scalars().all())

    async def get_emails_by_priority(
        self,
        user_id: int,
        min_priority: int,
        max_priority: int | None = None,
        since: datetime | None = None,
    ) -> list[Email]:
        """Get emails within a priority score range."""
        query = (
            select(Email)
            .join(EmailClassification)
            .options(selectinload(Email.classification))
            .where(
                and_(
                    Email.user_id == user_id,
                    EmailClassification.priority_score >= min_priority,
                )
            )
        )

        if max_priority is not None:
            query = query.where(EmailClassification.priority_score <= max_priority)

        if since:
            query = query.where(Email.received_at >= since)

        query = query.order_by(EmailClassification.priority_score.desc())

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_today_summary_stats(self, user_id: int) -> dict:
        """Get email statistics for today."""
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        total_result = await self.db.execute(
            select(func.count(Email.id)).where(
                and_(Email.user_id == user_id, Email.received_at >= today_start)
            )
        )
        total = total_result.scalar() or 0

        unread_result = await self.db.execute(
            select(func.count(Email.id)).where(
                and_(
                    Email.user_id == user_id,
                    Email.received_at >= today_start,
                    Email.is_unread == True,
                )
            )
        )
        unread = unread_result.scalar() or 0

        return {"total_today": total, "unread_today": unread}

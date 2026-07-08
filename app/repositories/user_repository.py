"""
User repository — data access layer for user operations.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.models.user_preference import UserPreference


class UserRepository:
    """Handles all database operations for User entity."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        """Get user by ID with related data."""
        result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.oauth_token),
                selectinload(User.telegram_connection),
                selectinload(User.preferences),
            )
            .where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email address."""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_all_active(self) -> list[User]:
        """Get all active users with their tokens and telegram connections."""
        result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.oauth_token),
                selectinload(User.telegram_connection),
                selectinload(User.preferences),
            )
            .where(User.is_active == True)
        )
        return list(result.scalars().all())

    async def create(self, email: str, name: str | None = None, picture_url: str | None = None) -> User:
        """Create a new user."""
        user = User(email=email, name=name, picture_url=picture_url)
        self.db.add(user)
        await self.db.flush()

        # Create default preferences
        preferences = UserPreference(user_id=user.id)
        self.db.add(preferences)
        await self.db.flush()

        return user

    async def get_or_create(self, email: str, name: str | None = None, picture_url: str | None = None) -> tuple[User, bool]:
        """Get existing user or create new one. Returns (user, created)."""
        user = await self.get_by_email(email)
        if user:
            # Update name/picture if provided
            if name and user.name != name:
                user.name = name
            if picture_url and user.picture_url != picture_url:
                user.picture_url = picture_url
            await self.db.flush()
            return user, False

        user = await self.create(email, name, picture_url)
        return user, True

    async def get_by_telegram_chat_id(self, chat_id: int) -> User | None:
        """Get user by their linked Telegram chat_id."""
        from app.models.telegram_connection import TelegramConnection
        result = await self.db.execute(
            select(User)
            .join(TelegramConnection)
            .options(
                selectinload(User.oauth_token),
                selectinload(User.telegram_connection),
                selectinload(User.preferences),
            )
            .where(TelegramConnection.chat_id == chat_id)
            .where(TelegramConnection.is_active == True)
        )
        return result.scalar_one_or_none()

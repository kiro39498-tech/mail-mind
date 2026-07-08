"""
Telegram Connection repository — data access layer for Telegram linking.
"""

from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.telegram_connection import TelegramConnection


class TelegramRepository:
    """Handles all database operations for Telegram connections."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_user_id(self, user_id: int) -> TelegramConnection | None:
        """Get Telegram connection for a user."""
        result = await self.db.execute(
            select(TelegramConnection).where(TelegramConnection.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_chat_id(self, chat_id: int) -> TelegramConnection | None:
        """Get Telegram connection by chat_id."""
        result = await self.db.execute(
            select(TelegramConnection).where(TelegramConnection.chat_id == chat_id)
        )
        return result.scalar_one_or_none()

    async def link_telegram(
        self,
        user_id: int,
        chat_id: int,
        username: str | None = None,
    ) -> TelegramConnection:
        """Link a Telegram chat_id to a user. Updates if already exists."""
        existing = await self.get_by_user_id(user_id)

        if existing:
            existing.chat_id = chat_id
            existing.username = username
            existing.is_active = True
            existing.updated_at = datetime.utcnow()
            await self.db.flush()
            return existing

        connection = TelegramConnection(
            user_id=user_id,
            chat_id=chat_id,
            username=username,
        )
        self.db.add(connection)
        await self.db.flush()
        return connection

    async def deactivate(self, user_id: int) -> bool:
        """Deactivate Telegram connection for a user."""
        connection = await self.get_by_user_id(user_id)
        if connection:
            connection.is_active = False
            connection.updated_at = datetime.utcnow()
            await self.db.flush()
            return True
        return False

    async def get_all_active(self) -> list[TelegramConnection]:
        """Get all active Telegram connections."""
        result = await self.db.execute(
            select(TelegramConnection).where(TelegramConnection.is_active == True)
        )
        return list(result.scalars().all())

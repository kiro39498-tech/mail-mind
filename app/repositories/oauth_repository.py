"""
OAuth Token repository — data access layer for token operations.
"""

from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.oauth_token import OAuthToken
from app.core.security import encrypt_token, decrypt_token


class OAuthRepository:
    """Handles all database operations for OAuth tokens."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_user_id(self, user_id: int) -> OAuthToken | None:
        """Get OAuth token for a user."""
        result = await self.db.execute(
            select(OAuthToken).where(OAuthToken.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def store_tokens(
        self,
        user_id: int,
        access_token: str,
        refresh_token: str,
        token_expiry: datetime,
        scopes: str | None = None,
    ) -> OAuthToken:
        """Store or update encrypted OAuth tokens for a user."""
        existing = await self.get_by_user_id(user_id)

        encrypted_access = encrypt_token(access_token)
        encrypted_refresh = encrypt_token(refresh_token)

        if existing:
            existing.access_token_encrypted = encrypted_access
            existing.refresh_token_encrypted = encrypted_refresh
            existing.token_expiry = token_expiry
            if scopes:
                existing.scopes = scopes
            existing.updated_at = datetime.utcnow()
            await self.db.flush()
            return existing

        token = OAuthToken(
            user_id=user_id,
            access_token_encrypted=encrypted_access,
            refresh_token_encrypted=encrypted_refresh,
            token_expiry=token_expiry,
            scopes=scopes,
        )
        self.db.add(token)
        await self.db.flush()
        return token

    def get_decrypted_access_token(self, oauth_token: OAuthToken) -> str:
        """Decrypt and return the access token."""
        return decrypt_token(oauth_token.access_token_encrypted)

    def get_decrypted_refresh_token(self, oauth_token: OAuthToken) -> str:
        """Decrypt and return the refresh token."""
        return decrypt_token(oauth_token.refresh_token_encrypted)

    async def get_expired_tokens(self) -> list[OAuthToken]:
        """Get all tokens that have expired or will expire soon."""
        result = await self.db.execute(
            select(OAuthToken).where(OAuthToken.token_expiry <= datetime.utcnow())
        )
        return list(result.scalars().all())

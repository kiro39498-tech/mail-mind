"""
Google OAuth 2.0 authentication service.
Handles authorization URL generation, token exchange, and token refresh.
"""

import json
import secrets
from datetime import datetime, timedelta
from pathlib import Path

import httpx
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Path to client secret file
CLIENT_SECRET_PATH = Path(__file__).parent.parent.parent / (
    "client_secret_940463308745-6k4pabjnib93gb9c55v2e7o6o87j6vks.apps.googleusercontent.com.json"
)


def _load_client_config() -> dict:
    """Load Google OAuth client configuration from the client secret JSON file."""
    settings = get_settings()

    # Try loading from file first
    if CLIENT_SECRET_PATH.exists():
        with open(CLIENT_SECRET_PATH) as f:
            config = json.load(f)
            web_config = config.get("web", {})
            return {
                "client_id": web_config["client_id"],
                "client_secret": web_config["client_secret"],
                "auth_uri": web_config["auth_uri"],
                "token_uri": web_config["token_uri"],
            }

    # Fallback to settings
    return {
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "auth_uri": settings.google_auth_uri,
        "token_uri": settings.google_token_uri,
    }


# In-memory state store for OAuth CSRF protection
# In production, use Redis or database-backed store
_oauth_states: dict[str, dict] = {}


def generate_auth_url(telegram_chat_id: int | None = None) -> tuple[str, str]:
    """
    Generate Google OAuth authorization URL.
    
    Args:
        telegram_chat_id: Optional Telegram chat_id to link after auth.
        
    Returns:
        Tuple of (auth_url, state_token)
    """
    settings = get_settings()
    config = _load_client_config()

    state = secrets.token_urlsafe(32)

    # Store state with metadata for verification
    _oauth_states[state] = {
        "created_at": datetime.utcnow().isoformat(),
        "telegram_chat_id": telegram_chat_id,
    }

    scopes = " ".join(settings.google_scopes)

    params = {
        "client_id": config["client_id"],
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": scopes,
        "access_type": "offline",  # Required for refresh token
        "prompt": "consent",  # Force consent to get refresh token
        "state": state,
    }

    auth_url = f"{config['auth_uri']}?" + "&".join(
        f"{k}={v}" for k, v in params.items()
    )

    logger.info("Generated OAuth URL", state=state, has_telegram=telegram_chat_id is not None)
    return auth_url, state


def verify_state(state: str) -> dict | None:
    """
    Verify OAuth state token and return associated metadata.
    Removes state after verification (single-use).
    """
    state_data = _oauth_states.pop(state, None)
    if not state_data:
        logger.warning("Invalid OAuth state", state=state)
        return None

    # Check if state is expired (10 minutes max)
    created = datetime.fromisoformat(state_data["created_at"])
    if datetime.utcnow() - created > timedelta(minutes=10):
        logger.warning("Expired OAuth state", state=state)
        return None

    return state_data


async def exchange_code_for_tokens(code: str) -> dict:
    """
    Exchange authorization code for access and refresh tokens.
    
    Args:
        code: Authorization code from Google callback.
        
    Returns:
        Dict with access_token, refresh_token, expires_in, user_info.
    """
    settings = get_settings()
    config = _load_client_config()

    token_data = {
        "code": code,
        "client_id": config["client_id"],
        "client_secret": config["client_secret"],
        "redirect_uri": settings.google_redirect_uri,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        # Exchange code for tokens
        token_response = await client.post(config["token_uri"], data=token_data)
        token_response.raise_for_status()
        tokens = token_response.json()

        # Get user info
        user_info_response = await client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        user_info_response.raise_for_status()
        user_info = user_info_response.json()

    expiry = datetime.utcnow() + timedelta(seconds=tokens.get("expires_in", 3600))

    logger.info("Token exchange successful", email=user_info.get("email"))

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens.get("refresh_token", ""),
        "token_expiry": expiry,
        "user_info": {
            "email": user_info["email"],
            "name": user_info.get("name"),
            "picture": user_info.get("picture"),
        },
    }


async def refresh_access_token(refresh_token: str) -> dict:
    """
    Refresh an expired access token using the refresh token.
    
    Args:
        refresh_token: The stored refresh token.
        
    Returns:
        Dict with new access_token and expires_in.
    """
    config = _load_client_config()

    token_data = {
        "client_id": config["client_id"],
        "client_secret": config["client_secret"],
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(config["token_uri"], data=token_data)
        response.raise_for_status()
        tokens = response.json()

    expiry = datetime.utcnow() + timedelta(seconds=tokens.get("expires_in", 3600))

    logger.info("Token refresh successful")

    return {
        "access_token": tokens["access_token"],
        "token_expiry": expiry,
    }

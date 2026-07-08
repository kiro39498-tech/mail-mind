"""
SQLAlchemy models for MailMind.
"""

from app.models.user import User
from app.models.oauth_token import OAuthToken
from app.models.telegram_connection import TelegramConnection
from app.models.email import Email
from app.models.email_classification import EmailClassification
from app.models.notification import Notification
from app.models.user_preference import UserPreference
from app.models.processing_log import ProcessingLog

__all__ = [
    "User",
    "OAuthToken",
    "TelegramConnection",
    "Email",
    "EmailClassification",
    "Notification",
    "UserPreference",
    "ProcessingLog",
]

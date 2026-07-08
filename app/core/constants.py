"""
Application-wide constants and enumerations.
"""

from enum import Enum


class EmailCategory(str, Enum):
    """Primary email classification categories."""
    URGENT = "URGENT"
    IMPORTANT = "IMPORTANT"
    ACTION_REQUIRED = "ACTION_REQUIRED"
    INFORMATIONAL = "INFORMATIONAL"
    PROMOTIONAL = "PROMOTIONAL"
    SOCIAL = "SOCIAL"
    SPAM_RISK = "SPAM_RISK"
    IGNORE = "IGNORE"


class NotificationType(str, Enum):
    """Types of notifications sent to users."""
    INSTANT_ALERT = "INSTANT_ALERT"
    DAILY_DIGEST = "DAILY_DIGEST"
    GROUPED_SUMMARY = "GROUPED_SUMMARY"


class ProcessingStatus(str, Enum):
    """Email processing pipeline status."""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


# Gmail categories to monitor
GMAIL_CATEGORIES = [
    "INBOX",
    "SPAM",
    "CATEGORY_PROMOTIONS",
    "CATEGORY_UPDATES",
    "CATEGORY_SOCIAL",
    "IMPORTANT",
    "STARRED",
]

# Priority score thresholds
PRIORITY_INSTANT_ALERT = 85
PRIORITY_DIGEST = 50
PRIORITY_GROUPED = 0

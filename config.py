"""
Configuration management for Links Snap Bot.
Handles environment variables and bot settings.
"""

import os
from typing import Final

# Bot Configuration
BOT_TOKEN: Final[str] = os.getenv("BOT_TOKEN", "")
BOT_NAME: Final[str] = "Links Snap Bot"
BOT_VERSION: Final[str] = "1.0.0"
BOT_USERNAME: Final[str] = os.getenv("BOT_USERNAME", "linksnapbot")

# Database Configuration (Neon PostgreSQL)
DATABASE_URL: Final[str] = os.getenv("DATABASE_URL", "")

# Domain Configuration
SHORT_DOMAIN: Final[str] = os.getenv("SHORT_DOMAIN", "link.snap")
BASE_URL: Final[str] = f"https://{SHORT_DOMAIN}"

# Admin Configuration
ADMIN_USER_IDS: Final[set] = set(
    int(uid.strip()) 
    for uid in os.getenv("ADMIN_USER_IDS", "").split(",") 
    if uid.strip().isdigit()
)

# Link Configuration
SHORT_CODE_LENGTH: Final[int] = 6
MAX_CUSTOM_CODE_LENGTH: Final[int] = 50
MAX_LINKS_PER_USER: Final[int] = 1000  # Free tier limit
MAX_FOLDER_NAME_LENGTH: Final[int] = 50
MAX_TAG_LENGTH: Final[int] = 30
MAX_TAGS_PER_LINK: Final[int] = 10

# Bulk Upload Limits
MAX_BULK_LINKS: Final[int] = 100  # Free tier optimization
MAX_FILE_SIZE: Final[int] = 5 * 1024 * 1024  # 5MB

# Analytics Configuration
ANALYTICS_RETENTION_DAYS: Final[int] = 90  # Free tier optimization
CLEANUP_INTERVAL: Final[int] = 86400  # 24 hours

# Bio Link Configuration
MAX_BIO_LINKS: Final[int] = 20
MAX_BIO_TITLE_LENGTH: Final[int] = 100
MAX_BIO_DESCRIPTION_LENGTH: Final[int] = 500

# QR Code Configuration
QR_CODE_SIZE: Final[int] = 300
QR_CODE_ERROR_CORRECTION: Final[str] = "M"

# Rate Limiting (Free tier optimization)
MAX_OPERATIONS_PER_MINUTE: Final[int] = 10
MAX_OPERATIONS_PER_HOUR: Final[int] = 100

# Channel Configuration
CHANNEL_USERNAME: Final[str] = "@SnapBotHub"
CHANNEL_LINK: Final[str] = "https://t.me/SnapBotHub"

# Feature Flags
ENABLE_ANALYTICS: Final[bool] = True
ENABLE_NOTIFICATIONS: Final[bool] = True
ENABLE_BULK_UPLOAD: Final[bool] = True
ENABLE_PASSWORD_PROTECTION: Final[bool] = True


def validate_config() -> bool:
    """
    Validate that all required configuration is present.
    
    Returns:
        bool: True if config is valid, False otherwise
    """
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN not found in environment variables!")
        print("Please set BOT_TOKEN in your .env file or environment.")
        return False
    
    if not DATABASE_URL:
        print("❌ ERROR: DATABASE_URL not found in environment variables!")
        print("Please set DATABASE_URL (Neon PostgreSQL connection string).")
        return False
    
    # Validate database URL format
    if not DATABASE_URL.startswith(('postgresql://', 'postgres://')):
        print("❌ ERROR: DATABASE_URL must be a valid PostgreSQL connection string!")
        return False
    
    if not ADMIN_USER_IDS:
        print("⚠️  WARNING: No admin users configured.")
        print("   Set ADMIN_USER_IDS in your .env file for admin features.")
    
    return True


def get_bot_info() -> dict:
    """
    Get bot information.
    
    Returns:
        dict: Bot information
    """
    return {
        "name": BOT_NAME,
        "version": BOT_VERSION,
        "username": BOT_USERNAME,
        "domain": SHORT_DOMAIN,
        "channel": CHANNEL_USERNAME
    }

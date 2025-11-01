"""
Links Snap Bot - Main Application
A comprehensive URL shortening and link management bot for Telegram.

Features:
- URL Shortener with auto-generated codes
- Custom short codes (aliases)
- Link redirection with click tracking
- Basic and detailed analytics
- QR code generator
- Link management (view, search, delete)
- Link expiration
- Password-protected links
- Bio link page (Linktree alternative)
- Link folders and tags
- UTM parameter builder
- Bulk link creation
- Click notifications
- Statistics exports

Author: Links Snap Bot Team
Version: 1.0.0
"""

import asyncio
import logging
import sys
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes
)

import config
from handlers import (
    start_handler,
    button_handler,
    url_handler,
    handle_custom_code_input,
    handle_password_input,
    handle_bulk_file,
    handle_utm_input,
    handle_folder_name_input,
    handle_biolink_input
)
from utils import cleanup_old_data

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the bot."""
    logger.error(f"Exception while handling an update: {context.error}")
    
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "❌ <b>An unexpected error occurred!</b>\n\n"
                "Please try again or contact support.\n\n"
                "💁 Join Channel: @SnapBotHub",
                parse_mode='HTML'
            )
        except Exception:
            pass


async def post_init(application: Application) -> None:
    """Post-initialization setup."""
    # Set bot commands
    commands = [
        ("start", "Start the bot and see main menu"),
        ("shorten", "Shorten a URL quickly"),
        ("custom", "Create custom short code"),
        ("mylinks", "View all your links"),
        ("analytics", "View link analytics"),
        ("qr", "Generate QR code"),
        ("biolink", "Manage bio link page"),
        ("folders", "Manage link folders"),
        ("help", "Show help guide"),
        ("cancel", "Cancel current operation")
    ]
    
    await application.bot.set_my_commands(commands)
    logger.info("Bot commands set successfully")
    
    # Start cleanup scheduler
    asyncio.create_task(cleanup_old_data())
    logger.info("Cleanup scheduler started")


def main() -> None:
    """Main function to start the bot."""
    
    # Validate configuration
    if not config.validate_config():
        logger.error("Configuration validation failed!")
        sys.exit(1)
    
    logger.info(f"Starting {config.BOT_NAME} v{config.BOT_VERSION}...")
    
    # Create the Application
    application = (
        Application.builder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    
    # Register command handlers
    application.add_handler(CommandHandler("start", start_handler))
    application.add_handler(CommandHandler("help", start_handler))
    application.add_handler(CommandHandler("shorten", start_handler))
    application.add_handler(CommandHandler("custom", start_handler))
    application.add_handler(CommandHandler("mylinks", start_handler))
    application.add_handler(CommandHandler("analytics", start_handler))
    application.add_handler(CommandHandler("qr", start_handler))
    application.add_handler(CommandHandler("biolink", start_handler))
    application.add_handler(CommandHandler("folders", start_handler))
    application.add_handler(CommandHandler("cancel", start_handler))
    
    # Callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Message handlers for different input types
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND & filters.Regex(r'^https?://'),
            url_handler
        )
    )
    
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_custom_code_input
        )
    )
    
    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            handle_bulk_file
        )
    )
    
    # Error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("Bot is starting... Press Ctrl+C to stop.")
    logger.info(f"Bot name: {config.BOT_NAME}")
    logger.info(f"Version: {config.BOT_VERSION}")
    
    # Run the bot
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True
    )
    
    logger.info("Bot stopped.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

"""URL handler for Links Snap Bot"""
from telegram import Update
from telegram.ext import ContextTypes
from utils.link_utils import create_short_link
import config

async def url_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle URL shortening"""
    url = update.message.text.strip()
    user_id = update.effective_user.id
    
    msg = await update.message.reply_text("🔄 Creating short link...")
    
    result = await create_short_link(user_id, url)
    
    if result['success']:
        short_url = f"{config.BASE_URL}/{result['code']}"
        await msg.edit_text(
            f"✅ <b>Link Created!</b>\n\n"
            f"🔗 <b>Short Link:</b>\n<code>{short_url}</code>\n\n"
            f"📊 <b>Original:</b>\n{url[:100]}...\n\n"
            f"💁 Join Channel: {config.CHANNEL_USERNAME}",
            parse_mode='HTML'
        )
    else:
        await msg.edit_text(f"❌ Error: {result['error']}")

"""
Main menu and button handlers for Links Snap Bot.
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import config
from database import db


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command and show main menu."""
    user = update.effective_user
    
    # Create user in database
    db.create_user(user.id, user.username, user.first_name, user.last_name)
    
    keyboard = [
        [
            InlineKeyboardButton("🔗 Shorten Link", callback_data="shorten"),
            InlineKeyboardButton("✏️ Custom Code", callback_data="custom")
        ],
        [
            InlineKeyboardButton("📊 My Links", callback_data="mylinks"),
            InlineKeyboardButton("📈 Analytics", callback_data="analytics")
        ],
        [
            InlineKeyboardButton("🎨 QR Code", callback_data="qr"),
            InlineKeyboardButton("🔐 Protected Link", callback_data="protected")
        ],
        [
            InlineKeyboardButton("🌳 Bio Page", callback_data="biopage"),
            InlineKeyboardButton("📁 Folders", callback_data="folders")
        ],
        [
            InlineKeyboardButton("📤 Bulk Upload", callback_data="bulk"),
            InlineKeyboardButton("🔔 Notifications", callback_data="notifications")
        ],
        [
            InlineKeyboardButton("📊 UTM Builder", callback_data="utm"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help")
        ]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"👋 <b>Welcome to {config.BOT_NAME}!</b>\n\n"
        "🔗 <b>Your Complete Link Management Solution</b>\n\n"
        "✨ <b>Features:</b>\n"
        "• Shorten any URL instantly\n"
        "• Custom short codes (aliases)\n"
        "• Detailed click analytics\n"
        "• QR code generation\n"
        "• Password protection\n"
        "• Bio link pages (like Linktree)\n"
        "• Organize with folders & tags\n"
        "• Bulk link creation\n"
        "• UTM parameter builder\n"
        "• Click notifications\n\n"
        "💡 <b>Quick Tip:</b> Just send any URL to shorten it!\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all inline keyboard button presses."""
    query = update.callback_query
    await query.answer()
    
    action = query.data
    
    if action == "main_menu":
        await show_main_menu(query)
    elif action == "shorten":
        await show_shorten_menu(query)
    elif action == "custom":
        await show_custom_menu(query)
    elif action == "mylinks":
        await show_my_links(query, context)
    elif action == "analytics":
        await show_analytics_menu(query)
    elif action == "qr":
        await show_qr_menu(query)
    elif action == "protected":
        await show_protected_menu(query)
    elif action == "biopage":
        await show_biopage_menu(query)
    elif action == "folders":
        await show_folders_menu(query, context)
    elif action == "bulk":
        await show_bulk_menu(query)
    elif action == "notifications":
        await show_notifications_menu(query)
    elif action == "utm":
        await show_utm_menu(query)
    elif action == "help":
        await show_help(query)
    elif action.startswith("link_"):
        await show_link_details(query, action, context)
    elif action.startswith("delete_"):
        await delete_link_handler(query, action, context)
    elif action.startswith("qr_"):
        await generate_qr_handler(query, action, context)
    elif action.startswith("analytics_"):
        await show_link_analytics(query, action, context)


async def show_main_menu(query):
    """Show main menu."""
    keyboard = [
        [
            InlineKeyboardButton("🔗 Shorten Link", callback_data="shorten"),
            InlineKeyboardButton("✏️ Custom Code", callback_data="custom")
        ],
        [
            InlineKeyboardButton("📊 My Links", callback_data="mylinks"),
            InlineKeyboardButton("📈 Analytics", callback_data="analytics")
        ],
        [
            InlineKeyboardButton("🎨 QR Code", callback_data="qr"),
            InlineKeyboardButton("🔐 Protected Link", callback_data="protected")
        ],
        [
            InlineKeyboardButton("🌳 Bio Page", callback_data="biopage"),
            InlineKeyboardButton("📁 Folders", callback_data="folders")
        ]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"🏠 <b>Main Menu</b>\n\n"
        "Choose an option below:\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_shorten_menu(query):
    """Show shorten link instructions."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🔗 <b>Shorten Link</b>\n\n"
        "Send me any URL and I'll shorten it instantly!\n\n"
        "<b>Example:</b>\n"
        "<code>https://example.com/very/long/url/here</code>\n\n"
        "➡️ <code>link.snap/abc123</code>\n\n"
        "✨ <b>Your short link will include:</b>\n"
        "• Auto-generated code\n"
        "• Click tracking\n"
        "• Basic analytics\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_custom_menu(query):
    """Show custom code instructions."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    context = query._bot.context if hasattr(query._bot, 'context') else {}
    if 'user_data' not in context:
        context['user_data'] = {}
    context['user_data']['awaiting_custom'] = True
    
    await query.edit_message_text(
        "✏️ <b>Custom Short Code</b>\n\n"
        "Create a memorable short link!\n\n"
        "<b>Step 1:</b> Send me your URL\n"
        "<b>Step 2:</b> I'll ask for your custom code\n\n"
        "<b>Example:</b>\n"
        "URL: https://example.com\n"
        "Custom code: mysite\n"
        "Result: link.snap/mysite\n\n"
        "📝 <b>Rules:</b>\n"
        "• 3-50 characters\n"
        "• Letters, numbers, hyphens only\n"
        "• Must be unique\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_my_links(query, context):
    """Show user's links."""
    user_id = query.from_user.id
    links = db.get_user_links(user_id, limit=10)
    
    if not links:
        keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "📊 <b>My Links</b>\n\n"
            "You haven't created any links yet.\n\n"
            "Send me a URL to get started!\n\n"
            f"💁 Join Channel: {config.CHANNEL_USERNAME}",
            parse_mode='HTML',
            reply_markup=reply_markup
        )
        return
    
    keyboard = []
    for link in links:
        keyboard.append([
            InlineKeyboardButton(
                f"🔗 {link['short_code']} ({link['clicks']} clicks)",
                callback_data=f"link_{link['id']}"
            )
        ])
    
    keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="main_menu")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    stats = db.get_user_stats(user_id)
    
    await query.edit_message_text(
        "📊 <b>My Links</b>\n\n"
        f"📈 Total Links: {stats.get('total_links', 0)}\n"
        f"👆 Total Clicks: {stats.get('total_clicks', 0)}\n\n"
        "Click on any link to see details:\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_analytics_menu(query):
    """Show analytics menu."""
    keyboard = [
        [
            InlineKeyboardButton("📊 All Links", callback_data="analytics_all"),
            InlineKeyboardButton("🔝 Top 10", callback_data="analytics_top")
        ],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "📈 <b>Analytics</b>\n\n"
        "View detailed statistics for your links.\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_qr_menu(query):
    """Show QR code menu."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🎨 <b>QR Code Generator</b>\n\n"
        "Generate QR codes for your short links!\n\n"
        "📱 <b>How to use:</b>\n"
        "1. Go to 'My Links'\n"
        "2. Select a link\n"
        "3. Click 'Generate QR'\n\n"
        "✨ <b>Features:</b>\n"
        "• High resolution (300x300)\n"
        "• PNG format\n"
        "• Error correction\n"
        "• Instant generation\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_protected_menu(query):
    """Show password protection menu."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🔐 <b>Password Protection</b>\n\n"
        "Add password protection to your links!\n\n"
        "🛡️ <b>How it works:</b>\n"
        "1. Create a link\n"
        "2. Set a password\n"
        "3. Share the link\n"
        "4. Visitors must enter password\n\n"
        "🔒 <b>Security:</b>\n"
        "• Strong encryption\n"
        "• No password storage\n"
        "• Secure validation\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_biopage_menu(query):
    """Show bio page menu."""
    keyboard = [
        [
            InlineKeyboardButton("➕ Create Bio Page", callback_data="bio_create"),
            InlineKeyboardButton("✏️ Edit Bio Page", callback_data="bio_edit")
        ],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🌳 <b>Bio Link Page</b>\n\n"
        "Create your own Linktree-style page!\n\n"
        "✨ <b>Features:</b>\n"
        "• Single page with all your links\n"
        "• Custom username (link.snap/your-name)\n"
        "• Add title & description\n"
        "• Multiple link buttons\n"
        "• Easy to share\n\n"
        "🎨 <b>Perfect for:</b>\n"
        "• Social media profiles\n"
        "• Business cards\n"
        "• Content creators\n"
        "• Personal branding\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_folders_menu(query, context):
    """Show folders menu."""
    user_id = query.from_user.id
    folders = db.get_user_folders(user_id)
    
    keyboard = []
    for folder in folders:
        keyboard.append([
            InlineKeyboardButton(
                f"📁 {folder['name']} ({folder['link_count']} links)",
                callback_data=f"folder_{folder['id']}"
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton("➕ New Folder", callback_data="folder_create")
    ])
    keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="main_menu")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "📁 <b>Folders</b>\n\n"
        "Organize your links into folders.\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_bulk_menu(query):
    """Show bulk upload menu."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "📤 <b>Bulk Link Creation</b>\n\n"
        "Create multiple short links at once!\n\n"
        "📋 <b>How to use:</b>\n"
        "1. Prepare a text file (.txt or .csv)\n"
        "2. Add one URL per line\n"
        "3. Send the file to me\n"
        "4. Get all short links instantly\n\n"
        "📝 <b>Format:</b>\n"
        "<code>https://example.com/page1\n"
        "https://example.com/page2\n"
        "https://example.com/page3</code>\n\n"
        "⚡ <b>Limits:</b>\n"
        "• Max 100 URLs per file\n"
        "• File size: 5MB max\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_notifications_menu(query):
    """Show notifications menu."""
    keyboard = [
        [
            InlineKeyboardButton("🔔 Enable", callback_data="notif_enable"),
            InlineKeyboardButton("🔕 Disable", callback_data="notif_disable")
        ],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🔔 <b>Click Notifications</b>\n\n"
        "Get instant notifications when someone clicks your links!\n\n"
        "✨ <b>Features:</b>\n"
        "• Real-time alerts\n"
        "• Click details\n"
        "• Geographic info\n"
        "• Device type\n\n"
        "⚙️ <b>Current Status:</b> Enabled\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_utm_menu(query):
    """Show UTM builder menu."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "📊 <b>UTM Parameter Builder</b>\n\n"
        "Track your marketing campaigns!\n\n"
        "🎯 <b>What are UTM parameters?</b>\n"
        "UTM parameters help you track where your traffic comes from.\n\n"
        "📝 <b>Parameters:</b>\n"
        "• <b>Source:</b> Where traffic comes from (facebook, google)\n"
        "• <b>Medium:</b> Marketing medium (cpc, email, social)\n"
        "• <b>Campaign:</b> Campaign name (summer_sale)\n"
        "• <b>Term:</b> Paid keywords (optional)\n"
        "• <b>Content:</b> Content variation (optional)\n\n"
        "💡 <b>Example:</b>\n"
        "<code>https://site.com/?utm_source=facebook&utm_medium=social&utm_campaign=launch</code>\n\n"
        "Send your URL to start building UTM parameters!\n\n"
        f"💁 Join Channel: {config.CHANNEL_USERNAME}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_help(query):
    """Show help information."""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"ℹ️ <b>{config.BOT_NAME} - Help</b>\n\n"
        "🔗 <b>Quick Start:</b>\n"
        "Just send any URL and get a short link instantly!\n\n"
        "✨ <b>All Features:</b>\n\n"
        "1️⃣ <b>URL Shortening</b>\n"
        "   • Send any URL\n"
        "   • Get instant short link\n"
        "   • Auto-generated code\n\n"
        "2️⃣ <b>Custom Codes</b>\n"
        "   • Choose your own code\n"
        "   • Memorable links\n"
        "   • Brand-friendly\n\n"
        "3️⃣ <b>Analytics</b>\n"
        "   • Total clicks\n"
        "   • Geographic data\n"
        "   • Device stats\n"
        "   • Browser info\n"
        "   • Hourly charts\n\n"
        "4️⃣ <b>QR Codes</b>\n"
        "   • High quality\n"
        "   • Instant generation\n"
        "   • Download & share\n\n"
        "5️⃣ <b>Password Protection</b>\n"
        "   • Secure links\n"
        "   • Private sharing\n\n"
        "6️⃣ <b>Bio Pages</b>\n"
        "   • Linktree alternative\n"
        "   • Multiple links\n"
        "   • Custom branding\n\n"
        "7️⃣ <b>Organization</b>\n"
        "   • Folders\n"
        "   • Tags\n"
        "   • Search\n\n"
        "8️⃣ <b>Bulk Creation</b>\n"
        "   • Upload file\n"
        "   • Multiple links\n"
        "   • Time-saving\n\n"
        "9️⃣ <b>UTM Builder</b>\n"
        "   • Campaign tracking\n"
        "   • Marketing analytics\n\n"
        "🔟 <b>Notifications</b>\n"
        "   • Real-time alerts\n"
        "   • Click updates\n\n"
        f"📞 <b>Support:</b> {config.CHANNEL_USERNAME}\n"
        f"🌐 <b>Domain:</b> {config.SHORT_DOMAIN}\n"
        f"📦 <b>Version:</b> {config.BOT_VERSION}",
        parse_mode='HTML',
        reply_markup=reply_markup
    )


async def show_link_details(query, action, context):
    """Show details for a specific link."""
    link_id = int(action.split('_')[1])
    # Implementation for showing link details
    pass


async def delete_link_handler(query, action, context):
    """Handle link deletion."""
    link_id = int(action.split('_')[1])
    # Implementation for link deletion
    pass


async def generate_qr_handler(query, action, context):
    """Generate QR code for a link."""
    link_id = int(action.split('_')[1])
    # Implementation for QR generation
    pass


async def show_link_analytics(query, action, context):
    """Show analytics for a link."""
    link_id = int(action.split('_')[1])
    # Implementation for showing analytics
    pass

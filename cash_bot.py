import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

# ================== الإعدادات ==================
TOKEN = "8525069138:AAH86VFjD94PTpP3u6GH_GCZ_rjlrEiPShQ"  # التوكن مضاف مباشرة
ADMIN_ID = 239119174
APPROVED_FILE = "approved_users.json"
BLOCKED_FILE = "blocked_users.json"

# ================== إدارة الملفات ==================
def load_users(filename):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()

def save_users(filename, users):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(list(users), f, ensure_ascii=False, indent=2)

approved_users = load_users(APPROVED_FILE)
blocked_users = load_users(BLOCKED_FILE)

# ================== النص الترحيبي ==================
WELCOME_TEXT = (
    "مرحبًا بكم 👋\n\n"
    "تم إنشاء هذا البوت لدعم وتسهيل العمل المتعلق بمشاريع التحويلات النقدية.\n\n"
    "يرجى استخدام القوائم أدناه للوصول إلى الخدمات."
)

# ================== القوائم ==================
def main_menu(is_admin=False):
    keyboard = [
        [InlineKeyboardButton("📁 استيراد ملفات المشاريع", callback_data="menu_projects")],
        [InlineKeyboardButton("🛠️ ملفات مساعدة", callback_data="menu_helpers")],
        [InlineKeyboardButton("📱 تطبيقات", callback_data="menu_apps")],
        [InlineKeyboardButton("🤖 AI", callback_data="menu_ai")]
    ]
    if is_admin:
        keyboard.append(
            [InlineKeyboardButton("👤 إدارة المستخدمين", callback_data="manage_users")]
        )
    return InlineKeyboardMarkup(keyboard)

# ================== /start ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user:
        return

    user_id = user.id
    username = user.username or "no_username"

    if user_id in blocked_users:
        await update.message.reply_text("❌ لا يمكنك استخدام هذا البوت.")
        return

    if user_id not in approved_users:
        keyboard = [[
            InlineKeyboardButton("✅ موافقة", callback_data=f"approve_{user_id}"),
            InlineKeyboardButton("❌ رفض", callback_data=f"reject_{user_id}")
        ]]
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"طلب انضمام جديد:\nID: {user_id}\nUsername: @{username}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        await update.message.reply_text("⏳ تم إرسال طلبك للموافقة.")
        return

    is_admin = user_id == ADMIN_ID
    await update.message.reply_text(
        WELCOME_TEXT,
        reply_markup=main_menu(is_admin)
    )

# ================== أزرار ==================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("approve_"):
        user_id = int(data.split("_")[1])
        approved_users.add(user_id)
        save_users(APPROVED_FILE, approved_users)
        await query.edit_message_text(f"✅ تمت الموافقة على المستخدم {user_id}")

    elif data.startswith("reject_"):
        user_id = int(data.split("_")[1])
        blocked_users.add(user_id)
        save_users(BLOCKED_FILE, blocked_users)
        await query.edit_message_text(f"❌ تم رفض المستخدم {user_id}")

    else:
        await query.edit_message_text("🔘 خيار غير معروف")

# ================== التشغيل ==================
def main():
    if not TOKEN:
        raise ValueError("❌ BOT_TOKEN غير موجود")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
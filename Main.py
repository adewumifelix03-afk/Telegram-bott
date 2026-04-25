import sqlite3
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import *

TOKEN = "8776444524:AAHjm7SN8zQv4O-5_RB8Uux_TYAdy5s25as"
ADMIN_ID = 7903440270
CHANNEL = "@https://t.me/tdlllllllllll"

# ---------------- DATABASE ----------------
conn = sqlite3.connect("v4.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    referrals INTEGER DEFAULT 0,
    premium INTEGER DEFAULT 0,
    vip INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS earnings (
    amount INTEGER
)
""")

conn.commit()

# ---------------- USER ----------------
def get_user(user_id):
    cursor.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()

def add_ref(ref_id):
    cursor.execute("UPDATE users SET referrals = referrals + 1 WHERE user_id=?", (ref_id,))
    conn.commit()

def set_premium(user_id):
    cursor.execute("UPDATE users SET premium=1 WHERE user_id=?", (user_id,))
    conn.commit()

def set_vip(user_id):
    cursor.execute("UPDATE users SET vip=1 WHERE user_id=?", (user_id,))
    conn.commit()

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    get_user(user_id)

    # referral
    if context.args:
        ref = int(context.args[0])
        if ref != user_id:
            add_ref(ref)

    cursor.execute("SELECT referrals, premium, vip FROM users WHERE user_id=?", (user_id,))
    ref, prem, vip = cursor.fetchone()

    if ref >= 5:
        set_premium(user_id)
    if ref >= 12:
        set_vip(user_id)

    bot = await context.bot.get_me()
    link = f"https://t.me/{bot.username}?start={user_id}"

    msg = f"""
🔥 Welcome to Timeless DL Growth Hub

Earn, learn & grow with this bot.

👥 Referrals: {ref}
💎 Premium: {'✅' if prem else '❌'}
👑 VIP: {'✅' if vip else '❌'}

🎁 Invite 5 → Premium
👑 Invite 12 → VIP
"""

    keyboard = [
        [InlineKeyboardButton("🚀 Start Earning", callback_data="funnel")],
        [InlineKeyboardButton("💎 Upgrade", callback_data="upgrade")],
        [InlineKeyboardButton("📈 Content Ideas", callback_data="ideas")],
        [InlineKeyboardButton("📊 TikTok Analyzer", callback_data="tiktok")],
        [InlineKeyboardButton("🛠 VIP Services", callback_data="services")]
    ]

    await update.message.reply_text(msg, reply_markup=InlineKeyboardMarkup(keyboard))

# ---------------- FUNNEL ----------------
async def funnel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    msg = """
💰 HOW TO MAKE MONEY HERE:

1. Get your referral link  : @Bsbsdjsjvsbshhsjshhssbot
2. Invite people  
3. Unlock premium  
4. Sell content/services  
5. contact Admim if you want instant promotion
@IIzabellaAtan

🔥 Or skip and go premium instantly
"""

    await query.message.reply_text(msg)

# ---------------- BUTTONS ----------------
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    cursor.execute("SELECT premium, vip FROM users WHERE user_id=?", (user_id,))
    prem, vip = cursor.fetchone()

    if query.data == "upgrade":
        await query.message.reply_text(
            "💳 Premium ₦1000\nVIP ₦1300\n\n"
            "Acct: 8069031453 opay \nCYRIL OKADONOR\n\n"
            "Send receipt after payment"
        )

    elif query.data == "ideas":
        if prem:
            ideas = [
                "Nobody is telling you this…",
                "This changed my life in 24hrs…",
                "Watch before it gets deleted…"
            ]
            hooks = ["Wait for it 👀", "Don’t skip tCommit changeshis", "This is crazy"]
            hashtags = "#fyp #viral #trending"

            await query.message.reply_text(
                f"🔥 Idea: {random.choice(ideas)}\n"
                f"🎯 Hook: {random.choice(hooks)}\n"
                f"{hashtags}"
            )
        else:
            await query.message.reply_text("❌ Premium only")

    elif query.data == "tiktok":
        await query.message.reply_text("Send stats like: Views 100 Likes 10")

    elif query.data == "services":
        if vip:
            await query.message.reply_text(
                "🛠 VIP Services:\n"
                "• Growth strategy\n• Editing\n• Setup\n\nSend request"
            )
        else:
            await query.message.reply_text("❌ VIP only")

# ---------------- MESSAGES ----------------
async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # receipt
    if update.message.photo:
        await context.bot.forward_message(ADMIN_ID, user_id, update.message.message_id)
        await update.message.reply_text("✅ Sent for approval")
        return

    text = update.message.text.lower()

    # TikTok analyzer
    if "views" in text and "likes" in text:
        try:
            parts = text.split()
            views = int(parts[1])
            likes = int(parts[3])

            rate = (likes / views) * 100

            if rate < 5:
                msg = "⚠️ Low engagement → fix hook"
            elif rate < 10:
                msg = "👍 Average → improve content"
            else:
                msg = "🔥 Good → keep posting"

            await update.message.reply_text(
                f"📊 Engagement: {rate:.2f}%\n{msg}\nPost at 6PM"
            )
        except:
            pass

    # VIP orders
    cursor.execute("SELECT vip FROM users WHERE user_id=?", (user_id,))
    vip = cursor.fetchone()[0]

    if vip:
        await context.bot.send_message(ADMIN_ID, f"🛒 Order from {user_id}:\n{text}")
        await update.message.reply_text("✅ Order received")

# ---------------- ADMIN ----------------
async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    user_id = int(context.args[0])
    set_premium(user_id)

    await context.bot.send_message(user_id, "✅ You are now Premium!")
    await update.message.reply_text("Done")

async def forcevip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    user_id = int(context.args[0])
    set_vip(user_id)

    await update.message.reply_text("VIP given")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(amount) FROM earnings")
    money = cursor.fetchone()[0] or 0

    await update.message.reply_text(f"👥 Users: {users}\n💰 ₦{money}")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    msg = " ".join(context.args)

    cursor.execute("SELECT user_id FROM users")
    all_users = cursor.fetchall()

    for u in all_users:
        try:
            await context.bot.send_message(u[0], msg)
        except:
            pass

    await update.message.reply_text("Broadcast sent")

# ---------------- RUN ----------------
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("approve", approve))
app.add_handler(CommandHandler("forcevip", forcevip))
app.add_handler(CommandHandler("stats", stats))
app.add_handler(CommandHandler("broadcast", broadcast))

app.add_handler(CallbackQueryHandler(funnel, pattern="funnel"))
app.add_handler(CallbackQueryHandler(buttons))

app.add_handler(MessageHandler(filters.ALL, messages))

app.run_polling()

import telebot
import json
import os
from telebot import types

# =============================
# CONFIG (Already Inserted)
# =============================
BOT_TOKEN = "8206435813:AAGf_8lqQwT6MjDbz4HXNlZQf9cs03GofrY"
CHANNEL_1 = "@titanxbotcodess"
CHANNEL_2 = "@buysellclub_titan"
ADMIN_ID = 8472198541  # Your Telegram ID

bot = telebot.TeleBot(BOT_TOKEN)

DATA_FILE = "database.json"

# =============================
# Load / Create JSON database
# =============================
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        db = json.load(f)
else:
    db = {}

def save_db():
    with open(DATA_FILE, "w") as f:
        json.dump(db, f, indent=4)

# =============================
# FORCE JOIN CHECK
# =============================
def is_joined(user_id):
    try:
        s1 = bot.get_chat_member(CHANNEL_1, user_id).status
        s2 = bot.get_chat_member(CHANNEL_2, user_id).status

        if s1 in ["left", "kicked"] or s2 in ["left", "kicked"]:
            return False
        return True
    except:
        return False

def force_join(msg):
    markup = types.InlineKeyboardMarkup()
    b1 = types.InlineKeyboardButton("Join Channel 1", url=f"https://t.me/{CHANNEL_1[1:]}")
    b2 = types.InlineKeyboardButton("Join Channel 2", url=f"https://t.me/{CHANNEL_2[1:]}")
    b3 = types.InlineKeyboardButton("✔ Check", callback_data="recheck")
    markup.add(b1)
    markup.add(b2)
    markup.add(b3)

    bot.reply_to(msg,
                 "⚠ You must join both channels to use this bot.",
                 reply_markup=markup)

# =============================
# /start + REFERRAL SYSTEM
# =============================
@bot.message_handler(commands=['start'])
def start(msg):
    user_id = str(msg.from_user.id)

    # force join check
    if not is_joined(msg.from_user.id):
        return force_join(msg)

    # first time join
    is_new = False
    if user_id not in db:
        db[user_id] = {"points": 0, "referrals": []}
        save_db()
        is_new = True

    # referral check
    parts = msg.text.split()
    if len(parts) > 1 and parts[1].startswith("ref_"):
        ref = parts[1].replace("ref_", "")
        if ref != user_id:
            if user_id not in db[ref]["referrals"]:
                db[ref]["referrals"].append(user_id)
                db[ref]["points"] += 1
                save_db()

    # NEW USER NOTIFY (TO ADMIN)
    if is_new:
        try:
            bot.send_message(
                ADMIN_ID,
                f"🆕 *New User Joined*\n\nID: `{user_id}`",
                parse_mode="Markdown"
            )
        except:
            pass

    # user UI
    ref_link = f"https://t.me/{bot.get_me().username}?start=ref_{user_id}"

    bot.reply_to(msg,
f"""👋 Welcome!

🔗 *Your Referral Link:*  
{ref_link}

⭐ *Points:* {db[user_id]['points']}
👥 *Referrals:* {len(db[user_id]['referrals'])}
""",
parse_mode="Markdown")

# =============================
# /points
# =============================
@bot.message_handler(commands=['points'])
def points(msg):
    user_id = str(msg.from_user.id)

    if not is_joined(msg.from_user.id):
        return force_join(msg)

    bot.reply_to(msg, f"⭐ Your points: {db[user_id]['points']}")

# =============================
# BROADCAST (ADMIN ONLY)
# =============================
@bot.message_handler(commands=['broadcast'])
def broadcast(msg):
    if msg.from_user.id != ADMIN_ID:
        return bot.reply_to(msg, "❌ You are not admin.")

    text = msg.text.replace("/broadcast", "").strip()
    if text == "":
        return bot.reply_to(msg, "Send like this:\n/broadcast Your message")

    sent = 0
    for uid in db.keys():
        try:
            bot.send_message(uid, text)
            sent += 1
        except:
            pass

    bot.reply_to(msg, f"📢 Broadcast sent to {sent} users.")

# =============================
# FORCE JOIN RECHECK
# =============================
@bot.callback_query_handler(func=lambda c: c.data == "recheck")
def recheck(call):
    if is_joined(call.from_user.id):
        bot.answer_callback_query(call.id, "✔ Verified!")
        bot.send_message(call.from_user.id, "You can use the bot now. Type /start")
    else:
        bot.answer_callback_query(call.id, "❌ Join both channels first!")

# =============================
# START BOT
# =============================
bot.infinity_polling()
import logging
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = "9278663272:AAHhH1EF4UXpPSKQG0pisNiqzQ7VaVaeaLg"
OWNER_ID = 8260674915
CURRENCY = "฿"

logging.basicConfig(level=logging.INFO)

conn = sqlite3.connect("numx.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY, name TEXT, balance REAL DEFAULT 0.0,
    spent REAL DEFAULT 0.0, orders INTEGER DEFAULT 0, success INTEGER DEFAULT 0
)""")
cur.execute("""CREATE TABLE IF NOT EXISTS admins (user_id INTEGER PRIMARY KEY)""")
cur.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (OWNER_ID,))
conn.commit()

def ensure_user(uid, name):
    cur.execute("SELECT user_id FROM users WHERE user_id=?", (uid,))
    if not cur.fetchone():
        cur.execute("INSERT INTO users (user_id, name) VALUES (?, ?)", (uid, name))
        conn.commit()

def get_balance(uid):
    cur.execute("SELECT balance FROM users WHERE user_id=?", (uid,))
    r = cur.fetchone()
    return r[0] if r else 0.0

def update_balance(uid, amount):
    cur.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amount, uid))
    conn.commit()

def main_menu(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("شراء أرقام تيليجرام", callback_data="buy_tg"),
         InlineKeyboardButton("شراء أرقام واتساب", callback_data="buy_wa")],
        [InlineKeyboardButton("🎮 شحن الألعاب", callback_data="games")],
        [InlineKeyboardButton("⭐ شحن نجوم تيليجرام", callback_data="stars")],
        [InlineKeyboardButton("شحن الرصيد", callback_data="deposit"),
         InlineKeyboardButton("جمع الرصيد", callback_data="earn")],
        [InlineKeyboardButton("تحويل", callback_data="transfer"),
         InlineKeyboardButton("حسابي", callback_data="account")],
        [InlineKeyboardButton("📋 نسخ الآيدي", callback_data=f"copy_{uid}")],
        [InlineKeyboardButton("متجر الشحن", callback_data="store")],
        [InlineKeyboardButton("↗️ الدعم", url="https://t.me/irocr7"),
         InlineKeyboardButton("↗️ التفاعلات", url="https://t.me/+kkG1u7b8uVg3ZWFk")],
        [InlineKeyboardButton("238", callback_data="page_238")]
    ])

def countries_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇪🇬 مصر ฿15.0", callback_data="c_eg"),
         InlineKeyboardButton("🇨🇦 كندا ฿15.0", callback_data="c_ca")],
        [InlineKeyboardButton("🇲🇦 المغرب ฿15.0", callback_data="c_ma"),
         InlineKeyboardButton("🇩🇿 الجزائر ฿15.0", callback_data="c_dz")],
        [InlineKeyboardButton("🇹🇳 تونس ฿15.0", callback_data="c_tn"),
         InlineKeyboardButton("🇱🇾 ليبيا ฿15.0", callback_data="c_ly")],
        [InlineKeyboardButton("1/4", callback_data="p1"),
         InlineKeyboardButton("⬅️ التالي", callback_data="next")],
        [InlineKeyboardButton("رجوع", callback_data="back_main")]
    ])

def games_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 اكواد فري فاير - جارينا", callback_data="g_ff"),
         InlineKeyboardButton("🎮 بوم بيتش", callback_data="g_pb")],
        [InlineKeyboardButton("🎮 شدات ببجي موبايل", callback_data="g_pubg"),
         InlineKeyboardButton("🎮 شحن فري فاير", callback_data="g_ff2")],
        [InlineKeyboardButton("🎮 ديكا لايف", callback_data="g_dl"),
         InlineKeyboardButton("🎮 واشتراكات ببجي موبايل", callback_data="g_sub")],
        [InlineKeyboardButton("🎮 دلتا فورس - Delta Force", callback_data="g_df")],
        [InlineKeyboardButton("📦 طلباتي", callback_data="my_orders")],
        [InlineKeyboardButton("رجوع", callback_data="back_main")]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    ensure_user(uid, update.effective_user.full_name)
    bal = get_balance(uid)
    text = (
        f"🏠 القائمة الرئيسية\n"
        f"💙 *NUMX* 💙\n\n"
        f"🆔 ID: `{uid}`\n"
        f"💶 الرصيد: {CURRENCY}{bal:.2f}\n\n"
        f"༄•─────(NUMX•BOT)─────•༄"
    )
    await update.message.reply_text(text, reply_markup=main_menu(uid), parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    ensure_user(uid, q.from_user.full_name)
    d = q.data

    if d.startswith("copy_"):
        target_uid = d.split("_")[1]
        await q.message.reply_text(f"📋 آيديك هو:\n`{target_uid}`", parse_mode="Markdown")
        return

    if d in ("buy_tg", "buy_wa"):
        await q.edit_message_text(f"💶 رصيدك: {CURRENCY}{get_balance(uid):.2f}\nاختر الدولة:", reply_markup=countries_menu())
    elif d == "games":
        await q.edit_message_text("🎮 شحن الألعاب\nاختر اللعبة:", reply_markup=games_menu())
    elif d == "stars":
        kb = [[InlineKeyboardButton("⭐ 50 — ฿28.08", callback_data="s_50"), InlineKeyboardButton("⭐ 100 — ฿56.16", callback_data="s_100")],
              [InlineKeyboardButton("⭐ 250 — ฿140.40", callback_data="s_250"), InlineKeyboardButton("⭐ 500 — ฿280.80", callback_data="s_500")],
              [InlineKeyboardButton("📦 طلباتي", callback_data="my_orders")],
              [InlineKeyboardButton("رجوع", callback_data="back_main")]]
        await q.edit_message_text("⭐ شحن نجوم تيليجرام\nاختر الباقة:", reply_markup=InlineKeyboardMarkup(kb))
    elif d == "transfer":
        await q.edit_message_text(
            "💸 تحويل الرصيد\nأرسل رسالة فيها سطرين:\nالسطر الأول: أيدي المستخدم\nالسطر الثاني: المبلغ\n\nمثال:\n511296598\n20",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📋 نسخ الآيدي", callback_data=f"copy_{uid}")],
                                               [InlineKeyboardButton("رجوع", callback_data="back_main")]])
        )
    elif d == "account":
        cur.execute("SELECT name, spent, orders, success FROM users WHERE user_id=?", (uid,))
        r = cur.fetchone()
        await q.edit_message_text(
            f"👤 بيانات حسابك:\n\n"
            f"🆔 الآيدي: `{uid}`\n"
            f"👤 الاسم: {r[0]}\n"
            f"💶 الرصيد: {CURRENCY}{get_balance(uid):.2f}\n"
            f"📊 إجمالي المصروفات: {CURRENCY}{r[1]:.2f}\n"
            f"📞 الأرقام الحالية: {r[2]}\n"
            f"✅ حالاتك الناجحة: {r[3]}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📋 نسخ الآيدي", callback_data=f"copy_{uid}")],
                                               [InlineKeyboardButton("مشترياتي", callback_data="my_orders")],
                                               [InlineKeyboardButton("رجوع", callback_data="back_main")]])
        )
    elif d == "deposit":
        await q.edit_message_text("💳 شحن الرصيد\nتواصل مع الدعم لإضافة الرصيد يدوياً.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع", callback_data="back_main")]]))
    elif d == "earn":
        await q.edit_message_text("🎁 جمع الرصيد\nشارك رابط الإحالة الخاص بك:\nhttps://t.me/numxstore_bot?start=ref_" + str(uid), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع", callback_data="back_main")]]))
    elif d == "store":
        await q.edit_message_text("🛒 متجر الشحن قريباً...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع", callback_data="back_main")]]))
    elif d == "back_main":
        await q.edit_message_text("🏠 القائمة الرئيسية", reply_markup=main_menu(uid))
    else:
        await q.edit_message_text("قريباً...", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("رجوع", callback_data="back_main")]]))

async def handle_transfer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    ensure_user(uid, update.effective_user.full_name)
    lines = update.message.text.strip().split("\n")
    if len(lines) != 2: return
    try:
        target = int(lines[0].strip())
        amount = float(lines[1].strip())
        if amount > 0 and get_balance(uid) >= amount:
            update_balance(uid, -amount)
            ensure_user(target, "مستخدم")
            update_balance(target, amount)
            await update.message.reply_text(f"✅ تم التحويل بنجاح\nإلى: {target}\nالمبلغ: {CURRENCY}{amount:.2f}\nرصيدك المتبقي: {CURRENCY}{get_balance(uid):.2f}")
        else:
            await update.message.reply_text("❌ رصيدك غير كافٍ!")
    except: pass

async def is_admin(uid):
    cur.execute("SELECT user_id FROM admins WHERE user_id=?", (uid,))
    return cur.fetchone() is not None

async def add_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id): return
    if len(context.args) < 2:
        await update.message.reply_text("❌ الاستخدام: /add [المبلغ] [ID]\nمثال: /add 100 8260674915")
        return
    try:
        amount = float(context.args[0])
        target = int(context.args[1])
        ensure_user(target, "مستخدم")
        update_balance(target, amount)
        await update.message.reply_text(f"✅ تم إضافة {CURRENCY}{amount:.2f} لـ {target}\nالرصيد الآن: {CURRENCY}{get_balance(target):.2f}")
    except:
        await update.message.reply_text("❌ خطأ في الأرقام.\nمثال: /add 100 8260674915")

async def deduct_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id): return
    if len(context.args) < 2:
        await update.message.reply_text("❌ الاستخدام: /deduct [المبلغ] [ID]\nمثال: /deduct 20 8260674915")
        return
    try:
        amount = float(context.args[0])
        target = int(context.args[1])
        if get_balance(target) >= amount:
            update_balance(target, -amount)
            await update.message.reply_text(f"✅ تم خصم {CURRENCY}{amount:.2f} من {target}\nالرصيد الآن: {CURRENCY}{get_balance(target):.2f}")
        else:
            await update.message.reply_text("❌ رصيد غير كافٍ.")
    except:
        await update.message.reply_text("❌ خطأ في الأرقام.\nمثال: /deduct 20 8260674915")

async def add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return
    if len(context.args) < 1:
        await update.message.reply_text("❌ الاستخدام: /addadmin [ID]\nمثال: /addadmin 1088375124")
        return
    try:
        target = int(context.args[0].strip())
        cur.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (target,))
        conn.commit()
        await update.message.reply_text(f"✅ تم إضافة {target} كأدمن.")
        try:
            await context.bot.send_message(target, "🎉 مبروك! تم تعيينك أدمن في بوت NUMX.")
        except:
            pass
    except:
        await update.message.reply_text("❌ خطأ. تأكد من الأيدي.\nمثال: /addadmin 1088375124")

async def list_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id): return
    cur.execute("SELECT user_id FROM admins")
    admins = cur.fetchall()
    text = "👑 قائمة الأدمن:\n" + "\n".join([f"`{a[0]}`" for a in admins])
    await update.message.reply_text(text, parse_mode="Markdown")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update.effective_user.id): return
    cur.execute("SELECT COUNT(*), SUM(balance) FROM users")
    r = cur.fetchone()
    await update.message.reply_text(f"📊 الإحصائيات:\n👥 المستخدمين: {r[0]}\n💰 إجمالي الرصيد: {CURRENCY}{(r[1] or 0):.2f}")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return
    if not context.args:
        await update.message.reply_text("❌ الاستخدام: /broadcast [الرسالة]")
        return
    msg = " ".join(context.args)
    cur.execute("SELECT user_id FROM users")
    users_list = cur.fetchall()
    count = 0
    for (u,) in users_list:
        try:
            await context.bot.send_message(u, f"📢 إعلان:\n\n{msg}")
            count += 1
        except:
            pass
    await update.message.reply_text(f"✅ تم إرسال الإعلان لـ {count} مستخدم.")

def main():
    app = Application.builder().token(TOKEN).connect_timeout(30.0).read_timeout(30.0).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_currency))
    app.add_handler(CommandHandler("deduct", deduct_currency))
    app.add_handler(CommandHandler("addadmin", add_admin))
    app.add_handler(CommandHandler("admins", list_admins))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_transfer))
    app.run_polling()

if __name__ == "__main__":
    main()

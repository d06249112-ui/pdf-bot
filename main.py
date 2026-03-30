import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
from PyPDF2 import PdfReader, PdfWriter

# 🔑 BOT TOKEN
BOT_TOKEN = "8645304453:AAEjMe_-biBzGrhWPjgIaq6fE5s50lce0cc"

# 👑 ADMIN ID
ADMIN_ID = 1292053214

user_files = {}
users = set()

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    users.add(user_id)

    await update.message.reply_text(
        "📄 Welcome to PDF Tool Bot 🔥\n\nSend password protected PDF to unlock"
    )

# RECEIVE PDF
async def handle_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    users.add(user_id)

    file = update.message.document

    if not file.file_name.endswith(".pdf"):
        await update.message.reply_text("❌ Send PDF only")
        return

    file_path = f"{user_id}.pdf"

    new_file = await context.bot.get_file(file.file_id)
    await new_file.download_to_drive(file_path)

    user_files[user_id] = file_path

    await update.message.reply_text("🔑 Send PDF password")

# REMOVE PASSWORD
async def remove_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    if user_id not in user_files:
        return

    password = update.message.text
    file_path = user_files[user_id]

    try:
        reader = PdfReader(file_path)

        if reader.is_encrypted:
            reader.decrypt(password)

        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        output_file = f"unlocked_{user_id}.pdf"

        with open(output_file, "wb") as f:
            writer.write(f)

        await update.message.reply_document(
            document=open(output_file, "rb"),
            caption="✅ PDF unlocked successfully!"
        )

        os.remove(file_path)
        os.remove(output_file)

        user_files.pop(user_id)

        await update.message.reply_text(
            "🙏 Thank you for using our bot ❤️\n\nSend more files anytime 😊"
        )

    except:
        await update.message.reply_text("❌ Wrong password or error")

# 📊 USER COUNT
async def users_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        await update.message.reply_text("❌ You are not admin")
        return

    await update.message.reply_text(f"📊 Total Users: {len(users)}")

# 📢 BROADCAST
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        await update.message.reply_text("❌ You are not admin")
        return

    msg = " ".join(context.args)

    if not msg:
        await update.message.reply_text("❌ Usage: /broadcast message")
        return

    count = 0

    for user in users:
        try:
            await context.bot.send_message(chat_id=user, text=msg)
            count += 1
        except:
            pass

    await update.message.reply_text(f"📢 Sent to {count} users")

# APP
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("users", users_count))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(MessageHandler(filters.Document.PDF, handle_pdf))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, remove_password))

print("🔥 PDF Tool Bot Running...")
app.run_polling()

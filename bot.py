import json
import os

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

BOT_TOKEN = os.getenv("8581838748:AAFhe4Fwd4bXQgjwz8GO6L-n-am0KeHYKzs")
ADMIN_CHAT_ID = 139832642
MAP_FILE = "map.json"


def load_map():
    if not os.path.exists(MAP_FILE):
        return {}
    with open(MAP_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_map(data):
    with open(MAP_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Напишите ваш отзыв 💬\n\n"
        "Сообщение увижу только я и отвечу вам здесь."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Ваш ID: {update.effective_chat.id}")


async def user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user_id = update.effective_chat.id

    if user_id == ADMIN_CHAT_ID:
        return

    text = update.message.text or "[не текстовое сообщение]"

    msg = await context.bot.send_message(
        chat_id=ADMIN_CHAT_ID,
        text=(
            f"📩 Новый отзыв\n\n"
            f"{text}\n\n"
            f"Ответьте reply на это сообщение, и бот отправит ответ пользователю."
        ),
    )

    data = load_map()
    data[str(msg.message_id)] = user_id
    save_map(data)

    await update.message.reply_text("Спасибо. Сообщение отправлено 💛")


async def reply_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    if update.effective_chat.id != ADMIN_CHAT_ID:
        return

    if not update.message.reply_to_message:
        return

    data = load_map()
    key = str(update.message.reply_to_message.message_id)

    if key not in data:
        return

    user_id = data[key]

    if update.message.text:
        await context.bot.send_message(chat_id=user_id, text=update.message.text)
        await update.message.reply_text("Ответ отправлен ✅")
        return

    if update.message.document:
        await context.bot.send_document(
            chat_id=user_id,
            document=update.message.document.file_id,
            caption=update.message.caption,
        )
        await update.message.reply_text("Файл отправлен ✅")
        return


app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("myid", myid))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, user_message))
app.add_handler(MessageHandler(filters.ALL, reply_handler))

print("Bot is running...")

app.run_polling()
%%writefile main.py
import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters
from faster_whisper import WhisperModel

# --- Логи ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("BOT_TOKEN not found in .env")

model = WhisperModel("small", compute_type="int8")

async def transcribe_uk(file_path: str):
    logger.info(f"Start transcribing (Ukrainian only): {file_path}")
    segments, _ = model.transcribe(file_path, language="uk", task="transcribe")
    text = "".join([segment.text for segment in segments])
    logger.info("Transcription finished")
    return text.strip()

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info(f"Received voice message from {update.message.from_user.username}")
    sent_msg = await update.message.reply_text("✅ Запит прийнято, обробляю...")

    file = await update.message.voice.get_file()
    file_path = "voice.ogg"
    await file.download_to_drive(file_path)

    text = await transcribe_uk(file_path)
    await update.message.reply_text(f"{text}")

    os.remove(file_path)
    await context.bot.delete_message(chat_id=update.message.chat_id, message_id=sent_msg.message_id)
    logger.info("Processed voice message")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info(f"Received audio message from {update.message.from_user.username}")
    sent_msg = await update.message.reply_text("✅ Запит прийнято, обробляю...")

    file = await update.message.audio.get_file()
    file_path = update.message.audio.file_name or "audio_file"
    await file.download_to_drive(file_path)

    text = await transcribe_uk(file_path)
    await update.message.reply_text(f"{text}")

    os.remove(file_path)
    await context.bot.delete_message(chat_id=update.message.chat_id, message_id=sent_msg.message_id)
    logger.info("Processed audio message")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.AUDIO, handle_audio))

    logger.info("Bot is starting...")
    app.run_polling()
    logger.info("Bot started and polling messages...")

if __name__ == "__main__":
    main()

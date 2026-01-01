import os, asyncio, logging
from telegram import Update, constants
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters, CommandHandler
import yt_dlp

logging.basicConfig(level=logging.INFO)

def progress_hook(d, status_msg, loop):
    if d['status'] == 'downloading':
        p = d.get('_percent_str', '0%')
        try:
            asyncio.run_coroutine_threadsafe(status_msg.edit_text(f"🚀 جاري التحميل... {p}"), loop)
        except: pass

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if not url.startswith("http"): return
    status_msg = await update.message.reply_text("🛰️ جاري المعالجة...")
    loop = asyncio.get_event_loop()
    try:
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': 'downloads/%(title).50s.%(ext)s',
            'progress_hooks': [lambda d: progress_hook(d, status_msg, loop)],
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
            file_path = ydl.prepare_filename(info)
        await update.message.reply_video(video=open(file_path, 'rb'), caption="✅ تم التحميل بنجاح!")
        os.remove(file_path)
        await status_msg.delete()
    except Exception as e:
        await status_msg.edit_text(f"❌ خطأ: {str(e)[:50]}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🌍 البوت شغال أونلاين الآن! ابعت اللينك.")

if __name__ == '__main__':
    TOKEN = '8501222409:AAFWhikhel0_bdyyUtgZdApJWuAABif4oUg'
    if not os.path.exists('downloads'): os.makedirs('downloads')
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_video))
    app.run_polling()

import logging
import sys
from pathlib import Path
from telegram.ext import Application,CommandHandler,ConversationHandler, MessageHandler, filters

sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.config import TOKEN
from db.base import Base
from db.session import engine,SessionLocal
from services.candidate_service import get_or_create_candidate
from services.trial_service import get_active_trial_for_candidate
from db.models import Candidate
from handlers.update import (
    start_update,
    receive_percent,
    receive_comment,
    receive_file,
    done
)

from states import PERCENT, COMMENT, FILE


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


async def start(update,context):
    user = update.effective_user
    
    db = SessionLocal()
    
    try:
        candidate = get_or_create_candidate(
            db          = db,
            telegram_id = user.id,
            username    = user.username,
            full_name   = user.full_name
        )
        
    finally:
        db.close()
        
    await update.message.reply_text(f"Assalomu alaykum, {candidate.full_name}.\n"
        "Siz tizimga ro'yxatdan o'tdingiz."
    )

async def trial(update,context):
    user = update.effective_user
    
    db = SessionLocal()
    try:
        candidate = (
            db.query(Candidate).filter(Candidate.telegram_id == user.id).first())

        if not candidate:
            await update.message.reply_text(
                "Siz ro'yxatdan o'tmagansiz. /start ni bosing."
            )
            
            return
        
        trial = get_active_trial_for_candidate(db, candidate)

        if not trial:
            await update.message.reply_text(
                "Sizga hozircha active trial biriktirilmagan."
            )
            return

        await update.message.reply_text(
            f"📌 Trial: {trial.title}\n"
            f"📝 Tavsif: {trial.description}\n"
            f"⏳ Boshlanish: {trial.start_at}\n"
            f"⌛ Tugash: {trial.end_at}"
        )
    finally:
        db.close()

update_conv = ConversationHandler(
    entry_points=[CommandHandler("update", start_update)],
    states={
        PERCENT: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_percent)
        ],
        COMMENT: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, receive_comment)
        ],
        FILE: [
            MessageHandler(filters.Document.ALL | filters.PHOTO, receive_file),
            CommandHandler("done", done)
        ],
    },
    fallbacks=[CommandHandler("done", done)]
)


    

def main()->None:
    
    Base.metadata.create_all(bind=engine)
    
    app = (Application.builder().token(TOKEN).build())
    
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("trial", trial))
    
    
    app.add_handler(update_conv)
    
      # 🔹 JobQueue mavjud
    job_queue = app.job_queue

    # ⚠️ HOZIRCHA: triallar DB’da bor bo‘lsa, startda schedule qilamiz
    from db.models import Trial
    from services.trial_schedule_service import schedule_trial_jobs

    db = SessionLocal()
    try:
        active_trials = db.query(Trial).filter(Trial.status == "ACTIVE").all()
        for t in active_trials:
            schedule_trial_jobs(job_queue, t)
    finally:
        db.close()
    
    
    app.run_polling()

    
    
if __name__ == "__main__":
    main()

from datetime import datetime, timedelta, timezone
from telegram.ext import ContextTypes
from db.session import SessionLocal
from db.models import Trial, Candidate

UTC = timezone.utc

async def send_start_message(context: ContextTypes.DEFAULT_TYPE):
    trial_id = context.job.data["trial_id"]

    db = SessionLocal()
    try:
        trial = db.query(Trial).get(trial_id)
        candidate = db.query(Candidate).get(trial.candidate_id)

        await context.bot.send_message(
            chat_id=candidate.telegram_id,
            text=(
                "📌 Trial boshlandi.\n\n"
                f"Vazifa: {trial.title}\n"
                f"Muddat: {trial.end_at:%Y-%m-%d %H:%M}"
            )
        )
    finally:
        db.close()


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    trial_id = context.job.data["trial_id"]

    db = SessionLocal()
    try:
        trial = db.query(Trial).get(trial_id)
        if trial.status != "ACTIVE":
            return

        candidate = db.query(Candidate).get(trial.candidate_id)

        await context.bot.send_message(
            chat_id=candidate.telegram_id,
            text="⏰ Eslatma: trial muddati kamaymoqda. /update bilan holat yuboring."
        )
    finally:
        db.close()


async def send_24h_warning(context: ContextTypes.DEFAULT_TYPE):
    trial_id = context.job.data["trial_id"]

    db = SessionLocal()
    try:
        trial = db.query(Trial).get(trial_id)
        if trial.reminded_24h or trial.status != "ACTIVE":
            return

        candidate = db.query(Candidate).get(trial.candidate_id)

        await context.bot.send_message(
            chat_id=candidate.telegram_id,
            text=(
                "⚠️ Trial tugashiga 24 soat qoldi.\n"
                "Majburiy izoh yuboring: /update"
            )
        )

        trial.reminded_24h = True
        db.commit()
    finally:
        db.close()


async def finish_trial(context: ContextTypes.DEFAULT_TYPE):
    trial_id = context.job.data["trial_id"]

    db = SessionLocal()
    try:
        trial = db.query(Trial).get(trial_id)
        if trial.finished_notified:
            return

        candidate = db.query(Candidate).get(trial.candidate_id)

        trial.status = "FINISHED"
        trial.finished_notified = True
        db.commit()

        await context.bot.send_message(
            chat_id=candidate.telegram_id,
            text="✅ Trial muddati yakunlandi. Rahmat!"
        )
    finally:
        db.close()

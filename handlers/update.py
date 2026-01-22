import os

from telegram import Update
from telegram.ext import ContextTypes
from states import PERCENT, COMMENT, FILE
from db.session import SessionLocal
from db.models import Candidate
from services.trial_service import get_active_trial_for_candidate
from services.trial_update_service import create_trial_update
from services.trial_file_service import save_trial_file


UPLOAD_DIR = "uploads"


async def start_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db = SessionLocal()

    try:
        candidate = db.query(Candidate).filter(
            Candidate.telegram_id == user.id
        ).first()

        if not candidate:
            await update.message.reply_text("Avval /start bosing.")
            return -1

        trial = get_active_trial_for_candidate(db, candidate)
        if not trial:
            await update.message.reply_text("Active trial yo‘q.")
            return -1

        context.user_data["trial_id"] = trial.id

        await update.message.reply_text(
            "Necha foiz bajarildi? (0–100)"
        )
        return PERCENT
    finally:
        db.close()

async def receive_percent(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        percent = int(update.message.text)
        if percent < 0 or percent > 100:
            raise ValueError
    except ValueError:
        await update.message.reply_text("0–100 oralig‘ida son kiriting.")
        return PERCENT

    context.user_data["percent"] = percent
    await update.message.reply_text("Izoh yozing.")
    return COMMENT

async def receive_comment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    comment = update.message.text

    db = SessionLocal()
    try:
        create_trial_update(
            db=db,
            trial_id=context.user_data["trial_id"],
            percent=context.user_data["percent"],
            comment=comment
        )
    finally:
        db.close()

    await update.message.reply_text(
        "✅ Holat qabul qilindi. Rahmat."
    )
    context.user_data.clear()
    return -1
async def receive_comment(update, context):
    comment = update.message.text

    context.user_data["comment"] = comment

    await update.message.reply_text(
        "Fayl yuboring (pdf, rasm, log).\n"
        "Agar fayl yo‘q bo‘lsa /done bosing."
    )
    return FILE




async def receive_file(update, context: ContextTypes.DEFAULT_TYPE):
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    message = update.message
    file = None
    file_type = None

    if message.document:
        file = message.document
        file_type = "document"
    elif message.photo:
        file = message.photo[-1]
        file_type = "image"
    else:
        await update.message.reply_text(
            "Faqat rasm yoki hujjat yuboring yoki /done bosing."
        )
        return FILE

    tg_file = await file.get_file()
    file_path = f"{UPLOAD_DIR}/{tg_file.file_unique_id}"
    await tg_file.download_to_drive(file_path)

    # agar hali update yaratilmagan bo‘lsa
    if "update_id" not in context.user_data:
        db = SessionLocal()
        try:
            update_obj = create_trial_update(
                db=db,
                trial_id=context.user_data["trial_id"],
                percent=context.user_data["percent"],
                comment=context.user_data["comment"]
            )
            context.user_data["update_id"] = update_obj.id
        finally:
            db.close()

    db = SessionLocal()
    try:
        save_trial_file(
            db=db,
            update_id=context.user_data["update_id"],
            file_path=file_path,
            file_type=file_type
        )
    finally:
        db.close()

    await update.message.reply_text(
        "📎 Fayl qabul qilindi. Yana yuborishingiz yoki /done bosishingiz mumkin."
    )
    return FILE

async def done(update, context):
    if "update_id" not in context.user_data:
        db = SessionLocal()
        try:
            create_trial_update(
                db=db,
                trial_id=context.user_data["trial_id"],
                percent=context.user_data["percent"],
                comment=context.user_data["comment"]
            )
        finally:
            db.close()

    context.user_data.clear()

    await update.message.reply_text(
        "✅ Holat yakunlandi. Rahmat."
    )
    return -1

import logging
import os
from telegram import ChatPermissions, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(name)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "أهلاً بك! أنا بوت إدارة الكروبات.\n"
            "الأوامر المتاحة (بالرد على رسالة العضو):\n"
            "/mute - كتم العضو\n"
            "/unmute - إلغاء الكتم\n"
            "/ban - حظر العضو"
        )


async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.new_chat_members:
        return
    for member in update.message.new_chat_members:
        if member.is_bot:
            continue
        await update.message.reply_text(f"نورت الكروب يا {member.mention_html()}!", parse_mode="HTML")


async def anti_link(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.text or not update.effective_chat:
        return
    text = msg.text.lower()
    if "http://" in text or "https://" in text or "t.me/" in text or "telegram.me/" in text:
        try:
            member = await context.bot.get_chat_member(update.effective_chat.id, msg.from_user.id)
            if member.status in ("administrator", "creator"):
                return
            await msg.delete()
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=f"يُمنع إرسال الروابط هنا يا {msg.from_user.mention_html()}.",
                parse_mode="HTML",
            )
        except Exception as e:
            logger.warning("Failed anti_link: %s", e)


async def mute_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.reply_to_message or not update.effective_chat:
        return
    target = msg.reply_to_message.from_user
    permissions = ChatPermissions(can_send_messages=False)
    await context.bot.restrict_chat_member(update.effective_chat.id, target.id, permissions=permissions)
    await msg.reply_text(f"تم كتم {target.mention_html()}.", parse_mode="HTML")


async def unmute_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.reply_to_message or not update.effective_chat:
        return
    target = msg.reply_to_message.from_user
    permissions = ChatPermissions(
        can_send_messages=True,
        can_send_audios=True,
        can_send_documents=True,
        can_send_photos=True,
        can_send_videos=True,
        can_send_video_notes=True,
        can_send_voice_notes=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True,
    )
    await context.bot.restrict_chat_member(update.effective_chat.id, target.id, permissions=permissions)
    await msg.reply_text(f"تم إلغاء كتم {target.mention_html()}.", parse_mode="HTML")


async def ban_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg or not msg.reply_to_message or not update.effective_chat:
        return
    target = msg.reply_to_message.from_user
    await context.bot.ban_chat_member(update.effective_chat.id, target.id)
    await msg.reply_text(f"تم حظر {target.mention_html()}.", parse_mode="HTML")


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is not set")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("mute", mute_user))
    app.add_handler(CommandHandler("unmute", unmute_user))
    app.add_handler(CommandHandler("ban", ban_user))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_link))

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if name == "main":
    main()

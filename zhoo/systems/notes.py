"""ملاحظات المجموعة 📝 والبلاغات 🚨.

الملاحظات: «حفظ ملاحظة القوانين» بالرد على أي رسالة (نص، صورة، فيديو، ملف، ملصق...)،
  أو «حفظ ملاحظة الرابط https://...» ⋅ الكل يطلبها بـ «#القوانين» أو «ملاحظة القوانين»
  ⋅ «الملاحظات» ⋅ «حذف ملاحظة الاسم» ⋅ «مسح الملاحظات»
البلاغ: «ابلاغ» بالرد على رسالة مسيئة ← زهو تنادي الإدارة، والإدارة تتصرف بالأزرار (حذف، كتم ساعة، تجاهل).
callback: rb:<d|m|x>:<رقم الرسالة>:<ايدي صاحبها>
"""
from __future__ import annotations

import logging
import time

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest, TelegramError

from zhoo.core import moderation as mod
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import RANK_NAMES, Rank
from zhoo.core.ratelimit import RateLimiter
from zhoo.core.swear import detector
from zhoo.database.db import now
from zhoo.repositories.replies import ReplyItem
from zhoo.systems.replies import capture, send_item, trigger_key

log = logging.getLogger(__name__)
S = "group"
EDIT_RANK = Rank.ADMIN
CLEAR_RANK = Rank.MANAGER
MAX_NOTES = 100
NAME_MAX = 30
REPORT_MUTE = 3600
_report_limiter = RateLimiter(1, 60)


def _key(name: str) -> str:
    return trigger_key(name.lstrip("#"))


async def get_note(svc: Services, chat_id: int, name: str):
    return await svc.db.fetchone("SELECT * FROM notes WHERE chat_id = ? AND name = ?", (chat_id, _key(name)))


@registry.command("note_save", ("حفظ ملاحظة", "حفظ ملاحظه", "اضف ملاحظة", "اضف ملاحظه"), section=S,
                  min_rank=EDIT_RANK, args="text", usage="الاسم (بالرد) أو الاسم + النص",
                  description="تحفظ رسالة باسم، والكل يطلبها بـ #الاسم 📝", order=90)
async def cmd_save(cx: CommandContext) -> None:
    words = cx.raw_args.split(maxsplit=1)
    name = words[0].lstrip("#") if words else ""
    key = _key(name)
    if not key or len(name) > NAME_MAX:
        await cx.reply(T.NOTE_HOW)
        return
    reply = cx.message.reply_to_message
    if reply is not None:
        item = capture(reply)
    elif len(words) > 1:
        item = ReplyItem("text", None, esc(words[1].strip()))
    else:
        item = None
    if item is None:
        await cx.reply(T.NOTE_HOW)
        return
    if item.text and detector.find(item.text):
        await cx.reply(T.NOTE_BAD)
        return
    svc = cx.services
    exists = await get_note(svc, cx.chat.id, name)
    count = await svc.db.fetchval("SELECT COUNT(*) FROM notes WHERE chat_id = ?", (cx.chat.id,), default=0)
    if exists is None and count >= MAX_NOTES:
        await cx.reply(T.NOTE_LIMIT.format(n=MAX_NOTES))
        return
    await svc.db.execute(
        "INSERT INTO notes (chat_id, name, display, kind, file_id, text, created_by, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (chat_id, name) DO UPDATE SET display = excluded.display, "
        "kind = excluded.kind, file_id = excluded.file_id, text = excluded.text, created_by = excluded.created_by, "
        "created_at = excluded.created_at",
        (cx.chat.id, key, name, item.kind, item.file_id, item.text, cx.user.id, now()))
    await svc.audit.log("note_save", chat_id=cx.chat.id, actor_id=cx.user.id, details={"name": name})
    await cx.reply((T.NOTE_UPDATED if exists else T.NOTE_SAVED).format(name=esc(name)))


async def send_note(svc: Services, msg: Message, chat_id: int, name: str, user) -> bool:
    row = await get_note(svc, chat_id, name)
    if row is None:
        return False
    target = msg.reply_to_message or msg          # إذا الطالب رد على أحد، الملاحظة تنرد عليه
    try:
        await send_item(target, ReplyItem(row["kind"], row["file_id"], row["text"]), user)
    except TelegramError as e:
        log.info("ما گدرت أرسل الملاحظة: %s", e)
        return False
    return True


async def maybe_hashtag(svc: Services, msg: Message, chat, user) -> bool:
    """«#القوانين» برسالة لحالها ← الملاحظة."""
    text = (msg.text or "").strip()
    if not text.startswith("#") or len(text) < 2 or len(text.split()) != 1:
        return False
    return await send_note(svc, msg, chat.id, text, user)


@registry.command("note_get", ("ملاحظة", "ملاحظه"), section=S, args="text", usage="الاسم",
                  description="تطلب ملاحظة محفوظة (أو اكتب #الاسم)", order=91)
async def cmd_get(cx: CommandContext) -> None:
    name = cx.raw_args.strip()
    if not name or not await send_note(cx.services, cx.message, cx.chat.id, name, cx.user):
        await cx.reply(T.NOTE_NOT_FOUND)


@registry.command("note_list", ("الملاحظات", "قائمة الملاحظات"), section=S,
                  description="كل ملاحظات المجموعة", order=92)
async def cmd_list(cx: CommandContext) -> None:
    rows = await cx.services.db.fetchall("SELECT display, kind FROM notes WHERE chat_id = ? ORDER BY display",
                                         (cx.chat.id,))
    if not rows:
        await cx.reply(T.NOTES_EMPTY)
        return
    icons = {"text": "📝", "photo": "🖼", "video": "🎬", "document": "📁", "sticker": "🧸", "voice": "🎙",
             "audio": "🎵", "animation": "🎞", "video_note": "⭕"}
    items = " | ".join(f"{icons.get(r['kind'], '📝')} <code>#{esc(r['display'])}</code>" for r in rows)
    await cx.reply(T.NOTES_LIST.format(n=len(rows), items=items))


@registry.command("note_del", ("حذف ملاحظة", "حذف ملاحظه", "مسح ملاحظة"), section=S, min_rank=EDIT_RANK,
                  args="text", usage="الاسم", description="تحذف ملاحظة", order=93)
async def cmd_del(cx: CommandContext) -> None:
    n = await cx.services.db.execute("DELETE FROM notes WHERE chat_id = ? AND name = ?",
                                     (cx.chat.id, _key(cx.raw_args.strip())))
    await cx.reply(T.NOTE_DELETED if n else T.NOTE_NOT_FOUND)


@registry.command("note_clear", ("مسح الملاحظات", "حذف الملاحظات"), section=S, min_rank=CLEAR_RANK,
                  description="تمسح كل الملاحظات", order=94)
async def cmd_clear(cx: CommandContext) -> None:
    n = await cx.services.db.execute("DELETE FROM notes WHERE chat_id = ?", (cx.chat.id,))
    await cx.services.audit.log("note_clear", chat_id=cx.chat.id, actor_id=cx.user.id, details={"n": n})
    await cx.reply(T.NOTES_CLEARED.format(n=n))


# ── البلاغات ────────────────────────────────────────
def message_link(chat_id: int, message_id: int, username: str | None) -> str:
    if username:
        return f"https://t.me/{username}/{message_id}"
    return f"https://t.me/c/{str(chat_id).removeprefix('-100')}/{message_id}"


@registry.command("report", ("ابلاغ", "إبلاغ", "بلاغ", "بلغ"), section="punish", args="text",
                  usage="بالرد على الرسالة + السبب (اختياري)",
                  description="تبلغ الإدارة عن رسالة مسيئة 🚨", order=50)
async def cmd_report(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    if reply is None or reply.from_user is None:
        await cx.reply(T.REPORT_HOW)
        return
    target = reply.from_user
    svc = cx.services
    if target.id in (cx.user.id, cx.bot.id) or await svc.perms.rank_of(cx.bot, cx.chat.id, target.id) >= Rank.ADMIN:
        await cx.reply(T.REPORT_INVALID)
        return
    if not _report_limiter.hit((cx.chat.id, cx.user.id)):
        await cx.reply(T.REPORT_SLOW)
        return
    admins = await svc.perms.admins(cx.bot, cx.chat.id)
    staff = [m.user for m in admins.values() if not m.user.is_bot and not getattr(m, "is_anonymous", False)][:5]
    tags = " ".join(mention(u.id, "🛡") for u in staff) or T.NONE_VALUE
    reason = esc(cx.raw_args.strip()[:150]) if cx.raw_args.strip() else T.REPORT_NO_REASON
    if cx.raw_args.strip() and detector.find(cx.raw_args):
        reason = T.REPORT_NO_REASON
    kb = InlineKeyboardMarkup([
        [Btn(T.REPORT_BTN_DELETE, callback_data=f"rb:d:{reply.message_id}:{target.id}"),
         Btn(T.REPORT_BTN_MUTE, callback_data=f"rb:m:{reply.message_id}:{target.id}")],
        [Btn(T.REPORT_BTN_IGNORE, callback_data=f"rb:x:{reply.message_id}:{target.id}")],
    ])
    await svc.audit.log("report", chat_id=cx.chat.id, actor_id=cx.user.id, target_id=target.id,
                        details={"msg": reply.message_id})
    await cx.reply(T.REPORT_SENT.format(
        reporter=mention(cx.user.id, cx.user.full_name), target=mention(target.id, target.full_name),
        link=message_link(cx.chat.id, reply.message_id, cx.chat.username), reason=reason, tags=tags),
        reply_markup=kb)


async def on_report_button(q, msg: Message, svc: Services, bot, action: str, msg_raw: str, uid_raw: str) -> None:
    if not msg_raw.isdigit() or not uid_raw.isdigit() or action not in ("d", "m", "x"):
        await q.answer()
        return
    chat_id, actor = msg.chat.id, q.from_user
    rank = await svc.perms.rank_of(bot, chat_id, actor.id)
    if rank < Rank.ADMIN:
        await q.answer(T.PL_NOT_ALLOWED.format(rank=RANK_NAMES[Rank.ADMIN]), show_alert=True)
        return
    target_msg, target = int(msg_raw), int(uid_raw)
    who = mention(actor.id, actor.full_name)
    if action == "d":
        try:
            await bot.delete_message(chat_id, target_msg)
            result = T.REPORT_DONE_DELETE.format(who=who)
        except TelegramError:
            result = T.REPORT_DONE_GONE.format(who=who)
    elif action == "m":
        if await svc.perms.rank_of(bot, chat_id, target) >= Rank.ADMIN:
            await q.answer(T.REPORT_INVALID, show_alert=True)
            return
        try:
            await bot.delete_message(chat_id, target_msg)
        except TelegramError:
            pass
        until = int(time.time()) + REPORT_MUTE
        try:
            await mod.apply(bot, chat_id, target, "mute", until)
        except TelegramError:
            await q.answer(T.PUNISH_FAILED.replace(f"{T.BULLET} ", ""), show_alert=True)
            return
        await svc.punishments.add(chat_id, target, "mute", actor.id, T.REPORT_MUTE_REASON, until)
        await svc.audit.log("mute", chat_id=chat_id, actor_id=actor.id, target_id=target,
                            details={"seconds": REPORT_MUTE, "reason": T.REPORT_MUTE_REASON})
        result = T.REPORT_DONE_MUTE.format(who=who)
    else:
        result = T.REPORT_DONE_IGNORE.format(who=who)
    await q.answer("✅")
    try:
        await msg.edit_text((msg.text_html or "") + "\n━━━━━━━━━━━━━━\n" + result, reply_markup=None)
    except BadRequest:
        pass

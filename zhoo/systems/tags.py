"""الوسوم 🏷: وسم العضو بتيليجرام نفسه (يطلع جنب اسمه بالمجموعة).

- الإدارة تعدّل وسم أي عضو رتبته أقل: «تعديل وسمه» بالرد، وإذا ما كتب الوسم زهو تسأله عنه.
- العضو يضيف وسمه بنفسه إذا الوسوم مفتوحة: «اضف وسم نجمة».
- «قفل الوسوم» و«فتح الوسوم» يغيرون صلاحية «تعديل الوسم» من تيليجرام نفسه.
- المشرفين: وسمهم هو «اللقب» (custom title)، وتيليجرام يخلي البوت يغيّره بس للي رفعهم البوت.
"""
from __future__ import annotations

import logging

from telegram import ChatMemberAdministrator, ChatMemberOwner, Message
from telegram.constants import TagLimit
from telegram.error import TelegramError

from zhoo.core import conversation
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import mention
from zhoo.core.guards import _EMOJI
from zhoo.core.ranks import Rank
from zhoo.core.swear import detector
from zhoo.core.targets import TargetError, resolve_target
from zhoo.systems import locks
from zhoo.systems.general import reply_target_error

log = logging.getLogger(__name__)
S = "group"
MAX_LEN = int(TagLimit.MAX_TAG_LENGTH)
EDIT_RANK = Rank.ADMIN


def check_tag(text: str) -> str | None:
    """يرجع سبب الرفض (نص) أو None إذا الوسم سليم."""
    if not text:
        return T.TAG_EMPTY
    if len(text) > MAX_LEN:
        return T.TAG_TOO_LONG.format(max=MAX_LEN)
    if _EMOJI.search(text):
        return T.TAG_NO_EMOJI
    low = text.lower()
    if "@" in text or "http" in low or "t.me" in low or "www." in low:
        return T.TAG_NO_LINKS
    if detector.scan(text) is not None:
        return T.TAG_BAD_WORD
    return None


def _clean(text: str) -> str:
    return " ".join((text or "").split())


async def apply(svc: Services, bot, chat_id: int, actor_id: int, uid: int, name: str, tag: str | None) -> str:
    """يغير وسم العضو (None = مسح). يرجع النص اللي تگوله زهو."""
    if tag is not None:
        tag = _clean(tag)
        bad = check_tag(tag)
        if bad:
            return bad
    who = mention(uid, name)
    member = (await svc.perms.admins(bot, chat_id)).get(uid)
    try:
        if isinstance(member, ChatMemberOwner):
            return T.TAG_OWNER
        if isinstance(member, ChatMemberAdministrator):          # المشرف: وسمه = لقبه
            await bot.set_chat_administrator_custom_title(chat_id, uid, tag or "")
        else:
            rights = await svc.perms.bot_rights(bot, chat_id)
            if rights is None:
                return T.TAG_BOT_NOT_ADMIN
            if not getattr(rights, "can_manage_tags", False):
                return T.TAG_NEED_RIGHT
            await bot.set_chat_member_tag(chat_id, uid, tag)
    except TelegramError as e:
        log.info("فشل تغيير الوسم: %s", e)
        err = str(e).lower()
        if isinstance(member, ChatMemberAdministrator):
            return T.TAG_ADMIN_FAIL
        if "not enough rights" in err or "admin" in err or "right" in err:
            return T.TAG_NEED_RIGHT
        if "not found" in err or "participant" in err:
            return T.TAG_NOT_MEMBER
        return T.TAG_FAIL
    await svc.audit.log("tag_set" if tag else "tag_clear", chat_id=chat_id, actor_id=actor_id, target_id=uid,
                        details={"tag": tag})
    if tag is None:
        return T.TAG_CLEARED.format(who=who)
    return T.TAG_DONE.format(who=who, tag=tag)


async def current_tag(svc: Services, bot, chat_id: int, uid: int) -> str | None:
    try:
        m = await bot.get_chat_member(chat_id, uid)
    except TelegramError:
        return None
    return getattr(m, "tag", None) or getattr(m, "custom_title", None)


async def _target(cx: CommandContext, example: str):
    try:
        return await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, example)
        return None


async def _can_touch(cx: CommandContext, uid: int) -> bool:
    if uid == cx.user.id:
        return True
    if await cx.services.perms.rank_of(cx.bot, cx.chat.id, uid) >= cx.rank:
        await cx.reply(T.TAG_HIGHER)
        return False
    return True


# ── الإدارة ─────────────────────────────────────────
@registry.command("tag_edit", ("تعديل وسمه", "تعديل وسمها", "تغيير وسمه", "تغيير وسمها", "وضع وسم", "تعديل الوسم"),
                  section=S, min_rank=EDIT_RANK, args="punish", usage="بالرد + الوسم (اختياري)",
                  description="يعدّل وسم العضو اللي يطلع جنب اسمه 🏷 (وإذا ما كتبت الوسم زهو تسألك)", order=60)
async def cmd_tag_edit(cx: CommandContext) -> None:
    t = await _target(cx, "تعديل وسمه @username نجمة")
    if t is None or not await _can_touch(cx, t.user_id):
        return
    if t.is_bot:
        await cx.reply(T.TAG_NOT_BOT)
        return
    if t.rest.strip():
        await cx.reply(await apply(cx.services, cx.bot, cx.chat.id, cx.user.id, t.user_id, t.name, t.rest))
        return
    cx.services.conversations.start(cx.chat.id, cx.user.id, "tag_edit", "name", uid=t.user_id, name=t.name)
    await cx.reply(T.TAG_ASK.format(who=mention(t.user_id, t.name), max=MAX_LEN))


@registry.command("tag_del", ("مسح وسمه", "مسح وسمها", "حذف وسمه", "حذف وسمها", "ازالة وسمه", "إزالة وسمه"),
                  section=S, min_rank=EDIT_RANK, args="target", usage="بالرد",
                  description="يمسح وسم العضو 🧹", order=61)
async def cmd_tag_del(cx: CommandContext) -> None:
    t = await _target(cx, "مسح وسمه @username")
    if t is None or not await _can_touch(cx, t.user_id):
        return
    await cx.reply(await apply(cx.services, cx.bot, cx.chat.id, cx.user.id, t.user_id, t.name, None))


@registry.command("tags_lock", ("قفل الوسوم", "قفل الوسم", "قفل تعديل الوسم", "منع الوسوم"), section=S,
                  min_rank=locks.EDIT_RANK, description="الأعضاء ما يگدرون يغيرون وسمهم (من تيليجرام نفسه) 🔒",
                  order=62)
async def cmd_tags_lock(cx: CommandContext) -> None:
    await _set_lock(cx, True)


@registry.command("tags_unlock", ("فتح الوسوم", "فتح الوسم", "فتح تعديل الوسم", "سماح الوسوم"), section=S,
                  min_rank=locks.EDIT_RANK, description="كل عضو يگدر يضيف ويغير وسمه بنفسه 🔓", order=63)
async def cmd_tags_unlock(cx: CommandContext) -> None:
    await _set_lock(cx, False)


async def _set_lock(cx: CommandContext, locked: bool) -> None:
    result = await locks.set_tags_lock(cx.services, cx.bot, cx.chat.id, locked, cx.user.id)
    if result == "no_rights":
        await cx.reply(T.LOCK_CHAT_NEED_RIGHTS)
    elif result == "same":
        await cx.reply(T.TAGS_ALREADY_LOCKED if locked else T.TAGS_ALREADY_OPEN)
    else:
        actor = mention(cx.user.id, cx.user.full_name)
        await cx.reply((T.TAGS_LOCKED if locked else T.TAGS_OPENED).format(actor=actor))


# ── الأعضاء ─────────────────────────────────────────
@registry.command("tag_self", ("اضف وسم", "أضف وسم", "اضافة وسم", "إضافة وسم", "وسمي", "تعديل وسمي", "غير وسمي",
                               "تغيير وسمي"), section=S, args="text", usage="الوسم",
                  description="تضيف أو تغيّر وسمك بنفسك (إذا الوسوم مفتوحة) 🏷", order=64)
async def cmd_tag_self(cx: CommandContext) -> None:
    svc = cx.services
    text = _clean(cx.raw_args)
    if not text and cx.message.text.strip() == "وسمي":
        tag = await current_tag(svc, cx.bot, cx.chat.id, cx.user.id)
        await cx.reply(T.TAG_SHOW.format(who=mention(cx.user.id, cx.user.full_name), tag=tag) if tag
                       else T.TAG_NONE.format(who=mention(cx.user.id, cx.user.full_name)))
        return
    if cx.rank < EDIT_RANK and await locks.tags_locked(svc, cx.chat.id):
        await cx.reply(T.TAG_LOCKED)
        return
    if not text:
        svc.conversations.start(cx.chat.id, cx.user.id, "tag_edit", "name", uid=cx.user.id, name=cx.user.full_name)
        await cx.reply(T.TAG_ASK_SELF.format(max=MAX_LEN))
        return
    await cx.reply(await apply(svc, cx.bot, cx.chat.id, cx.user.id, cx.user.id, cx.user.full_name, text))


@registry.command("tag_self_del", ("مسح وسمي", "حذف وسمي", "ازالة وسمي", "إزالة وسمي"), section=S, args="none",
                  description="يمسح وسمك 🧹", order=65)
async def cmd_tag_self_del(cx: CommandContext) -> None:
    if cx.rank < EDIT_RANK and await locks.tags_locked(cx.services, cx.chat.id):
        await cx.reply(T.TAG_LOCKED)
        return
    await cx.reply(await apply(cx.services, cx.bot, cx.chat.id, cx.user.id, cx.user.id, cx.user.full_name, None))


@registry.command("tag_show", ("وسمه", "وسمها"), section=S, args="target", usage="بالرد",
                  description="يعرض وسم العضو 🏷", order=66)
async def cmd_tag_show(cx: CommandContext) -> None:
    t = await _target(cx, "وسمه @username")
    if t is None:
        return
    tag = await current_tag(cx.services, cx.bot, cx.chat.id, t.user_id)
    who = mention(t.user_id, t.name)
    await cx.reply(T.TAG_SHOW.format(who=who, tag=tag) if tag else T.TAG_NONE.format(who=who))


@registry.command("tags_info", ("الوسوم", "الوسم"), section=S, args="none",
                  description="حالة الوسوم بالمجموعة وأوامرها 🏷", order=67)
async def cmd_tags_info(cx: CommandContext) -> None:
    locked = await locks.tags_locked(cx.services, cx.chat.id)
    await cx.reply(T.TAGS_INFO.format(state=T.TAGS_STATE_LOCKED if locked else T.TAGS_STATE_OPEN, max=MAX_LEN))


@conversation.handler("tag_edit")
async def _flow(svc: Services, context, msg: Message, chat, user, p) -> None:
    text = _clean(msg.text or "")
    if not text:
        await msg.reply_text(T.TAG_NEED_TEXT)
        return
    bad = check_tag(text)
    if bad:
        await msg.reply_text(bad + "\n" + T.TAG_TRY_AGAIN)
        return                                                # ننتظر وسم صحيح (أو «الغاء»)
    svc.conversations.end(chat.id, user.id)
    await msg.reply_text(await apply(svc, context.bot, chat.id, user.id, p.data["uid"], p.data["name"], text))

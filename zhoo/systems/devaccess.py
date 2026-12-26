"""وصول المطورة للمجموعات: بطاقة المجموعة ويا زر دخول لمن زهو تتفعّل، وقبول طلب انضمامها تلقائياً.

- المجموعة العامة: زرها رابطها. الخاصة: رابط «بطلب انضمام»، فإذا تسرّب ما يدخل بيه أحد بدون موافقة المشرفين.
- القبول التلقائي لحساب المطورة (OWNER_ID) بس. أي طلب ثاني يبقى للمشرفين.
- بشفافية: رسالة الترحيب تذكر هذا، ودخول المطورة يُعلن بالمجموعة.
"""
from __future__ import annotations

import logging
import time

from telegram import Chat, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import Rank

log = logging.getLogger(__name__)
_GROUPS = (Chat.GROUP, Chat.SUPERGROUP)
_announced: dict[int, float] = {}         # حتى ما ينعلن الدخول مرتين (القبول + رسالة الدخول)


def can_invite(member) -> bool:
    return bool(getattr(member, "can_invite_users", False))


def announced_recently(chat_id: int) -> bool:
    return time.monotonic() - _announced.get(chat_id, -1e9) < 60


async def entry_link(bot, chat_id: int, username: str | None) -> str | None:
    """رابط العامة، أو رابط جديد بطلب انضمام للخاصة (None = ماكو صلاحية دعوة)."""
    if username:
        return f"https://t.me/{username}"
    try:
        link = await bot.create_chat_invite_link(chat_id, name="Zhoo Dev", creates_join_request=True)
    except TelegramError as e:
        log.info("ما گدرت أسوي رابط دخول للمطورة %s: %s", chat_id, e)
        return None
    return getattr(link, "invite_link", None)


async def send_card(bot, svc: Services, chat, actor=None) -> bool:
    """بطاقة المجموعة بخاص المطورة. ترجع True إذا بيها زر دخول."""
    link = await entry_link(bot, chat.id, chat.username)
    try:
        members = await bot.get_chat_member_count(chat.id)
    except TelegramError:
        members = None
    text = T.NEW_GROUP_NOTICE.format(
        title=esc(chat.title or ""), chat_id=chat.id, kind=T.GROUP_PUBLIC if chat.username else T.GROUP_PRIVATE,
        members=members if isinstance(members, int) else "—",
        by=mention(actor.id, actor.full_name) if actor else "—")
    text += "\n" + (T.DEV_CARD_NO_LINK if not link else "" if chat.username else T.DEV_CARD_REQUEST)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(T.DEV_BTN_ENTER, url=link)]]) if link else None
    try:
        await bot.send_message(svc.settings.owner_id, text.rstrip(), reply_markup=kb)
    except TelegramError:
        pass  # المطورة ما بدت محادثة ويا البوت بعد
    return link is not None


async def on_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    req = update.chat_join_request
    svc = get_services(context)
    if req is None or req.chat.type not in _GROUPS or req.from_user.id != svc.settings.owner_id:
        return
    try:
        await context.bot.approve_chat_join_request(req.chat.id, req.from_user.id)
    except TelegramError as e:
        log.info("ما گدرت أقبل طلب المطورة بـ %s: %s", req.chat.id, e)
        try:
            await context.bot.send_message(svc.settings.owner_id,
                                           T.DEV_JOIN_FAILED.format(title=esc(req.chat.title or "")))
        except TelegramError:
            pass
        return
    _announced[req.chat.id] = time.monotonic()
    await svc.audit.log("dev_join_approved", chat_id=req.chat.id, actor_id=context.bot.id, target_id=req.from_user.id)
    from zhoo.systems.protect import send_notice
    await send_notice(context, req.chat.id,
                      T.DEV_JOINED.format(mention=mention(req.from_user.id, req.from_user.full_name)), ttl=0)


@registry.command("dev_enter", ("دخول مجموعة", "دخول المجموعة"), section="dev", min_rank=Rank.DEVELOPER,
                  where="private", args="text", usage="ايدي المجموعة", order=5,
                  description="بطاقة مجموعة موجودة بيها زر دخول (الايدي من «مجموعاتي»)")
async def cmd_enter(cx: CommandContext) -> None:
    raw = cx.raw_args.strip()
    if not raw.lstrip("-").isdigit():
        await cx.reply(T.DEV_ENTER_USAGE)
        return
    try:
        chat = await cx.bot.get_chat(int(raw))
    except TelegramError:
        chat = None
    if chat is None or getattr(chat, "type", None) not in _GROUPS:
        await cx.reply(T.DEV_ENTER_NOT_FOUND)
        return
    await send_card(cx.bot, cx.services, chat)

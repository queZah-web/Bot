"""صور التفاعل 🖼: منصة المتفاعلين ⋅ بطاقة المستوى ⋅ صورة الترحيب.

الصورة ترتسم بخيط جانبي، وإذا فشلت لأي سبب ينرسل الكلام وحده (ما تسكت زهو أبداً).
"""
from __future__ import annotations

import asyncio
import io
import logging
import re
import time

from telegram.error import TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.ranks import Rank
from zhoo.core.swear import detector

log = logging.getLogger(__name__)
CAPTION_MAX = 1000
WELCOME_GAP = 15                       # أقل وقت بين صورتين ترحيب بنفس المجموعة (ضد موجات الدخول)
_last_welcome_img: dict[int, float] = {}


def safe_name(name: str | None, fallback: str = "") -> str:
    """الكتابة على الصورة ما تمر على فلتر الرسائل، فالاسم اللي بيه سب ما ينكتب."""
    name = " ".join((name or "").split())
    return name if name and detector.scan(name) is None else fallback


def _visible_len(html: str) -> int:
    return len(re.sub(r"<[^>]+>", "", html))


async def send_image(bot, chat_id: int, render, caption: str, *, reply_markup=None, reply_to: int | None = None,
                     thread_id: int | None = None):
    """يرسم ويرسل. يرجع الرسالة، أو None. الكلام الطويل ينرسل برسالة لحاله تحت الصورة."""
    kw = {}
    if reply_to:
        kw["reply_to_message_id"] = reply_to
    if thread_id:
        kw["message_thread_id"] = thread_id
    try:
        data = await asyncio.to_thread(render)
    except Exception:                                    # الرسم ما لازم يوگف البوت أبداً
        log.exception("فشل رسم صورة")
        data = None
    long_caption = _visible_len(caption) > CAPTION_MAX
    if data:
        try:
            sent = await bot.send_photo(chat_id, io.BytesIO(data), caption=None if long_caption else caption,
                                        reply_markup=None if long_caption else reply_markup, **kw)
            if not long_caption:
                return sent
            kw.pop("reply_to_message_id", None)
        except TelegramError as e:
            log.info("ما گدرت أرسل الصورة: %s", e)
    try:
        return await bot.send_message(chat_id, caption, reply_markup=reply_markup, **kw)
    except TelegramError as e:
        log.info("ما گدرت أرسل الرسالة: %s", e)
        return None


def _topic(cx: CommandContext) -> int | None:
    m = cx.message
    return m.message_thread_id if getattr(m, "is_topic_message", False) else None


async def reply_image(cx: CommandContext, render, caption: str, reply_markup=None):
    return await send_image(cx.bot, cx.chat.id, render, caption, reply_markup=reply_markup,
                            reply_to=cx.message.message_id, thread_id=_topic(cx))


def row_name(r, id_key: str = "user_id") -> str:
    name = " ".join(p for p in (r["first_name"], r["last_name"]) if p) or str(r[id_key])
    return safe_name(name, "—")


async def podium(cx: CommandContext, rows, value_of, heading: str, caption: str, *, sub: str = "",
                 theme: str = "zhoo", id_key: str = "user_id") -> None:
    """صورة منصة لأول ثلاثة، والقائمة الكاملة بالكلام تحتها."""
    from zhoo.core import social_art
    entries = [(row_name(r, id_key), value_of(r)) for r in list(rows)[:3]]
    await reply_image(cx, lambda: social_art.podium_png(entries, heading, sub, theme), caption)


LEVELUP_TTL = 60
_last_levelup: dict[int, float] = {}


async def levelup(context, svc, chat_id: int, user, level: int, title: str, caption: str) -> None:
    """صورة «مبروك الترقية» تنحذف بعد دقيقة. أكثر من ترقية بنفس الوقت: الباقي كلام بس."""
    from zhoo.core import social_art
    from zhoo.systems import botstate
    from zhoo.systems.protect import _delete_later, send_notice
    if await botstate.is_quiet(svc, chat_id):
        return
    now = time.monotonic()
    if now - _last_levelup.get(chat_id, -1e9) < WELCOME_GAP:
        await send_notice(context, chat_id, caption, ttl=LEVELUP_TTL)
        return
    if len(_last_levelup) > 20000:
        _last_levelup.clear()
    _last_levelup[chat_id] = now
    name = safe_name(user.full_name, "—")
    shown = safe_name(title)
    sent = await send_image(context.bot, chat_id, lambda: social_art.levelup_png(name, level, shown, T.PIC_CONGRATS),
                            caption)
    jq = getattr(context, "job_queue", None)
    if sent is not None and jq is not None:
        jq.run_once(_delete_later, LEVELUP_TTL, data=(chat_id, sent.message_id))


def welcome_allowed(chat_id: int) -> bool:
    now = time.monotonic()
    if now - _last_welcome_img.get(chat_id, -1e9) < WELCOME_GAP:
        return False
    if len(_last_welcome_img) > 20000:
        _last_welcome_img.clear()
    _last_welcome_img[chat_id] = now
    return True


async def welcome_image_on(svc, chat_id: int) -> bool:
    return (await svc.group_settings.get(chat_id, "welcome_image")) != "0"


def _toggle(on: bool):
    async def handler(cx: CommandContext) -> None:
        await cx.services.group_settings.set(cx.chat.id, "welcome_image", "1" if on else "0", cx.user.id)
        await cx.services.audit.log("setting", chat_id=cx.chat.id, actor_id=cx.user.id,
                                    details={"key": "welcome_image", "value": on})
        await cx.reply(T.WELCOME_IMG_ON if on else T.WELCOME_IMG_OFF)
    return handler


registry.command("welcome_img_on", ("تفعيل صورة الترحيب", "تفعيل صوره الترحيب"), section="welcome",
                 min_rank=Rank.MANAGER, description="الترحيب ينرسل ويه صورة باسم العضو 🌸",
                 order=40)(_toggle(True))
registry.command("welcome_img_off", ("تعطيل صورة الترحيب", "تعطيل صوره الترحيب"), section="welcome",
                 min_rank=Rank.MANAGER, description="الترحيب يرجع كلام بس", order=41)(_toggle(False))

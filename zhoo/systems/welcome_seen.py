"""الترحيب ينحذف بعد ما يشوفه صاحبه 👀

تيليجرام ما يگول للبوتات منو قرا الرسالة، فزهو تعتبر العضو «شاف الترحيب» لما:
  ١) يكتب أي شي بالمجموعة، أو
  ٢) يضغط زر «🌸 شكراً زهو» اللي تحت ترحيبه.
بعدها الترحيب ينحذف بعد 30 ثانية، أو فوراً بوضع «حذف الترحيب فوراً». وإذا ما تفاعل، يبقى الترحيب لحد ما يتفاعل.
"""
from __future__ import annotations

import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.error import TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.ranks import Rank
from zhoo.database.db import now

log = logging.getLogger(__name__)
DELAY = 30
_pending: dict[tuple[int, int], int] = {}
_loaded = False
_tasks: set[asyncio.Task] = set()


async def enabled(svc: Services, chat_id: int) -> bool:
    return (await svc.group_settings.get(chat_id, "welcome_autodel")) in ("1", "now")


async def delay_for(svc: Services, chat_id: int) -> int:
    """«now»: ينحذف أول ما صاحبه يكتب ⋅ غيرها: بعد 30 ثانية."""
    return 0 if (await svc.group_settings.get(chat_id, "welcome_autodel")) == "now" else DELAY


def button(user_id: int) -> InlineKeyboardButton:
    return InlineKeyboardButton(T.WSEEN_BTN, callback_data=f"wd:{user_id}")


def with_button(kb: InlineKeyboardMarkup | None, user_id: int) -> InlineKeyboardMarkup:
    rows = [list(r) for r in kb.inline_keyboard] if kb else []
    return InlineKeyboardMarkup([[button(user_id)]] + rows)


async def _load(svc: Services) -> None:
    global _loaded
    if _loaded:
        return
    _loaded = True
    for r in await svc.db.fetchall("SELECT chat_id, user_id, message_id FROM welcome_seen"):
        _pending[(r["chat_id"], r["user_id"])] = r["message_id"]


async def remember(svc: Services, chat_id: int, user_id: int, message_id: int) -> None:
    """ترحيب جديد ينتظر صاحبه. إذا عنده ترحيب قديم ما شافه، ينحذف القديم (يكفي واحد)."""
    await _load(svc)
    old = _pending.get((chat_id, user_id))
    _pending[(chat_id, user_id)] = message_id
    await svc.db.execute("INSERT OR REPLACE INTO welcome_seen (chat_id, user_id, message_id, created_at) "
                         "VALUES (?, ?, ?, ?)", (chat_id, user_id, message_id, now()))
    return old


async def _delete_later(bot, chat_id: int, message_id: int, delay: float) -> None:
    await asyncio.sleep(delay)
    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramError:
        pass


def _schedule(bot, chat_id: int, message_id: int, delay: float = DELAY) -> None:
    if delay <= 0:
        task = asyncio.create_task(_delete_later(bot, chat_id, message_id, 0))
        _tasks.add(task)
        task.add_done_callback(_tasks.discard)
        return
    task = asyncio.create_task(_delete_later(bot, chat_id, message_id, delay))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)


async def seen(svc: Services, bot, chat_id: int, user_id: int) -> bool:
    """صاحب الترحيب تفاعل: يبدي العد (30 ثانية). يرجع True إذا جان عنده ترحيب ينتظر."""
    await _load(svc)
    mid = _pending.pop((chat_id, user_id), None)
    if mid is None:
        return False
    await svc.db.execute("DELETE FROM welcome_seen WHERE chat_id = ? AND user_id = ?", (chat_id, user_id))
    _schedule(bot, chat_id, mid, await delay_for(svc, chat_id))
    return True


async def on_activity(svc: Services, bot, chat_id: int, user_id: int) -> None:
    """ينادى ويه كل رسالة بالمجموعة (فحص سريع بالذاكرة)."""
    if not _loaded:
        await _load(svc)
    if (chat_id, user_id) in _pending:
        await seen(svc, bot, chat_id, user_id)


async def on_button(q, msg: Message, svc: Services, bot, uid_raw: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.WSEEN_NOT_YOURS, show_alert=True)
        return
    delay = await delay_for(svc, msg.chat.id)
    if not await seen(svc, bot, msg.chat.id, q.from_user.id):
        _schedule(bot, msg.chat.id, msg.message_id, delay)   # (بعد إعادة تشغيل) نحذف نفس الرسالة
    await q.answer(T.WSEEN_THANKS.format(n=delay) if delay else T.WSEEN_THANKS_NOW)


def _toggle(value: str):
    async def handler(cx: CommandContext) -> None:
        await cx.services.group_settings.set(cx.chat.id, "welcome_autodel", value, cx.user.id)
        await cx.services.audit.log("setting", chat_id=cx.chat.id, actor_id=cx.user.id,
                                    details={"key": "welcome_autodel", "value": value})
        await cx.reply({"1": T.WSEEN_ON.format(n=DELAY), "now": T.WSEEN_ON_NOW}.get(value, T.WSEEN_OFF))
    return handler


registry.command("welcome_autodel_on", ("تفعيل حذف الترحيب", "تفعيل مسح الترحيب"), section="welcome",
                 min_rank=Rank.MANAGER, description="الترحيب ينحذف بعد 30 ثانية من ما يشوفه صاحبه 👀",
                 order=42)(_toggle("1"))
registry.command("welcome_autodel_now", ("حذف الترحيب فورا", "حذف الترحيب فوراً", "تفعيل حذف الترحيب فورا",
                                         "تفعيل حذف الترحيب فوراً", "حذف الترحيب عند الكتابة"),
                 section="welcome", min_rank=Rank.MANAGER,
                 description="الترحيب ينحذف أول ما صاحبه يكتب رسالة (بدون انتظار) ⚡", order=43)(_toggle("now"))
registry.command("welcome_autodel_off", ("تعطيل حذف الترحيب", "تعطيل مسح الترحيب"), section="welcome",
                 min_rank=Rank.MANAGER, description="الترحيب يبقى وما ينحذف", order=44)(_toggle("0"))

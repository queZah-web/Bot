"""التسلية والأدوات: صراحة، لو خيروك (تصويت بالأزرار)، حكمة، نجم اليوم، التثبيت.

callback: wy:<رقم السؤال>:<1|2>
"""
from __future__ import annotations

import random
import secrets

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest, TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import Rank
from zhoo.data import fun_bank as F

S_GAMES, S_SOCIAL, S_GROUP = "games", "social", "group"
PIN_RANK = Rank.ADMIN
UNPIN_ALL_RANK = Rank.MANAGER
BAR = 10
_polls: dict[str, tuple[int, dict[int, int]]] = {}       # الرقم ← (رقم السؤال، {الايدي: الخيار})
_last: dict[tuple[int, str], int] = {}


def _pick(chat_id: int, kind: str, n: int) -> int:
    """عشوائي بدون ما يتكرر آخر واحد بنفس المجموعة."""
    choices = [i for i in range(n) if i != _last.get((chat_id, kind))] or [0]
    i = random.choice(choices)
    if len(_last) > 20_000:
        _last.clear()
    _last[(chat_id, kind)] = i
    return i


@registry.command("honesty", ("صراحة", "صراحه", "سؤال صراحة", "بصراحة"), section=S_GAMES,
                  description="سؤال صراحة للسوالف 💬", order=40)
async def cmd_honesty(cx: CommandContext) -> None:
    q = F.HONESTY[_pick(cx.chat.id, "h", len(F.HONESTY))]
    await cx.reply(f"{T.HONESTY_TITLE}\n{T.LINE}\n{q}\n{T.LINE}\n{T.HONESTY_HINT}")


@registry.command("wisdom", ("حكمة", "حكمه", "حكمة اليوم", "اقتباس"), section=S_SOCIAL,
                  description="حكمة حلوة 📜", where="any", order=61)
async def cmd_wisdom(cx: CommandContext) -> None:
    await cx.reply(f"{T.WISDOM_TITLE}\n{T.LINE}\n<i>«{F.WISDOM[_pick(cx.chat.id, 'w', len(F.WISDOM))]}»</i>")


# ── لو خيروك ───────────────────────────────────────
def _would_view(qi: int, votes: dict[int, int]) -> tuple[str, InlineKeyboardMarkup]:
    a, b = F.WOULD_YOU[qi]
    n1 = sum(1 for v in votes.values() if v == 1)
    n2 = len(votes) - n1
    total = max(1, len(votes))

    def bar(n: int) -> str:
        filled = round(n / total * BAR)
        return "▰" * filled + "▱" * (BAR - filled)
    text = T.WOULD_TEXT.format(a=esc(a), b=esc(b), bar1=bar(n1), bar2=bar(n2), n1=n1, n2=n2,
                               p1=round(n1 * 100 / total), p2=round(n2 * 100 / total), total=len(votes))
    return text, qi


@registry.command("would_you", ("لو خيروك", "خيروك", "لو خيرت", "لو خيروج"), section=S_GAMES,
                  description="سؤال «لو خيروك» والكل يصوّت بالأزرار 🤔", order=41)
async def cmd_would(cx: CommandContext) -> None:
    qi = _pick(cx.chat.id, "y", len(F.WOULD_YOU))
    pid = secrets.token_hex(3)
    if len(_polls) > 3000:
        _polls.clear()
    _polls[pid] = (qi, {})
    text, _ = _would_view(qi, {})
    await cx.reply(text, reply_markup=_would_kb(pid, qi))


def _would_kb(pid: str, qi: int) -> InlineKeyboardMarkup:
    a, b = F.WOULD_YOU[qi]
    return InlineKeyboardMarkup([[Btn(f"1️⃣ {a[:28]}", callback_data=f"wy:{pid}:1"),
                                  Btn(f"2️⃣ {b[:28]}", callback_data=f"wy:{pid}:2")]])


async def on_would_button(q, msg: Message, pid: str, choice: str) -> None:
    poll = _polls.get(pid)
    if poll is None or choice not in ("1", "2"):
        await q.answer(T.WOULD_EXPIRED, show_alert=True)
        return
    qi, votes = poll
    c = int(choice)
    if votes.get(q.from_user.id) == c:
        await q.answer(T.WOULD_SAME)
        return
    votes[q.from_user.id] = c
    await q.answer(T.WOULD_VOTED.format(n=c))
    text, _ = _would_view(qi, votes)
    try:
        await msg.edit_text(text, reply_markup=_would_kb(pid, qi))
    except BadRequest:
        pass


# ── نجم اليوم ───────────────────────────────────────
@registry.command("star_today", ("نجم اليوم", "نجمة اليوم", "متفاعل اليوم"), section=S_SOCIAL,
                  description="أكثر واحد تفاعل اليوم 🌟", order=62)
async def cmd_star(cx: CommandContext) -> None:
    svc = cx.services
    await svc.tracker.flush()
    rows = await svc.levels.top_since(cx.chat.id, 1, 3)
    if not rows or not rows[0]["value"]:
        await cx.reply(T.STAR_NONE)
        return
    medals = ("👑", "🥈", "🥉")
    lines = []
    for i, r in enumerate(rows):
        name = " ".join(p for p in (r["first_name"], r["last_name"]) if p) or str(r["user_id"])
        lines.append(f"{medals[i]} {mention(r['user_id'], name)} ⋅ <b>{r['value']:,}</b> خبرة")
    from zhoo.systems import pictures
    await pictures.podium(cx, rows, lambda r: T.PIC_XP.format(n=f"{r['value']:,}"), T.PIC_STAR,
                          T.STAR_TODAY.format(lines="\n".join(lines)), sub=pictures.safe_name(cx.chat.title),
                          theme="fire")


# ── التثبيت ─────────────────────────────────────────
async def _pin_rights(cx: CommandContext) -> bool:
    rights = await cx.services.perms.bot_rights(cx.bot, cx.chat.id)
    if rights is None or not getattr(rights, "can_pin_messages", False):
        await cx.reply(T.PIN_NEED_RIGHTS)
        return False
    return True


@registry.command("pin", ("تثبيت", "ثبت", "تثبيت بصمت"), section=S_GROUP, min_rank=PIN_RANK,
                  description="يثبت الرسالة اللي ترد عليها 📌", order=70)
async def cmd_pin(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    if reply is None:
        await cx.reply(T.PIN_NEED_REPLY)
        return
    if not await _pin_rights(cx):
        return
    loud = "بصمت" not in cx.message.text
    try:
        await cx.bot.pin_chat_message(cx.chat.id, reply.message_id, disable_notification=not loud)
    except TelegramError:
        await cx.reply(T.PIN_FAILED)
        return
    await cx.services.audit.log("pin", chat_id=cx.chat.id, actor_id=cx.user.id, details={"msg": reply.message_id})
    await cx.reply(T.PINNED.format(actor=mention(cx.user.id, cx.user.full_name)))


@registry.command("unpin", ("الغاء التثبيت", "إلغاء التثبيت", "الغاء تثبيت", "شيل التثبيت"), section=S_GROUP,
                  min_rank=PIN_RANK, description="يشيل تثبيت الرسالة (بالرد) أو آخر رسالة مثبتة", order=71)
async def cmd_unpin(cx: CommandContext) -> None:
    if not await _pin_rights(cx):
        return
    reply = cx.message.reply_to_message
    try:
        await cx.bot.unpin_chat_message(cx.chat.id, reply.message_id if reply else None)
    except TelegramError:
        await cx.reply(T.PIN_FAILED)
        return
    await cx.reply(T.UNPINNED.format(actor=mention(cx.user.id, cx.user.full_name)))


@registry.command("unpin_all", ("الغاء تثبيت الكل", "إلغاء تثبيت الكل", "شيل كل التثبيتات"), section=S_GROUP,
                  min_rank=UNPIN_ALL_RANK, description="يشيل كل الرسائل المثبتة", order=72)
async def cmd_unpin_all(cx: CommandContext) -> None:
    if not await _pin_rights(cx):
        return
    try:
        await cx.bot.unpin_all_chat_messages(cx.chat.id)
    except TelegramError:
        await cx.reply(T.PIN_FAILED)
        return
    await cx.services.audit.log("unpin_all", chat_id=cx.chat.id, actor_id=cx.user.id)
    await cx.reply(T.UNPINNED_ALL.format(actor=mention(cx.user.id, cx.user.full_name)))


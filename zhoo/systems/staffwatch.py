"""تنبيهات الإدارة 🚪: زهو تبلّغ مالكين المجموعة بالخاص إذا صار شي بأصحاب الرتب.

- غادر أو انطرد شخص عنده رتبة (بزهو أو مشرف بتيليجرام).
- انشال إشراف مشرف من تيليجرام، أو انرفع مشرف جديد من تيليجرام (مو من زهو).
التنبيه يروح لصاحب المجموعة والمالكين بالخاص، وإذا محد منهم فاتح خاص زهو ينرسل بالمجموعة.
شغّال افتراضياً ⋅ «تعطيل تنبيه المغادرة» / «تفعيل تنبيه المغادرة» للمالك وفوگ.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from telegram.constants import ChatMemberStatus as S
from telegram.error import TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import Rank, rank_label

log = logging.getLogger(__name__)
KEY = "staff_alerts"
MAX_TARGETS = 8
BAGHDAD = timezone(timedelta(hours=3))
_IN = {S.MEMBER, S.ADMINISTRATOR, S.OWNER}


def _is_in(cm) -> bool:
    return cm.status in _IN or (cm.status == S.RESTRICTED and getattr(cm, "is_member", False))


async def enabled(svc: Services, chat_id: int) -> bool:
    return (await svc.group_settings.get(chat_id, KEY)) != "0"


def _group(chat) -> str:
    title = esc(chat.title or str(chat.id))
    return f'<a href="https://t.me/{chat.username}">{title}</a>' if getattr(chat, "username", None) else f"<b>{title}</b>"


def _rank_text(stored: Rank, old_status: str) -> str:
    if old_status == S.OWNER:
        return rank_label(Rank.CREATOR)
    parts = []
    if stored > Rank.MEMBER:
        parts.append(rank_label(stored))
    if old_status == S.ADMINISTRATOR:
        parts.append(T.SW_TG_ADMIN)
    return " ⋅ ".join(parts)


def _title(stored: Rank, old_status: str) -> str:
    if old_status == S.OWNER:
        return "صاحب المجموعة"
    if old_status == S.ADMINISTRATOR and stored <= Rank.ADMIN:
        return "مشرف"
    return T.SW_RANK_WORD.get(int(stored), "شخص عنده رتبة")


async def recipients(bot, svc: Services, chat_id: int, skip: int) -> list[int]:
    out: list[int] = []
    for uid, m in (await svc.perms.admins(bot, chat_id)).items():
        if m.status == S.OWNER and uid != skip and not m.user.is_bot:
            out.append(uid)
    for r in await svc.members.list_ranked(chat_id):
        if r["rank"] >= Rank.OWNER and r["user_id"] not in out and r["user_id"] != skip:
            out.append(r["user_id"])
    return out[:MAX_TARGETS]


async def _deliver(bot, svc: Services, chat, text: str, skip: int) -> int:
    from zhoo.systems import botstate
    sent = 0
    for uid in await recipients(bot, svc, chat.id, skip):
        try:
            await bot.send_message(uid, text, disable_web_page_preview=True)
            sent += 1
        except TelegramError:
            pass                                     # ما فاتح خاص زهو
    if not sent and not await botstate.is_quiet(svc, chat.id):
        try:
            await bot.send_message(chat.id, text + "\n" + T.SW_NO_DM, disable_web_page_preview=True)
        except TelegramError as e:
            log.info("تعذر إرسال تنبيه الإدارة بـ %s: %s", chat.id, e)
    return sent


def _card(head: str, user, chat, rank: str, actor=None, by_bot: bool = False) -> str:
    lines = [head, "", T.SW_NAME.format(v=mention(user.id, user.full_name)), T.SW_ID.format(v=user.id)]
    if user.username:
        lines.append(T.SW_USER.format(v=esc(user.username)))
    if rank:
        lines.append(T.SW_RANK.format(v=rank))
    if actor is not None:
        lines.append(T.SW_BY.format(v=mention(actor.id, actor.full_name)))
    elif by_bot:
        lines.append(T.SW_BY.format(v=T.LOG_BY_ZHOO))
    lines.append(T.SW_GROUP.format(v=_group(chat)))
    lines.append(T.SW_TIME.format(v=datetime.now(BAGHDAD).strftime("%Y-%m-%d ⋅ %H:%M")))
    return "\n".join(lines)


async def on_member_update(bot, svc: Services, cmu) -> str | None:
    """يرجّع نوع التنبيه اللي انرسل (للاختبار)، أو None."""
    chat, user = cmu.chat, cmu.new_chat_member.user
    if user.is_bot or not await enabled(svc, chat.id):
        return None
    from zhoo.systems import botstate
    if not await botstate.is_active(svc, chat.id):
        return None
    old_cm, new_cm = cmu.old_chat_member, cmu.new_chat_member
    old, new = old_cm.status, new_cm.status
    actor = cmu.from_user if cmu.from_user and cmu.from_user.id not in (user.id, bot.id) else None
    by_bot = bool(cmu.from_user and cmu.from_user.id == bot.id)
    if actor is not None and actor.is_bot:
        actor = None
    stored = await svc.members.get_rank(chat.id, user.id)
    kind = None
    if _is_in(old_cm) and not _is_in(new_cm):
        if stored <= Rank.MEMBER and old not in (S.ADMINISTRATOR, S.OWNER):
            return None
        word = _title(stored, old)
        kind = "kicked" if actor or by_bot or new == S.BANNED else "left"
        head = (T.SW_KICKED if kind == "kicked" else T.SW_LEFT).format(who=word)
        text = _card(head, user, chat, _rank_text(stored, old), actor, by_bot)
    elif old == S.ADMINISTRATOR and new in (S.MEMBER, S.RESTRICTED) and _is_in(new_cm):
        if cmu.from_user and cmu.from_user.id == bot.id:
            return None                                # زهو نزلته (مسجّل بسجلها)
        kind = "demoted"
        text = _card(T.SW_DEMOTED, user, chat, _rank_text(stored, old), actor)
    elif new == S.ADMINISTRATOR and old in (S.MEMBER, S.RESTRICTED):
        if cmu.from_user and cmu.from_user.id == bot.id:
            return None                                # زهو رفعته
        kind = "promoted"
        text = _card(T.SW_PROMOTED, user, chat, rank_label(stored) if stored > Rank.MEMBER else "", actor)
    else:
        return None
    await svc.audit.log(f"staff_{kind}", chat_id=chat.id, actor_id=actor.id if actor else None, target_id=user.id,
                        details={"rank": int(stored)})
    await _deliver(bot, svc, chat, text, user.id)
    return kind


def _toggle(on: bool):
    async def handler(cx: CommandContext) -> None:
        await cx.services.group_settings.set(cx.chat.id, KEY, "1" if on else "0", cx.user.id)
        await cx.services.audit.log("staff_alerts_on" if on else "staff_alerts_off", chat_id=cx.chat.id,
                                    actor_id=cx.user.id)
        await cx.reply(T.SW_TOGGLED[on])
    return handler


registry.command("staff_alerts_on", ("تفعيل تنبيه المغادرة", "تفعيل تنبيهات الإدارة", "تفعيل تنبيه المشرفين"),
                 section="group", min_rank=Rank.OWNER, args="none",
                 description="يبلّغ المالكين بالخاص إذا غادر صاحب رتبة أو تغيّر مشرف 🚪", order=90)(_toggle(True))
registry.command("staff_alerts_off", ("تعطيل تنبيه المغادرة", "تعطيل تنبيهات الإدارة", "تعطيل تنبيه المشرفين"),
                 section="group", min_rank=Rank.OWNER, args="none",
                 description="يوقف تنبيهات مغادرة أصحاب الرتب", order=91)(_toggle(False))

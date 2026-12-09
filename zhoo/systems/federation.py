"""اتحاد المجموعات 🔗 — تربط مجموعاتك سوا: اللي ينحظر بوحدة ينحظر بكلهن، وفك الحظر هم.

«انشاء اتحاد اسم» (صاحب المجموعة) ← يطلع كود ⋅ «انضمام اتحاد الكود» بالمجموعة الثانية
«الاتحاد» ⋅ «مغادرة الاتحاد» ⋅ «حذف الاتحاد»

الأمان: بس صاحب الاتحاد نفسه يگدر يضم مجموعة، ولازم يكون مالك فما فوق بيها،
فمحد غريب يگدر يربط مجموعته ويحظر ناس بمجموعاتك.
الحظر بالاتحاد ما يشمل الإدارة بالمجموعة الثانية (الأدمن فما فوق).
"""
from __future__ import annotations

import asyncio
import logging
import secrets

from telegram.error import TelegramError

from zhoo.core import moderation as mod
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc
from zhoo.core.ranks import Rank
from zhoo.core.swear import detector
from zhoo.database.db import now

log = logging.getLogger(__name__)
S = "protect"
MANAGE_RANK = Rank.OWNER
MAX_CHATS = 50


async def fed_of(svc: Services, chat_id: int):
    return await svc.db.fetchone("SELECT f.* FROM federation_chats c JOIN federations f ON f.id = c.fed_id "
                                 "WHERE c.chat_id = ?", (chat_id,))


async def fed_chats(svc: Services, fed_id: str) -> list[int]:
    rows = await svc.db.fetchall("SELECT chat_id FROM federation_chats WHERE fed_id = ?", (fed_id,))
    return [r["chat_id"] for r in rows]


@registry.command("fed_create", ("انشاء اتحاد", "إنشاء اتحاد", "اتحاد جديد"), section=S, min_rank=MANAGE_RANK,
                  args="text", usage="اسم الاتحاد", description="تربط مجموعاتك: الحظر بوحدة يشمل كلهن 🔗", order=70)
async def cmd_create(cx: CommandContext) -> None:
    svc = cx.services
    name = " ".join(cx.raw_args.split())[:40]
    if not name or detector.find(name):
        await cx.reply(T.FED_NAME_NEED)
        return
    if await fed_of(svc, cx.chat.id):
        await cx.reply(T.FED_ALREADY)
        return
    fid = secrets.token_hex(4)
    async with svc.db.transaction() as conn:
        await conn.execute("INSERT INTO federations (id, name, owner_id, created_at) VALUES (?, ?, ?, ?)",
                           (fid, name, cx.user.id, now()))
        await conn.execute("INSERT INTO federation_chats (chat_id, fed_id, joined_at) VALUES (?, ?, ?)",
                           (cx.chat.id, fid, now()))
    await svc.audit.log("fed_create", chat_id=cx.chat.id, actor_id=cx.user.id, details={"fed": fid})
    await cx.reply(T.FED_CREATED.format(name=esc(name), code=fid))


@registry.command("fed_join", ("انضمام اتحاد", "ضم للاتحاد", "انضمام للاتحاد"), section=S, min_rank=MANAGE_RANK,
                  args="text", usage="كود الاتحاد", description="تضم هاي المجموعة لاتحادك", order=71)
async def cmd_join(cx: CommandContext) -> None:
    svc = cx.services
    code = cx.raw_args.strip().lower()
    fed = await svc.db.fetchone("SELECT * FROM federations WHERE id = ?", (code,))
    if fed is None:
        await cx.reply(T.FED_NOT_FOUND)
        return
    if fed["owner_id"] != cx.user.id:
        await cx.reply(T.FED_NOT_OWNER)
        return
    current = await fed_of(svc, cx.chat.id)
    if current is not None:
        await cx.reply(T.FED_ALREADY)
        return
    if len(await fed_chats(svc, code)) >= MAX_CHATS:
        await cx.reply(T.FED_FULL.format(n=MAX_CHATS))
        return
    await svc.db.execute("INSERT INTO federation_chats (chat_id, fed_id, joined_at) VALUES (?, ?, ?)",
                         (cx.chat.id, code, now()))
    await svc.audit.log("fed_join", chat_id=cx.chat.id, actor_id=cx.user.id, details={"fed": code})
    await cx.reply(T.FED_JOINED.format(name=esc(fed["name"]), n=len(await fed_chats(svc, code))))


@registry.command("fed_info", ("الاتحاد", "معلومات الاتحاد"), section=S, min_rank=Rank.ADMIN,
                  description="اتحاد هاي المجموعة ومجموعاته", order=72)
async def cmd_info(cx: CommandContext) -> None:
    svc = cx.services
    fed = await fed_of(svc, cx.chat.id)
    if fed is None:
        await cx.reply(T.FED_NONE)
        return
    chats = await fed_chats(svc, fed["id"])
    rows = await svc.db.fetchall(f"SELECT chat_id, title FROM groups WHERE chat_id IN ({','.join('?' * len(chats))})",
                                 chats) if chats else []
    names = {r["chat_id"]: r["title"] for r in rows}
    lines = [f"{i}. {esc(names.get(c) or str(c))}" for i, c in enumerate(chats, 1)]
    show_code = cx.user.id == fed["owner_id"]
    await cx.reply(T.FED_INFO.format(name=esc(fed["name"]), n=len(chats), groups="\n".join(lines[:30]),
                                     code=T.FED_CODE_LINE.format(code=fed["id"]) if show_code else ""))


@registry.command("fed_leave", ("مغادرة الاتحاد", "خروج من الاتحاد"), section=S, min_rank=MANAGE_RANK,
                  description="تطلع هاي المجموعة من الاتحاد", order=73)
async def cmd_leave(cx: CommandContext) -> None:
    svc = cx.services
    if await fed_of(svc, cx.chat.id) is None:
        await cx.reply(T.FED_NONE)
        return
    await svc.db.execute("DELETE FROM federation_chats WHERE chat_id = ?", (cx.chat.id,))
    await svc.audit.log("fed_leave", chat_id=cx.chat.id, actor_id=cx.user.id)
    await cx.reply(T.FED_LEFT)


@registry.command("fed_delete", ("حذف الاتحاد", "مسح الاتحاد"), section=S, min_rank=MANAGE_RANK,
                  description="يحذف الاتحاد كله (صاحبه بس)", order=74)
async def cmd_delete(cx: CommandContext) -> None:
    svc = cx.services
    fed = await fed_of(svc, cx.chat.id)
    if fed is None:
        await cx.reply(T.FED_NONE)
        return
    if fed["owner_id"] != cx.user.id:
        await cx.reply(T.FED_NOT_OWNER)
        return
    async with svc.db.transaction() as conn:
        await conn.execute("DELETE FROM federation_chats WHERE fed_id = ?", (fed["id"],))
        await conn.execute("DELETE FROM federations WHERE id = ?", (fed["id"],))
    await svc.audit.log("fed_delete", chat_id=cx.chat.id, actor_id=cx.user.id, details={"fed": fed["id"]})
    await cx.reply(T.FED_DELETED.format(name=esc(fed["name"])))


# ── نشر الحظر ───────────────────────────────────────
async def on_audit(bot, svc: Services, action: str, chat_id: int | None, actor_id: int | None,
                   target_id: int | None, details: dict, result: str = "ok") -> None:
    """مستمع سجل التدقيق: حظر أو فك حظر بمجموعة باتحاد ← نفس الشي بباقي المجموعات."""
    if action not in ("ban", "unban") or result != "ok" or not chat_id or not target_id:
        return
    fed = await fed_of(svc, chat_id)
    if fed is None:
        return
    origin = await svc.db.fetchval("SELECT title FROM groups WHERE chat_id = ?", (chat_id,), default="") or str(chat_id)
    seconds = details.get("seconds") if isinstance(details.get("seconds"), int) else None
    until = now() + seconds if seconds else None
    reason = T.FED_REASON.format(group=origin)
    for other in await fed_chats(svc, fed["id"]):
        if other == chat_id:
            continue
        try:
            if await svc.perms.rank_of(bot, other, target_id) >= Rank.ADMIN:
                continue                       # ما نعاقب إدارة المجموعة الثانية
            if action == "ban":
                await mod.apply(bot, other, target_id, "ban", until)
                await svc.punishments.add(other, target_id, "ban", bot.id, reason, until)
            else:
                await mod.lift(bot, other, target_id, "ban")
                await svc.punishments.lift(other, target_id, "ban", bot.id)
            await svc.audit.log(f"fed_{action}", chat_id=other, actor_id=bot.id, target_id=target_id,
                                details={"from": chat_id})
        except TelegramError as e:
            log.info("الاتحاد: ما گدرت %s على %s بـ %s: %s", action, target_id, other, e)
        await asyncio.sleep(0.05)

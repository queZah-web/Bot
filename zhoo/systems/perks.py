"""امتيازات اللاعبين: خصم حسب تقييم الأخلاق ⋅ تخطي الانتظار بالفلوس ⏩

callback:
  tw:<المفتاح>:<الايدي>        تخطي انتظار (بس صاحبه يگدر يضغط)
"""
from __future__ import annotations

import math

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import duration, mention
from zhoo.core.scope import global_scope
from zhoo.database.db import now
from zhoo.repositories.economy import InsufficientFunds

S = "economy"

# (أقل معدل، أقل عدد تقييمات، نسبة الخصم، الاسم) — الخصم أقل من فرق البيع بالسوق (10%) حتى ما يصير ربح مضمون
TIERS = (
    (4.8, 10, 8, "💎 ماسي"),
    (4.5, 5, 5, "🥇 ذهبي"),
    (4.0, 3, 3, "🥈 فضي"),
)

# الانتظارات اللي تنشال بالفلوس: المفتاح ← (الاسم، السعر لكل دقيقة)
# السعر أعلى من اللي تكسبه بنفس الوقت، فالتخطي للعجلة مو للربح
SKIP = {
    "work": ("الدوام", 30),
    "tip": ("البخشيش", 8),
    "treasure": ("الكنز", 15),
    "wheel": ("عجلة الحظ", 3),
    "travel": ("السفر بين الأبعاد", 20),
}
SKIP_ALIASES = {
    "الدوام": "work", "دوام": "work", "اشتغل": "work", "العمل": "work", "الشغل": "work",
    "البخشيش": "tip", "بخشيش": "tip", "البقشيش": "tip",
    "الكنز": "treasure", "كنز": "treasure",
    "عجلة الحظ": "wheel", "العجلة": "wheel", "العجله": "wheel", "عجلة": "wheel",
    "السفر": "travel", "سفر": "travel", "الرحلة": "travel", "الرحله": "travel",
}
SKIP_MIN = 50


async def tier(svc: Services, user_id: int) -> tuple[int, str | None, float | None, int]:
    """(نسبة الخصم، اسم الدرجة، المعدل، عدد التقييمات)."""
    row = await svc.db.fetchone("SELECT AVG(score) AS a, COUNT(*) AS n FROM morals WHERE target_id = ?", (user_id,))
    avg, n = (row["a"], row["n"]) if row else (None, 0)
    if avg is not None:
        for lo, need, pct, name in TIERS:
            if avg >= lo and n >= need:
                return pct, name, avg, n
    return 0, None, avg, n


def apply(price: int, pct: int) -> int:
    return price if pct <= 0 else price * (100 - pct) // 100


def saved_line(full: int, pct: int) -> str:
    return T.PERK_SAVED.format(saved=f"{full - apply(full, pct):,}", pct=pct) if pct else ""


# ── التخطي ─────────────────────────────────────────
@global_scope
async def wait_of(svc: Services, chat_id: int, user_id: int, key: str) -> int:
    if key == "travel":
        row = await svc.db.fetchone("SELECT arrive_at, dest FROM dim_state WHERE chat_id = ? AND user_id = ?",
                                    (chat_id, user_id))
        return max(0, row["arrive_at"] - now()) if row and row["dest"] else 0
    until = await svc.db.fetchval("SELECT until FROM bank_cooldowns WHERE chat_id = ? AND user_id = ? AND key = ?",
                                  (chat_id, user_id, key), default=0)
    return max(0, until - now())


def skip_cost(key: str, left: int) -> int:
    return max(SKIP_MIN, math.ceil(left / 60) * SKIP[key][1])


@global_scope
async def skip(svc: Services, chat_id: int, user_id: int, key: str) -> tuple[str, int, int]:
    """يدفع ويشيل الانتظار بمعاملة وحدة. يرجع (ok|none|funds، السعر، الرصيد)."""
    left = await wait_of(svc, chat_id, user_id, key)
    if not left:
        return "none", 0, 0
    pct = (await tier(svc, user_id))[0]
    cost = apply(skip_cost(key, left), pct)
    try:
        async with svc.db.transaction() as conn:
            if key == "travel":
                cur = await conn.execute("UPDATE dim_state SET arrive_at = ? WHERE chat_id = ? AND user_id = ? "
                                         "AND dest IS NOT NULL AND arrive_at > ?", (now(), chat_id, user_id, now()))
            else:
                cur = await conn.execute("UPDATE bank_cooldowns SET until = ? WHERE chat_id = ? AND user_id = ? "
                                         "AND key = ? AND until > ?", (now(), chat_id, user_id, key, now()))
            if cur.rowcount != 1:
                return "none", 0, 0
            balance = await svc.economy.change_in(conn, chat_id, user_id, -cost, "skip", key)
    except InsufficientFunds as e:
        return "funds", cost, e.args[0]
    await svc.audit.log("skip_wait", chat_id=chat_id, actor_id=user_id, details={"key": key, "cost": cost})
    return "ok", cost, balance


def skip_button(key: str, user_id: int, left: int, pct: int = 0) -> InlineKeyboardMarkup:
    cost = apply(skip_cost(key, left), pct)
    return InlineKeyboardMarkup([[Btn(T.SKIP_BTN.format(cost=f"{cost:,}"), callback_data=f"tw:{key}:{user_id}")]])


async def skip_markup(svc: Services, key: str, user_id: int, left: int) -> InlineKeyboardMarkup | None:
    if key not in SKIP or left <= 0:
        return None
    return skip_button(key, user_id, left, (await tier(svc, user_id))[0])


def _result_text(result: str, key: str, cost: int, balance: int, who: str) -> str:
    if result == "ok":
        return T.SKIP_DONE.format(who=who, what=SKIP[key][0], cost=f"{cost:,}", cash=f"{balance:,}")
    if result == "funds":
        return T.NO_FUNDS_TEXT.format(price=f"{cost:,}", balance=f"{balance:,}")
    return T.SKIP_NONE.format(what=SKIP[key][0])


@registry.command("skip_wait", ("تخطي", "تخطى", "تسريع", "تخطي الوقت"), section=S, args="text",
                  usage="الدوام / الكنز / البخشيش / العجلة / السفر",
                  description="تدفع وتخلص الانتظار فوراً ⏩", order=64)
async def cmd_skip(cx: CommandContext) -> None:
    from zhoo.systems import economy
    if cx.chat.id < 0 and not await economy._guard(cx):
        return
    svc, who = cx.services, mention(cx.user.id, cx.user.full_name)
    raw = cx.raw_args.strip()
    key = SKIP_ALIASES.get(raw) or SKIP_ALIASES.get(raw.replace("تخطي", "").strip())
    if raw and key is None:
        await cx.reply(T.SKIP_HOW)
        return
    if key:
        result, cost, balance = await skip(svc, cx.chat.id, cx.user.id, key)
        await cx.reply(_result_text(result, key, cost, balance, who))
        return
    pct = (await tier(svc, cx.user.id))[0]
    lines, rows = [], []
    for k, (name, _) in SKIP.items():
        left = await wait_of(svc, cx.chat.id, cx.user.id, k)
        if left:
            cost = apply(skip_cost(k, left), pct)
            lines.append(T.SKIP_ROW.format(what=name, left=duration(left), cost=f"{cost:,}"))
            rows.append([Btn(T.SKIP_BTN_NAMED.format(what=name, cost=f"{cost:,}"), callback_data=f"tw:{k}:{cx.user.id}")])
    if not lines:
        await cx.reply(T.SKIP_NOTHING)
        return
    disc = T.PERK_ACTIVE.format(pct=pct) if pct else ""
    await cx.reply(T.SKIP_LIST.format(rows="\n".join(lines), disc=disc), reply_markup=InlineKeyboardMarkup(rows))


async def on_skip_button(q, msg: Message, svc: Services, key: str, uid_raw: str) -> None:
    user = q.from_user
    if not uid_raw.lstrip("-").isdigit() or int(uid_raw) != user.id:
        await q.answer(T.SKIP_NOT_YOURS, show_alert=True)
        return
    if key not in SKIP:
        await q.answer()
        return
    result, cost, balance = await skip(svc, msg.chat.id, user.id, key)
    if result == "ok":
        await q.answer(T.SKIP_ALERT.format(cost=f"{cost:,}"))
        try:
            await msg.edit_reply_markup(reply_markup=None)
        except Exception:                                  # الرسالة يمكن انمسحت
            pass
        await msg.reply_text(_result_text(result, key, cost, balance, mention(user.id, user.full_name)))
    elif result == "funds":
        await q.answer(T.SKIP_FUNDS.format(cost=f"{cost:,}", cash=f"{balance:,}"), show_alert=True)
    else:
        await q.answer(T.SKIP_NONE.format(what=SKIP[key][0]), show_alert=True)


# ── خصمي ──────────────────────────────────────────
@registry.command("my_discount", ("خصمي", "تخفيضي", "امتيازاتي"), section=S, where="any",
                  description="خصمك حسب تقييم أخلاقك 💎", order=65)
async def cmd_discount(cx: CommandContext) -> None:
    pct, name, avg, n = await tier(cx.services, cx.user.id)
    tiers = "\n".join(T.PERK_TIER_ROW.format(name=nm, lo=lo, need=need, pct=p,
                                             mark="✅" if nm == name else "▫️") for lo, need, p, nm in TIERS)
    now_line = (T.PERK_NOW.format(name=name, pct=pct) if pct else T.PERK_NONE)
    await cx.reply(T.PERK_CARD.format(who=mention(cx.user.id, cx.user.full_name),
                                      avg=f"{avg:.1f}" if avg is not None else "—", n=n, now=now_line, tiers=tiers))

"""الأوسمة 🏅 ⋅ المقارنة ⚖️ ⋅ سجل الأسماء 🪪.

الأوسمة تنحسب من بيانات حقيقية (ما تنخزن، فدائماً دقيقة): الرسائل، الفوز، المستوى، الثروة، الكواكب،
الهدايا، الشكر، الأقدمية، سلسلة المكافأة اليومية. كل وسام إله 4 درجات: 🥉 🥈 🥇 💎
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import Rank
from zhoo.core.targets import TargetError, resolve_target
from zhoo.core.scope import GLOBAL
from zhoo.systems.general import reply_target_error

S = "social"
TIERS = ("🥉", "🥈", "🥇", "💎")
TIER_NAMES = ("برونزي", "فضي", "ذهبي", "ماسي")
BAR = 8


@dataclass(frozen=True)
class Badge:
    key: str
    name: str
    emoji: str
    levels: tuple[int, int, int, int]
    unit: str


BADGES: tuple[Badge, ...] = (
    Badge("messages", "المتفاعل", "💬", (100, 1_000, 5_000, 20_000), "رسالة"),
    Badge("wins", "البطل", "🏆", (10, 50, 200, 1_000), "فوز"),
    Badge("level", "الخبير", "⭐", (5, 15, 30, 50), "مستوى"),
    Badge("wealth", "الثري", "💰", (10_000, 100_000, 1_000_000, 10_000_000), "زهرة"),
    Badge("planets", "الإمبراطور", "🪐", (1, 5, 20, 50), "كوكب"),
    Badge("gifts", "المحبوب", "🎁", (1, 10, 50, 200), "هدية"),
    Badge("thanks", "الطيب", "🤍", (10, 50, 200, 1_000), "شكر"),
    Badge("days", "الأصيل", "📅", (30, 180, 365, 730), "يوم"),
    Badge("streak", "المواظب", "🔥", (3, 7, 30, 100), "يوم متتالي"),
)


def tier_of(value: int, levels: tuple[int, ...]) -> int:
    """-1 = ماكو ⋅ 0..3 = الدرجة"""
    t = -1
    for i, need in enumerate(levels):
        if value >= need:
            t = i
    return t


async def stats(svc: Services, chat_id: int, user_id: int) -> dict[str, int]:
    from zhoo.core import levels as L
    from zhoo.systems import gifts, market
    await svc.tracker.flush()
    xp, wins = await svc.levels.get(chat_id, user_id)
    first = await svc.db.fetchval("SELECT first_seen FROM group_members WHERE chat_id = ? AND user_id = ?",
                                  (chat_id, user_id))
    wallet = await svc.economy.wallet(chat_id, user_id)
    planets = await svc.db.fetchval("SELECT COUNT(*) FROM space_planets WHERE chat_id = ? AND owner_id = ?",
                                    (GLOBAL, user_id), default=0)
    gift_count, _, _ = await gifts.received(svc, chat_id, user_id)
    _, _, avg, _ = await svc.ratings.summary(chat_id, user_id)
    return {
        "messages": await svc.members.message_count(chat_id, user_id),
        "wins": wins or 0,
        "level": L.level_for(xp or 0),
        "wealth": (await market.net_worth(svc, chat_id, user_id))["total"],
        "planets": planets,
        "gifts": gift_count,
        "thanks": await svc.social.thanks_count(chat_id, user_id),
        "days": int((time.time() - first) // 86400) if first else 0,
        "streak": wallet["streak"] or 0,
        "rating": round(avg * 10) if avg is not None else 0,       # من 100 (للمقارنة)
    }


def _bar(value: int, lo: int, hi: int) -> str:
    frac = 1.0 if hi <= lo else max(0.0, min(1.0, (value - lo) / (hi - lo)))
    filled = round(frac * BAR)
    return "▰" * filled + "▱" * (BAR - filled)


def badges_text(st: dict[str, int], who: str) -> str:
    earned, lines = 0, []
    for b in BADGES:
        v = st[b.key]
        t = tier_of(v, b.levels)
        if t >= 0:
            earned += 1
        if t == 3:
            lines.append(T.BADGE_MAX.format(tier=TIERS[3], emoji=b.emoji, name=b.name, v=f"{v:,}", unit=b.unit))
            continue
        nxt = b.levels[t + 1]
        lo = b.levels[t] if t >= 0 else 0
        mark = TIERS[t] if t >= 0 else "▫️"
        lines.append(T.BADGE_LINE.format(tier=mark, emoji=b.emoji, name=b.name, bar=_bar(v, lo, nxt), v=f"{v:,}",
                                         need=f"{nxt:,}", unit=b.unit, next=TIERS[t + 1]))
    return T.BADGES.format(who=who, n=earned, total=len(BADGES), lines="\n".join(lines))


async def _target_or_self(cx: CommandContext):
    if cx.message.reply_to_message is None and not cx.args:
        return cx.user.id, cx.user.full_name
    target = await resolve_target(cx)
    return target.user_id, target.name


@registry.command("badges", ("اوسمتي", "أوسمتي", "الاوسمة", "الأوسمة", "اوسمته", "أوسمته", "اوسمتها"), section=S,
                  args="target", usage="اختياري: بالرد", description="أوسمتك ودرجاتها، وشكد باقي للدرجة الجاية 🏅", order=85)
async def cmd_badges(cx: CommandContext) -> None:
    try:
        uid, name = await _target_or_self(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "اوسمته @username")
        return
    await cx.reply(badges_text(await stats(cx.services, cx.chat.id, uid), mention(uid, name)))


# ── المقارنة ────────────────────────────────────────
COMPARE_ROWS = (("level", "⭐ المستوى"), ("messages", "💬 الرسائل"), ("wins", "🏆 الفوز"), ("wealth", "💰 الثروة"),
                ("planets", "🪐 الكواكب"), ("gifts", "🎁 الهدايا"), ("thanks", "🤍 الشكر"), ("rating", "⭐ التقييم"),
                ("days", "📅 الأقدمية"))


@registry.command("compare", ("قارن", "مقارنة", "مقارنه", "قارني"), section=S, args="target", usage="بالرد/اليوزر",
                  description="تقارنك ويا عضو بكل شي ⚖️", order=86)
async def cmd_compare(cx: CommandContext) -> None:
    try:
        target = await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "قارن @username")
        return
    if target.user_id == cx.user.id or target.is_bot:
        await cx.reply(T.COMPARE_SELF)
        return
    a = await stats(cx.services, cx.chat.id, cx.user.id)
    b = await stats(cx.services, cx.chat.id, target.user_id)
    score_a = score_b = 0
    lines = []
    for key, label in COMPARE_ROWS:
        va, vb = a[key], b[key]
        if key == "rating":
            sa, sb = (f"{va / 10:.1f}" if va else "—"), (f"{vb / 10:.1f}" if vb else "—")
        else:
            sa, sb = f"{va:,}", f"{vb:,}"
        if va > vb:
            score_a += 1
            sa = f"<b>{sa}</b> ✅"
        elif vb > va:
            score_b += 1
            sb = f"✅ <b>{sb}</b>"
        lines.append(f"{label}\n   {sa}  ⚔️  {sb}")
    na, nb = mention(cx.user.id, cx.user.full_name), mention(target.user_id, target.name)
    if score_a > score_b:
        verdict = T.COMPARE_WIN.format(who=na, a=score_a, b=score_b)
    elif score_b > score_a:
        verdict = T.COMPARE_WIN.format(who=nb, a=score_b, b=score_a)
    else:
        verdict = T.COMPARE_DRAW.format(n=score_a)
    await cx.reply(T.COMPARE.format(a=na, b=nb, lines="\n".join(lines), verdict=verdict))


# ── سجل الأسماء ─────────────────────────────────────
def _date(ts: int) -> str:
    return time.strftime("%Y-%m-%d", time.gmtime(ts + 3 * 3600))


async def _names(cx: CommandContext, uid: int, name: str) -> None:
    rows = await cx.services.users.name_history(uid)
    if not rows:
        await cx.reply(T.NAMES_NONE.format(who=mention(uid, name)))
        return
    lines = []
    for r in rows:
        user = f" ⋅ @{esc(r['username'])}" if r["username"] else ""
        lines.append(f"▫️ <b>{esc(r['name'])}</b>{user} ⋅ <code>{_date(r['seen_at'])}</code>")
    await cx.reply(T.NAMES.format(who=mention(uid, name), n=len(rows), lines="\n".join(lines)))


@registry.command("my_names", ("اسمائي", "أسمائي", "سجل اسمائي"), section=S, description="الأسماء اللي استخدمتها 🪪",
                  order=87)
async def cmd_my_names(cx: CommandContext) -> None:
    await _names(cx, cx.user.id, cx.user.full_name)


@registry.command("their_names", ("اسماءه", "أسماءه", "اسماءها", "سجل الاسماء", "سجل الأسماء"), section="punish",
                  min_rank=Rank.ADMIN, args="target", usage="بالرد/اليوزر/الايدي",
                  description="كل الأسماء واليوزرات اللي استخدمها العضو (يكشف اللي يبدّل اسمه) 🪪", order=51)
async def cmd_their_names(cx: CommandContext) -> None:
    try:
        target = await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "اسماءه @username")
        return
    await _names(cx, target.user_id, target.name)

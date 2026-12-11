"""تقييم الأخلاق 🌿 (عام بكل المجموعات) + ترتيبي العالمي 🌍.

كل شخص يقيّم أخلاق غيره من 1 لـ 5 نجوم، ويختار صفة تميّزه. تقييم واحد لكل شخص يگدر يغيّره بأي وقت.
"""
from __future__ import annotations

from collections import Counter

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.error import BadRequest

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.scope import GLOBAL
from zhoo.core.targets import TargetError, resolve_target
from zhoo.database.db import now
from zhoo.systems.general import reply_target_error

S = "social"
P = "mo"
TRAITS = ("🤍 محترم", "🤝 صادق", "😇 طيب", "🛡 أمين", "🌿 هادئ", "😊 خلوق", "🎁 كريم", "🧠 حكيم", "🫶 وفي")
MIN_TOP = 3                     # أقل عدد مقيّمين حتى يدخل ترتيب الأخلاق
BAR = 10


# ── البيانات ─────────────────────────────────────────
async def rate(svc: Services, target_id: int, rater_id: int, score: int) -> None:
    await svc.db.execute(
        "INSERT INTO morals (target_id, rater_id, score, updated_at) VALUES (?, ?, ?, ?) "
        "ON CONFLICT (target_id, rater_id) DO UPDATE SET score = excluded.score, updated_at = excluded.updated_at",
        (target_id, rater_id, score, now()))


async def set_trait(svc: Services, target_id: int, rater_id: int, trait: int) -> bool:
    """الصفة تنحفظ بس إذا عنده تقييم نجوم قبلها."""
    n = await svc.db.execute("UPDATE morals SET trait = ?, updated_at = ? WHERE target_id = ? AND rater_id = ?",
                             (str(trait), now(), target_id, rater_id))
    return bool(n)


async def summary(svc: Services, target_id: int) -> dict:
    rows = await svc.db.fetchall("SELECT score, trait FROM morals WHERE target_id = ?", (target_id,))
    scores = [r["score"] for r in rows]
    traits = Counter(int(r["trait"]) for r in rows if r["trait"] is not None and r["trait"].isdigit()
                     and int(r["trait"]) < len(TRAITS))
    avg = sum(scores) / len(scores) if scores else None
    return {"avg": avg, "count": len(scores), "dist": Counter(scores), "traits": traits}


def stars_line(avg: float | None) -> str:
    if avg is None:
        return "☆☆☆☆☆"
    full = int(avg + 0.5)
    return "⭐" * full + "☆" * (5 - full)


def label(avg: float | None, count: int) -> str:
    if avg is None or count == 0:
        return T.MORAL_LABEL_NONE
    if avg >= 4.5:
        return T.MORAL_LABEL[0]
    if avg >= 3.5:
        return T.MORAL_LABEL[1]
    if avg >= 2.5:
        return T.MORAL_LABEL[2]
    return T.MORAL_LABEL[3]


def profile_line(s: dict) -> str:
    """سطر قصير للملف الشخصي."""
    if not s["count"]:
        return T.PROFILE_MORAL.format(stars=stars_line(None), score="—", n=0)
    return T.PROFILE_MORAL.format(stars=stars_line(s["avg"]), score=f"{s['avg']:.1f}", n=s["count"])


def card_text(s: dict, who: str) -> str:
    if not s["count"]:
        return T.MORAL_CARD_EMPTY.format(who=who)
    dist = []
    for star in range(5, 0, -1):
        n = s["dist"].get(star, 0)
        filled = round(n / s["count"] * BAR)
        dist.append(f"{star}⭐ {'▰' * filled}{'▱' * (BAR - filled)} {n}")
    traits = " ⋅ ".join(f"{TRAITS[i]} ×{n}" for i, n in s["traits"].most_common(3)) or T.MORAL_NO_TRAITS
    return T.MORAL_CARD.format(who=who, stars=stars_line(s["avg"]), score=f"{s['avg']:.1f}", n=s["count"],
                               label=label(s["avg"], s["count"]), dist="\n".join(dist), traits=traits)


def keyboard(target_id: int) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton("⭐" * n if n <= 2 else f"{n}⭐", callback_data=f"{P}:{target_id}:s:{n}")
             for n in range(1, 6)]]
    for i in range(0, len(TRAITS), 3):
        rows.append([InlineKeyboardButton(TRAITS[j], callback_data=f"{P}:{target_id}:t:{j}")
                     for j in range(i, min(i + 3, len(TRAITS)))])
    return InlineKeyboardMarkup(rows)


# ── الأوامر ──────────────────────────────────────────
@registry.command("moral_rate", ("قيم اخلاقه", "قيم أخلاقه", "تقييم اخلاقه", "تقييم أخلاقه", "قيم اخلاقها",
                                 "تقييم الاخلاق", "تقييم الأخلاق"), section=S, args="target", usage="بالرد/اليوزر",
                  description="تقيّم أخلاق عضو من 5 نجوم وتختار صفة تميّزه 🌿", order=17)
async def cmd_moral_rate(cx: CommandContext) -> None:
    try:
        target = await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "قيم اخلاقه @username")
        return
    if target.is_bot:
        await cx.reply(T.RATE_BOT)
        return
    if target.user_id == cx.user.id:
        await cx.reply(T.MORAL_SELF)
        return
    s = await summary(cx.services, target.user_id)
    await cx.reply(card_text(s, mention(target.user_id, target.name)) + "\n" + T.MORAL_HINT,
                   reply_markup=keyboard(target.user_id))


@registry.command("moral_show", ("اخلاقه", "أخلاقه", "اخلاقها", "اخلاقي", "أخلاقي"), section=S, args="target",
                  usage="اختياري: بالرد", description="بطاقة أخلاق العضو: النجوم والتوزيع وأكثر صفاته 🌿", order=18)
async def cmd_moral_show(cx: CommandContext) -> None:
    if cx.message.reply_to_message is None and not cx.args:
        uid, name = cx.user.id, cx.user.full_name
    else:
        try:
            target = await resolve_target(cx)
        except TargetError as e:
            await reply_target_error(cx, e, "اخلاقه @username")
            return
        uid, name = target.user_id, target.name
    await cx.reply(card_text(await summary(cx.services, uid), mention(uid, name)))


@registry.command("moral_top", ("توب الاخلاق", "توب الأخلاق", "اعلى اخلاق", "أعلى أخلاق"), section=S,
                  description="أعلى 10 بالأخلاق بكل المجموعات (3 تقييمات أو أكثر) 🌿", order=19)
async def cmd_moral_top(cx: CommandContext) -> None:
    rows = await cx.services.db.fetchall(
        "SELECT m.target_id, AVG(m.score) AS avg, COUNT(*) AS n, u.first_name, u.last_name FROM morals m "
        "LEFT JOIN users u ON u.user_id = m.target_id GROUP BY m.target_id HAVING n >= ? "
        "ORDER BY avg DESC, n DESC LIMIT 10", (MIN_TOP,))
    if not rows:
        await cx.reply(T.MORAL_TOP_EMPTY.format(n=MIN_TOP))
        return
    medals = ("🥇", "🥈", "🥉")
    lines = []
    for i, r in enumerate(rows):
        name = " ".join(p for p in (r["first_name"], r["last_name"]) if p) or str(r["target_id"])
        mark = medals[i] if i < 3 else f"{i + 1}."
        lines.append(f"{mark} {mention(r['target_id'], name)} ⋅ ⭐ <b>{r['avg']:.1f}</b> <i>({r['n']})</i>")
    from zhoo.systems import pictures
    await pictures.podium(cx, rows, lambda r: f"{r['avg']:.1f} / 5", T.PIC_MORALS, T.MORAL_TOP.format(
        lines="\n".join(lines)), sub=T.PIC_ALL_GROUPS, theme="green", id_key="target_id")


async def on_button(q, msg: Message, svc: Services, uid_raw: str, action: str, arg: str) -> None:
    """mo:<target>:s|t:<n> — أي شخص يقيّم عدا صاحب البطاقة."""
    if not (uid_raw.isdigit() and arg.isdigit()):
        await q.answer()
        return
    target_id, rater, n = int(uid_raw), q.from_user.id, int(arg)
    if target_id == rater:
        await q.answer(T.MORAL_SELF, show_alert=True)
        return
    if action == "s" and 1 <= n <= 5:
        await rate(svc, target_id, rater, n)
        await q.answer(T.MORAL_DONE.format(stars="⭐" * n))
    elif action == "t" and 0 <= n < len(TRAITS):
        if not await set_trait(svc, target_id, rater, n):
            await q.answer(T.MORAL_STARS_FIRST, show_alert=True)
            return
        await q.answer(T.MORAL_TRAIT_DONE.format(trait=TRAITS[n]))
    else:
        await q.answer()
        return
    target = await svc.users.get(target_id)
    who = mention(target_id, target.full_name if target else str(target_id))
    try:
        await msg.edit_text(card_text(await summary(svc, target_id), who) + "\n" + T.MORAL_HINT,
                            reply_markup=keyboard(target_id))
    except BadRequest:
        pass


# ── ترتيبي العالمي ───────────────────────────────────
async def global_ranks(svc: Services, user_id: int) -> list[tuple[str, int, int, str]]:
    """[(الاسم، ترتيبك، العدد الكلي، قيمتك)] — كله عام بكل المجموعات."""
    db = svc.db
    out = []
    w = await db.fetchval(
        "SELECT w.balance + COALESCE(b.balance, 0) FROM wallets w LEFT JOIN bank_accounts b "
        "ON b.chat_id = w.chat_id AND b.user_id = w.user_id WHERE w.chat_id = ? AND w.user_id = ?",
        (GLOBAL, user_id), default=0)
    total = await db.fetchval("SELECT COUNT(*) FROM wallets WHERE chat_id = ? AND balance > 0", (GLOBAL,), default=0)
    pos = 1 + await db.fetchval(
        "SELECT COUNT(*) FROM wallets w LEFT JOIN bank_accounts b ON b.chat_id = w.chat_id AND b.user_id = w.user_id "
        "WHERE w.chat_id = ? AND w.balance + COALESCE(b.balance, 0) > ?", (GLOBAL, w), default=0)
    out.append(("💰 الفلوس (كاش + بنك)", pos, max(total, pos), f"{w:,}"))
    xp, wins = await svc.levels.get(GLOBAL, user_id)
    for label_, col, val in (("⭐ الخبرة", "xp", xp), ("🏆 الفوز بالألعاب", "wins", wins)):
        total = await db.fetchval(f"SELECT COUNT(*) FROM player_stats WHERE {col} > 0", default=0)
        pos = 1 + await db.fetchval(f"SELECT COUNT(*) FROM player_stats WHERE {col} > ?", (val,), default=0)
        out.append((label_, pos, max(total, pos), f"{val:,}"))
    thanks = await svc.social.thanks_count(GLOBAL, user_id)
    total = await db.fetchval("SELECT COUNT(DISTINCT to_id) FROM thanks", default=0)
    pos = 1 + await db.fetchval("SELECT COUNT(*) FROM (SELECT to_id FROM thanks GROUP BY to_id HAVING COUNT(*) > ?)",
                                (thanks,), default=0)
    out.append(("🤍 الشكر", pos, max(total, pos), f"{thanks:,}"))
    planets = await db.fetchval("SELECT COUNT(*) FROM space_planets WHERE chat_id = ? AND owner_id = ?",
                                (GLOBAL, user_id), default=0)
    total = await db.fetchval("SELECT COUNT(DISTINCT owner_id) FROM space_planets WHERE chat_id = ?", (GLOBAL,), default=0)
    pos = 1 + await db.fetchval("SELECT COUNT(*) FROM (SELECT owner_id FROM space_planets WHERE chat_id = ? "
                                "GROUP BY owner_id HAVING COUNT(*) > ?)", (GLOBAL, planets), default=0)
    out.append(("🪐 الكواكب", pos, max(total, pos), f"{planets:,}"))
    return out


@registry.command("my_global_rank", ("ترتيبي", "ترتيبي العالمي", "ترتيبه"), section=S, args="target",
                  usage="اختياري: بالرد", description="ترتيبك بين كل لاعبين زهو بكل المجموعات 🌍", order=88)
async def cmd_my_rank(cx: CommandContext) -> None:
    if cx.message.reply_to_message is None and not cx.args:
        uid, name = cx.user.id, cx.user.full_name
    else:
        try:
            target = await resolve_target(cx)
        except TargetError as e:
            await reply_target_error(cx, e, "ترتيبه @username")
            return
        uid, name = target.user_id, target.name
    lines = []
    for lbl, pos, total, val in await global_ranks(cx.services, uid):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(pos, "▫️")
        lines.append(f"{medal} {lbl}\n   #{pos} من {total} ⋅ <b>{esc(val)}</b>")
    await cx.reply(T.GLOBAL_RANK.format(who=mention(uid, name), lines="\n".join(lines)))

"""الهدايا 🎁 — تهدي عضو هدية رمزية من كاشك، ويه رسالة حلوة اختيارية.

«هدية وردة» بالرد ⋅ «هدية دبدوب كل عام وانت بخير» ⋅ «الهدايا» (القائمة) ⋅ «هداياي» ⋅ «هداياه» ⋅ «توب الهدايا»
"""
from __future__ import annotations

from dataclasses import dataclass

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.normalize import normalize
from zhoo.core.swear import detector
from zhoo.core.scope import GLOBAL, global_scope
from zhoo.database.db import now
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import economy

S = "social"
NOTE_MAX = 120
MAX_COUNT = 100
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


@dataclass(frozen=True)
class Gift:
    key: str
    name: str
    emoji: str
    price: int
    aliases: tuple[str, ...] = ()


GIFTS: tuple[Gift, ...] = (
    Gift("rose", "وردة", "🌹", 50, ("ورده", "جورية", "جوريه")),
    Gift("choco", "شوكولاتة", "🍫", 80, ("شوكولاته", "چكليت", "جكليت")),
    Gift("tea", "استكان چاي", "🫖", 30, ("چاي", "جاي", "شاي")),
    Gift("teddy", "دبدوب", "🧸", 200, ("دبدوبة",)),
    Gift("bouquet", "باقة ورد", "💐", 300, ("باقه ورد", "بوكيه")),
    Gift("cake", "كيكة", "🎂", 400, ("كيكه", "كعكة")),
    Gift("perfume", "عطر", "🧴", 800, ("عطور",)),
    Gift("watch", "ساعة", "⌚", 1500, ("ساعه",)),
    Gift("ring", "خاتم ألماس", "💍", 5000, ("خاتم الماس", "خاتم")),
    Gift("car", "سيارة", "🚗", 20000, ("سياره",)),
    Gift("crown", "تاج", "👑", 50000, ("تاج ملكي",)),
)
GIFT_MAP = {g.key: g for g in GIFTS}
_NAMES = sorted(((normalize(n), g) for g in GIFTS for n in (g.name,) + g.aliases), key=lambda x: -len(x[0]))


def parse_count(text: str) -> tuple[int, str]:
    """«5 وردة» أو «وردة 5» ← (5، «وردة»)."""
    words = (text or "").translate(_DIGITS).replace(",", "").split()
    if words and words[0].isdigit():
        return int(words[0]), " ".join(words[1:])
    if len(words) >= 2 and words[1].isdigit():
        return int(words[1]), " ".join([words[0]] + words[2:])
    return 1, " ".join(words)


def parse(text: str) -> tuple[Gift | None, str]:
    """«دبدوب كل عام وانت بخير» ← (الدبدوب، الرسالة)"""
    t = " ".join((text or "").split())
    norm = normalize(t)
    for name, g in _NAMES:
        if norm == name or norm.startswith(name + " "):
            words = len(name.split())
            return g, " ".join(t.split()[words:])
    return None, ""


def catalog() -> str:
    lines = [f"{g.emoji} <b>{g.name}</b> ⋅ {g.price:,} 🌸" for g in GIFTS]
    return f"{T.GIFT_CATALOG}\n{T.LINE}\n" + "\n".join(lines) + f"\n{T.LINE}\n{T.GIFT_HOW}"


@registry.command("gifts_catalog", ("الهدايا", "قائمة الهدايا"), section=S, description="الهدايا وأسعارها 🎁", order=80)
async def cmd_catalog(cx: CommandContext) -> None:
    if await economy._guard(cx):
        await cx.reply(catalog())


@registry.command("gift", ("هدية", "هديه", "اهدي", "أهدي", "اهداء", "إهداء"), section=S, args="text", usage="بالرد + الهدية + رسالة",
                  description="تهدي عضو هدية ويه رسالة 💝", order=81)
async def cmd_gift(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    reply = cx.message.reply_to_message
    count, rest = parse_count(cx.raw_args)
    if rest.strip() == "" and count > 0 and cx.raw_args.strip():   # «اهداء 5000» = تحويل فلوس
        await economy.cmd_transfer(cx)
        return
    gift, note = parse(rest)
    if reply is None or reply.from_user is None or reply.sender_chat is not None or gift is None:
        await cx.reply(catalog())
        return
    to = reply.from_user
    if to.id == cx.user.id or to.is_bot:
        await cx.reply(T.GIFT_SELF)
        return
    note = note[:NOTE_MAX]
    if note and detector.find(note):
        await cx.reply(T.GIFT_BAD_NOTE)
        return
    svc = cx.services
    if count < 1:
        await cx.reply(catalog())
        return
    total = gift.price * count
    have = (await svc.economy.wallet(cx.chat.id, cx.user.id))["balance"]
    if total > have:                                   # ما عنده: نگله شكد يحتاج وشكد عنده
        await cx.reply(T.NO_FUNDS_TEXT.format(price=f"{total:,}", balance=f"{have:,}"))
        return
    if count > MAX_COUNT:
        await cx.reply(T.GIFT_MANY.format(max=MAX_COUNT))
        return
    try:
        async with svc.db.transaction() as conn:
            await svc.economy.change_in(conn, cx.chat.id, cx.user.id, -total, "gift", gift.key)
            for _ in range(count):
                await conn.execute("INSERT INTO gifts (chat_id, from_id, to_id, gift, price, note, created_at) "
                                   "VALUES (?, ?, ?, ?, ?, ?, ?)",
                                   (GLOBAL, cx.user.id, to.id, gift.key, gift.price, note or None, now()))
    except InsufficientFunds as e:
        await cx.reply(T.NO_FUNDS_TEXT.format(price=f"{total:,}", balance=f"{e.args[0]:,}"))
        return
    await svc.users.upsert(to.id, to.first_name, to.last_name, to.username, False)
    text = T.GIFT_SENT.format(a=mention(cx.user.id, cx.user.full_name), b=mention(to.id, to.full_name),
                              gift=f"{gift.emoji} {gift.name}" + (f" × {count}" if count > 1 else ""))
    if note:
        text += "\n" + T.GIFT_NOTE.format(note=esc(note))
    await cx.reply(text)


@global_scope
async def received(svc: Services, chat_id: int, user_id: int) -> tuple[int, int, dict[str, int]]:
    rows = await svc.db.fetchall("SELECT gift, COUNT(*) AS n, SUM(price) AS v FROM gifts WHERE chat_id = ? AND to_id = ? "
                                 "GROUP BY gift", (chat_id, user_id))
    counts = {r["gift"]: r["n"] for r in rows if r["gift"] in GIFT_MAP}
    return sum(counts.values()), sum(r["v"] or 0 for r in rows), counts


async def _show(cx: CommandContext, user_id: int, name: str) -> None:
    if not await economy._guard(cx):
        return
    svc = cx.services
    total, value, counts = await received(svc, cx.chat.id, user_id)
    who = mention(user_id, name)
    if not total:
        await cx.reply(T.GIFT_NONE.format(who=who))
        return
    items = " ⋅ ".join(f"{GIFT_MAP[k].emoji}×{n}" for k, n in sorted(counts.items(), key=lambda kv: -GIFT_MAP[kv[0]].price))
    top = await svc.db.fetchone("SELECT from_id, SUM(price) AS v FROM gifts WHERE chat_id = ? AND to_id = ? "
                                "GROUP BY from_id ORDER BY v DESC LIMIT 1", (GLOBAL, user_id))
    u = await svc.users.get(top["from_id"])
    await cx.reply(T.GIFT_BOX.format(who=who, total=total, value=f"{value:,}", items=items,
                                     top=mention(top["from_id"], u.full_name if u else str(top["from_id"]))))


@registry.command("gifts_mine", ("هداياي",), section=S, description="الهدايا اللي وصلتك 🎁", order=82)
async def cmd_mine(cx: CommandContext) -> None:
    await _show(cx, cx.user.id, cx.user.full_name)


@registry.command("gifts_their", ("هداياه", "هداياها"), section=S, description="هدايا عضو (بالرد)", order=83)
async def cmd_their(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    if reply is None or reply.from_user is None:
        await cx.reply(T.BANK_NEED_REPLY.format(cmd="هداياه"))
        return
    await _show(cx, reply.from_user.id, reply.from_user.full_name)


@global_scope
async def top_text(svc: Services, chat_id: int) -> str:
    rows = await svc.db.fetchall(
        "SELECT g.to_id, SUM(g.price) AS v, COUNT(*) AS n, u.first_name, u.last_name FROM gifts g "
        "LEFT JOIN users u ON u.user_id = g.to_id WHERE g.chat_id = ? GROUP BY g.to_id ORDER BY v DESC LIMIT 10",
        (chat_id,))
    head = f"{T.GIFT_TOP}\n{T.LINE}"
    if not rows:
        return f"{head}\n{T.LEADERBOARD_EMPTY}"
    medals = ["🥇", "🥈", "🥉"] + ["🏅"] * 7
    lines = [f"{medals[i]} {mention(r['to_id'], ' '.join(p for p in (r['first_name'], r['last_name']) if p) or str(r['to_id']))}"
             f" ⋅ 🎁 {r['n']} ⋅ <b>{r['v']:,}</b> 🌸" for i, r in enumerate(rows)]
    return head + "\n" + "\n".join(lines)


@registry.command("gifts_top", ("توب الهدايا", "الاكثر هدايا", "الأكثر هدايا"), section=S,
                  description="أكثر 10 وصلتهم هدايا 🏆", order=84)
async def cmd_top(cx: CommandContext) -> None:
    if await economy._guard(cx):
        await cx.reply(await top_text(cx.services, cx.chat.id))


# ── مركز الترتيبات ──────────────────────────────────
@registry.command("boards_hub", ("الترتيبات", "كل الترتيبات", "ترتيبات"), section="levels",
                  description="كل ترتيبات المجموعة بمكان واحد 🏆", order=0)
async def cmd_hub(cx: CommandContext) -> None:
    await cx.reply(T.BOARDS_HUB)

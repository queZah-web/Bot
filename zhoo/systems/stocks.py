"""البورصة 📈 — 10 شركات وهمية، أسعار أسهمها تتحرك كل ساعة، وتوزع أرباح يومية.

السعر = الأساس × (1 + التذبذب × (اتجاه اليوم + حركة الساعة + خبر اليوم)) ← دائماً بحدود معقولة وما يصير صفر.
عمولة التداول 1%، والأرباح (التوزيعات) تنضاف لأمر «ارباحي».

«البورصة» ⋅ «سهم زهو» ⋅ «شراء سهم زهو 10» ⋅ «بيع سهم زهو 10» ⋅ «اسهمي»
callback: sk:<فعل>:<الرمز>:<العدد>   v=عرض ⋅ b=شراء ⋅ s=بيع ⋅ h=البورصة
"""
from __future__ import annotations

import math
import random
import time
import zlib
from dataclasses import dataclass

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import mention
from zhoo.core.normalize import normalize
from zhoo.core.scope import global_scope
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import economy

S = "economy"
FEE_PCT = 1
MAX_SHARES = 100_000
SPARK = "▁▂▃▄▅▆▇█"


@dataclass(frozen=True)
class Company:
    ticker: str
    name: str
    emoji: str
    sector: str
    base: int
    vol: float          # التذبذب
    dividend: float     # التوزيع اليومي من سعر الأساس
    about: str
    aliases: tuple[str, ...] = ()


COMPANIES: tuple[Company, ...] = (
    Company("ZHT", "زهو للتقنية", "🌸", "تقنية", 420, .22, .004, "شركة البوتات الذكية الأشهر بالمجموعات.", ("زهو",)),
    Company("RFO", "نفط الرافدين", "🛢", "طاقة", 260, .12, .008, "حقول نفط بين دجلة والفرات، أرباحها ثابتة.", ("نفط", "الرافدين")),
    Company("MSK", "مسگوف إكسبريس", "🐟", "مطاعم", 75, .18, .006, "أسرع توصيل مسگوف بالعالم.", ("مسگوف", "مسكوف")),
    Company("BBS", "بابل للفضاء", "🚀", "فضاء", 900, .30, .002, "صواريخ تنقل التجار بين الأبعاد.", ("بابل",)),
    Company("DJL", "دجلة للطاقة النظيفة", "⚡", "طاقة", 180, .15, .006, "ألواح شمسية على سطوح بغداد.", ("دجلة",)),
    Company("TMR", "التمور الذهبية", "🌴", "زراعة", 55, .10, .009, "أطيب تمر برحي، يتصدر للعالم كله.", ("تمور", "التمور")),
    Company("SMA", "سما للطيران", "✈️", "سفر", 310, .20, .004, "رحلات فخمة لكل مدن العالم.", ("سما", "طيران")),
    Company("FRT", "اتصالات الفرات", "📡", "اتصالات", 140, .13, .007, "أقوى شبكة إنترنت من الشمال للجنوب.", ("الفرات", "اتصالات")),
    Company("NKH", "بنك النخلة", "🏦", "مصارف", 520, .09, .007, "أقدم بنك بالمجموعة، والأكثر أماناً.", ("النخلة", "بنك")),
    Company("PHX", "ألعاب العنقاء", "🎮", "ترفيه", 95, .28, .003, "ألعاب تحطم الأرقام كل موسم.", ("العنقاء", "العاب")),
)
BY_TICKER = {c.ticker: c for c in COMPANIES}
_NAMES = {normalize(n): c for c in COMPANIES for n in (c.name, c.ticker.lower(), c.ticker) + c.aliases}


def find(text: str) -> Company | None:
    t = normalize((text or "").strip())
    return _NAMES.get(t) or BY_TICKER.get((text or "").strip().upper())


def _gauss(*seed) -> float:
    return random.Random(zlib.crc32(":".join(map(str, seed)).encode())).gauss(0, 1)


def price(c: Company, ts: float | None = None) -> int:
    t = ts or time.time()
    hour, day = int(t // 3600), int((t + 3 * 3600) // 86400)
    trend = _gauss("d", day, c.ticker) * 0.55 + _gauss("d", day - 1, c.ticker) * 0.25     # اتجاه يمتد يومين
    wiggle = _gauss("h", hour, c.ticker) * 0.35
    news = 0.0
    rnd = random.Random(zlib.crc32(f"n:{day}:{c.ticker}".encode()))
    if rnd.random() < 0.15:                                                              # خبر اليوم
        news = rnd.choice([-1, 1]) * rnd.uniform(0.6, 1.2)
    x = (trend + wiggle + news) * c.vol
    return max(1, int(c.base * math.exp(max(-1.2, min(1.2, x)))))


def news_today(c: Company, ts: float | None = None) -> int:
    """+1 خبر حلو ⋅ -1 خبر سيئ ⋅ 0 ماكو."""
    day = int(((ts or time.time()) + 3 * 3600) // 86400)
    rnd = random.Random(zlib.crc32(f"n:{day}:{c.ticker}".encode()))
    return rnd.choice([-1, 1]) if rnd.random() < 0.15 else 0


def history(c: Company, hours: int = 24) -> list[int]:
    now = time.time()
    return [price(c, now - h * 3600) for h in range(hours - 1, -1, -1)]


def sparkline(values: list[int]) -> str:
    lo, hi = min(values), max(values)
    if hi == lo:
        return SPARK[3] * len(values)
    return "".join(SPARK[int((v - lo) / (hi - lo) * (len(SPARK) - 1))] for v in values)


def change(c: Company, hours: int) -> float:
    old = price(c, time.time() - hours * 3600)
    return (price(c) / old - 1) * 100


def dividend(c: Company) -> int:
    return max(1, int(c.base * c.dividend))


def _n(x: int) -> str:
    return f"{x:,}"


def _pct(p: float) -> str:
    return f"{'🟢 ▲' if p > 0.05 else '🔴 ▼' if p < -0.05 else '⚪ ▬'} {p:+.1f}%"


# ── المحفظة ─────────────────────────────────────────
@global_scope
async def holdings(svc: Services, chat_id: int, user_id: int) -> dict[str, tuple[int, int]]:
    rows = await svc.db.fetchall("SELECT ticker, qty, paid FROM stocks WHERE chat_id = ? AND user_id = ? AND qty > 0",
                                 (chat_id, user_id))
    return {r["ticker"]: (r["qty"], r["paid"]) for r in rows if r["ticker"] in BY_TICKER}


async def portfolio_value(svc: Services, chat_id: int, user_id: int) -> int:
    return sum(price(BY_TICKER[t]) * q for t, (q, _) in (await holdings(svc, chat_id, user_id)).items())


async def dividends(svc: Services, chat_id: int, user_id: int) -> int:
    return sum(dividend(BY_TICKER[t]) * q for t, (q, _) in (await holdings(svc, chat_id, user_id)).items())


@global_scope
async def buy(svc: Services, chat_id: int, user_id: int, c: Company, qty: int) -> tuple[str, int]:
    have = (await holdings(svc, chat_id, user_id)).get(c.ticker, (0, 0))[0]
    if qty < 1 or have + qty > MAX_SHARES:
        return "qty", MAX_SHARES
    cost = price(c) * qty
    total = cost + max(1, cost * FEE_PCT // 100)
    try:
        async with svc.db.transaction() as conn:
            await svc.economy.change_in(conn, chat_id, user_id, -total, "stock_buy", c.ticker)
            await conn.execute(
                "INSERT INTO stocks (chat_id, user_id, ticker, qty, paid) VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT (chat_id, user_id, ticker) DO UPDATE SET qty = qty + ?, paid = paid + ?",
                (chat_id, user_id, c.ticker, qty, total, qty, total))
    except InsufficientFunds as e:
        return "funds", e.args[0]
    return "ok", total


@global_scope
async def sell(svc: Services, chat_id: int, user_id: int, c: Company, qty: int) -> tuple[str, tuple[int, int]]:
    have, paid = (await holdings(svc, chat_id, user_id)).get(c.ticker, (0, 0))
    if qty < 1 or qty > have:
        return "none", (have, 0)
    gross = price(c) * qty
    total = gross - max(1, gross * FEE_PCT // 100)
    cost = paid * qty // have
    async with svc.db.transaction() as conn:
        cur = await conn.execute("UPDATE stocks SET qty = qty - ?, paid = paid - ? WHERE chat_id = ? AND user_id = ? "
                                 "AND ticker = ? AND qty >= ?", (qty, cost, chat_id, user_id, c.ticker, qty))
        if cur.rowcount != 1:
            return "none", (0, 0)
        await svc.economy.change_in(conn, chat_id, user_id, total, "stock_sell", c.ticker)
    return "ok", (total, total - cost)


# ── العرض ───────────────────────────────────────────
def board_view() -> tuple[str, InlineKeyboardMarkup]:
    lines = [T.STK_HEAD, T.LINE]
    for c in sorted(COMPANIES, key=lambda c: -change(c, 24)):
        flag = {1: " 📰🔥", -1: " 📰❄️"}.get(news_today(c), "")
        lines.append(T.STK_LINE.format(emoji=c.emoji, name=c.name, ticker=c.ticker, price=_n(price(c)),
                                       pct=_pct(change(c, 24)), flag=flag))
    lines += [T.LINE, T.STK_TIP]
    kb = [Btn(f"{c.emoji} {c.ticker}", callback_data=f"sk:v:{c.ticker}:0") for c in COMPANIES]
    return "\n".join(lines), InlineKeyboardMarkup([kb[i:i + 5] for i in range(0, len(kb), 5)])


@global_scope
async def card_view(svc: Services, chat_id: int, user_id: int, c: Company, note: str = "") -> tuple[str, InlineKeyboardMarkup]:
    h = history(c, 24)
    mine = (await holdings(svc, chat_id, user_id)).get(c.ticker, (0, 0))
    holders = await svc.db.fetchval("SELECT COUNT(*) FROM stocks WHERE chat_id = ? AND ticker = ? AND qty > 0",
                                    (chat_id, c.ticker), default=0)
    news = {1: T.STK_NEWS_GOOD, -1: T.STK_NEWS_BAD}.get(news_today(c), "")
    lines = [
        T.title(f"{c.name}", c.emoji) + f" <code>{c.ticker}</code>", T.LINE,
        f"<i>{c.about}</i>",
        T.STK_CARD_PRICE.format(price=_n(price(c)), h1=_pct(change(c, 1)), d1=_pct(change(c, 24))),
        T.STK_CARD_CHART.format(spark=sparkline(h)),
        T.STK_CARD_RANGE.format(lo=_n(min(h)), hi=_n(max(h))),
        T.STK_CARD_INFO.format(sector=c.sector, div=_n(dividend(c)), holders=holders),
    ]
    if news:
        lines.append(news)
    if mine[0]:
        value = price(c) * mine[0]
        lines.append(T.STK_CARD_MINE.format(qty=_n(mine[0]), value=_n(value), pl=f"{value - mine[1]:+,}"))
    if note:
        lines += [T.LINE, note]
    t = c.ticker
    kb = [[Btn(T.STK_BTN_BUY.format(n=1), callback_data=f"sk:b:{t}:1"),
           Btn(T.STK_BTN_BUY.format(n=10), callback_data=f"sk:b:{t}:10"),
           Btn(T.STK_BTN_BUY.format(n=100), callback_data=f"sk:b:{t}:100")]]
    if mine[0]:
        kb.append([Btn(T.STK_BTN_SELL.format(n=1), callback_data=f"sk:s:{t}:1"),
                   Btn(T.STK_BTN_SELL.format(n=10), callback_data=f"sk:s:{t}:10"),
                   Btn(T.STK_BTN_SELL_ALL, callback_data=f"sk:s:{t}:{mine[0]}")])
    kb.append([Btn(T.STK_BTN_BOARD, callback_data="sk:h:0:0")])
    return "\n".join(lines), InlineKeyboardMarkup(kb)


def _parse(raw: str) -> tuple[Company | None, int]:
    words = (raw or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")).split()
    qty = 1
    if words and words[-1].isdigit():
        qty = int(words.pop())
    return find(" ".join(words)), qty


def _trade_text(buying: bool, result: str, value, c: Company, qty: int) -> str:
    if buying:
        if result == "ok":
            return T.STK_BOUGHT.format(qty=_n(qty), name=c.name, total=_n(value))
        if result == "qty":
            return T.STK_QTY_BAD.format(n=_n(MAX_SHARES))
        return T.STK_NO_FUNDS.format(need=_n(price(c) * qty), have=_n(value))
    if result == "ok":
        total, profit = value
        return T.STK_SOLD.format(qty=_n(qty), name=c.name, total=_n(total), pl=f"{profit:+,}",
                                 icon="📈" if profit >= 0 else "📉")
    return T.STK_NOT_OWNED.format(name=c.name, have=_n(value[0]))


# ── الأوامر ─────────────────────────────────────────
@registry.command("stocks", ("البورصة", "البورصه", "الاسهم", "الأسهم", "سوق الاسهم"), section=S,
                  description="بورصة 10 شركات، أسعارها تتحرك كل ساعة 📈", order=70)
async def cmd_board(cx: CommandContext) -> None:
    if await economy._guard(cx):
        text, kb = board_view()
        await cx.reply(text, reply_markup=kb)


@registry.command("stock_card", ("سهم", "شركة"), section=S, args="text", usage="اسم الشركة أو رمزها",
                  description="بطاقة سهم: السعر، الرسم البياني، التوزيعات", order=71)
async def cmd_card(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    c = find(cx.raw_args)
    if c is None:
        await cx.reply(T.STK_BAD.format(names=" ⋅ ".join(f"{x.ticker}" for x in COMPANIES)))
        return
    text, kb = await card_view(cx.services, cx.chat.id, cx.user.id, c)
    await cx.reply(text, reply_markup=kb)


async def _trade(cx: CommandContext, buying: bool) -> None:
    if not await economy._guard(cx):
        return
    c, qty = _parse(cx.raw_args)
    if c is None:
        await cx.reply(T.STK_BAD.format(names=" ⋅ ".join(x.ticker for x in COMPANIES)))
        return
    fn = buy if buying else sell
    result, value = await fn(cx.services, cx.chat.id, cx.user.id, c, qty)
    await cx.reply(_trade_text(buying, result, value, c, qty))


async def _buy_cmd(cx): await _trade(cx, True)     # noqa: E704
async def _sell_cmd(cx): await _trade(cx, False)   # noqa: E704


registry.command("stock_buy", ("شراء سهم", "شراء اسهم", "شراء أسهم"), section=S, args="text", usage="الشركة + العدد",
                 description="تشتري أسهم (عمولة 1%)", order=72)(_buy_cmd)
registry.command("stock_sell", ("بيع سهم", "بيع اسهم", "بيع أسهم"), section=S, args="text", usage="الشركة + العدد",
                 description="تبيع أسهم (عمولة 1%)", order=73)(_sell_cmd)


@registry.command("stock_mine", ("اسهمي", "أسهمي", "محفظتي الاستثمارية"), section=S,
                  description="أسهمك وقيمتها وربحك", order=74)
async def cmd_mine(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    mine = await holdings(cx.services, cx.chat.id, cx.user.id)
    who = mention(cx.user.id, cx.user.full_name)
    if not mine:
        await cx.reply(T.STK_MINE_EMPTY.format(who=who))
        return
    lines = [T.STK_MINE_HEAD.format(who=who), T.LINE]
    value = paid = 0
    for t, (q, p) in sorted(mine.items(), key=lambda kv: -price(BY_TICKER[kv[0]]) * kv[1][0]):
        c = BY_TICKER[t]
        v = price(c) * q
        value, paid = value + v, paid + p
        lines.append(T.STK_MINE_LINE.format(emoji=c.emoji, ticker=t, qty=_n(q), value=_n(v), pl=f"{v - p:+,}"))
    lines += [T.LINE, T.STK_MINE_TOTAL.format(value=_n(value), pl=f"{value - paid:+,}",
                                              icon="📈" if value >= paid else "📉",
                                              div=_n(await dividends(cx.services, cx.chat.id, cx.user.id)))]
    await cx.reply("\n".join(lines))


# ── الأزرار ─────────────────────────────────────────
async def on_button(q, msg: Message, svc: Services, action: str, ticker: str, qty_raw: str) -> None:
    chat_id, uid = msg.chat.id, q.from_user.id
    if not await economy.enabled(svc, chat_id):
        await q.answer(T.ECONOMY_OFF.replace(f"{T.BULLET} ", ""), show_alert=True)
        return
    if action == "h":
        await q.answer()
        text, kb = board_view()
    else:
        c = BY_TICKER.get(ticker)
        if c is None or not qty_raw.isdigit():
            await q.answer()
            return
        note = ""
        if action in ("b", "s"):
            qty = int(qty_raw)
            result, value = await (buy if action == "b" else sell)(svc, chat_id, uid, c, qty)
            note = _trade_text(action == "b", result, value, c, qty)
            import re
            await q.answer(re.sub(r"<[^>]+>", "", note).replace(f"{T.BULLET} ", "")[:190], show_alert=result != "ok")
        else:
            await q.answer()
        text, kb = await card_view(svc, chat_id, uid, c)
    try:
        await msg.edit_text(text, reply_markup=kb)
    except BadRequest:
        pass

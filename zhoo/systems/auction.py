"""المزاد العلني 🏛 — تعرض أي شي (كوكب، أملاك، موارد الأبعاد) والناس تزايد لحد ما يخلص الوقت.

«مزاد كوكب 2-1250» ⋅ «مزاد ألماسة 1 بسعر 40000» ⋅ «مزاد رماد العنقاء 5 لمدة 15»
«زايد 50000» أو أزرار (+5% ⋅ +10% ⋅ +25%) ⋅ «المزاد» ⋅ «الغاء المزاد»

- مزاد واحد بكل مجموعة، من 3 لـ 60 دقيقة (افتراضي 10).
- آخر 30 ثانية: أي مزايدة تمدد الوقت 30 ثانية (ضد الخطف بالثانية الأخيرة).
- بالنهاية: البضاعة تنتقل للفائز والفلوس للبائع (عمولة 5%) بمعاملة وحدة.
  إذا الفائز ما عنده كاش وقتها، تروح لصاحب المزايدة اللي بعده. وإذا البائع باع البضاعة، المزاد ينلغي.
- البضاعة ما تنحجز: محد يخسر شي إذا البوت انعاد تشغيله وسط المزاد.
callback: au:<فعل>:<رقم المزاد>   p5 / p10 / p25 = مزايدة بنسبة
"""
from __future__ import annotations

import logging
import re
import secrets
import time
from dataclasses import dataclass, field

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest, TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.fmt import duration, mention
from zhoo.core.ranks import Rank
from zhoo.systems import economy, space, trade

log = logging.getLogger(__name__)
S = "economy"
FEE_PCT = 5
MIN_MIN, MAX_MIN, DEFAULT_MIN = 3, 60, 10
SNIPE = 30
MIN_STEP_PCT = 2
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


@dataclass
class Auction:
    id: str
    chat_id: int
    seller: int
    good: trade.Good
    start: int
    ends: float
    bids: list[tuple[int, int]] = field(default_factory=list)   # (المبلغ، الايدي) بالترتيب
    message_id: int | None = None

    @property
    def top(self) -> tuple[int, int] | None:
        return self.bids[-1] if self.bids else None

    @property
    def min_next(self) -> int:
        if not self.bids:
            return self.start
        return self.bids[-1][0] + max(1, self.bids[-1][0] * MIN_STEP_PCT // 100)


_auctions: dict[int, Auction] = {}


def _n(x: int) -> str:
    return f"{x:,}"


def parse(raw: str) -> tuple[trade.Good | None, int | None, int]:
    """«ألماسة 1 بسعر 40000 لمدة 15» ← (البضاعة، سعر البداية، الدقايق)"""
    text = " ".join(raw.translate(_DIGITS).split())
    minutes, start = DEFAULT_MIN, None
    m = re.search(r"\s*لمد[ةه]\s+(\d+)(?:\s*دقيق[ةه]|\s*دقايق)?\s*$", text)
    if m:
        minutes, text = int(m.group(1)), text[:m.start()]
    m = re.search(r"\s*(?:بسعر|يبدا من|يبدأ من|من)\s+(\d+)\s*$", text)
    if m:
        start, text = int(m.group(1)), text[:m.start()]
    return trade.parse_good(text), start, minutes


async def _name(svc: Services, uid: int) -> str:
    return await space._name(svc, uid)


async def view(svc: Services, a: Auction, status: str = "") -> tuple[str, InlineKeyboardMarkup | None]:
    left = max(0, int(a.ends - time.time()))
    lines = [T.AU_HEAD, T.LINE, T.AU_GOOD.format(good=a.good.label), T.AU_SELLER.format(who=await _name(svc, a.seller))]
    if a.top:
        lines.append(T.AU_TOP.format(amount=_n(a.top[0]), who=await _name(svc, a.top[1]), n=len(a.bids)))
    else:
        lines.append(T.AU_START.format(amount=_n(a.start)))
    lines.append(T.LINE)
    if status:
        lines.append(status)
        return "\n".join(lines), None
    lines += [T.AU_LEFT.format(left=duration(left) if left else T.AU_ENDING), T.AU_HOW.format(min=_n(a.min_next))]
    base = a.top[0] if a.top else a.start
    kb = InlineKeyboardMarkup([[
        Btn(f"💰 {_n(max(a.min_next, base + base * p // 100))}", callback_data=f"au:p{p}:{a.id}") for p in (5, 10, 25)
    ]])
    return "\n".join(lines), kb


async def _refresh(bot, svc: Services, a: Auction) -> None:
    if a.message_id is None:
        return
    text, kb = await view(svc, a)
    try:
        await bot.edit_message_text(text, chat_id=a.chat_id, message_id=a.message_id, reply_markup=kb)
    except (BadRequest, TelegramError):
        pass


async def bid(bot, svc: Services, chat_id: int, user_id: int, amount: int) -> tuple[str, object]:
    a = _auctions.get(chat_id)
    if a is None:
        return "none", None
    if time.time() >= a.ends:
        await finish(bot, svc, chat_id)
        return "ended", None
    if user_id == a.seller:
        return "seller", None
    if a.top and a.top[1] == user_id:
        return "leading", None
    if amount < a.min_next:
        return "low", a.min_next
    cash = (await svc.economy.wallet(chat_id, user_id))["balance"]
    if cash < amount:
        return "funds", cash
    a.bids.append((amount, user_id))
    if a.ends - time.time() < SNIPE:
        a.ends = time.time() + SNIPE
    await _refresh(bot, svc, a)
    return "ok", amount


async def finish(bot, svc: Services, chat_id: int) -> str | None:
    """ينهي المزاد ويرجع النتيجة كنص (أو None إذا ماكو مزاد)."""
    a = _auctions.pop(chat_id, None)
    if a is None:
        return None
    if await trade.has_goods(svc, chat_id, a.seller, [a.good]):
        status = T.AU_CANCELLED_SELLER
    else:
        status = T.AU_NO_BIDS
        for amount, buyer in reversed(a.bids):          # الأعلى أول، وإذا ما عنده كاش للي بعده
            if (await svc.economy.wallet(chat_id, buyer))["balance"] < amount:
                continue
            fee = amount * FEE_PCT // 100
            offer = trade.Offer("auction", chat_id, a.seller, buyer, [a.good], [trade.Good("cash", "cash", amount)])
            if await trade.execute(svc, offer) is not None:
                continue
            if fee:
                await svc.economy.change(chat_id, a.seller, -fee, "auction_fee")
            await svc.audit.log("auction_sold", chat_id=chat_id, actor_id=a.seller, target_id=buyer,
                                details={"good": a.good.__dict__, "price": amount})
            status = T.AU_SOLD.format(who=await _name(svc, buyer), amount=_n(amount), fee=_n(fee))
            break
    text, _ = await view(svc, a, status)
    from zhoo.systems import botstate
    try:
        if a.message_id is not None:
            await bot.edit_message_text(text, chat_id=chat_id, message_id=a.message_id, reply_markup=None)
        if not await botstate.is_quiet(svc, chat_id):     # موقوفة: الصفقة تتم بصمت
            await bot.send_message(chat_id, status)
    except TelegramError:
        pass
    return status


async def _end_job(context) -> None:
    chat_id, auction_id = context.job.data
    svc = get_services(context)
    a = _auctions.get(chat_id)
    if a is None or a.id != auction_id:
        return
    left = a.ends - time.time()
    if left > 1:                                         # انمدد بسبب مزايدة بآخر ثواني
        context.job_queue.run_once(_end_job, left, data=(chat_id, auction_id))
        return
    await finish(context.bot, svc, chat_id)


# ── الأوامر ─────────────────────────────────────────
@registry.command("auction_start", ("مزاد", "مزاد علني", "افتح مزاد"), section=S, args="text",
                  usage="الشي + بسعر (اختياري) + لمدة (اختياري)", description="تعرض شي بالمزاد العلني 🏛", order=80)
async def cmd_start(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    svc, chat_id = cx.services, cx.chat.id
    current = _auctions.get(chat_id)
    if current is not None and time.time() >= current.ends:
        await finish(cx.bot, svc, chat_id)
        current = None
    if current is not None:
        await cx.reply(T.AU_RUNNING)
        return
    good, start, minutes = parse(cx.raw_args)
    if good is None or good.kind == "cash":
        await cx.reply(T.AU_HOW_START)
        return
    if not MIN_MIN <= minutes <= MAX_MIN:
        await cx.reply(T.AU_MINUTES_BAD.format(lo=MIN_MIN, hi=MAX_MIN))
        return
    if await trade.has_goods(svc, chat_id, cx.user.id, [good]):
        await cx.reply(T.TR_YOU_MISSING.format(good=good.label))
        return
    a = Auction(secrets.token_hex(3), chat_id, cx.user.id, good, max(1, start or 100), time.time() + minutes * 60)
    _auctions[chat_id] = a
    text, kb = await view(svc, a)
    sent = await cx.reply(text, reply_markup=kb)
    a.message_id = getattr(sent, "message_id", None)
    jq = getattr(cx.context, "job_queue", None)
    if jq is not None:
        jq.run_once(_end_job, minutes * 60, data=(chat_id, a.id))
    await svc.audit.log("auction_start", chat_id=chat_id, actor_id=cx.user.id, details={"good": good.__dict__})


def _bid_text(result: str, value) -> str:
    return {
        "none": T.AU_NONE, "ended": T.AU_ENDED, "seller": T.AU_SELLER_BID, "leading": T.AU_LEADING,
        "low": T.AU_LOW.format(min=_n(value) if isinstance(value, int) else ""),
        "funds": T.AU_FUNDS.format(have=_n(value) if isinstance(value, int) else ""),
        "ok": T.AU_BID_OK.format(amount=_n(value) if isinstance(value, int) else ""),
    }[result]


@registry.command("auction_bid", ("زايد", "مزايدة", "مزايده"), section=S, args="text", usage="المبلغ",
                  description="تزايد على المزاد الشغّال", order=81)
async def cmd_bid(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    raw = cx.raw_args.strip().translate(_DIGITS).replace(",", "")
    if not raw.isdigit():
        a = _auctions.get(cx.chat.id)
        await cx.reply(T.AU_BID_HOW.format(min=_n(a.min_next)) if a else T.AU_NONE)
        return
    result, value = await bid(cx.bot, cx.services, cx.chat.id, cx.user.id, int(raw))
    await cx.reply(_bid_text(result, value))


@registry.command("auction_show", ("المزاد",), section=S, description="المزاد الشغّال هسه", order=82)
async def cmd_show(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    a = _auctions.get(cx.chat.id)
    if a is None:
        await cx.reply(T.AU_NONE)
        return
    if time.time() >= a.ends:
        await finish(cx.bot, cx.services, cx.chat.id)
        return
    text, kb = await view(cx.services, a)
    sent = await cx.reply(text, reply_markup=kb)
    a.message_id = getattr(sent, "message_id", a.message_id)


@registry.command("auction_cancel", ("الغاء المزاد", "إلغاء المزاد", "سحب المزاد"), section=S,
                  description="البائع يلغيه إذا ماكو مزايدات، والأدمن بأي وقت", order=83)
async def cmd_cancel(cx: CommandContext) -> None:
    a = _auctions.get(cx.chat.id)
    if a is None:
        await cx.reply(T.AU_NONE)
        return
    if not (cx.rank >= Rank.ADMIN or (cx.user.id == a.seller and not a.bids)):
        await cx.reply(T.AU_CANCEL_DENIED)
        return
    _auctions.pop(cx.chat.id, None)
    text, _ = await view(cx.services, a, T.AU_CANCELLED.format(who=mention(cx.user.id, cx.user.full_name)))
    if a.message_id is not None:
        try:
            await cx.bot.edit_message_text(text, chat_id=a.chat_id, message_id=a.message_id, reply_markup=None)
        except TelegramError:
            pass
    await cx.reply(T.AU_CANCELLED.format(who=mention(cx.user.id, cx.user.full_name)))


async def on_button(q, msg: Message, svc: Services, bot, action: str, auction_id: str) -> None:
    a = _auctions.get(msg.chat.id)
    if a is None or a.id != auction_id or not action.startswith("p") or not action[1:].isdigit():
        await q.answer(T.AU_ENDED, show_alert=True)
        return
    if a.message_id is None:
        a.message_id = msg.message_id
    base = a.top[0] if a.top else a.start
    amount = max(a.min_next, base + base * int(action[1:]) // 100)
    result, value = await bid(bot, svc, msg.chat.id, q.from_user.id, amount)
    plain = re.sub(r"<[^>]+>", "", _bid_text(result, value)).replace(f"{T.BULLET} ", "")
    await q.answer(plain[:190], show_alert=result != "ok")

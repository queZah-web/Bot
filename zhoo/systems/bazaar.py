"""متجر التاجر بين الأبعاد 🧙 — أغراض بصور ووصف وقوة، لكل بعد ولكل كوكب.

- كل بعد إله تاجر، وكل كوكب (قرابة 120 ألف) إله متجر وثلاث كنوز باسمه.
- البضاعة تتجدد كل 6 ساعات، وكل غرض ينشرى مرة وحدة لكل شخص بالدفعة.
- تاجر البعد: تتفرج من أي مكان، وتشتري بس إذا انت بنفس البعد.
- صاحب الكوكب: خصم 10% بمتجر كوكبه، وياخذ 5% من كل بيعة لغيره.
- البيع للتاجر بـ 60% من السعر، فماكو طريقة تطبع فلوس بالشراء والبيع.

callback: it:<فعل>:<أ>:<ب>
  v=واجهة (متجر، قسم) ⋅ o=غرض من المتجر (متجر، رمز) ⋅ b=شراء (متجر، رمز)
  B=الحقيبة (صاحبها، صفحة) ⋅ i=غرض من الحقيبة (رمز، صاحبها) ⋅ s/S=بيع 1/الكل ⋅ x=فتح صندوق
"""
from __future__ import annotations

import re

import hashlib
import logging
import random

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import TelegramError

from zhoo.core import item_art as A
from zhoo.core import items as I
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import duration, mention
from zhoo.core.scope import GLOBAL
from zhoo.data import items_bank as B
from zhoo.database.db import now
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import economy, perks

log = logging.getLogger(__name__)
S = "space"
MAX_KINDS = 300
MAX_QTY = 99
BAG_PAGE = 8
OWNER_OFF = 10
OWNER_CUT = 5
DAILY = 86400
# البيع: (النسبة من السعر، الانتظار بالثواني) ⋅ أعلى سعر بيع (85% + 3% زبون كريم) أقل من أرخص شراء (90%)
SELL_TIERS = {"now": (60, 0), "wait": (75, 600), "slow": (85, 1800)}
BONUS_PCT, BONUS_CHANCE = 3, 0.10
MAX_PENDING = 10
TIER_WORDS = {"فوري": "now", "فورا": "now", "فوراً": "now", "بتاني": "wait", "بتأني": "wait", "عادي": "wait",
              "بصبر": "slow", "صبر": "slow", "غالي": "slow", "اغلى": "slow", "أغلى": "slow"}
CAT_SHORT = {"weapon": "⚔️ أسلحة", "armor": "🛡 دروع", "potion": "🧪 جرعات", "book": "📜 كتب",
             "treasure": "👑 تحف", "material": "💠 مواد", "creature": "🥚 مخلوقات", "oddity": "🌀 غرائب"}


def _n(x: int) -> str:
    return f"{x:,}"


def _cat_label(cat: str) -> str:
    name, emoji = B.CATEGORIES[cat]
    return f"{emoji} {name}"


# ── الحقيبة ─────────────────────────────────────────
async def bag(svc: Services, user_id: int) -> list[tuple[I.Item, int]]:
    rows = await svc.db.fetchall("SELECT code, qty FROM item_bag WHERE user_id = ? AND qty > 0", (user_id,))
    out = [(it, r["qty"]) for r in rows if (it := I.from_code(r["code"]))]
    out.sort(key=lambda p: (-B.RARITY_ORDER.index(p[0].rarity), -p[0].price))
    return out


async def have(svc: Services, user_id: int, code: str) -> int:
    return await svc.db.fetchval("SELECT qty FROM item_bag WHERE user_id = ? AND code = ?", (user_id, code), default=0)


async def bag_value(svc: Services, user_id: int) -> int:
    """قيمة الحقيبة بالبيع الفوري + المبيعات اللي بالانتظار."""
    waiting = await svc.db.fetchval("SELECT COALESCE(SUM(total), 0) FROM item_sales WHERE user_id = ?", (user_id,),
                                    default=0)
    return sum(it.sell_price * q for it, q in await bag(svc, user_id)) + waiting


async def bag_power(svc: Services, user_id: int) -> int:
    return sum(it.power * q for it, q in await bag(svc, user_id))


async def _add(conn, user_id: int, code: str, qty: int, paid: int) -> bool:
    """يضيف للحقيبة داخل معاملة. يرجع False إذا الحقيبة مليانة أو العدد تجاوز الحد."""
    cur = await conn.execute("SELECT qty FROM item_bag WHERE user_id = ? AND code = ?", (user_id, code))
    row = await cur.fetchone()
    if row and row[0] > 0:
        if row[0] + qty > MAX_QTY:
            return False
    else:
        cur = await conn.execute("SELECT COUNT(*) FROM item_bag WHERE user_id = ? AND qty > 0", (user_id,))
        if (await cur.fetchone())[0] >= MAX_KINDS:
            return False
    await conn.execute(
        "INSERT INTO item_bag (user_id, code, qty, paid, got_at) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT (user_id, code) DO UPDATE SET qty = qty + excluded.qty, paid = paid + excluded.paid, "
        "got_at = excluded.got_at", (user_id, code, qty, paid, now()))
    return True


async def _take(conn, user_id: int, code: str, qty: int) -> bool:
    cur = await conn.execute("UPDATE item_bag SET qty = qty - ?, paid = paid * (qty - ?) / qty "
                             "WHERE user_id = ? AND code = ? AND qty >= ?", (qty, qty, user_id, code, qty))
    if cur.rowcount != 1:
        return False
    await conn.execute("DELETE FROM item_bag WHERE user_id = ? AND code = ? AND qty <= 0", (user_id, code))
    return True


# ── الشراء والبيع ────────────────────────────────────
async def planet_owner(svc: Services, shop: I.Shop) -> int | None:
    p = shop.planet
    if p is None:
        return None
    return await svc.db.fetchval("SELECT owner_id FROM space_planets WHERE chat_id = ? AND galaxy = ? AND idx = ?",
                                 (GLOBAL, p.galaxy, p.idx))


async def discount(svc: Services, user_id: int, shop: I.Shop) -> int:
    pct = (await perks.tier(svc, user_id))[0]
    if shop.kind == "p" and await planet_owner(svc, shop) == user_id:
        pct = max(pct, OWNER_OFF)
    return pct


async def where(svc: Services, user_id: int) -> tuple[str, str | None]:
    """(البعد اللي انت بيه أو رايح له، والوجهة إذا بالطريق)."""
    from zhoo.systems import dims
    st, _ = await dims.settle(svc, GLOBAL, user_id)
    return (st["dest"] or st["dim"]), st["dest"]


async def buy(svc: Services, user_id: int, shop: I.Shop, code: str) -> tuple[str, int, I.Item | None]:
    """(النتيجة، رقم، الغرض) ⋅ النتيجة: ok, stale, away, road, once, full, funds."""
    per = I.period()
    item = I.in_stock(shop, per, code)
    if item is None:
        return "stale", 0, None
    if shop.kind == "d":
        dim, dest = await where(svc, user_id)
        if dest:
            return "road", 0, item
        if dim != shop.ref:
            return "away", 0, item
    pct = await discount(svc, user_id, shop)
    price = perks.apply(item.price, pct)
    owner = await planet_owner(svc, shop) if shop.kind == "p" else None
    try:
        async with svc.db.transaction() as conn:
            cur = await conn.execute("INSERT OR IGNORE INTO item_buys (user_id, shop, period, code) VALUES (?, ?, ?, ?)",
                                     (user_id, shop.key, per, code))
            if cur.rowcount != 1:
                return "once", 0, item
            if not await _add(conn, user_id, code, 1, price):
                raise _Full
            await svc.economy.change_in(conn, GLOBAL, user_id, -price, "item_buy", code)
            if owner and owner != user_id:
                await svc.economy.change_in(conn, GLOBAL, owner, max(1, price * OWNER_CUT // 100), "item_comm", code)
    except _Full:
        return "full", 0, item
    except InsufficientFunds as e:
        return "funds", e.args[0], item
    return "ok", price, item


class _Full(Exception):
    pass


async def sell(svc: Services, user_id: int, item: I.Item, qty: int) -> tuple[str, int]:
    if qty < 1:
        return "none", 0
    total = item.sell_price * qty
    async with svc.db.transaction() as conn:
        if not await _take(conn, user_id, item.code, qty):
            return "none", 0
        await svc.economy.change_in(conn, GLOBAL, user_id, total, "item_sell", item.code)
    return "ok", total


def tier_price(item: I.Item, tier: str) -> int:
    return item.price * SELL_TIERS[tier][0] // 100


def _mins(tier: str) -> int:
    return SELL_TIERS[tier][1] // 60


async def pending(svc: Services, user_id: int) -> list:
    return await svc.db.fetchall("SELECT * FROM item_sales WHERE user_id = ? ORDER BY ready_at", (user_id,))


async def sell_later(svc: Services, user_id: int, item: I.Item, qty: int, tier: str,
                     chat_id: int | None = None, thread_id: int | None = None) -> tuple[str, int, int]:
    """يعرض الغرض عند التاجر بسعر أعلى: يطلع من الحقيبة هسه، والفلوس توصل بعد الانتظار.
    يرجع (النتيجة، المجموع، الثواني) ⋅ النتيجة: ok, none, busy."""
    if qty < 1:
        return "none", 0, 0
    total = tier_price(item, tier) * qty
    wait = SELL_TIERS[tier][1]
    async with svc.db.transaction() as conn:
        cur = await conn.execute("SELECT COUNT(*) FROM item_sales WHERE user_id = ?", (user_id,))
        if (await cur.fetchone())[0] >= MAX_PENDING:
            return "busy", 0, 0
        if not await _take(conn, user_id, item.code, qty):
            return "none", 0, 0
        await conn.execute(
            "INSERT INTO item_sales (user_id, code, qty, total, tier, chat_id, thread_id, created_at, ready_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, item.code, qty, total, tier, chat_id, thread_id, now(), now() + wait))
    return "ok", total, wait


async def cancel_sale(svc: Services, user_id: int, sale_id: int) -> str:
    try:
        async with svc.db.transaction() as conn:
            cur = await conn.execute("SELECT code, qty FROM item_sales WHERE id = ? AND user_id = ?", (sale_id, user_id))
            row = await cur.fetchone()
            if row is None:
                return "gone"
            cur = await conn.execute("DELETE FROM item_sales WHERE id = ? AND user_id = ?", (sale_id, user_id))
            if cur.rowcount != 1:
                return "gone"
            if not await _add(conn, user_id, row[0], row[1], 0):
                raise _Full
    except _Full:
        return "full"
    return "ok"


async def settle_sales(svc: Services, at: int | None = None) -> list[dict]:
    """يكمّل المبيعات اللي خلص وقتها. يرجع اللي خلصت (حتى نبلغ أصحابها)."""
    at = now() if at is None else at
    rows = await svc.db.fetchall("SELECT * FROM item_sales WHERE ready_at <= ? ORDER BY ready_at LIMIT 200", (at,))
    done = []
    for r in rows:
        item = I.from_code(r["code"])
        bonus = 0
        if r["tier"] != "now" and item and random.random() < BONUS_CHANCE:
            bonus = item.price * BONUS_PCT // 100 * r["qty"]
        async with svc.db.transaction() as conn:
            cur = await conn.execute("DELETE FROM item_sales WHERE id = ?", (r["id"],))
            if cur.rowcount != 1:
                continue
            await svc.economy.change_in(conn, GLOBAL, r["user_id"], r["total"] + bonus, "item_sell", r["code"])
        done.append({**dict(r), "bonus": bonus, "name": item.name if item else r["code"]})
    return done


async def sales_job(context) -> None:
    from zhoo.core.context import get_services
    from zhoo.systems import botstate
    svc = get_services(context)
    for d in await settle_sales(svc):
        if not d["chat_id"] or await botstate.is_quiet(svc, d["chat_id"]):
            continue
        name = await _owner_name(svc, d["user_id"])
        text = T.IT_SALE_DONE.format(who=mention(d["user_id"], name), name=d["name"], n=d["qty"],
                                     total=_n(d["total"] + d["bonus"]))
        if d["bonus"]:
            text += "\n" + T.IT_SALE_BONUS.format(bonus=_n(d["bonus"]))
        kw = {"message_thread_id": d["thread_id"]} if d["thread_id"] else {}
        try:
            await context.bot.send_message(d["chat_id"], text, **kw)
        except TelegramError as e:
            log.info("ما گدرت أبلغ بالبيعة %s: %s", d["id"], e)


async def give(svc: Services, giver: int, target: int, item: I.Item, qty: int) -> str:
    try:
        async with svc.db.transaction() as conn:
            if not await _take(conn, giver, item.code, qty):
                return "none"
            if not await _add(conn, target, item.code, qty, 0):
                raise _Full
    except _Full:
        return "full"
    return "ok"


def _open_roll(chest: I.Item, seed: str) -> I.Item:
    rnd = random.Random(seed)
    order = B.RARITY_ORDER
    r = chest.rarity
    if rnd.random() < 0.15 and r != order[-1]:
        r = order[order.index(r) + 1]
    return I.random_item(rnd, (r,))


async def open_chest(svc: Services, user_id: int, chest: I.Item) -> I.Item | None:
    got = _open_roll(chest, f"{chest.code}:{user_id}:{now()}:{random.random()}")
    try:
        async with svc.db.transaction() as conn:
            if not await _take(conn, user_id, chest.code, 1):
                return None
            if not await _add(conn, user_id, got.code, 1, 0):
                raise _Full
    except _Full:
        return None
    return got


async def daily_gift(svc: Services, user_id: int) -> tuple[I.Item | None, int]:
    """(الغرض، 0) أو (None، الوقت الباقي)."""
    last = await svc.db.fetchval("SELECT last_at FROM item_gift WHERE user_id = ?", (user_id,), default=0)
    left = last + DAILY - now()
    if left > 0:
        return None, left
    got = I.random_item(random.Random(f"gift:{user_id}:{now()}"), ("common", "rare", "epic"))
    try:
        async with svc.db.transaction() as conn:
            cur = await conn.execute(
                "INSERT INTO item_gift (user_id, last_at) VALUES (?, ?) ON CONFLICT (user_id) DO UPDATE "
                "SET last_at = excluded.last_at WHERE item_gift.last_at <= ?", (user_id, now(), now() - DAILY))
            if cur.rowcount != 1:
                return None, DAILY
            if not await _add(conn, user_id, got.code, 1, 0):
                raise _Full
    except _Full:
        return None, -1
    return got, 0


# ── العرض ───────────────────────────────────────────
def _place(shop: I.Shop) -> str:
    if shop.kind == "d":
        from zhoo.systems import dims
        d = dims.DIMS.get(shop.ref)
        return d.label if d else shop.ref
    p = shop.planet
    return f"🪐 كوكب {p.name} ({p.code})" if p else shop.ref


def _place_plain(shop: I.Shop) -> str:
    if shop.kind == "d":
        from zhoo.systems import dims
        d = dims.DIMS.get(shop.ref)
        return d.name if d else shop.ref
    p = shop.planet
    return f"كوكب {p.name}" if p else shop.ref


def _greet(shop: I.Shop, per: int) -> str:
    return T.IT_MERCHANT_LINES[I._seed(shop.key, per) % len(T.IT_MERCHANT_LINES)]


def _shop_key(shop: I.Shop, per: int, view: str) -> str:
    return f"it1:{shop.key}:{per}:{view}"


def _shop_render(shop: I.Shop, per: int, view: str):
    items = I.stock(shop, per, view)
    sub = _place_plain(shop) + ("" if view == "all" else f" ⋅ {B.CATEGORIES[view][0]}")
    return lambda: A.grid_png(items, T.IT_SHOP_TITLE, sub, greet=_greet(shop, per), seed=I._seed(shop.key) & 0xFFFF)


async def shop_view(svc: Services, user_id: int, shop: I.Shop, view: str = "all"):
    per = I.period()
    items = I.stock(shop, per, view)
    lines = [T.IT_SHOP_HEAD, T.LINE, T.IT_SHOP_PLACE.format(place=_place(shop)),
             T.IT_SHOP_VIEW.format(view=T.IT_VIEW_ALL if view == "all" else _cat_label(view)),
             T.IT_SHOP_TIMER.format(left=duration(I.period_left())), T.LINE]
    sig = {s.code for s in I.signatures(shop)}
    for n, it in enumerate(items, 1):
        star = "⭐" if it.code in sig else it.rarity_icon
        lines.append(T.IT_SHOP_LINE.format(n=n, icon=star, name=it.name, price=_n(it.price)))
    lines.append(T.LINE)
    if sig and view == "all":
        lines.append(T.IT_SHOP_SIG)
    if shop.kind == "d":
        dim, dest = await where(svc, user_id)
        if dest == shop.ref:
            from zhoo.systems import dims
            lines.append(T.IT_TRAVELLING.format(dest=dims.DIMS[dest].label))
        elif dim != shop.ref or dest:
            lines.append(T.IT_SHOP_AWAY.format(dim=_place(shop)))
    else:
        owner = await planet_owner(svc, shop)
        if owner:
            from zhoo.systems import space
            lines.append(T.IT_SHOP_OWNER.format(who=await space._name(svc, owner)))
    lines.append(T.IT_SHOP_TIP)
    k = shop.key
    tabs = [Btn(("• " if view == "all" else "") + T.IT_VIEW_ALL, callback_data=f"it:v:{k}:all")]
    tabs += [Btn(("• " if view == c else "") + CAT_SHORT[c], callback_data=f"it:v:{k}:{c}") for c in I.ALL_CATS]
    nums = [Btn(f"{n}. {it.type_name}", callback_data=f"it:o:{k}:{it.code}") for n, it in enumerate(items, 1)]
    rows = [nums[i:i + 4] for i in range(0, len(nums), 4)]
    rows += [tabs[i:i + 4] for i in range(0, len(tabs), 4)]
    extra = [Btn(T.IT_BTN_BAG, callback_data=f"it:B:{user_id}:1"), Btn(T.IT_BTN_GIFT, callback_data="it:g:0:0")]
    if shop.kind == "p" and shop.planet:
        p = shop.planet
        extra.append(Btn(T.IT_BTN_PLANET, callback_data=f"sp:v:{p.galaxy}:{p.idx}"))
    rows.append(extra)
    return "\n".join(lines), InlineKeyboardMarkup(rows), _shop_key(shop, per, view), _shop_render(shop, per, view)


def _item_lines(item: I.Item) -> list[str]:
    return [item.effect, f"القسم: {B.CATEGORIES[item.category][0]}", f"المصدر: {item.origin}"]


def _item_key(item: I.Item) -> str:
    return f"it1:i:{item.code}"


def _item_render(item: I.Item):
    return lambda: A.item_png(item, _item_lines(item))


async def item_caption(svc: Services, user_id: int, item: I.Item, pct: int = 0, note: str = "",
                       extra: str = "") -> str:
    lines = [T.title(item.name, B.CATEGORIES[item.category][1]), T.LINE,
             T.IT_CARD_RARITY.format(icon=item.rarity_icon, rarity=item.rarity_name, cat=_cat_label(item.category)),
             f"<i>{item.description}</i>", T.LINE,
             T.IT_CARD_EFFECT.format(effect=item.effect), T.IT_CARD_POWER.format(power=item.power),
             T.IT_CARD_ORIGIN.format(origin=item.origin)]
    if pct:
        lines.append(T.IT_CARD_PRICE_OFF.format(old=_n(item.price), price=_n(perks.apply(item.price, pct)), pct=pct))
    else:
        lines.append(T.IT_CARD_PRICE.format(price=_n(item.price)))
    lines.append(T.IT_CARD_SELL.format(sell=_n(item.sell_price)))
    n = await have(svc, user_id, item.code)
    if n:
        lines.append(T.IT_CARD_HAVE.format(n=n))
    lines.append(T.IT_CARD_CODE.format(code=item.code))
    if extra:
        lines += [T.LINE, extra]
    if note:
        lines += [T.LINE, note]
    return "\n".join(lines)


async def shop_item_view(svc: Services, user_id: int, shop: I.Shop, item: I.Item, note: str = ""):
    pct = await discount(svc, user_id, shop)
    bought = await svc.db.fetchval("SELECT 1 FROM item_buys WHERE user_id = ? AND shop = ? AND period = ? AND code = ?",
                                   (user_id, shop.key, I.period(), item.code))
    cap = await item_caption(svc, user_id, item, pct, note or (T.IT_CARD_BOUGHT if bought else ""))
    rows = []
    if not bought:
        rows.append([Btn(T.IT_BTN_BUY.format(price=_n(perks.apply(item.price, pct))),
                         callback_data=f"it:b:{shop.key}:{item.code}")])
    rows.append([Btn(T.IT_BTN_BACK, callback_data=f"it:v:{shop.key}:all"),
                 Btn(T.IT_BTN_BAG, callback_data=f"it:B:{user_id}:1")])
    return cap, InlineKeyboardMarkup(rows), _item_key(item), _item_render(item)


async def bag_item_view(svc: Services, owner: int, item: I.Item, note: str = ""):
    n = await have(svc, owner, item.code)
    sell_lines = ""
    if n:
        sell_lines = "\n".join([
            T.IT_SELL_HEAD,
            T.IT_SELL_NOW_LINE.format(price=_n(tier_price(item, "now"))),
            T.IT_SELL_WAIT_LINE.format(mins=_mins("wait"), price=_n(tier_price(item, "wait"))),
            T.IT_SELL_SLOW_LINE.format(mins=_mins("slow"), price=_n(tier_price(item, "slow")), bonus=BONUS_PCT)])
    cap = await item_caption(svc, owner, item, note=note, extra=sell_lines)
    rows = []
    if n:
        c = item.code
        rows.append([Btn(T.IT_BTN_SELL_NOW.format(price=_n(tier_price(item, "now"))), callback_data=f"it:s:{c}:{owner}")])
        rows.append([Btn(T.IT_BTN_SELL_WAIT.format(mins=_mins("wait"), price=_n(tier_price(item, "wait"))),
                         callback_data=f"it:m:{c}:{owner}"),
                     Btn(T.IT_BTN_SELL_SLOW.format(mins=_mins("slow"), price=_n(tier_price(item, "slow"))),
                         callback_data=f"it:l:{c}:{owner}")])
        if n > 1:
            rows.append([Btn(T.IT_BTN_SELL_ALL_NOW.format(n=n, price=_n(tier_price(item, "now") * n)),
                             callback_data=f"it:S:{c}:{owner}")])
        if item.type == "chest":
            rows.append([Btn(T.IT_BTN_OPEN, callback_data=f"it:x:{item.code}:{owner}")])
    back = [Btn(T.IT_BTN_BAG_BACK, callback_data=f"it:B:{owner}:1")]
    if item.place.startswith("مجرة") and (g := _odd_galaxy_of(item)):
        back.append(Btn(T.ODD_BTN_GALAXY, callback_data=f"it:G:{g}:{owner}"))
    rows.append(back)
    return cap, InlineKeyboardMarkup(rows), _item_key(item), _item_render(item)


async def bag_view(svc: Services, owner: int, who: str, name: str, page: int = 1, note: str = "",
                   cat: str = "all"):
    every = await bag(svc, owner)
    waiting = await pending(svc, owner)
    sales_btn = [Btn(T.IT_BTN_SALES.format(n=len(waiting)), callback_data=f"it:P:{owner}:0")] if waiting else []
    if not every:
        empty = T.IT_BAG_EMPTY.format(who=who)
        text = f"{note}\n{T.LINE}\n{empty}" if note else empty
        if waiting:
            text += "\n" + T.IT_BAG_PENDING.format(n=len(waiting), total=_n(sum(r["total"] for r in waiting)))
        return text, (InlineKeyboardMarkup([sales_btn]) if sales_btn else None), None, None
    cats = [c for c in I.ALL_CATS if any(i.category == c for i, _ in every)]
    cat = cat if cat in cats else "all"
    items = every if cat == "all" else [(i, q) for i, q in every if i.category == cat]
    pages = (len(items) + BAG_PAGE - 1) // BAG_PAGE
    page = min(max(1, page), pages)
    chunk = items[(page - 1) * BAG_PAGE: page * BAG_PAGE]
    lines = [T.IT_BAG_HEAD, T.IT_BAG_WHO.format(who=who), T.LINE,
             T.IT_BAG_STATS.format(kinds=len(every), count=_n(sum(q for _, q in every)),
                                   power=_n(sum(i.power * q for i, q in every)),
                                   value=_n(sum(i.sell_price * q for i, q in every)))]
    if waiting:
        lines.append(T.IT_BAG_PENDING.format(n=len(waiting), total=_n(sum(r["total"] for r in waiting))))
    lines.append(T.LINE)
    if cat != "all":
        lines.append(T.IT_SHOP_VIEW.format(view=_cat_label(cat)))
    first = (page - 1) * BAG_PAGE
    for n, (it, q) in enumerate(chunk, first + 1):
        lines.append(T.IT_BAG_LINE.format(n=n, icon=it.rarity_icon, name=it.name, qty=q))
    if pages > 1:
        lines.append(T.IT_BAG_PAGE.format(page=page, pages=pages))
    lines.append(T.IT_BAG_TIP)
    if note:
        lines += [T.LINE, note]
    nums = [Btn(f"{n}. {it.type_name}", callback_data=f"it:i:{it.code}:{owner}")
            for n, (it, _) in enumerate(chunk, first + 1)]
    rows = [nums[i:i + 4] for i in range(0, len(nums), 4)]
    if pages > 1:
        nav = []
        if page > 1:
            nav.append(Btn(T.IT_BTN_PREV, callback_data=f"it:B:{owner}:{page - 1}.{cat}"))
        if page < pages:
            nav.append(Btn(T.IT_BTN_NEXT, callback_data=f"it:B:{owner}:{page + 1}.{cat}"))
        rows.append(nav)
    if len(cats) > 1:
        tabs = [Btn(("• " if cat == "all" else "") + T.IT_BTN_ALL, callback_data=f"it:B:{owner}:1.all")]
        tabs += [Btn(("• " if cat == c else "") + CAT_SHORT[c], callback_data=f"it:B:{owner}:1.{c}") for c in cats]
        rows += [tabs[i:i + 4] for i in range(0, len(tabs), 4)]
    tools = list(sales_btn)
    if any(i.rarity == "common" for i, _ in every):
        tools.append(Btn(T.IT_BTN_QUICK, callback_data=f"it:K:{owner}:common"))
    if tools:
        rows.append(tools)
    sig = hashlib.sha1("|".join(f"{i.code}{q}" for i, q in chunk).encode()).hexdigest()[:16]
    from zhoo.systems.pictures import safe_name
    title = T.IT_BAG_TITLE.format(name=safe_name(name, "مسافر"))
    render = (lambda: A.grid_png([i for i, _ in chunk], title, T.IT_BAG_PAGE.format(page=page, pages=pages)
                                 .replace("📄 ", ""), badges=[T.IT_BAG_BADGE.format(qty=q) for _, q in chunk],
                                 theme="zhoo", seed=owner & 0xFFFF))
    return "\n".join(lines), InlineKeyboardMarkup(rows), f"it1:bag:{sig}:{page}", render


async def sales_view(svc: Services, owner: int, who: str, note: str = ""):
    rows = await pending(svc, owner)
    if not rows:
        text = T.IT_SALES_EMPTY.format(who=who)
        kb = InlineKeyboardMarkup([[Btn(T.IT_BTN_BAG_BACK, callback_data=f"it:B:{owner}:1")]])
        return (f"{note}\n{T.LINE}\n{text}" if note else text), kb, None, None
    lines = [T.IT_SALES_HEAD, T.IT_BAG_WHO.format(who=who), T.LINE]
    btns = []
    for n, r in enumerate(rows, 1):
        it = I.from_code(r["code"])
        lines.append(T.IT_SALES_LINE.format(n=n, icon=it.rarity_icon if it else "▫️", name=it.name if it else r["code"],
                                            qty=r["qty"], total=_n(r["total"]),
                                            left=duration(max(0, r["ready_at"] - now()))))
        btns.append(Btn(T.IT_BTN_SALE_CANCEL.format(n=n), callback_data=f"it:c:{r['id']}:{owner}"))
    lines += [T.LINE, T.IT_SALES_TOTAL.format(total=_n(sum(r["total"] for r in rows))), T.IT_SALES_TIP]
    if note:
        lines += [T.LINE, note]
    kb = [btns[i:i + 4] for i in range(0, len(btns), 4)]
    kb.append([Btn(T.IT_BTN_BAG_BACK, callback_data=f"it:B:{owner}:1")])
    return "\n".join(lines), InlineKeyboardMarkup(kb), None, None


async def quick_total(svc: Services, owner: int, rarity: str) -> tuple[int, int]:
    rows = [(i, q) for i, q in await bag(svc, owner) if i.rarity == rarity]
    return sum(q for _, q in rows), sum(tier_price(i, "now") * q for i, q in rows)


async def quick_sell(svc: Services, owner: int, rarity: str) -> tuple[int, int]:
    """يبيع كل أغراض الندرة هاي فوري، بمعاملة وحدة."""
    rows = [(i, q) for i, q in await bag(svc, owner) if i.rarity == rarity]
    count = total = 0
    async with svc.db.transaction() as conn:
        for it, q in rows:
            if await _take(conn, owner, it.code, q):
                count += q
                total += tier_price(it, "now") * q
        if total:
            await svc.economy.change_in(conn, GLOBAL, owner, total, "item_sell", f"quick:{rarity}")
    return count, total


# ── الإرسال ─────────────────────────────────────────
async def _send(cx: CommandContext, view) -> None:
    from zhoo.systems import space
    text, kb, key, render = view
    if key is None:
        await cx.reply(text, reply_markup=kb)
        return
    await space._send_card(cx.bot, cx.services, cx.chat.id, key, render, text, kb, cx.message.message_id)


async def _show(msg: Message, svc: Services, bot, view) -> None:
    """يبدّل الرسالة بمكانها إذا هي صورة، وإلا يرسل رسالة جديدة بالصورة."""
    from zhoo.systems import space
    text, kb, key, render = view
    if key is None:
        try:
            if getattr(msg, "photo", None):
                await msg.edit_caption(caption=text, reply_markup=kb)
            else:
                await msg.edit_text(text, reply_markup=kb)
        except TelegramError:
            pass
        return
    if getattr(msg, "photo", None):
        await space._edit_card(svc, msg, key, render, text, kb)
    else:
        await space._send_card(bot, svc, msg.chat.id, key, render, text, kb, None)


# ── الأوامر ─────────────────────────────────────────
@registry.command("item_shop", ("متجر الابعاد", "متجر الأبعاد", "متجر التاجر", "التاجر", "متجر البعد"),
                  section=S, args="text", usage="(اسم البعد اختياري)",
                  description="متجر التاجر بين الأبعاد: أسلحة ودروع وجرعات وكنوز بصورها 🧙", order=60)
async def cmd_shop(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    from zhoo.systems import dims
    if cx.raw_args.strip():
        d = dims.find_dim(cx.raw_args)
        if d is None:
            await cx.reply(T.IT_DIM_BAD.format(names=" ⋅ ".join(x.name for x in dims.DIMS.values())))
            return
        key = d.key
    else:
        key, _ = await where(cx.services, cx.user.id)
    await _send(cx, await shop_view(cx.services, cx.user.id, I.dim_shop(key)))


@registry.command("planet_shop", ("متجر الكوكب", "متجر كوكب"), section=S, args="text", usage="رمز الكوكب (مثال: 2-1250)",
                  description="متجر الكوكب: بضاعته من طبيعته، وثلاث كنوز باسمه ⭐", order=61)
async def cmd_planet_shop(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    from zhoo.core import universe as U
    p = U.parse_code(cx.args[0] if cx.args else "")
    if p is None:
        await cx.reply(T.IT_PLANET_BAD)
        return
    await _send(cx, await shop_view(cx.services, cx.user.id, I.planet_shop(p.galaxy, p.idx)))


@registry.command("item_card", ("غرض", "وصف غرض", "الغرض"), section=S, args="text", usage="رمز الغرض",
                  description="بطاقة غرض: صورته ووصفه وقوته وسعره", order=62)
async def cmd_item(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    item = I.from_code(cx.args[0] if cx.args else "")
    if item is None:
        await cx.reply(T.IT_BAD_CODE)
        return
    await _send(cx, await bag_item_view(cx.services, cx.user.id, item))


@registry.command("item_bag", ("حقيبتي", "حقيبتي الكونية", "حقيبته", "حقيبتها"), section=S,
                  description="حقيبتك: كل أغراضك بصورها وقوتها وقيمتها 🎒", order=63)
async def cmd_bag(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    reply = cx.message.reply_to_message
    target = reply.from_user if cx.message.text.strip().endswith(("ه", "ها")) and reply and reply.from_user \
        else cx.user
    who = mention(target.id, target.full_name)
    await _send(cx, await bag_view(cx.services, target.id, who, target.full_name))


def _code_qty(args: list[str]) -> tuple[I.Item | None, int | None]:
    item, qty, _ = _sell_args(args)
    return item, qty


def _sell_args(args: list[str]) -> tuple[I.Item | None, int | None, str]:
    """الرمز + العدد (أو الكل) + طريقة البيع (فوري/بتأني/بصبر)، بأي ترتيب بعد الرمز."""
    item = I.from_code(args[0]) if args else None
    qty, tier = 1, "now"
    for a in args[1:]:
        from zhoo.core.normalize import normalize
        w = TIER_WORDS.get(a) or TIER_WORDS.get(normalize(a))
        if w:
            tier = w
        elif a in ("الكل", "كلها", "كله"):
            qty = -1
        elif a.isdigit() and 0 < int(a) <= MAX_QTY:
            qty = int(a)
        else:
            return item, None, tier
    return item, qty, tier


@registry.command("item_sell", ("بيع غرض", "بيع الغرض"), section=S, args="text",
                  usage="الرمز + العدد + (فوري أو بتأني أو بصبر)",
                  description="تبيع للتاجر: فوري بـ 60%، أو بسعر أعلى بعد 10 أو 30 دقيقة", order=64)
async def cmd_sell(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    item, qty, tier = _sell_args(cx.args)
    if item is None or qty is None:
        await cx.reply(T.IT_SELL_BAD2)
        return
    n = await have(cx.services, cx.user.id, item.code)
    qty = n if qty == -1 else qty
    if tier != "now":
        thread = cx.message.message_thread_id if getattr(cx.message, "is_topic_message", False) else None
        result, total, wait = await sell_later(cx.services, cx.user.id, item, qty, tier, cx.chat.id, thread)
        if result == "busy":
            await cx.reply(T.BULLET + " " + T.IT_A_PENDING_FULL.format(n=MAX_PENDING))
        elif result != "ok":
            await cx.reply(T.IT_NOT_OWNED.format(have=n))
        else:
            await cx.reply(T.IT_LISTED.format(n=qty, name=item.name, total=_n(total), left=duration(wait)))
        return
    result, total = await sell(cx.services, cx.user.id, item, qty)
    if result != "ok":
        await cx.reply(T.IT_NOT_OWNED.format(have=n))
        return
    cash = (await cx.services.economy.wallet(GLOBAL, cx.user.id))["balance"]
    await cx.reply(T.IT_SOLD.format(n=qty, name=item.name, total=_n(total), cash=_n(cash)))


@registry.command("item_sales", ("مبيعاتي", "مبيعاتي بالانتظار"), section=S,
                  description="أغراضك المعروضة عند التاجر وشكد باقي حتى تنباع ⏳", order=64)
async def cmd_sales(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    await _send(cx, await sales_view(cx.services, cx.user.id, mention(cx.user.id, cx.user.full_name)))


@registry.command("item_give", ("اهداء غرض", "إهداء غرض", "اهدي غرض"), section=S, args="text",
                  usage="بالرد + الرمز + العدد", description="تهدي غرض من حقيبتك لشخص 🎁", order=65)
async def cmd_give(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    reply = cx.message.reply_to_message
    item, qty = _code_qty(cx.args)
    if not reply or not reply.from_user or item is None or qty is None or qty == -1:
        await cx.reply(T.IT_GIFT_BAD)
        return
    target = reply.from_user
    if target.is_bot:
        await cx.reply(T.IT_GIFT_BOT)
        return
    if target.id == cx.user.id:
        await cx.reply(T.IT_GIFT_SELF)
        return
    result = await give(cx.services, cx.user.id, target.id, item, qty)
    tm = mention(target.id, target.full_name)
    if result == "none":
        await cx.reply(T.IT_NOT_OWNED.format(have=await have(cx.services, cx.user.id, item.code)))
    elif result == "full":
        await cx.reply(T.IT_GIFT_FULL.format(target=tm))
    else:
        await cx.reply(T.IT_GIFT_DONE.format(giver=mention(cx.user.id, cx.user.full_name), n=qty, name=item.name,
                                             target=tm))


@registry.command("item_open", ("فتح صندوق", "افتح صندوق", "فتح الصندوق"), section=S, args="text", usage="رمز الصندوق",
                  description="تفتح صندوق من حقيبتك ويطلعلك غرض (وأحياناً أندر) 🎁", order=66)
async def cmd_open(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    item = I.from_code(cx.args[0] if cx.args else "")
    if item is None:
        await cx.reply(T.IT_OPEN_BAD)
        return
    if item.type != "chest":
        await cx.reply(T.IT_OPEN_NOT_CHEST)
        return
    got = await open_chest(cx.services, cx.user.id, item)
    if got is None:
        await cx.reply(T.IT_NOT_OWNED.format(have=await have(cx.services, cx.user.id, item.code)))
        return
    await _send(cx, await bag_item_view(cx.services, cx.user.id, got, _opened_note(cx.user, item, got)))


def _opened_note(user, chest: I.Item, got: I.Item) -> str:
    note = T.IT_OPENED.format(who=mention(user.id, user.full_name), chest=chest.name, icon=got.rarity_icon,
                              name=got.name, rarity=got.rarity_name)
    if B.RARITY_ORDER.index(got.rarity) > B.RARITY_ORDER.index(chest.rarity):
        note += "\n" + T.IT_OPENED_UP
    return note


def _gift_note(user, got: I.Item) -> str:
    return T.IT_DAILY_GOT.format(who=mention(user.id, user.full_name), icon=got.rarity_icon, name=got.name,
                                 rarity=got.rarity_name, sell=_n(got.sell_price))


@registry.command("item_daily", ("هدية التاجر", "هديه التاجر", "مكافأة التاجر", "مكافاة التاجر"), section=S,
                  description="التاجر يهديك غرض مجاني كل يوم 🎁", order=67)
async def cmd_daily(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    got, left = await daily_gift(cx.services, cx.user.id)
    if got is None:
        await cx.reply(T.IT_A_FULL if left < 0 else T.IT_DAILY_WAIT.format(left=duration(left)))
        return
    await _send(cx, await bag_item_view(cx.services, cx.user.id, got, _gift_note(cx.user, got)))


async def _ranking(svc: Services) -> list[tuple[int, int]]:
    rows = await svc.db.fetchall("SELECT user_id, code, qty FROM item_bag WHERE qty > 0")
    power: dict[int, int] = {}
    for r in rows:
        it = I.from_code(r["code"])
        if it:
            power[r["user_id"]] = power.get(r["user_id"], 0) + it.power * r["qty"]
    return sorted(power.items(), key=lambda kv: -kv[1])


@registry.command("item_power", ("قوتي", "قوته", "قوتها"), section=S,
                  description="قوتك من أغراضك، وترتيبك بين كل المسافرين 💪", order=68)
async def cmd_power(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    reply = cx.message.reply_to_message
    target = reply.from_user if cx.message.text.strip().endswith(("ه", "ها")) and reply and reply.from_user \
        else cx.user
    ranking = await _ranking(cx.services)
    mine = dict(ranking).get(target.id, 0)
    pos = next((i for i, (u, _) in enumerate(ranking, 1) if u == target.id), len(ranking) + 1)
    items = await bag(cx.services, target.id)
    if items:
        best = sorted(items, key=lambda p: -p[0].power)[:3]
        extra = T.IT_POWER_BEST + "\n" + "\n".join(f"{i.rarity_icon} {i.name} ⋅ 💪 {i.power}" for i, _ in best)
    else:
        extra = T.IT_POWER_NONE
    await cx.reply(T.IT_POWER.format(who=mention(target.id, target.full_name), power=_n(mine), pos=pos,
                                     total=max(len(ranking), pos), best=extra))


@registry.command("item_top", ("توب القوة", "توب القوه", "اقوى المسافرين", "أقوى المسافرين"), section=S,
                  description="أقوى 10 مسافرين بكل المجموعات 💪", order=69)
async def cmd_top(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    ranking = (await _ranking(cx.services))[:10]
    if not ranking:
        await cx.reply(T.IT_TOP_EMPTY)
        return
    from zhoo.systems import pictures
    rows = []
    for uid, pw in ranking:
        u = await cx.services.db.fetchone("SELECT first_name, last_name FROM users WHERE user_id = ?", (uid,))
        rows.append({"user_id": uid, "first_name": u["first_name"] if u else None,
                     "last_name": u["last_name"] if u else None, "power": pw})
    medals = ["🥇", "🥈", "🥉"] + [f"{i}." for i in range(4, 11)]
    lines = [T.IT_TOP_HEAD, T.LINE] + [
        T.IT_TOP_LINE.format(medal=medals[i], name=mention(r["user_id"], pictures.row_name(r)), power=_n(r["power"]))
        for i, r in enumerate(rows)]
    await pictures.podium(cx, rows, lambda r: _n(r["power"]), T.IT_TOP_PIC, "\n".join(lines),
                          sub=T.IT_TOP_SUB, theme="night")


@registry.command("item_guide", ("دليل الاغراض", "دليل الأغراض", "الاغراض", "الأغراض"), section=S,
                  description="دليل الأغراض: الندرة والأقسام ووين تلگاها 📚", order=59)
async def cmd_guide(cx: CommandContext) -> None:
    from zhoo.core import universe as U
    rar = "\n".join(T.IT_GUIDE_RARITY.format(icon=B.RARITY_ICON[r], name=B.RARITIES[r][0], lo=_n(B.RARITIES[r][3]),
                                             hi=_n(B.RARITIES[r][4])) for r in B.RARITY_ORDER)
    cats = "\n".join(T.IT_GUIDE_CAT.format(emoji=e, name=n, types="، ".join(
        v[0] for v in I.ALL_TYPES.values() if v[1] == c)) for c, (n, e) in B.CATEGORIES.items())
    planets = sum(g.count for g in U.GALAXIES)
    await cx.reply(T.IT_GUIDE.format(variety=f"{I.total_variety() // 1_000_000:,} مليون", planets=_n(planets),
                                     rarities=rar, cats=cats) + "\n" + T.IT_GUIDE_ODD.format(n=_n(I.total_oddities())))


# ── الغرائب 🌀 ──────────────────────────────────────
def _odd_galaxy_of(item: I.Item) -> int | None:
    n = I._from36(item.code[1:]) if item.code.startswith("W") else None
    return n // 4 // 8 if n is not None and n % 4 == 1 else None


async def odd_codes(svc: Services, user_id: int) -> set[str]:
    rows = await svc.db.fetchall("SELECT code FROM item_bag WHERE user_id = ? AND qty > 0 AND code LIKE 'W%'",
                                 (user_id,))
    return {r["code"] for r in rows}


def _bar(have: int, total: int) -> str:
    full = round(10 * have / total) if total else 0
    return "▰" * full + "▱" * (10 - full)


async def odd_galaxy_view(svc: Services, user_id: int, gnum: int):
    from zhoo.core import universe as U
    g = U.galaxy(gnum)
    items = I.galaxy_oddities(gnum)
    mine = await odd_codes(svc, user_id)
    owned = [it.code in mine for it in items]
    have = sum(owned)
    lines = [T.ODD_G_HEAD.format(emoji=g.emoji, name=g.name), T.LINE]
    for n, (it, ok) in enumerate(zip(items, owned), 1):
        lines.append(T.ODD_G_LINE.format(n=n, mark="✅" if ok else "▫️", icon=it.rarity_icon, name=it.name,
                                         price=_n(it.price)))
    lines += [T.LINE, T.ODD_G_PROGRESS.format(have=have, total=len(items), bar=_bar(have, len(items)))]
    if have == len(items):
        lines.append(T.ODD_G_FULL.format(name=g.name))
    lines += [T.ODD_G_WHERE.format(code=f"{gnum}-{1 + (gnum * 37) % g.count}"), T.ODD_G_TIP]
    nums = [Btn(f"{n}. {it.type_name}", callback_data=f"it:i:{it.code}:{user_id}") for n, it in enumerate(items, 1)]
    rows = [nums[i:i + 4] for i in range(0, len(nums), 4)]
    total = len(U.GALAXIES)
    rows.append([Btn(T.ODD_BTN_PREV, callback_data=f"it:G:{(gnum - 2) % total + 1}:{user_id}"),
                 Btn(T.ODD_BTN_NEXT, callback_data=f"it:G:{gnum % total + 1}:{user_id}")])
    rows.append([Btn(T.ODD_BTN_BACK_G, callback_data=f"sp:h:{gnum}:0"),
                 Btn(T.IT_BTN_BAG, callback_data=f"it:B:{user_id}:1.oddity")])
    mask = "".join("1" if o else "0" for o in owned)
    badges = [T.ODD_OWNED if o else "" for o in owned]

    def render():
        return A.grid_png(items, T.ODD_G_PIC.format(name=g.name), T.ODD_G_SUB.format(have=have, total=len(items)),
                          badges=badges, merchant=False, seed=gnum * 131, footer=T.ODD_G_FOOT)
    return "\n".join(lines), InlineKeyboardMarkup(rows), f"it1:og:{gnum}:{mask}", render


async def full_galaxies(svc: Services, user_id: int) -> int:
    from zhoo.core import universe as U
    mine = await odd_codes(svc, user_id)
    return sum(all(it.code in mine for it in I.galaxy_oddities(g.num)) for g in U.GALAXIES)


@registry.command("oddities", ("غرائب", "الغرائب", "دليل الغرائب", "غرائب الكون"), section=S,
                  description="الغرائب: أشياء ما موجودة بأي مكان، لكل بعد ومجرة وكوكب 🌀", order=60)
async def cmd_oddities(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    from zhoo.systems import dims
    svc, uid = cx.services, cx.user.id
    dim_lines = []
    for key in I.ODD_DIMS:
        d = dims.DIMS.get(key)
        names = "، ".join(o.name for o in I.dim_oddities(key)[:3]) + "…"
        dim_lines.append(T.ODD_DIM_LINE.format(label=d.label if d else key, names=names))
    text = T.ODD_HEAD.format(total=_n(I.total_oddities()), dims="\n".join(dim_lines),
                             mine=len(await odd_codes(svc, uid)), full=await full_galaxies(svc, uid))
    btns = [Btn(T.ODD_BTN_DIM.format(emoji=dims.DIMS[k].emoji, name=dims.DIMS[k].name),
                callback_data=f"it:v:d.{k}:oddity") for k in I.ODD_DIMS if k in dims.DIMS]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([Btn(T.ODD_BTN_FIRST, callback_data=f"it:G:1:{uid}"), Btn(T.IT_BTN_BAG, callback_data=f"it:B:{uid}:1.oddity")])
    await cx.reply(text, reply_markup=InlineKeyboardMarkup(rows))


@registry.command("odd_mine", ("غرائبي", "مجموعتي الغريبة", "غرائبه"), section=S,
                  description="مجموعتك من الغرائب: الأبعاد والمجرات والكواكب، وشكد باقي 🌀", order=62)
async def cmd_odd_mine(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    from zhoo.core import universe as U
    from zhoo.systems import dims
    reply = cx.message.reply_to_message
    target = reply.from_user if cx.message.text.strip().endswith("ه") and reply and reply.from_user else cx.user
    mine = await odd_codes(cx.services, target.id)
    kinds = [I._from36(c[1:]) % 4 for c in mine if I._from36(c[1:]) is not None]
    dim_total = sum(len(v) for v in I.O.DIM_ODDITIES.values())
    gal_total = len(U.GALAXIES) * I.O.GALAXY_ODDITIES
    lines = [T.ODD_MINE_HEAD.format(who=mention(target.id, target.full_name)), T.LINE,
             T.ODD_MINE_DIMS.format(n=kinds.count(0), total=dim_total, bar=_bar(kinds.count(0), dim_total))]
    for key in I.ODD_DIMS:
        n = sum(o.code in mine for o in I.dim_oddities(key))
        if n:
            lines.append(T.ODD_MINE_DIM_LINE.format(label=dims.DIMS[key].label, n=n))
    lines.append(T.ODD_MINE_GALS.format(n=kinds.count(1), total=gal_total, bar=_bar(kinds.count(1), gal_total)))
    best = []
    for g in U.GALAXIES:
        n = sum(o.code in mine for o in I.galaxy_oddities(g.num))
        if n:
            best.append((n, g))
    best.sort(key=lambda x: (-x[0], x[1].num))
    for n, g in best[:6]:
        lines.append(T.ODD_MINE_GAL_LINE.format(emoji=g.emoji, name=g.name, n=n, total=I.O.GALAXY_ODDITIES,
                                                mark=" 🏆" if n == I.O.GALAXY_ODDITIES else ""))
    lines += [T.ODD_MINE_PLANETS.format(n=kinds.count(2)), T.LINE,
              T.ODD_MINE_FULL.format(full=sum(1 for n, _ in best if n == I.O.GALAXY_ODDITIES))]
    if not mine:
        lines.append(T.ODD_MINE_EMPTY)
    await cx.reply("\n".join(lines))


@registry.command("odd_galaxy", ("غرائب مجرة", "غرائب المجرة"), section=S, args="text", usage="رقم أو اسم المجرة",
                  description="غرائب مجرة: الثمانية بصورها، وشكد جمعت منها 🌌", order=61)
async def cmd_odd_galaxy(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    from zhoo.core import universe as U
    text = " ".join(cx.args).strip()
    g = U.find_galaxy(text) if text else U.galaxy(1)
    if g is None:
        await cx.reply(T.ODD_G_BAD)
        return
    await _send(cx, await odd_galaxy_view(cx.services, cx.user.id, g.num))


# ── الأزرار ─────────────────────────────────────────
async def on_button(q, msg: Message, svc: Services, bot, action: str, a: str, b: str) -> None:
    uid, user = q.from_user.id, q.from_user
    if not await economy.enabled(svc, msg.chat.id):
        await q.answer(T.ECONOMY_OFF.replace(f"{T.BULLET} ", ""), show_alert=True)
        return
    if action in ("v", "o", "b"):
        shop = I.shop_from_key(a)
        if shop is None:
            await q.answer()
            return
        if action == "v":
            view = b if b in I.ALL_CATS else "all"
            await q.answer()
            await _show(msg, svc, bot, await shop_view(svc, uid, shop, view))
            return
        item = I.in_stock(shop, I.period(), b)
        if item is None:
            await q.answer(T.IT_A_STALE, show_alert=True)
            await _show(msg, svc, bot, await shop_view(svc, uid, shop))
            return
        if action == "o":
            await q.answer()
            await _show(msg, svc, bot, await shop_item_view(svc, uid, shop, item))
            return
        result, n, item = await buy(svc, uid, shop, b)
        if result != "ok":
            await q.answer({"away": T.IT_A_AWAY.format(dim=_place_plain(shop)), "road": T.IT_A_ROAD,
                            "once": T.IT_A_ONCE, "full": T.IT_A_FULL, "stale": T.IT_A_STALE,
                            "funds": T.IT_A_FUNDS.format(price=_n(perks.apply(item.price, await discount(svc, uid, shop))),
                                                         have=_n(n))}[result], show_alert=True)
            return
        await q.answer(T.IT_A_BOUGHT.format(name=item.name, price=_n(n)))
        cash = (await svc.economy.wallet(GLOBAL, uid))["balance"]
        note = T.IT_BOUGHT_NOTE.format(name=item.name, price=_n(n), cash=_n(cash))
        await _show(msg, svc, bot, await shop_item_view(svc, uid, shop, item, note))
        return
    if action == "C":
        from zhoo.systems import crafting
        if not a.isdigit() or not b.lstrip("-").isdigit() or crafting.find(a) is None:
            await q.answer()
            return
        if int(b) != uid:
            await q.answer(T.IT_A_NOT_YOURS, show_alert=True)
            return
        recipe = crafting.find(a)
        miss = await crafting.missing(svc, uid, recipe)
        result, item, master = await crafting.craft(svc, uid, recipe)
        if result != "ok":
            plain = re.sub(r"<[^>]+>", "", crafting.fail_text(result, recipe, miss)).replace(f"{T.BULLET} ", "")
            await q.answer(plain[:190], show_alert=True)
            return
        await q.answer(T.CR_A_DONE.format(name=item.name))
        await _show(msg, svc, bot, await bag_item_view(svc, uid, item, crafting.crafted_note(recipe, item, master)))
        return
    if action == "G":
        from zhoo.core import universe as U
        if not a.isdigit() or U.galaxy(int(a)) is None:
            await q.answer()
            return
        await q.answer()
        await _show(msg, svc, bot, await odd_galaxy_view(svc, uid, int(a)))
        return
    if action == "g":
        got, left = await daily_gift(svc, uid)
        if got is None:
            await q.answer(T.IT_A_FULL if left < 0 else T.IT_DAILY_WAIT.replace(f"{T.BULLET} ", "")
                           .replace("<b>", "").replace("</b>", "").format(left=duration(left)), show_alert=True)
            return
        await q.answer()
        await _show(msg, svc, bot, await bag_item_view(svc, uid, got, _gift_note(user, got)))
        return
    if action in ("B", "P", "K", "Y"):
        if not a.lstrip("-").isdigit():
            await q.answer()
            return
        owner = int(a)
        name = user.full_name if owner == uid else (await _owner_name(svc, owner))
        who = mention(owner, name)
        if action == "B":
            page_s, _, cat = b.partition(".")
            await q.answer()
            await _show(msg, svc, bot, await bag_view(svc, owner, who, name, int(page_s) if page_s.isdigit() else 1,
                                                      cat=cat or "all"))
            return
        if action == "P":
            await q.answer()
            await _show(msg, svc, bot, await sales_view(svc, owner, who))
            return
        if owner != uid:
            await q.answer(T.IT_A_NOT_YOURS, show_alert=True)
            return
        if b != "common":
            await q.answer()
            return
        if action == "K":
            n, total = await quick_total(svc, uid, b)
            if not n:
                await q.answer(T.IT_QUICK_NONE, show_alert=True)
                return
            await q.answer()
            kb = InlineKeyboardMarkup([[Btn(T.IT_BTN_YES, callback_data=f"it:Y:{uid}:{b}"),
                                        Btn(T.IT_BTN_NO, callback_data=f"it:B:{uid}:1")]])
            await _show(msg, svc, bot, (T.IT_QUICK_ASK.format(n=n, total=_n(total)), kb, None, None))
            return
        n, total = await quick_sell(svc, uid, b)
        if not n:
            await q.answer(T.IT_QUICK_NONE, show_alert=True)
            return
        await q.answer()
        await _show(msg, svc, bot, await bag_view(svc, uid, who, name, 1, T.IT_QUICK_DONE.format(n=n, total=_n(total))))
        return
    if action == "c":
        if not a.isdigit() or not b.lstrip("-").isdigit():
            await q.answer()
            return
        if int(b) != uid:
            await q.answer(T.IT_A_NOT_YOURS, show_alert=True)
            return
        result = await cancel_sale(svc, uid, int(a))
        await q.answer({"ok": T.IT_A_SALE_CANCELLED, "gone": T.IT_A_SALE_GONE, "full": T.IT_A_FULL}[result],
                       show_alert=result != "ok")
        await _show(msg, svc, bot, await sales_view(svc, uid, mention(uid, user.full_name)))
        return
    item = I.from_code(a)
    if item is None or not b.lstrip("-").isdigit():
        await q.answer()
        return
    owner = int(b)
    if action == "i":
        await q.answer()
        await _show(msg, svc, bot, await bag_item_view(svc, owner, item))
        return
    if owner != uid:
        await q.answer(T.IT_A_NOT_YOURS, show_alert=True)
        return
    if action in ("s", "S"):
        qty = 1 if action == "s" else await have(svc, uid, item.code)
        result, total = await sell(svc, uid, item, qty)
        if result != "ok":
            await q.answer(T.IT_A_NONE, show_alert=True)
            return
        await q.answer(T.IT_A_SOLD.format(n=qty, name=item.name, total=_n(total)))
        if await have(svc, uid, item.code):
            await _show(msg, svc, bot, await bag_item_view(svc, uid, item))
        else:
            await _show(msg, svc, bot, await bag_view(svc, uid, mention(uid, user.full_name), user.full_name, 1,
                                                      T.IT_SOLD.format(n=qty, name=item.name, total=_n(total),
                                                                       cash=_n((await svc.economy.wallet(GLOBAL, uid))["balance"]))))
        return
    if action in ("m", "l"):
        tier = "wait" if action == "m" else "slow"
        thread = getattr(msg, "message_thread_id", None) if getattr(msg, "is_topic_message", False) else None
        result, total, wait = await sell_later(svc, uid, item, 1, tier, msg.chat.id, thread)
        if result != "ok":
            await q.answer(T.IT_A_PENDING_FULL.format(n=MAX_PENDING) if result == "busy" else T.IT_A_NONE,
                           show_alert=True)
            return
        await q.answer(T.IT_A_LISTED.format(name=item.name, total=_n(total), left=duration(wait)))
        note = T.IT_LISTED.format(n=1, name=item.name, total=_n(total), left=duration(wait))
        if await have(svc, uid, item.code):
            await _show(msg, svc, bot, await bag_item_view(svc, uid, item, note))
        else:
            await _show(msg, svc, bot, await bag_view(svc, uid, mention(uid, user.full_name), user.full_name, 1, note))
        return
    if action == "x" and item.type == "chest":
        got = await open_chest(svc, uid, item)
        if got is None:
            await q.answer(T.IT_A_NONE, show_alert=True)
            return
        await q.answer()
        await _show(msg, svc, bot, await bag_item_view(svc, uid, got, _opened_note(user, item, got)))
        return
    await q.answer()


async def _owner_name(svc: Services, user_id: int) -> str:
    u = await svc.db.fetchone("SELECT first_name, last_name FROM users WHERE user_id = ?", (user_id,))
    return " ".join(p for p in ((u["first_name"], u["last_name"]) if u else ()) if p) or str(user_id)

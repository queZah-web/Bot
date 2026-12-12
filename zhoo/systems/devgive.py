"""أدوات المطور للاقتصاد 💎: إعطاء وخصم أي شي، كشف حساب كامل، توزيع على المجموعة، وتصفير حساب.

كل عملية ذرية: إذا جزء منها ما يصير (مثلاً يخصم أكثر من اللي عنده)، ولا شي يتغيّر.
وكل شي ينسجل بالسجل (audit) وبحركات المحفظة، فالحسابات تبقى مطابقة.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from types import SimpleNamespace

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.error import BadRequest

from zhoo.core import texts as T
from zhoo.core import universe as U
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.normalize import normalize
from zhoo.core.ranks import Rank
from zhoo.core.scope import GLOBAL
from zhoo.core.targets import TargetError, resolve_target
from zhoo.database.db import now
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import dims, market, space, stocks, trade
from zhoo.systems.general import reply_target_error

S = "dev"
P = "dg"
MAX_CASH = 10**12
MAX_QTY = 1_000_000
MAX_SPLIT = 1_000_000_000          # أعلى مبلغ لكل شخص بالتوزيع
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


class DevFail(Exception):
    def __init__(self, good: DevGood, have: int | str):
        super().__init__(good.key)
        self.good, self.have = good, have


@dataclass(frozen=True)
class DevGood:
    kind: str               # cash | asset | planet | res | stock | xp | wins
    key: str
    qty: int

    @property
    def label(self) -> str:
        if self.kind == "stock":
            c = stocks.find(self.key)
            return f"{c.emoji} سهم {c.name} × <b>{self.qty:,}</b>"
        if self.kind == "xp":
            return f"⭐ خبرة <b>{self.qty:,}</b>"
        if self.kind == "wins":
            return f"🏆 فوز <b>{self.qty:,}</b>"
        if self.kind == "item":
            from zhoo.core import items as I
            it = I.from_code(self.key)
            return f"{it.rarity_icon} {esc(it.name)} × <b>{self.qty:,}</b>"
        return trade.Good(self.kind, self.key, self.qty).label


def _qty(words: list[str]) -> tuple[list[str], int]:
    if words and words[-1].isdigit():
        return words[:-1], int(words[-1])
    return words, 1


def parse_one(text: str) -> DevGood | None:
    raw = " ".join(text.translate(_DIGITS).replace(",", "").split())
    if not raw:
        return None
    words = raw.split()
    head = normalize(words[0])
    if head in (normalize("خبرة"), normalize("خبره"), "xp"):
        rest, n = _qty(words[1:])
        return DevGood("xp", "xp", n) if not rest and 0 < n <= MAX_CASH else None
    if head in (normalize("فوز"), normalize("انتصار")):
        rest, n = _qty(words[1:])
        return DevGood("wins", "wins", n) if not rest and 0 < n <= MAX_QTY else None
    if head in (normalize("غرض"), normalize("اغراض"), normalize("غريبة"), normalize("غريبه")):
        from zhoo.core import items as I
        rest, n = _qty(words[1:])
        it = I.from_code(rest[0]) if len(rest) == 1 else None
        return DevGood("item", it.code, n) if it is not None and 0 < n <= 99 else None
    if head in (normalize("سهم"), normalize("اسهم"), normalize("أسهم")):
        rest, n = _qty(words[1:])
        c = stocks.find(" ".join(rest))
        return DevGood("stock", c.ticker, n) if c is not None and 0 < n <= MAX_QTY else None
    g = trade.parse_good(raw)
    if g is None:
        return None
    limit = MAX_CASH if g.kind == "cash" else MAX_QTY
    return DevGood(g.kind, g.key, g.qty) if 0 < g.qty <= limit else None


def parse_all(text: str) -> list[DevGood] | None:
    parts = [x for x in re.split(r"\s*\+\s*|\s+و\s+", text.strip()) if x.strip()]
    if not parts or len(parts) > 8:
        return None
    goods = [parse_one(x) for x in parts]
    return None if any(g is None for g in goods) else goods


# ── التنفيذ ──────────────────────────────────────────
async def _qty_table(conn, table: str, col: str, uid: int, key: str, delta: int, unit_price: int, good: DevGood):
    cur = await conn.execute(f"SELECT qty, paid FROM {table} WHERE chat_id = ? AND user_id = ? AND {col} = ?",
                             (GLOBAL, uid, key))
    row = await cur.fetchone()
    have, paid = (row[0], row[1]) if row else (0, 0)
    if delta < 0 and have < -delta:
        raise DevFail(good, have)
    if delta < 0:
        await conn.execute(f"UPDATE {table} SET qty = qty - ?, paid = paid - ? WHERE chat_id = ? AND user_id = ? "
                           f"AND {col} = ?", (-delta, paid * -delta // have, GLOBAL, uid, key))
        return
    paid_delta = unit_price * delta
    await conn.execute(f"INSERT INTO {table} (chat_id, user_id, {col}, qty, paid) VALUES (?, ?, ?, ?, ?) "
                       f"ON CONFLICT (chat_id, user_id, {col}) DO UPDATE SET qty = qty + ?, paid = paid + ?",
                       (GLOBAL, uid, key, delta, paid_delta, delta, paid_delta))


async def _stat(conn, col: str, uid: int, delta: int, good: DevGood):
    cur = await conn.execute(f"SELECT {col} FROM player_stats WHERE user_id = ?", (uid,))
    row = await cur.fetchone()
    have = row[0] if row else 0
    if have + delta < 0:
        raise DevFail(good, have)
    await conn.execute(f"INSERT INTO player_stats (user_id, {col}) VALUES (?, ?) "
                       f"ON CONFLICT (user_id) DO UPDATE SET {col} = {col} + ?", (uid, max(delta, 0), delta))


async def apply(svc: Services, uid: int, goods: list[DevGood], sign: int, actor: int) -> None:
    """sign = +1 إعطاء ⋅ -1 خصم. كلشي سوا أو ولا شي."""
    async with svc.db.transaction() as conn:
        for g in goods:
            d = sign * g.qty
            if g.kind == "cash":
                try:
                    await svc.economy.change_in(conn, GLOBAL, uid, d, "dev_give" if sign > 0 else "dev_take", str(actor))
                except InsufficientFunds as e:
                    raise DevFail(g, e.args[0] if e.args else 0) from None
            elif g.kind == "asset":
                await _qty_table(conn, "assets", "item", uid, g.key, d, market.price(market.ITEM_MAP[g.key]), g)
            elif g.kind == "res":
                await _qty_table(conn, "dim_cargo", "res", uid, g.key, d, dims.RES[g.key].base, g)
            elif g.kind == "stock":
                await _qty_table(conn, "stocks", "ticker", uid, g.key, d, stocks.price(stocks.find(g.key)), g)
            elif g.kind in ("xp", "wins"):
                await _stat(conn, g.kind, uid, d, g)
            elif g.kind == "item":
                from zhoo.systems import bazaar
                if sign > 0:
                    if not await bazaar._add(conn, uid, g.key, g.qty, 0):
                        raise DevFail(g, "full")
                elif not await bazaar._take(conn, uid, g.key, g.qty):
                    raise DevFail(g, await bazaar.have(svc, uid, g.key))
            elif g.kind == "planet":
                p = U.parse_code(g.key)
                cur = await conn.execute("SELECT owner_id FROM space_planets WHERE chat_id = ? AND galaxy = ? AND idx = ?",
                                         (GLOBAL, p.galaxy, p.idx))
                row = await cur.fetchone()
                owner = row[0] if row else None
                if sign > 0:
                    if owner is not None:
                        raise DevFail(g, "owned" if owner != uid else "his")
                    await conn.execute("INSERT INTO space_planets (chat_id, galaxy, idx, owner_id, paid, bought_at) "
                                       "VALUES (?, ?, ?, ?, ?, ?)", (GLOBAL, p.galaxy, p.idx, uid, U.market_price(p), now()))
                else:
                    if owner != uid:
                        raise DevFail(g, 0)
                    await conn.execute("DELETE FROM space_planets WHERE chat_id = ? AND galaxy = ? AND idx = ?",
                                       (GLOBAL, p.galaxy, p.idx))


def _fail_text(e: DevFail, sign: int) -> str:
    if e.good.kind == "planet":
        if e.have == "his":
            return T.DG_PLANET_HIS
        return T.DG_PLANET_TAKEN if sign > 0 else T.DG_PLANET_NOT_HIS
    if e.have == "full":
        return T.DG_BAG_FULL
    have = e.have if isinstance(e.have, int) else 0
    return T.DG_NOT_ENOUGH.format(good=e.good.label, have=f"{have:,}")


async def _give_take(cx: CommandContext, sign: int, example: str, self_only: bool = False) -> None:
    if self_only:
        u = cx.user
        target = SimpleNamespace(user_id=u.id, name=u.full_name, username=u.username, is_bot=False,
                                 rest=cx.raw_args)
    else:
        try:
            target = await resolve_target(cx)
        except TargetError as e:
            await reply_target_error(cx, e, example)
            return
    if target.is_bot:
        await cx.reply(T.DG_BOT)
        return
    goods = parse_all(target.rest)
    if not goods:
        await cx.reply(T.DG_SELF_USAGE if self_only else T.DG_USAGE)
        return
    await cx.services.users.upsert(target.user_id, target.name, None, target.username, False)
    try:
        await apply(cx.services, target.user_id, goods, sign, cx.user.id)
    except DevFail as e:
        await cx.reply(_fail_text(e, sign))
        return
    await cx.services.audit.log("dev_give" if sign > 0 else "dev_take", chat_id=cx.chat.id, actor_id=cx.user.id,
                                target_id=target.user_id,
                                details={"goods": [f"{g.kind}:{g.key}:{g.qty}" for g in goods]})
    cash = (await cx.services.economy.wallet(GLOBAL, target.user_id))["balance"]
    head = T.DG_GIVEN if sign > 0 else T.DG_TAKEN
    await cx.reply(head.format(who=mention(target.user_id, target.name),
                               goods="\n".join(f"{'➕' if sign > 0 else '➖'} {g.label}" for g in goods),
                               cash=f"{cash:,}"))


@registry.command("dev_give", ("اعطاء", "إعطاء", "منح"), section=S, min_rank=Rank.DEVELOPER, where="any",
                  args="punish", usage="بالرد/اليوزر + الشي",
                  description="تعطي أي شي: فلوس، أملاك، كوكب، موارد، أسهم، خبرة، فوز (وتگدر تجمعهن بـ +)", order=60)
async def cmd_give(cx: CommandContext) -> None:
    await _give_take(cx, +1, "اعطاء @username 5000")


@registry.command("dev_take", ("خصم", "سحب منه", "اخذ منه", "أخذ منه"), section=S, min_rank=Rank.DEVELOPER,
                  where="any", args="punish", usage="بالرد/اليوزر + الشي",
                  description="تاخذ أي شي من حساب شخص (إذا ما عنده كفاية ما يتغير شي)", order=61)
async def cmd_take(cx: CommandContext) -> None:
    await _give_take(cx, -1, "خصم @username 5000")


# ── كشف الحساب ───────────────────────────────────────
async def statement(svc: Services, uid: int) -> str:
    w = await svc.economy.wallet(GLOBAL, uid)
    bank = await svc.db.fetchval("SELECT balance FROM bank_accounts WHERE chat_id = ? AND user_id = ?", (GLOBAL, uid))
    xp, wins = await svc.levels.get(GLOBAL, uid)
    worth = await market.net_worth(svc, GLOBAL, uid)
    assets = await market.holdings(svc, GLOBAL, uid)
    shares = await stocks.holdings(svc, GLOBAL, uid)
    cargo = await dims.cargo(svc, GLOBAL, uid)
    planets = await space.owned_by(svc, GLOBAL, uid)
    lines = [T.DG_ST_MONEY.format(cash=f"{w['balance']:,}", bank="—" if bank is None else f"{bank:,}",
                                  worth=f"{worth['total']:,}"),
             T.DG_ST_STATS.format(xp=f"{xp:,}", wins=f"{wins:,}", streak=w["streak"] or 0)]
    if assets:
        lines.append("🏙 " + " ⋅ ".join(f"{market.ITEM_MAP[k].emoji}{esc(market.ITEM_MAP[k].name)}×{q}"
                                        for k, (q, _) in assets.items() if q))
    if shares:
        lines.append("📈 " + " ⋅ ".join(f"{k}×{q}" for k, (q, _) in shares.items() if q))
    if cargo:
        lines.append("🌀 " + " ⋅ ".join(f"{dims.RES[k].label}×{q}" for k, (q, _) in cargo.items() if q))
    if planets:
        more = f" …+{len(planets) - 6}" if len(planets) > 6 else ""
        lines.append("🪐 " + " ⋅ ".join(f"<code>{p.code}</code>" for p in planets[:6]) + more)
    tx = await svc.economy.history(GLOBAL, uid, 5)
    if tx:
        lines.append(T.DG_ST_TX + "\n".join(f"   {'🟢' if r['amount'] >= 0 else '🔴'} {r['amount']:+,} ⋅ {T.TX_KINDS.get(r['kind'], esc(r['kind']))}"
                                             for r in tx))
    return "\n".join(lines)


@registry.command("dev_statement", ("كشف حسابه", "حساب اللاعب"), section=S, min_rank=Rank.DEVELOPER,
                  where="any", args="target", usage="بالرد/اليوزر/الايدي",
                  description="كل اللي عند الشخص: الكاش والبنك والأملاك والكواكب والأسهم وآخر الحركات", order=62)
async def cmd_statement(cx: CommandContext) -> None:
    try:
        target = await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "كشف حسابه @username")
        return
    await cx.reply(T.DG_STATEMENT.format(who=mention(target.user_id, target.name), id=target.user_id,
                                         body=await statement(cx.services, target.user_id)))


# ── التوزيع على المجموعة ─────────────────────────────
@registry.command("dev_split", ("توزيع", "توزيع فلوس"), section=S, min_rank=Rank.DEVELOPER, args="text",
                  usage="المبلغ لكل شخص", description="تعطي كل المتفاعلين هالأسبوع بالمجموعة نفس المبلغ 🎉", order=63)
async def cmd_split(cx: CommandContext) -> None:
    raw = cx.raw_args.translate(_DIGITS).replace(",", "").strip()
    if not raw.isdigit() or not 0 < int(raw) <= MAX_SPLIT:
        await cx.reply(T.DG_SPLIT_USAGE)
        return
    amount = int(raw)
    await cx.services.tracker.flush()
    users = [u for u in await cx.services.members.recent_active(cx.chat.id, days=7, limit=500)]
    if not users:
        await cx.reply(T.DG_SPLIT_NONE)
        return
    async with cx.services.db.transaction() as conn:
        for uid in users:
            await cx.services.economy.change_in(conn, GLOBAL, uid, amount, "dev_split", str(cx.user.id))
    await cx.services.audit.log("dev_split", chat_id=cx.chat.id, actor_id=cx.user.id,
                                details={"amount": amount, "users": len(users)})
    await cx.reply(T.DG_SPLIT_DONE.format(n=len(users), amount=f"{amount:,}", total=f"{amount * len(users):,}"))


# ── تصفير الحساب (بتأكيد) ────────────────────────────
RESET_TABLES = ("wallets", "bank_accounts", "bank_cooldowns", "assets", "stocks", "dim_cargo", "dim_state",
                "inventory", "missions")


async def reset(svc: Services, uid: int, actor: int) -> None:
    async with svc.db.transaction() as conn:
        cur = await conn.execute("SELECT balance FROM wallets WHERE chat_id = ? AND user_id = ?", (GLOBAL, uid))
        row = await cur.fetchone()
        if row and row[0]:
            await svc.economy.change_in(conn, GLOBAL, uid, -row[0], "dev_reset", str(actor))
        for t in RESET_TABLES:
            await conn.execute(f"DELETE FROM {t} WHERE chat_id = ? AND user_id = ?", (GLOBAL, uid))
        await conn.execute("DELETE FROM space_planets WHERE chat_id = ? AND owner_id = ?", (GLOBAL, uid))
        await conn.execute("DELETE FROM player_stats WHERE user_id = ?", (uid,))
        await conn.execute("DELETE FROM item_bag WHERE user_id = ?", (uid,))
        await conn.execute("DELETE FROM item_sales WHERE user_id = ?", (uid,))


@registry.command("dev_self_give", ("اعطيني", "اعطاء نفسي", "اعطني", "شحن حسابي"), section=S,
                  min_rank=Rank.DEVELOPER, where="any", args="text", usage="الشي",
                  description="تعطين نفسك أي شي: فلوس، أغراض، كوكب، خبرة… (مثل اعطاء)", order=58)
async def cmd_self_give(cx: CommandContext) -> None:
    await _give_take(cx, 1, "اعطيني 5000", self_only=True)


@registry.command("dev_self_take", ("خصم مني", "اسحب مني"), section=S, min_rank=Rank.DEVELOPER, where="any",
                  args="text", usage="الشي", description="تخصمين من حسابك أي شي", order=59)
async def cmd_self_take(cx: CommandContext) -> None:
    await _give_take(cx, -1, "خصم مني 5000", self_only=True)


# ── لوحة المطورة 💎 ──────────────────────────────────
PANEL_CASH = {"c1": 100_000, "c2": 1_000_000, "c3": 10_000_000, "c4": 100_000_000}


async def panel_text(svc: Services, uid: int, name: str, note: str = "") -> str:
    from zhoo.systems import bazaar
    nw = await market.net_worth(svc, GLOBAL, uid)
    st = await svc.db.fetchone("SELECT xp, wins FROM player_stats WHERE user_id = ?", (uid,))
    planets = await svc.db.fetchval("SELECT COUNT(*) FROM space_planets WHERE chat_id = ? AND owner_id = ?",
                                    (GLOBAL, uid))
    items = len(await bazaar.bag(svc, uid))
    text = T.DG_PANEL.format(who=mention(uid, name), cash=f"{nw['cash']:,}", bank=f"{nw['bank']:,}",
                             worth=f"{nw['total']:,}", xp=f"{(st['xp'] if st else 0):,}", wins=f"{(st['wins'] if st else 0):,}",
                             planets=planets or 0, items=items)
    return text + ("\n" + T.LINE + "\n" + note if note else "")


def panel_kb(uid: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardButton
    return InlineKeyboardMarkup([
        [b("💵 +100K", callback_data=f"{P}:{uid}:c1"), b("💵 +1M", callback_data=f"{P}:{uid}:c2")],
        [b("💰 +10M", callback_data=f"{P}:{uid}:c3"), b("👑 +100M", callback_data=f"{P}:{uid}:c4")],
        [b(T.DG_BTN_XP, callback_data=f"{P}:{uid}:x"), b(T.DG_BTN_WINS, callback_data=f"{P}:{uid}:w")],
        [b(T.DG_BTN_ITEM, callback_data=f"{P}:{uid}:i"), b(T.DG_BTN_ODD, callback_data=f"{P}:{uid}:o")],
        [b(T.DG_BTN_PLANET, callback_data=f"{P}:{uid}:p"), b(T.DG_BTN_REFRESH, callback_data=f"{P}:{uid}:r")],
    ])


@registry.command("dev_panel", ("لوحة المطورة", "لوحة المطور", "محفظة المطورة"), section=S, min_rank=Rank.DEVELOPER,
                  where="any", args="none", description="لوحة أزرار تشحنين بيها حسابك بضغطة 💎", order=57)
async def cmd_panel(cx: CommandContext) -> None:
    await cx.reply(await panel_text(cx.services, cx.user.id, cx.user.full_name), reply_markup=panel_kb(cx.user.id))


async def _free_planet(svc: Services):
    import random
    rnd = random.Random()
    for _ in range(60):
        g = rnd.choice(U.GALAXIES)
        idx = rnd.choice(U.rarest(g.num, "legendary") or (rnd.randint(1, g.count),))
        taken = await svc.db.fetchval("SELECT 1 FROM space_planets WHERE chat_id = ? AND galaxy = ? AND idx = ?",
                                      (GLOBAL, g.num, idx))
        if not taken:
            return U.planet(g.num, idx)
    return None


async def panel_action(svc: Services, uid: int, action: str) -> str:
    import random
    from zhoo.core import items as I
    if action in PANEL_CASH:
        goods = [DevGood("cash", "cash", PANEL_CASH[action])]
    elif action == "x":
        goods = [DevGood("xp", "xp", 5_000)]
    elif action == "w":
        goods = [DevGood("wins", "wins", 10)]
    elif action == "i":
        goods = [DevGood("item", I.random_item(random.Random(), ("legendary", "mythic")).code, 1)]
    elif action == "o":
        g = random.choice(U.GALAXIES)
        goods = [DevGood("item", I.galaxy_oddities(g.num)[-1].code, 1)]
    elif action == "p":
        p = await _free_planet(svc)
        if p is None:
            return T.DG_PANEL_NO_PLANET
        goods = [DevGood("planet", p.code, 1)]
    else:
        return ""
    try:
        await apply(svc, uid, goods, 1, uid)
    except DevFail as e:
        return _fail_text(e, 1)
    await svc.audit.log("dev_give", actor_id=uid, target_id=uid,
                        details={"goods": [f"{g.kind}:{g.key}:{g.qty}" for g in goods], "panel": True})
    return T.DG_PANEL_GOT.format(goods="\n".join(f"➕ {g.label}" for g in goods))


@registry.command("dev_reset", ("تصفير حسابه", "تصفير حساب"), section=S, min_rank=Rank.DEVELOPER, where="any",
                  args="target", usage="بالرد/اليوزر/الايدي",
                  description="يمسح كل فلوسه وأملاكه وكواكبه وخبرته (يسألك تأكيد أول)", order=64)
async def cmd_reset(cx: CommandContext) -> None:
    try:
        target = await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, "تصفير حسابه @username")
        return
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(T.DG_RESET_YES, callback_data=f"{P}:{target.user_id}:y"),
                                InlineKeyboardButton(T.DG_RESET_NO, callback_data=f"{P}:{target.user_id}:n")]])
    await cx.reply(T.DG_RESET_ASK.format(who=mention(target.user_id, target.name),
                                         body=await statement(cx.services, target.user_id)), reply_markup=kb)


async def on_button(q, msg: Message, svc: Services, bot, uid_raw: str, action: str) -> None:
    if not uid_raw.isdigit():
        await q.answer()
        return
    if await svc.perms.rank_of(bot, msg.chat.id, q.from_user.id) < Rank.DEVELOPER:
        await q.answer(T.DG_ONLY_DEV, show_alert=True)
        return
    uid = int(uid_raw)
    if action in (*PANEL_CASH, "x", "w", "i", "o", "p", "r"):
        if q.from_user.id != uid:
            await q.answer(T.DG_ONLY_DEV, show_alert=True)
            return
        note = await panel_action(svc, uid, action) if action != "r" else ""
        await q.answer()
        try:
            await msg.edit_text(await panel_text(svc, uid, q.from_user.full_name, note), reply_markup=panel_kb(uid))
        except BadRequest:
            pass
        return
    if action == "y":
        await reset(svc, uid, q.from_user.id)
        await svc.audit.log("dev_reset", chat_id=msg.chat.id, actor_id=q.from_user.id, target_id=uid)
        text = T.DG_RESET_DONE.format(id=uid)
    else:
        text = T.DG_RESET_CANCELLED
    await q.answer()
    try:
        await msg.edit_text(text, reply_markup=None)
    except BadRequest:
        pass

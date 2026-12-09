"""البورصة (أسعار، شراء، بيع، توزيعات) والمزاد العلني (مزايدة، تمديد، بيع ذري، إلغاء)."""
import time
from types import SimpleNamespace

from telegram import User

from zhoo.core import universe as U
from zhoo.systems import auction as A
from zhoo.systems import market, stocks
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401

DEV_X = 5005


async def _setup(env, cash=0):
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    A._auctions.clear()
    for uid in (ALI, SARA, DEV_X):
        await svc.users.upsert(uid, f"U{uid}", None, None, False)
        if cash:
            await svc.economy.change(GROUP, uid, cash, "admin_give")


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


async def _cash(svc, uid):
    return (await svc.economy.wallet(GROUP, uid))["balance"]


# ── البورصة ──
def test_prices_bounded_and_move():
    for c in stocks.COMPANIES:
        h = stocks.history(c, 72)
        assert all(c.base * 0.29 < p < c.base * 3.4 for p in h), c.ticker
        assert len(set(h)) > 5, c.ticker                          # تتحرك فعلاً
    assert len(stocks.sparkline([1, 5, 3, 9])) == 4
    assert stocks.find("زهو").ticker == "ZHT" and stocks.find("rfo").ticker == "RFO"


async def test_buy_sell_and_portfolio(env):
    svc, bot, _ = env
    await _setup(env, cash=100_000)
    c = stocks.BY_TICKER["TMR"]
    out = await _say(env, ALI, "شراء سهم التمور 10")
    assert "اشتريت <b>10</b>" in out
    cost = stocks.price(c) * 10
    assert await _cash(svc, ALI) == 100_000 - cost - max(1, cost // 100)
    assert "TMR" in await _say(env, ALI, "اسهمي")
    assert "ما عندك عدد كافي" in await _say(env, ALI, "بيع سهم التمور 50")
    assert "بعت <b>4</b>" in await _say(env, ALI, "بيع سهم التمور 4")
    assert (await stocks.holdings(svc, GROUP, ALI))["TMR"][0] == 6
    assert "الكاش ما يكفي" in await _say(env, SARA, "شراء سهم بابل 100000")


async def test_board_card_and_buttons(env):
    svc, bot, _ = env
    await _setup(env, cash=10_000)
    assert "الـبُـورْصَـة" in await _say(env, ALI, "البورصة")
    out = await _say(env, ALI, "سهم زهو")
    assert "ZHT" in out and "📊" in out
    edits, alerts = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    q = SimpleNamespace(from_user=User(ALI, "A", False), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text)
    await stocks.on_button(q, msg, svc, "b", "FRT", "10")
    assert "اشتريت" in alerts[-1] and "عندك <b>10</b>" in edits[-1]
    await stocks.on_button(q, msg, svc, "s", "FRT", "10")
    assert "بعت" in alerts[-1]


async def test_dividends_and_worth(env):
    svc, bot, _ = env
    await _setup(env, cash=100_000)
    await _say(env, ALI, "شراء سهم النخلة 20")
    out = await _say(env, ALI, "ارباحي")
    div = stocks.dividend(stocks.BY_TICKER["NKH"]) * 20
    assert f"<b>{div:,}</b>" in out
    out = await _say(env, ALI, "ثروتي")
    assert "الأسهم" in out
    w = await market.net_worth(svc, GROUP, ALI)
    assert w["stocks"] == stocks.price(stocks.BY_TICKER["NKH"]) * 20


# ── المزاد ──
async def test_auction_parse():
    g, start, minutes = A.parse("ألماسة 1 بسعر 40000 لمدة 15")
    assert g.key == "diamond" and start == 40000 and minutes == 15
    g, start, minutes = A.parse("كوكب 2-1250")
    assert g.kind == "planet" and start is None and minutes == A.DEFAULT_MIN


async def test_auction_full_flow(env):
    svc, bot, _ = env
    await _setup(env, cash=100_000)
    await _say(env, ALI, "شراء خاتم 1")
    out = await _say(env, ALI, "مزاد خاتم 1 بسعر 1000")
    assert "الـمَـزَاد" in out
    assert "اكو مزاد" in await _say(env, SARA, "مزاد خاتم 1")
    assert "مزادك" in await _say(env, ALI, "زايد 5000")
    assert "1,000" in await _say(env, SARA, "زايد 500")
    assert "زايدت" in await _say(env, SARA, "زايد 2000")
    assert "أعلى مزايد" in await _say(env, SARA, "زايد 3000")
    assert "زايدت" in await _say(env, DEV_X, "زايد 2500")
    a_before, s_before = await _cash(svc, ALI), await _cash(svc, SARA)
    A._auctions[GROUP].ends = time.time() - 1
    status = await A.finish(bot, svc, GROUP)
    assert "بيع" in status and "2,500" in status
    assert (await market.holdings(svc, GROUP, DEV_X))["ring"][0] == 1
    assert await _cash(svc, ALI) == a_before + 2500 - 125            # عمولة 5%
    assert await _cash(svc, SARA) == s_before                        # الخسران ما ينخصم منه


async def test_auction_falls_back_to_next_bidder(env):
    svc, bot, _ = env
    await _setup(env, cash=10_000)
    await _say(env, ALI, "شراء خاتم 1")
    await _say(env, ALI, "مزاد خاتم 1 بسعر 1000")
    await _say(env, SARA, "زايد 1500")
    await _say(env, DEV_X, "زايد 9000")
    await svc.economy.change(GROUP, DEV_X, -9500, "admin_take")       # صرف فلوسه قبل النهاية
    status = await A.finish(bot, svc, GROUP)
    assert "1,500" in status and (await market.holdings(svc, GROUP, SARA))["ring"][0] == 1


async def test_anti_snipe_and_cancel(env):
    svc, bot, _ = env
    await _setup(env, cash=10_000)
    p = U.planet(1, 9)
    await svc.db.execute("INSERT INTO space_planets (chat_id, galaxy, idx, owner_id, paid, bought_at) VALUES (?, 1, 9, ?, 1, 1)",
                         (GROUP, ALI))
    await _say(env, ALI, f"مزاد كوكب {p.code}")
    A._auctions[GROUP].ends = time.time() + 5
    await _say(env, SARA, "زايد 200")
    assert A._auctions[GROUP].ends - time.time() > 20                # انمدد
    assert "البائع يلغيه" in await _say(env, ALI, "الغاء المزاد")      # اكو مزايدات
    assert "انلغى" in await _say(env, CREATOR, "الغاء المزاد")
    assert GROUP not in A._auctions


async def test_auction_seller_sold_goods_cancels(env):
    svc, bot, _ = env
    await _setup(env, cash=10_000)
    await _say(env, ALI, "شراء خاتم 1")
    await _say(env, ALI, "مزاد خاتم 1")
    await _say(env, SARA, "زايد 500")
    await _say(env, ALI, "بيع خاتم 1")
    status = await A.finish(bot, svc, GROUP)
    assert "انلغى" in status and await _cash(svc, SARA) == 10_000


async def test_auction_buttons(env):
    svc, bot, _ = env
    await _setup(env, cash=10_000)
    await _say(env, ALI, "شراء خاتم 1")
    await _say(env, ALI, "مزاد خاتم 1 بسعر 1000")
    a = A._auctions[GROUP]
    alerts = []

    async def answer(text=None, show_alert=False):
        alerts.append(text)
    q = SimpleNamespace(from_user=User(SARA, "S", False), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), message_id=7)
    await A.on_button(q, msg, svc, bot, "p10", a.id)
    assert "1,100" in alerts[-1] and a.top == (1100, SARA)

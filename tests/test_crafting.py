"""الحداد ⚒ (صناعة الأغراض من موارد الأبعاد) ومقايضة ومزاد الأغراض."""
import random
import time

from zhoo.core import items as I
from zhoo.core.scope import GLOBAL
from zhoo.systems import auction as A
from zhoo.systems import bazaar as Z
from zhoo.systems import crafting as C
from zhoo.systems import trade
from tests.test_bazaar import _data, _give_item, _press, shots  # noqa: F401
from tests.test_devgive import _books_ok
from tests.test_dims_trade import _press as _tr_press
from tests.test_flow import ALI, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


async def _res(svc, uid, res, qty):
    await svc.db.execute("INSERT INTO dim_cargo (chat_id, user_id, res, qty, paid) VALUES (?, ?, ?, ?, ?) "
                         "ON CONFLICT (chat_id, user_id, res) DO UPDATE SET qty = qty + ?", (GLOBAL, uid, res, qty, 0, qty))


async def _cash(svc, uid):
    return (await svc.economy.wallet(GLOBAL, uid))["balance"]


def test_recipes_never_print_money():
    for r in C.RECIPES:
        assert r.fee + r.res_value >= r.expected_best() * 1.1, r.name


def test_find_and_roll():
    assert C.find("1") is C.RECIPES[0] and C.find("تاج العنقاء").key == "crown" and C.find("99") is None
    rnd = random.Random(3)
    rars = {C.roll(C.RECIPE_MAP["blade"], rnd)[0].rarity for _ in range(300)}
    assert rars == {"epic", "legendary"}
    assert all(C.roll(C.RECIPE_MAP["blade"], rnd)[0].category == "weapon" for _ in range(50))
    assert C.roll(C.RECIPE_MAP["odd"], rnd)[0].category == "oddity"


async def test_craft_flow_atomic(env, shots):
    svc = env[0]
    await _setup(env)
    r = C.RECIPE_MAP["elixir"]
    out = await _say(env, ALI, "اصنع إكسير الزمن")
    assert "ما عندك موارد" in out
    for res, q in r.inputs:
        await _res(svc, ALI, res, q)
    assert "أجرة الحداد" in await _say(env, ALI, "اصنع 3")
    await svc.economy.change(GLOBAL, ALI, r.fee + 7, "dev_give", "t")
    await _say(env, ALI, "اصنع 3")
    assert "صنعت" in shots[-1].caption or "تحفة" in shots[-1].caption
    bag = await Z.bag(svc, ALI)
    assert len(bag) == 1 and bag[0][0].category == "potion"
    assert await _cash(svc, ALI) == 7
    assert await C.missing(svc, ALI, r)                                # الموارد انصرفت
    await _books_ok(svc, ALI)


async def test_craft_list_and_buttons(env, shots):
    svc = env[0]
    await _setup(env)
    r = C.RECIPE_MAP["dust"]
    for res, q in r.inputs:
        await _res(svc, ALI, res, q)
    await svc.economy.change(GLOBAL, ALI, r.fee, "dev_give", "t")
    out = await _say(env, ALI, "الصناعة")
    assert "الحداد" in out or "الـحَـدَّاد" in out
    assert "مادة الأحلام" in out and "⚒" in out
    n = C.RECIPES.index(r) + 1
    assert "مو حقيبتك" in (await _press(env, SARA, f"it:C:{n}:{ALI}"))[-1]
    alerts = await _press(env, ALI, f"it:C:{n}:{ALI}")
    assert "صنعت" in alerts[-1]
    assert len(await Z.bag(svc, ALI)) == 1
    alerts = await _press(env, ALI, f"it:C:{n}:{ALI}")
    assert "موارد" in alerts[-1]
    await _books_ok(svc, ALI)


def test_parse_item_goods():
    odd = I.galaxy_oddities(2)[0]
    assert trade.parse_good(f"غرض {odd.code} 2") == trade.Good("item", odd.code, 2)
    assert trade.parse_good(odd.code) == trade.Good("item", odd.code, 1)
    assert trade.parse_good("غرض ZZZZ!!") is None and trade.parse_good("W") is None
    assert trade.parse_good("خاتم 2").kind == "asset"


async def test_barter_items(env):
    svc = env[0]
    await _setup(env)
    odd = I.galaxy_oddities(5)[3]
    await _give_item(svc, ALI, odd, 2)
    await svc.economy.change(GLOBAL, SARA, 9000, "dev_give", "t")
    await _say(env, ALI, f"مقايضة غرض {odd.code} 2 مقابل 9000", reply_to=SARA)
    offer_id = next(iter(trade._offers))
    _, edits = await _tr_press(env, "a", offer_id, SARA)
    assert "تمت المقايضة" in edits[-1]
    assert await Z.have(svc, SARA, odd.code) == 2 and await Z.have(svc, ALI, odd.code) == 0
    assert await _cash(svc, ALI) == 9000
    assert "ما عندك" in await _say(env, ALI, f"مقايضة غرض {odd.code} مقابل 10", reply_to=SARA)


async def test_auction_item(env):
    svc, bot, _ = env
    await _setup(env)
    it = I.dim_oddities("time")[0]
    await _give_item(svc, ALI, it, 1)
    await svc.economy.change(GLOBAL, SARA, 50_000, "dev_give", "t")
    await _say(env, ALI, f"مزاد غرض {it.code} بسعر 1000")
    await _say(env, SARA, "زايد 20000")
    A._auctions[next(iter(A._auctions))].ends = time.time() - 1
    await A.finish(bot, svc, next(iter(A._auctions)))
    assert await Z.have(svc, SARA, it.code) == 1 and await Z.have(svc, ALI, it.code) == 0
    assert await _cash(svc, ALI) == 19_000                              # عمولة 5%

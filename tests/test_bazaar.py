"""متجر التاجر بين الأبعاد 🧙: توليد الأغراض، الرموز، الصور، الشراء والبيع والإهداء والصناديق والقوة."""
import random
from types import SimpleNamespace

import pytest
from telegram import User

from zhoo.core import item_art as A
from zhoo.core import items as I
from zhoo.core.scope import GLOBAL
from zhoo.data import items_bank as B
from zhoo.systems import bazaar as Z
from zhoo.systems import market, space
from tests.test_devgive import _books_ok
from tests.test_flow import ALI, GROUP, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


# ── التوليد والرموز ──
def test_codes_roundtrip_and_reject_garbage():
    rnd = random.Random(7)
    for _ in range(3000):
        it = I.random_item(rnd, B.RARITY_ORDER)
        assert I.from_code(it.code) == it
        assert I.from_code(it.code.lower()) == it
    for bad in ("", "Z", "Q123", "Z!!", "ZZZZZZZZZZZZZZ", "X0", "#"):
        assert I.from_code(bad) is None


def test_every_type_and_source_builds_with_text():
    for t in I.TYPE_KEYS:
        for src in I.SOURCES:
            for mat in range(len(I._materials(src))):
                it = I.make(t, src, mat, (mat * 7) % len(B.EPITHETS), "rare", 512)
                assert it.name.startswith(it.type_name) and it.tail
                assert it.description and "{" not in it.description and it.effect and it.origin
                assert 0 < it.sell_price < it.price


def test_variety_is_huge():
    assert I.total_variety() > 700_000_000


def test_prices_follow_rarity():
    for t in I.TYPE_KEYS:
        prices = [I.make(t, ("c", "common"), 0, 0, r, 1023).price for r in B.RARITY_ORDER]
        assert prices == sorted(prices)
        powers = [I.make(t, ("c", "common"), 0, 0, r, v).power for r in B.RARITY_ORDER for v in (0, 1023)]
        assert powers == sorted(powers)


def test_epithet_matches_gender():
    fem = I.make("sword", ("p", "lava"), 4, 0, "rare", 1)          # النار مؤنثة ← الأبدية
    masc = I.make("sword", ("p", "lava"), 0, 0, "rare", 1)         # الجمر مذكر ← الأبدي
    assert fem.name == "سيف النار الأبدية" and masc.name == "سيف الجمر الأبدي"


def test_planet_signatures_fixed_and_unique():
    a = [I.signature(2, 1250, k) for k in range(3)]
    b = [I.signature(2, 1250, k) for k in range(3)]
    assert a == b and len({x.code for x in a}) == 3 and len({x.type for x in a}) == 3
    p = space.U.planet(2, 1250)
    assert all(p.name in x.name and x.planet == "2-1250" for x in a)
    assert all(I.from_code(x.code) == x for x in a)
    assert I.signature(999, 1, 0) is None and I.signature(2, 1250, 3) is None


def test_shop_stock_stable_per_period_and_changes_later():
    shop = I.dim_shop("time")
    per = I.period()
    assert I.featured(shop, per) == I.featured(shop, per)
    for c in I.CAT_KEYS:
        st = I.category_stock(shop, per, c)
        assert len(st) == I.PER_CAT and all(i.category == c for i in st)
        assert len({i.code for i in st}) == I.PER_CAT
    assert I.featured(shop, per) != I.featured(shop, per + 1)
    assert len(I.featured(shop, per)) == I.FEATURED
    ps = I.planet_shop(2, 1250)
    feat = I.featured(ps, per)
    assert feat[:3] == I.signatures(ps)
    assert I.in_stock(ps, per, feat[0].code) and I.in_stock(ps, per, "ZABC") is None
    assert I.shop_from_key(shop.key) == shop and I.shop_from_key(ps.key) == ps
    assert I.shop_from_key("d.nowhere") is None and I.shop_from_key("p.0-0") is None


def test_period_timer():
    t = 1_000_000.0
    assert 0 < I.period_left(t) <= I.PERIOD
    assert I.period(t + I.period_left(t)) == I.period(t) + 1


# ── الصور ──
def test_every_shape_draws():
    for t in I.TYPE_KEYS:
        it = I.make(t, ("p", "crystal"), 0, 0, "mythic", 900)
        png = A.icon_png(it, 96)
        assert png[:8] == b"\x89PNG\r\n\x1a\n"


def test_shop_bag_and_card_images():
    shop = I.planet_shop(2, 1250)
    items = I.featured(shop, I.period())
    assert A.grid_png(items, "متجر التاجر بين الأبعاد", "كوكب", greet="أهلاً")[:4] == b"\x89PNG"
    assert A.grid_png(items[:3], "حقيبة علي", "صفحة", badges=["الكمية 2"] * 3, merchant=False)[:4] == b"\x89PNG"
    assert A.item_png(items[0], ["سطر"])[:4] == b"\x89PNG"


# ── الأوامر والأزرار ──
@pytest.fixture
def shots(monkeypatch):
    got = []

    async def fake_send(bot, svc, chat_id, key, render, caption, kb, reply_to):
        got.append(SimpleNamespace(key=key, caption=caption, kb=kb, render=render))
        bot.sent.append(caption)

    async def fake_edit(svc, msg, key, render, caption, kb):
        got.append(SimpleNamespace(key=key, caption=caption, kb=kb, render=render))
    monkeypatch.setattr(space, "_send_card", fake_send)
    monkeypatch.setattr(space, "_edit_card", fake_edit)
    return got


def _data(kb):
    return [b.callback_data for row in kb.inline_keyboard for b in row]


async def _press(env, user, data):
    svc, bot, _ = env
    alerts = []

    async def answer(text=None, show_alert=False):
        alerts.append(text)
    q = SimpleNamespace(from_user=User(user, f"U{user}", False), answer=answer)
    async def edit_caption(caption=None, reply_markup=None):
        alerts.append(caption)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), photo=[1], edit_caption=edit_caption)
    _, action, a, b = data.split(":")
    await Z.on_button(q, msg, svc, bot, action, a, b)
    return alerts


async def _rich(env, user, amount=5_000_000):
    await env[0].economy.change(GLOBAL, user, amount, "dev_give", "t")


async def test_dim_shop_buy_flow(env, shots):
    svc = env[0]
    await _setup(env)
    await _rich(env, ALI)
    await _say(env, ALI, "متجر الابعاد")
    s = shots[-1]
    assert "البعد الأرضي" in s.caption and "يتجدد المتجر" in s.caption
    data = _data(s.kb)
    opens = [d for d in data if d.startswith("it:o:d.earth:")]
    assert len(opens) == I.FEATURED and "it:v:d.earth:weapon" in data
    await _press(env, ALI, opens[0])
    card = shots[-1]
    buy = next(d for d in _data(card.kb) if d.startswith("it:b:"))
    code = buy.split(":")[3]
    item = I.from_code(code)
    alerts = await _press(env, ALI, buy)
    assert "اشتريت" in alerts[-1] and await Z.have(svc, ALI, code) == 1
    assert "اشتريته من هالدفعة" in shots[-1].caption or "اشتريت" in shots[-1].caption
    assert not any(d.startswith("it:b:") for d in _data(shots[-1].kb))      # زر الشراء يختفي
    assert "هالدفعة" in (await _press(env, ALI, buy))[-1]                    # مرة وحدة بالدفعة
    assert await Z.have(svc, ALI, code) == 1
    await _books_ok(svc, ALI)
    assert (await market.net_worth(svc, GROUP, ALI))["items"] == item.sell_price


async def test_dim_shop_needs_presence(env, shots):
    await _setup(env)
    await _rich(env, ALI)
    await _say(env, ALI, "متجر الابعاد بعد الزمن")
    assert "تتفرج" in shots[-1].caption
    buy_code = I.featured(I.dim_shop("time"), I.period())[0].code
    alerts = await _press(env, ALI, f"it:b:d.time:{buy_code}")
    assert "سافر" in alerts[-1] and await Z.have(env[0], ALI, buy_code) == 0
    assert "ما لگيت" in await _say(env, ALI, "متجر الابعاد بعد الوهم")


async def test_stale_and_bad_buttons(env, shots):
    await _setup(env)
    alerts = await _press(env, ALI, "it:b:d.earth:ZABC")
    assert "تجدد" in alerts[-1]
    assert await _press(env, ALI, "it:v:p.0-0:all") == [None]
    assert await _press(env, ALI, "it:i:BAD:1") == [None]


async def test_funds_and_rating_discount(env, shots, monkeypatch):
    svc = env[0]
    await _setup(env)
    shop = I.dim_shop("earth")
    item = I.featured(shop, I.period())[0]
    alerts = await _press(env, SARA, f"it:b:{shop.key}:{item.code}")
    assert "رصيدك ما يكفي" in alerts[-1]

    async def tier(svc_, uid):
        return 8, "ماسي", 4.9, 12
    monkeypatch.setattr(Z.perks, "tier", tier)
    await svc.economy.change(GLOBAL, SARA, item.price, "dev_give", "t")
    await _press(env, SARA, f"it:b:{shop.key}:{item.code}")
    left = (await svc.economy.wallet(GLOBAL, SARA))["balance"]
    assert left == item.price - Z.perks.apply(item.price, 8)
    await _books_ok(svc, SARA)


async def test_planet_shop_owner_gets_cut(env, shots):
    svc = env[0]
    await _setup(env)
    await svc.db.execute("INSERT INTO space_planets (chat_id, galaxy, idx, owner_id, paid, bought_at) "
                         "VALUES (0, 2, 1250, ?, 1, 1)", (SARA,))
    await _rich(env, ALI)
    await _say(env, ALI, "متجر الكوكب 2-1250")
    assert "صاحب الكوكب" in shots[-1].caption and "كنوز الكوكب" in shots[-1].caption
    sig = I.signature(2, 1250, 0)
    await _press(env, ALI, f"it:b:p.2-1250:{sig.code}")
    assert await Z.have(svc, ALI, sig.code) == 1
    assert (await svc.economy.wallet(GLOBAL, SARA))["balance"] == sig.price * Z.OWNER_CUT // 100
    # صاحب الكوكب ياخذ خصم 10% وما ياخذ عمولة من نفسه
    await _rich(env, SARA)
    before = (await svc.economy.wallet(GLOBAL, SARA))["balance"]
    await _press(env, SARA, f"it:b:p.2-1250:{sig.code}")
    assert before - (await svc.economy.wallet(GLOBAL, SARA))["balance"] == Z.perks.apply(sig.price, 10)
    await _books_ok(svc, ALI)
    await _books_ok(svc, SARA)
    assert "اكتب رمز الكوكب" in await _say(env, ALI, "متجر الكوكب")


async def _give_item(svc, user, item, qty=1):
    async with svc.db.transaction() as conn:
        assert await Z._add(conn, user, item.code, qty, 0)


async def test_bag_sell_give(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.make("crown", ("c", "common"), 0, 0, "epic", 500)
    await _give_item(svc, ALI, it, 3)
    await _say(env, ALI, "حقيبتي")
    assert it.name in shots[-1].caption and "القوة" in shots[-1].caption
    assert f"it:i:{it.code}:{ALI}" in _data(shots[-1].kb)
    assert "فارغة" in (await _say(env, SARA, "حقيبتي"))
    # بيع بالأمر
    out = await _say(env, ALI, f"بيع غرض {it.code} 2")
    assert "بعت" in out and await Z.have(svc, ALI, it.code) == 1
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == it.sell_price * 2
    assert "غير" in await _say(env, ALI, f"بيع غرض {it.code} 5")
    assert "اكتب رمز" in await _say(env, ALI, "بيع غرض")
    # إهداء بالرد
    assert "رد على الشخص" in await _say(env, ALI, f"اهداء غرض {it.code}")
    out = await _say(env, ALI, f"اهداء غرض {it.code}", reply_to=SARA)
    assert "أهدى" in out and await Z.have(svc, SARA, it.code) == 1 and await Z.have(svc, ALI, it.code) == 0
    # أزرار البيع لصاحب الحقيبة بس
    assert "مو حقيبتك" in (await _press(env, ALI, f"it:s:{it.code}:{SARA}"))[-1]
    alerts = await _press(env, SARA, f"it:s:{it.code}:{SARA}")
    assert "بعت" in alerts[0] and "فارغة" in alerts[-1] and await Z.have(svc, SARA, it.code) == 0
    await _books_ok(svc, ALI)
    await _books_ok(svc, SARA)


async def test_chest_open(env, shots):
    svc = env[0]
    await _setup(env)
    chest = I.make("chest", ("c", "common"), 0, 0, "rare", 500)
    await _give_item(svc, ALI, chest)
    assert "مو صندوق" in await _say(env, ALI, f"فتح صندوق {I.make('ring', ('c', 'common'), 0, 0, 'rare', 1).code}")
    await _say(env, ALI, f"فتح صندوق {chest.code}")
    assert "فتح" in shots[-1].caption and await Z.have(svc, ALI, chest.code) == 0
    rows = await Z.bag(svc, ALI)
    assert len(rows) == 1 and rows[0][0].type != "chest" and rows[0][0].rarity in ("rare", "epic")
    assert "غير" in await _say(env, ALI, f"فتح صندوق {chest.code}")


def test_chest_roll_rarity():
    chest = I.make("chest", ("c", "common"), 0, 0, "legendary", 1)
    got = {Z._open_roll(chest, str(i)).rarity for i in range(300)}
    assert got == {"legendary", "mythic"}
    top = I.make("chest", ("c", "common"), 0, 0, "mythic", 1)
    assert {Z._open_roll(top, str(i)).rarity for i in range(100)} == {"mythic"}


async def test_daily_gift_once(env, shots):
    svc = env[0]
    await _setup(env)
    await _say(env, ALI, "هدية التاجر")
    assert "التاجر أهدى" in shots[-1].caption and len(await Z.bag(svc, ALI)) == 1
    assert "ترجع بعد" in await _say(env, ALI, "هدية التاجر")
    assert "ترجع بعد" in (await _press(env, ALI, "it:g:0:0"))[-1]
    assert len(await Z.bag(svc, ALI)) == 1


async def test_power_and_top(env, shots):
    svc = env[0]
    await _setup(env)
    await svc.users.upsert(ALI, "Ali", None, None, False)
    strong = I.make("sword", ("c", "common"), 0, 0, "mythic", 1023)
    await _give_item(svc, ALI, strong)
    out = await _say(env, ALI, "قوتي")
    assert str(strong.power) in out and "#1" in out
    assert "ما عنده أغراض" in await _say(env, SARA, "قوتي")
    await _say(env, ALI, "توب القوة")
    assert "الـمُـسَـافِـرِيـن" in env[1].sent[-1] and str(strong.power) in env[1].sent[-1]


async def test_guide_and_card(env, shots):
    await _setup(env)
    out = await _say(env, ALI, "دليل الاغراض")
    assert "مليون" in out and "خالد" in out and "أسلحة" in out
    it = I.signature(2, 1250, 1)
    await _say(env, ALI, f"غرض {it.code}")
    assert it.name in shots[-1].caption and it.code in shots[-1].caption
    assert "ما لگيت" in await _say(env, ALI, "غرض Q12")


async def test_bag_full_blocks(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.make("herb", ("c", "common"), 0, 0, "common", 1)
    await _give_item(svc, ALI, it, Z.MAX_QTY)
    async with svc.db.transaction() as conn:
        assert not await Z._add(conn, ALI, it.code, 1, 0)


async def test_reset_clears_bag(env, shots):
    svc = env[0]
    from zhoo.systems import devgive
    await _setup(env)
    await _give_item(svc, ALI, I.make("herb", ("c", "common"), 0, 0, "common", 1))
    await devgive.reset(svc, ALI, 1)
    assert not await Z.bag(svc, ALI)


def test_planet_card_and_dims_have_shop_buttons():
    p = space.U.planet(2, 1250)
    kb = space.planet_keyboard(p, None, 100)
    assert "it:v:p.2-1250:all" in _data(kb)


# ── البيع: فوري أو بسعر أعلى ⏳ ──
def test_sell_tiers_never_beat_buying():
    for t in I.TYPE_KEYS:
        for r in B.RARITY_ORDER:
            it = I.make(t, ("c", "common"), 0, 0, r, 1023)
            cheapest_buy = Z.perks.apply(it.price, 10)               # أعلى خصم ممكن
            best_sell = Z.tier_price(it, "slow") + it.price * Z.BONUS_PCT // 100
            assert Z.tier_price(it, "now") < Z.tier_price(it, "wait") < Z.tier_price(it, "slow")
            assert best_sell < cheapest_buy


async def test_sell_later_waits_then_pays(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.make("crown", ("c", "common"), 0, 0, "epic", 500)
    await _give_item(svc, ALI, it, 3)
    out = await _say(env, ALI, f"بيع غرض {it.code} 2 بصبر")
    assert "عرضت" in out and await Z.have(svc, ALI, it.code) == 1
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 0
    total = Z.tier_price(it, "slow") * 2
    assert (await market.net_worth(svc, GROUP, ALI))["items"] == total + it.sell_price   # المعروض ينحسب
    assert await Z.settle_sales(svc) == []                                   # بعده ما خلص
    done = await Z.settle_sales(svc, at=Z.now() + 1801)
    assert len(done) == 1
    got = (await svc.economy.wallet(GLOBAL, ALI))["balance"]
    assert got in (total, total + it.price * Z.BONUS_PCT // 100 * 2)
    assert not await Z.pending(svc, ALI)
    await _books_ok(svc, ALI)


async def test_sell_later_buttons_and_cancel(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.make("ring", ("c", "common"), 0, 0, "rare", 300)
    await _give_item(svc, ALI, it, 2)
    await _say(env, ALI, f"غرض {it.code}")
    data = _data(shots[-1].kb)
    assert f"it:m:{it.code}:{ALI}" in data and f"it:l:{it.code}:{ALI}" in data and f"it:s:{it.code}:{ALI}" in data
    assert "البيع" in shots[-1].caption and "فوري" in shots[-1].caption
    assert "مو حقيبتك" in (await _press(env, SARA, f"it:m:{it.code}:{ALI}"))[-1]
    alerts = await _press(env, ALI, f"it:m:{it.code}:{ALI}")
    assert "عرضت" in alerts[0] and await Z.have(svc, ALI, it.code) == 1
    sale = (await Z.pending(svc, ALI))[0]
    assert sale["tier"] == "wait" and sale["total"] == Z.tier_price(it, "wait")
    await _say(env, ALI, "مبيعاتي")
    assert f"it:c:{sale['id']}:{ALI}" in _data(env[1].last_kw["reply_markup"])
    assert "مو حقيبتك" in (await _press(env, SARA, f"it:c:{sale['id']}:{ALI}"))[-1]
    alerts = await _press(env, ALI, f"it:c:{sale['id']}:{ALI}")
    assert "انلغى" in alerts[0] and await Z.have(svc, ALI, it.code) == 2
    assert "خلصت" in (await _press(env, ALI, f"it:c:{sale['id']}:{ALI}"))[0]
    assert await Z.settle_sales(svc, at=Z.now() + 10_000) == []
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 0


async def test_pending_limit(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.make("herb", ("c", "common"), 0, 0, "common", 1)
    await _give_item(svc, ALI, it, 20)
    for _ in range(Z.MAX_PENDING):
        assert (await Z.sell_later(svc, ALI, it, 1, "wait"))[0] == "ok"
    assert (await Z.sell_later(svc, ALI, it, 1, "wait"))[0] == "busy"
    assert "بالانتظار" in await _say(env, ALI, f"بيع غرض {it.code} بتأني")
    assert await Z.have(svc, ALI, it.code) == 20 - Z.MAX_PENDING


async def test_bag_filter_tabs_and_quick_sell(env, shots):
    svc = env[0]
    await _setup(env)
    c1 = I.make("herb", ("c", "common"), 0, 0, "common", 100)
    c2 = I.make("sword", ("c", "common"), 1, 1, "common", 200)
    keep = I.make("crown", ("c", "common"), 0, 0, "legendary", 200)
    for it, q in ((c1, 3), (c2, 1), (keep, 1)):
        await _give_item(svc, ALI, it, q)
    await _say(env, ALI, "حقيبتي")
    data = _data(shots[-1].kb)
    assert f"it:B:{ALI}:1.weapon" in data and f"it:K:{ALI}:common" in data
    await _press(env, ALI, f"it:B:{ALI}:1.weapon")
    assert c2.name in shots[-1].caption and c1.name not in shots[-1].caption
    assert "مو حقيبتك" in (await _press(env, SARA, f"it:Y:{ALI}:common"))[-1]
    alerts = await _press(env, ALI, f"it:K:{ALI}:common")
    assert "متأكد" in alerts[-1]
    await _press(env, ALI, f"it:Y:{ALI}:common")
    want = Z.tier_price(c1, "now") * 3 + Z.tier_price(c2, "now")
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == want
    assert [i for i, _ in await Z.bag(svc, ALI)] == [keep]
    await _books_ok(svc, ALI)


def test_sell_args_any_order():
    it = I.make("herb", ("c", "common"), 0, 0, "common", 1)
    assert Z._sell_args([it.code]) == (it, 1, "now")
    assert Z._sell_args([it.code, "بتأني", "3"]) == (it, 3, "wait")
    assert Z._sell_args([it.code, "الكل", "بصبر"]) == (it, -1, "slow")
    assert Z._sell_args([it.code, "شي"])[1] is None


async def test_sales_job_notifies_in_chat(env, shots):
    svc, bot, ctx = env
    await _setup(env)
    it = I.make("ring", ("c", "common"), 0, 0, "rare", 300)
    await _give_item(svc, ALI, it)
    await Z.sell_later(svc, ALI, it, 1, "wait", GROUP, None)
    await svc.db.execute("UPDATE item_sales SET ready_at = 0")
    await Z.sales_job(ctx)
    assert "انباع غرضك" in bot.sent[-1] and not await Z.pending(svc, ALI)
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] >= Z.tier_price(it, "wait")

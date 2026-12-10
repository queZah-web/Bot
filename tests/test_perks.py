"""خصم التقييم (بدون ربح مضمون) وتخطي الانتظار بالفلوس."""
import pytest

from zhoo.core import universe as U
from zhoo.systems import bank, market, perks, space
from zhoo.systems import arcade as G
from zhoo.database.db import now
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401
from tests.test_playroom import _q, _say, _setup


async def _rate(svc, target, scores):
    for i, sc in enumerate(scores):
        await svc.db.execute("INSERT INTO morals (target_id, rater_id, score, trait, updated_at) VALUES (?, ?, ?, NULL, 1)",
                             (target, 7000 + i, sc))


async def _ready(env, cash=0):
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    await svc.users.upsert(ALI, "Ali", None, None, False)
    if cash:
        await svc.economy.change(GROUP, ALI, cash, "test")
    return svc


@pytest.mark.parametrize("scores,pct", [
    ([], 0), ([5, 5], 0), ([4, 4, 4], 3), ([5, 5, 4, 4, 5], 5), ([5] * 10, 8), ([5] * 8 + [3, 3], 5), ([2, 2, 2], 0),
])
async def test_tiers(env, scores, pct):
    svc = await _ready(env)
    await _rate(svc, ALI, scores)
    assert (await perks.tier(svc, ALI))[0] == pct


def test_discount_never_beats_resale():
    """الخصم بالسوق لازم أقل من فرق البيع، حتى الشراء والبيع فوراً ما يصير ربح."""
    assert max(t[2] for t in perks.TIERS) < (1 - market.SELL_RATE) * 100
    assert perks.apply(1000, 8) == 920 and perks.apply(1000, 0) == 1000


async def test_skip_work_pays_and_clears(env):
    svc = await _ready(env, cash=5000)
    await svc.db.execute("INSERT INTO jobs (user_id, job, works, earned, updated_at) VALUES (?, 'baker', 0, 0, 1)", (ALI,))
    await _say(env, ALI, "اشتغل")
    cash = (await svc.economy.wallet(GROUP, ALI))["balance"]
    out = await _say(env, ALI, "اشتغل")
    assert "بعد" in out
    left = await perks.wait_of(svc, GROUP, ALI, "work")
    cost = perks.skip_cost("work", left)
    assert cost >= 30 * 59                                     # التخطي أغلى من اللي تكسبه بنفس الوقت
    out = await _say(env, ALI, "تخطي الدوام")
    assert "تخطى" in out
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == cash - cost
    assert await perks.wait_of(svc, GROUP, ALI, "work") == 0
    assert "الراتب" in await _say(env, ALI, "اشتغل")
    assert "على الدوام" in await _say(env, ALI, "تخطي الدوام") or "ما عندك" in await _say(env, ALI, "تخطي")


async def test_skip_not_enough_money_changes_nothing(env):
    svc = await _ready(env, cash=10)
    await bank.set_wait(svc, GROUP, ALI, "treasure", 3 * 3600)
    out = await _say(env, ALI, "تخطي الكنز")
    assert "10" in out
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == 10
    assert await perks.wait_of(svc, GROUP, ALI, "treasure") > 3 * 3600 - 5


async def test_skip_list_and_button_owner_only(env):
    svc = await _ready(env, cash=10_000)
    await bank.set_wait(svc, GROUP, ALI, "tip", 600)
    await bank.set_wait(svc, GROUP, ALI, "wheel", 3600)
    out = await _say(env, ALI, "تخطي")
    assert "البخشيش" in out and "عجلة الحظ" in out
    alerts, sent = [], []

    async def reply_text(t, **k):
        sent.append(t)

    async def edit_reply_markup(**k):
        return None
    from types import SimpleNamespace
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), reply_text=reply_text, edit_reply_markup=edit_reply_markup)
    await perks.on_skip_button(_q(SARA, alerts), msg, svc, "tip", str(ALI))
    assert alerts[-1] == perks.T.SKIP_NOT_YOURS
    await perks.on_skip_button(_q(ALI, alerts), msg, svc, "tip", str(ALI))
    assert await perks.wait_of(svc, GROUP, ALI, "tip") == 0 and sent
    await perks.on_skip_button(_q(ALI, alerts), msg, svc, "tip", str(ALI))
    assert "ما عندك انتظار" in alerts[-1]


async def test_skip_travel(env):
    svc = await _ready(env, cash=10_000)
    await svc.db.execute("INSERT INTO dim_state (chat_id, user_id, dim, arrive_at, cap, event, dest) "
                         "VALUES (0, ?, 'earth', ?, 10, NULL, 'mirror')", (ALI, now() + 600))
    assert "تخطى" in await _say(env, ALI, "تخطي السفر")
    assert await perks.wait_of(svc, GROUP, ALI, "travel") == 0


async def test_discount_on_planet_and_hold_rule(env):
    svc = await _ready(env, cash=10_000_000)
    await _rate(svc, ALI, [5] * 10)
    p = next(U.planet(1, i) for i in range(1, 500) if U.planet(1, i).rarity == "common")
    full = U.buy_price(p)[0]
    out = await _say(env, ALI, f"شراء كوكب {p.code}")
    assert "وفّرت" in out and "8%" in out
    paid = await svc.db.fetchval("SELECT paid FROM space_planets WHERE owner_id = ?", (ALI,))
    assert paid == perks.apply(full, 8)
    before = (await svc.economy.wallet(GROUP, ALI))["balance"]
    result, got = await space.sell(svc, GROUP, ALI, p)
    assert result == "ok" and got <= paid                      # بيع فوري ما يطلع بربح
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == before + got


async def test_discount_on_market_and_shield(env):
    svc = await _ready(env, cash=1_000_000)
    await _rate(svc, ALI, [5, 5, 4, 5, 5])
    item = market.ITEM_MAP["ring"] if "ring" in market.ITEM_MAP else next(iter(market.ITEM_MAP.values()))
    before = (await svc.economy.wallet(GROUP, ALI))["balance"]
    result, bal = await market.buy(svc, GROUP, ALI, item, 1)
    assert result == "ok" and before - bal == perks.apply(market.price(item), 5)


async def test_my_discount_card(env):
    svc = await _ready(env)
    out = await _say(env, ALI, "خصمي")
    assert "ماسي" in out and "ما وصلت" in out
    await _rate(svc, ALI, [4, 5, 4])
    assert "3%" in await _say(env, ALI, "خصمي")

"""أدوات المطور للاقتصاد: إعطاء وخصم ذري، كشف الحساب، التوزيع، والتصفير بتأكيد."""
from types import SimpleNamespace

from telegram import User

from zhoo.core import universe as U
from zhoo.core.scope import GLOBAL
from zhoo.systems import devgive, dims, market, stocks
from tests.test_flow import ALI, CREATOR, DEV, GROUP, SARA, env, say  # noqa: F401


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


async def _books_ok(svc, uid):
    w = (await svc.economy.wallet(GLOBAL, uid))["balance"]
    total = await svc.db.fetchval("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE chat_id = 0 AND user_id = ?",
                                  (uid,), default=0)
    assert w == total


async def test_only_developer(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    for who in (ALI, CREATOR):                     # حتى صاحب المجموعة ما يگدر (وأوامر المطور مخفية عن غيره)
        for t in ("اعطاء 5000", "اضافة زهرات 500", "توزيع 100", "تصفير حسابه"):
            out = await _say(env, who, t, reply_to=SARA)
            assert out is None or "رتبة" in out, t
    assert (await svc.economy.wallet(GLOBAL, SARA))["balance"] == 0


async def test_give_everything_at_once(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    p = U.planet(4, 321)
    out = await _say(env, DEV, f"اعطاء 10000 + خاتم 2 + كوكب {p.code} + رماد العنقاء 3 + سهم زهو 5 + خبرة 400 + فوز 7",
                     reply_to=SARA)
    assert "تَـمَّ الإِعْـطَـاء" in out and "10,000" in out
    assert (await svc.economy.wallet(GLOBAL, SARA))["balance"] == 10_000
    assert (await market.holdings(svc, GROUP, SARA))["ring"][0] == 2
    assert (await dims.cargo(svc, GROUP, SARA))["phoenixash"][0] == 3
    assert (await stocks.holdings(svc, GROUP, SARA))["ZHT"] == (5, 5 * stocks.price(stocks.find("ZHT")))
    assert await svc.levels.get(GROUP, SARA) == (400, 7)
    row = await svc.db.fetchone("SELECT owner_id FROM space_planets WHERE chat_id = 0 AND galaxy = ? AND idx = ?",
                                (p.galaxy, p.idx))
    assert row["owner_id"] == SARA
    await _books_ok(svc, SARA)
    # كشف الحساب يطلع كلشي
    st = await _say(env, DEV, "كشف حسابه", reply_to=SARA)
    assert "10,000" in st and p.code in st and "ZHT×5" in st and "💎 هدية من المطوّرة" in st


async def test_take_is_all_or_nothing(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    await _say(env, DEV, "اعطاء 1000 + خاتم 1", reply_to=ALI)
    out = await _say(env, DEV, "خصم 500 + خاتم 3", reply_to=ALI)           # الخاتم ما يكفي
    assert "ما عنده كفاية" in out and "<b>1</b>" in out
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 1000      # حتى الـ500 ما انخصمت
    out = await _say(env, DEV, "خصم 500 + خاتم 1", reply_to=ALI)
    assert "تَـمَّ الـخَـصْـم" in out
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 500
    assert (await market.holdings(svc, GROUP, ALI)).get("ring", (0, 0))[0] == 0
    assert "ما عنده كفاية" in await _say(env, DEV, "خصم خبرة 1", reply_to=ALI)
    await _books_ok(svc, ALI)


async def test_planet_rules(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    p = U.planet(1, 1)
    await _say(env, DEV, f"اعطاء كوكب {p.code}", reply_to=ALI)
    assert "إله صاحب" in await _say(env, DEV, f"اعطاء كوكب {p.code}", reply_to=SARA)
    assert "أصلاً إله" in await _say(env, DEV, f"اعطاء كوكب {p.code}", reply_to=ALI)
    assert "مو إله" in await _say(env, DEV, f"خصم كوكب {p.code}", reply_to=SARA)
    await _say(env, DEV, f"خصم كوكب {p.code}", reply_to=ALI)
    assert "تَـمَّ الإِعْـطَـاء" in await _say(env, DEV, f"اعطاء كوكب {p.code}", reply_to=SARA)


async def test_bad_input(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    for t in ("اعطاء", "اعطاء 0", "اعطاء شي_غلط", "اعطاء خاتم -2"):
        out = await _say(env, DEV, t, reply_to=ALI)
        assert "الإِعْـطَـاء" in out or "بالرد" in out or "@" in out, t
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 0


async def test_split(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    for u in (ALI, SARA, CREATOR):
        await _say(env, u, "هلا")
    out = await _say(env, DEV, "توزيع 250")
    assert "<b>250</b>" in out
    for u in (ALI, SARA, CREATOR):
        assert (await svc.economy.wallet(GLOBAL, u))["balance"] == 250
    assert "اكتب المبلغ" in await _say(env, DEV, "توزيع شي")


async def test_reset_needs_confirmation_by_dev(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await _say(env, DEV, f"اعطاء 9000 + خاتم 2 + خبرة 50 + كوكب {U.planet(2, 2).code}", reply_to=ALI)
    out = await _say(env, DEV, "تصفير حسابه", reply_to=ALI)
    assert "متأكدة" in out and "9,000" in out
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 9000      # بعد ما صار شي

    alerts, edits = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)

    def press(user, action):
        q = SimpleNamespace(from_user=User(user, "U", False), answer=answer)
        msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text)
        return devgive.on_button(q, msg, svc, bot, str(ALI), action)

    await press(CREATOR, "y")
    assert "للمطورة" in alerts[-1] and (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 9000
    await press(DEV, "n")
    assert "انلغى" in edits[-1]
    await press(DEV, "y")
    assert "انصفّر" in edits[-1]
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == 0
    assert await svc.levels.get(GROUP, ALI) == (0, 0)
    assert not await market.holdings(svc, GROUP, ALI)
    assert await svc.db.fetchval("SELECT COUNT(*) FROM space_planets WHERE owner_id = ?", (ALI,)) == 0
    await _books_ok(svc, ALI)

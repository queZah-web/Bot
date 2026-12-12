"""المطورة تعطي نفسها 💎: اعطيني، خصم مني، الأغراض بالرمز، ولوحة الأزرار."""
from types import SimpleNamespace

from telegram import User

from zhoo.core import items as I
from zhoo.core.scope import GLOBAL
from zhoo.systems import bazaar as Z
from zhoo.systems import devgive as D
from tests.test_devgive import _books_ok
from tests.test_flow import ALI, DEV, GROUP, env  # noqa: F401
from tests.test_playroom import _say, _setup


async def _wallet(svc, uid):
    return (await svc.economy.wallet(GLOBAL, uid))["balance"]


async def test_give_myself_and_take(env):
    svc = env[0]
    await _setup(env)
    out = await _say(env, DEV, "اعطيني 50000 + خبرة 500 + فوز 3")
    assert "تم" in out or "الإعطاء" in out or "50,000" in out
    assert await _wallet(svc, DEV) == 50_000
    await _say(env, DEV, "خصم مني 20000")
    assert await _wallet(svc, DEV) == 30_000
    assert "ما عنده كفاية" in await _say(env, DEV, "خصم مني 999999")
    assert await _wallet(svc, DEV) == 30_000
    await _books_ok(svc, DEV)
    assert "اعطيني" in await _say(env, DEV, "اعطيني")


async def test_only_developer(env):
    svc = env[0]
    await _setup(env)
    await _say(env, ALI, "اعطيني 50000")
    await _say(env, ALI, "لوحة المطورة")
    assert await _wallet(svc, ALI) == 0


async def test_give_items_by_code(env):
    svc = env[0]
    await _setup(env)
    odd = I.galaxy_oddities(4)[7]
    await _say(env, DEV, f"اعطيني غرض {odd.code} 2")
    assert await Z.have(svc, DEV, odd.code) == 2
    await _say(env, DEV, f"اعطاء غرض {odd.code}", reply_to=ALI)
    assert await Z.have(svc, ALI, odd.code) == 1
    await _say(env, DEV, f"خصم غرض {odd.code} 1", reply_to=ALI)
    assert await Z.have(svc, ALI, odd.code) == 0
    assert "ما عنده كفاية" in await _say(env, DEV, f"خصم غرض {odd.code} 1", reply_to=ALI)
    assert D.parse_one("غرض ZZZZ!!") is None


async def _press(env, user, action):
    svc, bot, _ = env
    alerts, edits = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    q = SimpleNamespace(from_user=User(user, f"U{user}", False), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text)
    await D.on_button(q, msg, svc, bot, str(user), action)
    return alerts, edits


async def test_panel_buttons(env):
    svc = env[0]
    await _setup(env)
    out = await _say(env, DEV, "لوحة المطورة")
    assert "لوحة" in out or "الكاش" in out
    _, edits = await _press(env, DEV, "c2")
    assert await _wallet(svc, DEV) == 1_000_000 and "وصلج" in edits[-1] and "1,000,000" in edits[-1]
    await _press(env, DEV, "x")
    await _press(env, DEV, "w")
    await _press(env, DEV, "i")
    await _press(env, DEV, "o")
    await _press(env, DEV, "p")
    assert len(await Z.bag(svc, DEV)) == 2
    assert await svc.db.fetchval("SELECT COUNT(*) FROM space_planets WHERE owner_id = ?", (DEV,)) == 1
    _, edits = await _press(env, DEV, "r")
    assert "الكواكب: <b>1</b>" in edits[-1]
    alerts, _ = await _press(env, ALI, "c4")
    assert alerts and await _wallet(svc, ALI) == 0
    await _books_ok(svc, DEV)

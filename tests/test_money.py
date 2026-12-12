"""الفلوس والعملة 💱: كتابة الأرقام بالحروف، تغيير العملة (للمطورة بس)، وما أحد يعطي إلا من فلوسه."""
import pytest

from zhoo.core import currency as C
from zhoo.core.safebot import clean
from zhoo.core.scope import GLOBAL
from tests.test_devgive import _books_ok
from tests.test_flow import ALI, DEV, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


@pytest.fixture(autouse=True)
def _reset():
    C.set_current(None)
    yield
    C.set_current(None)


async def _wallet(svc, uid):
    return (await svc.economy.wallet(GLOBAL, uid))["balance"]


@pytest.mark.parametrize("n,w", [
    (0, "صفر"), (1, "واحد"), (11, "أحد عشر"), (21, "واحد وعشرون"), (100, "مئة"), (200, "مئتان"),
    (1000, "ألف"), (2000, "ألفان"), (3000, "ثلاثة آلاف"), (11000, "أحد عشر ألف"),
    (1_000_000, "مليون"), (2_000_000, "مليونان"),
    (1_700_474, "مليون وسبعمئة ألف وأربعمئة وأربعة وسبعون"),
])
def test_words(n, w):
    assert C.words(n) == w


def test_apply_and_noun():
    C.set_current("iqd")
    assert clean("<b>10,000</b> 🌸") == "<b>10,000</b> IQD"
    assert clean("شكراً 🌸") == "شكراً 🌸"
    assert "دنانير" in C.amount_words(5) and "دينار" in C.amount_words(15)
    C.set_current("usd")
    assert clean("وصلك 1,200 🌸") == "وصلك 1,200 $"
    assert clean("عندك 50 زهرة") == "عندك 50 $"
    C.set_current("flower")
    assert clean("1,200 🌸") == "1,200 🌸"
    assert C.find("دينار عراقي").key == "iqd" and C.find("الدولار").key == "usd"
    assert C.find("زهرات").key == "flower" and C.find("يورو") is None


async def test_money_words_and_number(env):
    svc = env[0]
    await _setup(env)
    await svc.economy.change(GLOBAL, ALI, 1_700_474, "test", None)
    out = await _say(env, ALI, "احسب فلوسي")
    assert "1,700,474" in out and "مليون وسبعمئة ألف وأربعمئة وأربعة وسبعون" in out
    assert "سبعون" in await _say(env, SARA, "احسب الرقم 70")
    assert "رقم صحيح" in await _say(env, SARA, "احسب الرقم ابد")


async def test_currency_dev_only(env):
    svc = env[0]
    await _setup(env)
    await _say(env, ALI, "تغيير العملة الى دولار")
    assert C.current().key == "flower"
    out = await _say(env, DEV, "تغيير العملة الى دينار عراقي")
    assert C.current().key == "iqd" and "IQD" in out
    assert svc.bot_settings.get("currency") == "iqd"
    assert "IQD" in await _say(env, ALI, "العملة")
    assert "تغيير العملة الى" in await _say(env, DEV, "تغيير العملة الى يورو")
    await _say(env, DEV, "تغيير العملة الى زهرات")
    assert C.current().key == "flower"


async def test_transfer_huge_says_not_enough(env):
    svc = env[0]
    await _setup(env)
    await svc.economy.change(GLOBAL, ALI, 5_000, "test", None)
    out = await _say(env, ALI, "تحويل 1000000000000", reply_to=SARA)
    assert "5,000" in out
    assert await _wallet(svc, ALI) == 5_000 and await _wallet(svc, SARA) == 0


async def test_gift_count_and_not_enough(env):
    svc = env[0]
    await _setup(env)
    await svc.economy.change(GLOBAL, ALI, 1_000, "test", None)
    out = await _say(env, ALI, "اهداء 1000000000000 تاج", reply_to=SARA)
    assert "1,000" in out
    assert await _wallet(svc, ALI) == 1_000
    await _say(env, ALI, "هدية وردة 5", reply_to=SARA)
    assert await _wallet(svc, ALI) == 750
    rows = await svc.db.fetchall("SELECT COUNT(*) AS n FROM gifts WHERE to_id = ?", (SARA,))
    assert rows[0]["n"] == 5
    await _books_ok(svc, ALI)

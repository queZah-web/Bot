"""اتحاد المجموعات (نشر الحظر وفكه بأمان)، الهدايا، قفل الإعلانات، ومركز الترتيبات."""
from types import SimpleNamespace

import pytest
from telegram import Chat, Message, User

from zhoo.core import guards
from zhoo.core.ranks import Rank
from zhoo.systems import federation, gifts
from tests.test_flow import ALI, CREATOR, GROUP, SARA, _mid, env, say  # noqa: F401

GROUP2 = GROUP - 7


async def _setup(env):
    svc = env[0]
    await svc.groups.upsert(GROUP, "الأولى", None)
    await svc.groups.upsert(GROUP2, "الثانية", None)
    for uid in (ALI, SARA):
        await svc.users.upsert(uid, f"U{uid}", None, None, False)


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


# ── الاتحاد ──
async def test_federation_spreads_ban_and_unban(env):
    svc, bot, _ = env
    await _setup(env)
    svc.audit.listeners.append(lambda *a: federation.on_audit(bot, svc, *a))
    out = await _say(env, CREATOR, "انشاء اتحاد مجموعاتي")
    assert "تَـمَّ إِنْـشَـاء" in out
    code = (await federation.fed_of(svc, GROUP))["id"]
    await svc.db.execute("INSERT INTO federation_chats (chat_id, fed_id, joined_at) VALUES (?, ?, 1)", (GROUP2, code))
    bot.calls.clear()
    await _say(env, CREATOR, "حظر", reply_to=ALI)
    await svc.audit.drain()
    assert ("ban", ALI, None) in [(c[0], c[1], c[2]) for c in bot.calls if c[0] == "ban"]
    assert await svc.punishments.is_active(GROUP2, ALI, "ban")
    await _say(env, CREATOR, "الغاء الحظر", reply_to=ALI)
    await svc.audit.drain()
    assert not await svc.punishments.is_active(GROUP2, ALI, "ban")
    assert "الثانية" in await _say(env, CREATOR, "الاتحاد") and code in await _say(env, CREATOR, "الاتحاد")


async def test_federation_spares_admins_of_other_group(env, monkeypatch):
    svc, bot, _ = env
    await _setup(env)
    await svc.db.execute("INSERT INTO federations (id, name, owner_id, created_at) VALUES ('f1', 'x', ?, 1)", (CREATOR,))
    for c in (GROUP, GROUP2):
        await svc.db.execute("INSERT INTO federation_chats (chat_id, fed_id, joined_at) VALUES (?, 'f1', 1)", (c,))
    await svc.members.set_rank(GROUP2, SARA, Rank.ADMIN, CREATOR)
    await federation.on_audit(bot, svc, "ban", GROUP, CREATOR, SARA, {})
    assert not await svc.punishments.is_active(GROUP2, SARA, "ban")


async def test_federation_join_needs_owner(env):
    svc, bot, _ = env
    await _setup(env)
    await svc.db.execute("INSERT INTO federations (id, name, owner_id, created_at) VALUES ('abcd1234', 'x', ?, 1)",
                         (SARA,))
    assert "صاحب الاتحاد" in await _say(env, CREATOR, "انضمام اتحاد abcd1234")
    assert "ما لگيت" in await _say(env, CREATOR, "انضمام اتحاد zzzz")
    assert "مو باتحاد" in await _say(env, CREATOR, "مغادرة الاتحاد")


# ── الهدايا ──
def test_gift_parse():
    g, note = gifts.parse("دبدوب كل عام وانت بخير")
    assert g.key == "teddy" and note == "كل عام وانت بخير"
    assert gifts.parse("خاتم الماس")[0].key == "ring"
    assert gifts.parse("باقة ورد")[0].key == "bouquet"
    assert gifts.parse("شي غريب")[0] is None


async def test_gift_flow(env):
    svc, bot, _ = env
    await _setup(env)
    await svc.economy.change(GROUP, ALI, 1000, "admin_give")
    out = await _say(env, ALI, "هدية دبدوب تستاهل", reply_to=SARA)
    assert "أهدى" in out and "🧸" in out and "تستاهل" in out
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == 800
    assert "ما يكفي" in await _say(env, ALI, "هدية تاج", reply_to=SARA)
    assert "لعضو ثاني" in await _say(env, ALI, "هدية وردة", reply_to=ALI)
    box = await _say(env, ALI, "هداياه", reply_to=SARA)
    assert "🧸×1" in box and "200" in box
    assert "🥇" in await _say(env, ALI, "توب الهدايا")
    assert "الـهَـدَايَـا" in await _say(env, ALI, "الهدايا")


# ── الإعلانات ──
def _msg(text):
    return Message(next(_mid), None, Chat(GROUP, Chat.SUPERGROUP), from_user=User(ALI, "A", False), text=text)


@pytest.mark.parametrize("text", [
    "ربح يومي مضمون 100 دولار ادخل هسه", "زيادة متابعين حقيقيين بأرخص الأسعار",
    "للتواصل خاص 07801234567 عروض حلوة", "استثمار مضمون وسحب فوري",
])
def test_ads_detected(text):
    assert guards.is_ad(_msg(text))


@pytest.mark.parametrize("text", [
    "شلونكم يا جماعة الخير", "للتواصل خاص ويا الإدارة اكتبوا بالمجموعة", "ربحت باللعبة اليوم 😄",
    "عندي سؤال عن الاستثمار بالبورصة مال زهو", "رقمي القديم ضاع",
])
def test_normal_messages_not_ads(text):
    assert not guards.is_ad(_msg(text))


async def test_ads_lock(env):
    svc, bot, _ = env
    await _setup(env)
    await _say(env, CREATOR, "قفل الاعلانات")
    bot.calls.clear()
    await _say(env, ALI, "ربح يومي مضمون ادخلوا هسه")
    assert any(c[0] == "delete" for c in bot.calls)


async def test_boards_hub(env):
    await _setup(env)
    out = await _say(env, ALI, "الترتيبات")
    assert "『 الثروة 』" in out and "<code>توب الهدايا</code>" in out


def test_hub_commands_exist():
    import re
    from zhoo.core import texts as T
    from zhoo.core.commands import registry
    names = re.findall(r"<code>([^<]+)</code>", T.BOARDS_HUB)
    assert names and not [n for n in names if registry.parse(n) is None]

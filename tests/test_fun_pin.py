"""صراحة، لو خيروك بالتصويت، حكمة، نجم اليوم، التثبيت، والأسماء الجديدة + فحص تكرار رموز الأزرار."""
import collections
import re
from types import SimpleNamespace

from telegram import User

from zhoo.core.ranks import Rank
from zhoo.data import fun_bank as F
from zhoo.systems import fun
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401


async def _setup(env):
    await env[0].groups.upsert(GROUP, "g", None)


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


def test_callback_prefixes_routed_once():
    src = open("zhoo/handlers/callbacks.py", encoding="utf-8").read()
    kinds = re.findall(r'kind == "([a-z]+)"', src)
    dup = [k for k, n in collections.Counter(kinds).items() if n > 1]
    assert dup == []


def test_content_clean():
    from zhoo.core.swear import detector
    texts = F.HONESTY + F.WISDOM + [x for p in F.WOULD_YOU for x in p]
    assert not [t for t in texts if detector.find(t)]
    assert len(set(F.HONESTY)) == len(F.HONESTY) and len(set(F.WOULD_YOU)) == len(F.WOULD_YOU)


async def test_honesty_wisdom_no_repeat(env):
    await _setup(env)
    a = await _say(env, ALI, "صراحة")
    b = await _say(env, ALI, "صراحة")
    assert "صَـرَاحَـة" in a and a != b
    assert "حِـكْـمَـة" in await _say(env, ALI, "حكمة")


async def test_would_you_votes(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "لو خيروك")
    assert "لَـو خَـيَّـرُوك" in out and "0%" in out
    pid = next(b.callback_data for row in bot.last_kw["reply_markup"].inline_keyboard for b in row).split(":")[1]
    edits, alerts = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    msg = SimpleNamespace(edit_text=edit_text)
    for uid, c in ((ALI, "1"), (SARA, "1"), (CREATOR, "2")):
        await fun.on_would_button(SimpleNamespace(from_user=User(uid, "U", False), answer=answer), msg, pid, c)
    assert "67%" in edits[-1] and "33%" in edits[-1] and "<b>3</b>" in edits[-1]
    await fun.on_would_button(SimpleNamespace(from_user=User(ALI, "U", False), answer=answer), msg, pid, "1")
    assert "أصلاً" in alerts[-1]
    await fun.on_would_button(SimpleNamespace(from_user=User(ALI, "U", False), answer=answer), msg, "nope", "1")
    assert "قديم" in alerts[-1]


async def test_star_today(env):
    svc, bot, _ = env
    await _setup(env)
    assert "ماكو تفاعل" in await _say(env, ALI, "نجم اليوم")
    await svc.levels.add_xp(GROUP, SARA, 50)
    await svc.users.upsert(SARA, "Sara", None, None, False)
    assert "👑" in await _say(env, ALI, "نجم اليوم")


async def test_pin_unpin(env):
    svc, bot, _ = env
    await _setup(env)
    calls = []

    async def pin(chat_id, message_id, disable_notification=None, **kw):
        calls.append(("pin", message_id, disable_notification))

    async def unpin(chat_id, message_id=None, **kw):
        calls.append(("unpin", message_id))

    async def unpin_all(chat_id, **kw):
        calls.append(("unpin_all",))
    bot.pin_chat_message, bot.unpin_chat_message, bot.unpin_all_chat_messages = pin, unpin, unpin_all

    async def rights(b, chat_id):
        return SimpleNamespace(can_pin_messages=True, can_restrict_members=True, can_delete_messages=True)
    svc.perms.bot_rights = rights
    assert "بالرد" in await _say(env, CREATOR, "تثبيت")
    assert "تم التثبيت" in await _say(env, CREATOR, "تثبيت", reply_to=ALI)
    assert calls[-1][0] == "pin" and calls[-1][2] is False
    await _say(env, CREATOR, "تثبيت بصمت", reply_to=ALI)
    assert calls[-1][2] is True
    assert "انشال" in await _say(env, CREATOR, "الغاء التثبيت")
    assert "انشالت كل" in await _say(env, CREATOR, "الغاء تثبيت الكل")
    assert "رتبة" in await _say(env, ALI, "تثبيت", reply_to=SARA)


async def test_new_aliases(env):
    svc, bot, _ = env
    await _setup(env)
    assert str(ALI) in await _say(env, ALI, "معلومات العضو")
    assert await _say(env, ALI, "المتصدرين") is not None
    await _say(env, CREATOR, "تفعيل الثنائيات")
    assert await _say(env, ALI, "زواج", reply_to=SARA) is not None
    assert await _say(env, ALI, "طلاق") is not None

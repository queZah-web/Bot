"""الأقفال الجديدة (القنوات، الأرقام، اللغات الغريبة، الإيموجي، المخفي، النرد، القصص، الأسماء المسيئة)،
«حماية مجموعتي»، ولوحة «الحالة»."""
import pytest
from telegram import Chat, Message, MessageEntity, Update, User

from zhoo.core import guards
from zhoo.handlers import router
from zhoo.systems import locks, protect, protection, shield
from tests.test_flow import ALI, CREATOR, GROUP, SARA, _mid, env, say  # noqa: F401

CHAT = Chat(GROUP, Chat.SUPERGROUP, title="g")


async def _setup(env):
    await env[0].groups.upsert(GROUP, "g", None)


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


@pytest.mark.parametrize("text,phone", [
    ("رقمي 07801234567", True), ("اتصل +9647712345678", True), ("00447911123456 واتساب", True),
    ("ايدي 8864617026", False), ("سعرها 1500000 زهرة", False), ("2026-12-09", False), ("07 الصبح", False),
])
def test_phone_detection(text, phone):
    assert guards.has_phone(text) is phone


@pytest.mark.parametrize("text,foreign", [
    ("Привет друзья", True), ("免费赚钱 点击", True), ("هلا بيكم hello", False), ("سلاو چۆنی", False),
])
def test_foreign(text, foreign):
    assert guards.has_foreign(text) is foreign


def test_emoji_spam():
    assert guards.is_emoji_spam("😂" * 16)
    assert guards.is_emoji_spam("🔥🔥🔥🔥🔥🔥🔥🔥🔥")
    assert not guards.is_emoji_spam("هلا 😂😂 شلونكم")


@pytest.mark.parametrize("name,bad", [
    ("ربح يومي مضمون", True), ("Join t.me/spamchan", True), ("علي @spamchannel", True),
    ("علي محمد", False), ("Sara ✨", False), ("زهراء 🌸", False),
])
def test_bad_names(name, bad):
    assert guards.bad_name(name) is bad


async def test_numbers_lock(env):
    svc, bot, _ = env
    await _setup(env)
    await _say(env, CREATOR, "قفل الارقام")
    bot.calls.clear()
    await _say(env, ALI, "رقمي 07801234567")
    assert any(c[0] == "delete" for c in bot.calls)
    bot.calls.clear()
    await _say(env, ALI, "ايدي مالتي 8864617026")
    assert not any(c[0] == "delete" for c in bot.calls)


async def test_channel_posts_locked(env):
    svc, bot, ctx = env
    await _setup(env)
    await _say(env, CREATOR, "قفل القنوات")
    channel = Chat(-1009999, Chat.CHANNEL, title="spam")
    msg = Message(next(_mid), None, CHAT, from_user=User(136817688, "Channel", True), sender_chat=channel,
                  text="تعالوا لقناتي")
    msg.set_bot(bot)
    bot.calls.clear()
    await router.on_message(Update(next(_mid), message=msg), ctx)
    assert any(c[0] == "delete" for c in bot.calls)
    # المشرف المخفي (باسم المجموعة نفسها) ما ينمسح
    anon = Message(next(_mid), None, CHAT, from_user=User(1087968824, "Group", True), sender_chat=CHAT, text="هلا")
    anon.set_bot(bot)
    bot.calls.clear()
    await router.on_message(Update(next(_mid), message=anon), ctx)
    assert not any(c[0] == "delete" for c in bot.calls)


async def test_bad_name_kicked_on_join(env):
    svc, bot, ctx = env
    await _setup(env)
    await _say(env, CREATOR, "قفل الاسماء المسيئة")
    spam = User(5550222, "ربح يومي مضمون", False)
    msg = Message(next(_mid), None, CHAT, from_user=spam, new_chat_members=[spam])
    msg.set_bot(bot)
    bot.calls.clear()
    await protect.on_new_members(Update(next(_mid), message=msg), ctx)
    assert [c[0] for c in bot.calls[:2]] == ["ban", "unban"]
    good = User(5550223, "علي", False)
    msg = Message(next(_mid), None, CHAT, from_user=good, new_chat_members=[good])
    msg.set_bot(bot)
    bot.calls.clear()
    await protect.on_new_members(Update(next(_mid), message=msg), ctx)
    assert not [c for c in bot.calls if c[0] == "ban"]


async def test_spoiler_and_emoji_locks(env):
    svc, bot, ctx = env
    await _setup(env)
    await _say(env, CREATOR, "قفل المخفي")
    msg = Message(next(_mid), None, CHAT, from_user=User(ALI, "A", False), text="سر",
                  entities=[MessageEntity("spoiler", 0, 2)])
    msg.set_bot(bot)
    bot.calls.clear()
    await router.on_message(Update(next(_mid), message=msg), ctx)
    assert any(c[0] == "delete" for c in bot.calls)


async def test_shield_on_off_and_status(env):
    svc, bot, _ = env
    await _setup(env)
    assert "رتبة" in await _say(env, ALI, "حماية مجموعتي")
    out = await _say(env, CREATOR, "حماية مجموعتي")
    assert "✅" in out and "الإعلانات" in out and "قفل السب" in out
    for key, mode in protection.LEVELS["strict"].locks.items():
        assert await locks.get_mode(svc, GROUP, key) == mode, key
    assert await svc.group_settings.get(GROUP, "guard_captcha") == "1"
    status = await _say(env, CREATOR, "الحالة")
    assert "🔒 الإعلانات" in status and "✅ قفل السب" in status and len(status) < 4096
    assert "كلشي شغّال من قبل" in await _say(env, CREATOR, "حماية مجموعتي")
    assert "رجعت الحماية مثل ما جانت" in await _say(env, CREATOR, "الغاء حماية مجموعتي")
    assert await locks.get_mode(svc, GROUP, "ads") is None
    assert await svc.group_settings.get(GROUP, "guard_flood") == "1"          # الخفيف يبقى
    assert "▫️" in await _say(env, CREATOR, "الحالة")

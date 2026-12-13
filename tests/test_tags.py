"""الوسوم 🏷: تعديل وسم العضو، الإضافة بالنفس، وقفل وفتح الوسوم من تيليجرام نفسه."""
from telegram import ChatMemberAdministrator, User

from zhoo.core.ranks import Rank
from zhoo.systems import tags as G
from tests.test_flow import ALI, BOT_ID, CREATOR, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


def _grant(bot, tags=True):
    bot.admins[BOT_ID] = ChatMemberAdministrator(
        User(BOT_ID, "Zhoo", True), False, False, True, True, True, True, False, True, True,
        False, False, False, can_manage_tags=tags)


def _tag_calls(bot):
    return [c for c in bot.calls if c[0] == "set_chat_member_tag"]


def test_check_tag():
    assert G.check_tag("نجمة") is None
    assert G.check_tag("") and G.check_tag("ا" * 17)
    assert G.check_tag("نجمة 🌸") and G.check_tag("@abc") and G.check_tag("t.me/x")


async def test_admin_edits_tag_inline_and_by_question(env):
    svc, bot, _ = env
    await _setup(env)
    _grant(bot)
    await svc.members.set_rank(-1001234567890, ALI, Rank.ADMIN, CREATOR)
    out = await _say(env, ALI, "تعديل وسمه نجمة المجموعة", reply_to=SARA)
    assert "نجمة المجموعة" in out and _tag_calls(bot)
    out = await _say(env, ALI, "تعديل وسمه", reply_to=SARA)
    assert "ارسل الوسم" in out
    assert "إيموجي" in await _say(env, ALI, "ملكة 👑")
    out = await _say(env, ALI, "ملكة")
    assert "ملكة" in out and len(_tag_calls(bot)) == 2
    assert "انمسح" in await _say(env, ALI, "مسح وسمه", reply_to=SARA)


async def test_member_cannot_edit_others_or_higher(env):
    svc, bot, _ = env
    await _setup(env)
    _grant(bot)
    await _say(env, SARA, "تعديل وسمه نجمة", reply_to=ALI)
    assert not _tag_calls(bot)
    await svc.members.set_rank(-1001234567890, ALI, Rank.ADMIN, CREATOR)
    await svc.members.set_rank(-1001234567890, SARA, Rank.MANAGER, CREATOR)
    assert "رتبته" in await _say(env, ALI, "تعديل وسمه نجمة", reply_to=SARA)
    assert not _tag_calls(bot)


async def test_self_tag_and_lock(env):
    svc, bot, _ = env
    await _setup(env)
    _grant(bot)
    assert "نجمة" in await _say(env, SARA, "اضف وسم نجمة")
    out = await _say(env, CREATOR, "قفل الوسوم")
    assert "انقفلت" in out
    assert await svc.group_settings.get(-1001234567890, "tags_locked") == "1"
    assert "مقفولة" in await _say(env, SARA, "اضف وسم قمر")
    assert len(_tag_calls(bot)) == 1
    assert "من قبل" in await _say(env, CREATOR, "قفل الوسوم")
    assert "مقفولة" in await _say(env, SARA, "الوسوم")
    assert "انفتحت" in await _say(env, CREATOR, "فتح الوسوم")
    assert "قمر" in await _say(env, SARA, "اضف وسم قمر")


async def test_needs_manage_tags_right(env):
    svc, bot, _ = env
    await _setup(env)
    _grant(bot, tags=False)
    assert "إدارة الوسوم" in await _say(env, SARA, "اضف وسم نجمة")
    assert not _tag_calls(bot)


async def test_other_locks_keep_tag_permission(env):
    svc, bot, _ = env
    await _setup(env)
    from zhoo.systems import locks as L
    assert (await L.expected_permissions(svc, -1001234567890)).can_edit_tag is True
    await _say(env, CREATOR, "قفل الوسوم")
    assert (await L.expected_permissions(svc, -1001234567890)).can_edit_tag is False
    perms = await L._permissions_after(svc, bot, -1001234567890, "chat", None)   # فتح الدردشة
    assert perms.can_edit_tag is False and perms.can_send_messages is True

"""رفع مشرف بتيليجرام (صلاحيات زهو فقط + أسباب الفشل + إعادة المحاولة)، أوامر البوتات الثانية، وأقفال المواضيع."""
from types import SimpleNamespace

from telegram import Chat, ChatMemberAdministrator, Message, Update, User
from telegram.error import BadRequest

from zhoo.handlers import router
from zhoo.systems import botcmds, locks
from tests.test_flow import ALI, BOT_ID, CREATOR, GROUP, SARA, _mid, env, say  # noqa: F401

CHAT = Chat(GROUP, Chat.SUPERGROUP, title="g", is_forum=True)


async def _setup(env):
    await env[0].groups.upsert(GROUP, "g", None)


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


def _bot_rights(bot, **rights):
    base = dict(can_be_edited=False, is_anonymous=False, can_manage_chat=True, can_delete_messages=True,
                can_manage_video_chats=False, can_restrict_members=True, can_promote_members=True,
                can_change_info=False, can_invite_users=True, can_post_stories=False, can_edit_stories=False,
                can_delete_stories=False, can_pin_messages=False)
    base.update(rights)
    bot.admins[BOT_ID] = ChatMemberAdministrator(User(BOT_ID, "Zhoo", True), **base)


# ── رفع مشرف ──
async def test_promote_grants_only_bot_rights(env):
    svc, bot, _ = env
    await _setup(env)
    _bot_rights(bot)                                   # زهو ما عندها «مكالمات» ولا «تثبيت»
    granted = {}

    async def promote(chat_id, user_id, **kw):
        granted.update(kw)
        if kw.get("can_manage_video_chats") or kw.get("can_pin_messages"):
            raise BadRequest("Right_forbidden")       # مثل تيليجرام بالضبط
    bot.promote_chat_member = promote
    out = await _say(env, CREATOR, "رفع مشرف", reply_to=ALI)
    assert "مشرف بتيليجرام" in out and "ما گدرت" not in out
    assert granted.get("can_delete_messages") and "can_pin_messages" not in granted


async def test_promote_explains_missing_right_and_retries(env):
    svc, bot, _ = env
    await _setup(env)
    _bot_rights(bot, can_promote_members=False)
    out = await _say(env, CREATOR, "رفع مشرف", reply_to=ALI)
    assert "إضافة مشرفين" in out
    # انطوها الصلاحية ← نفس الأمر يرفعه بتيليجرام هسه (بدل «هو مشرف أصلاً»)
    _bot_rights(bot)
    svc.perms.invalidate(GROUP)

    async def promote(chat_id, user_id, **kw):
        return True
    bot.promote_chat_member = promote
    out = await _say(env, CREATOR, "رفع مشرف", reply_to=ALI)
    assert "صار مشرف بتيليجرام هسه" in out


# ── أوامر البوتات ──
def test_target_parsing():
    assert botcmds.target_of("/game@GameBot hi", None) == ("gamebot", "game")
    assert botcmds.target_of("/dice", None) == (None, "dice")
    assert botcmds.target_of("هلا", None) is None
    assert botcmds.target_of("/فتح زهو", None) is None
    assert botcmds.target_of("هلا", "InlineBot") == ("inlinebot", None)


async def test_block_and_allow_lists(env):
    svc, bot, _ = env
    await _setup(env)
    assert "🚫" in await _say(env, CREATOR, "مسح اوامر البوت @SpamBot")
    assert await botcmds.should_delete(svc, GROUP, bot.username, "/start@SpamBot", None)
    assert not await botcmds.should_delete(svc, GROUP, bot.username, "/start@GoodBot", None)
    await _say(env, CREATOR, "قفل اوامر البوتات")
    await _say(env, CREATOR, "سماح امر /dice")
    await _say(env, CREATOR, "سماح بوت @GameBot")
    assert await botcmds.should_delete(svc, GROUP, bot.username, "/start@GoodBot", None)
    assert not await botcmds.should_delete(svc, GROUP, bot.username, "/dice@AnyBot", None)
    assert not await botcmds.should_delete(svc, GROUP, bot.username, "/top@GameBot", None)
    assert not await botcmds.should_delete(svc, GROUP, bot.username, f"/help@{bot.username}", None)
    status = await _say(env, CREATOR, "اوامر البوتات")
    assert "@spambot" in status and "/dice" in status and "✅" in status
    assert "بوت" in await _say(env, CREATOR, "مسح اوامر البوت @")


async def test_slash_command_deleted_for_members_only(env):
    svc, bot, ctx = env
    await _setup(env)
    await _say(env, CREATOR, "قفل اوامر البوتات")
    for user, deleted in ((ALI, True), (CREATOR, False)):
        msg = Message(next(_mid), None, Chat(GROUP, Chat.SUPERGROUP), from_user=User(user, "U", False),
                      text="/play@OtherBot")
        msg.set_bot(bot)
        bot.calls.clear()
        await botcmds.on_command(Update(next(_mid), message=msg), ctx)
        assert any(c[0] == "delete" for c in bot.calls) is deleted


# ── أقفال المواضيع ──
def _topic_msg(bot, user, thread, **kw):
    msg = Message(next(_mid), None, CHAT, from_user=User(user, "U", False), message_thread_id=thread,
                  is_topic_message=True, **kw)
    msg.set_bot(bot)
    return msg


async def _send(env, msg):
    svc, bot, ctx = env
    svc.command_limiter._hits.clear()
    svc.flood.reset((GROUP, msg.from_user.id))
    bot.calls.clear()
    bot.sent.clear()
    await router.on_message(Update(next(_mid), message=msg), ctx)
    return bot.sent[-1] if bot.sent else None


async def test_topic_override(env):
    from telegram import PhotoSize
    svc, bot, _ = env
    await _setup(env)
    await _say(env, CREATOR, "قفل الصور بالمسح")                     # كل المجموعة
    out = await _send(env, _topic_msg(bot, CREATOR, 77, text="فتح الصور هنا"))
    assert "بهذا الموضوع" in out
    photo = [PhotoSize("p", "u", 10, 10)]
    await _send(env, _topic_msg(bot, ALI, 77, photo=photo))           # موضوع الصور: مسموح
    assert not any(c[0] == "delete" for c in bot.calls)
    await _send(env, _topic_msg(bot, ALI, 88, photo=photo))           # موضوع ثاني: تنمسح
    assert any(c[0] == "delete" for c in bot.calls)
    out = await _send(env, _topic_msg(bot, CREATOR, 88, text="قفل الروابط هنا"))
    assert "بهذا الموضوع" in out
    assert await locks.mode_in(svc, GROUP, "links", 88) == "delete" and await locks.mode_in(svc, GROUP, "links", 77) is None
    assert "الروابط" in await _send(env, _topic_msg(bot, CREATOR, 88, text="اقفال الموضوع"))
    assert "رجع الموضوع" in await _send(env, _topic_msg(bot, CREATOR, 88, text="مسح اقفال الموضوع"))
    assert await locks.mode_in(svc, GROUP, "links", 88) is None
    assert "داخل الموضوع" in await _say(env, CREATOR, "قفل الصور هنا")  # مو بموضوع

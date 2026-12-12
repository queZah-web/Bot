"""تنبيهات الإدارة 🚪: مغادرة/طرد أصحاب الرتب، وتغيير المشرفين من تيليجرام، توصل للمالكين بالخاص."""
from datetime import datetime
from types import SimpleNamespace

from telegram import Chat, ChatMemberAdministrator, ChatMemberBanned, ChatMemberLeft, ChatMemberMember, User
from telegram.error import Forbidden

from zhoo.core.ranks import Rank
from zhoo.systems import staffwatch as W
from tests.test_flow import ALI, BOT_ID, CREATOR, GROUP, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup

TOMIKO = 8076720380


def _admin(u):
    return ChatMemberAdministrator(u, False, False, True, True, True, True, False, True, True, False, False, False)


def _upd(user, old, new, actor=None, chat=None):
    chat = chat or Chat(GROUP, "supergroup", title="Zyther Smp", username="zyther_smp")
    return SimpleNamespace(chat=chat, from_user=actor or user, date=datetime.now(),
                           old_chat_member=old, new_chat_member=new)


def _tomiko():
    return User(TOMIKO, "Tomiko", False, username="tomiko")


async def test_admin_left_reaches_creator_dm(env):
    svc, bot, _ = env
    await _setup(env)
    u = _tomiko()
    kind = await W.on_member_update(bot, svc, _upd(u, _admin(u), ChatMemberLeft(u)))
    assert kind == "left"
    to, text = bot.dm[-1]
    assert to == CREATOR
    assert "هنالك مشرف غادر قروبك" in text
    assert f'<a href="tg://user?id={TOMIKO}">Tomiko</a>' in text       # الاسم أزرق ويفتح الملف
    assert f"<code>{TOMIKO}</code>" in text and "@tomiko" in text
    assert 'href="https://t.me/zyther_smp"' in text and "Zyther Smp" in text


async def test_zhoo_rank_left_and_owner_gets_it_too(env):
    svc, bot, _ = env
    await _setup(env)
    await svc.members.set_rank(GROUP, SARA, Rank.OWNER, CREATOR)
    await svc.members.set_rank(GROUP, ALI, Rank.MANAGER, CREATOR)
    u = User(ALI, "Ali", False)
    await W.on_member_update(bot, svc, _upd(u, ChatMemberMember(u), ChatMemberLeft(u)))
    got = {to for to, _ in bot.dm}
    assert {CREATOR, SARA} <= got
    assert "هنالك مدير غادر قروبك" in bot.dm[-1][1] and "مدير" in bot.dm[-1][1]


async def test_kicked_shows_actor(env):
    svc, bot, _ = env
    await _setup(env)
    await svc.members.set_rank(GROUP, ALI, Rank.ADMIN, CREATOR)
    u, boss = User(ALI, "Ali", False), User(SARA, "Sara", False)
    kind = await W.on_member_update(bot, svc, _upd(u, ChatMemberMember(u), ChatMemberBanned(u, 0), actor=boss))
    assert kind == "kicked"
    text = bot.dm[-1][1]
    assert "انطرد" in text and f'tg://user?id={SARA}' in text


async def test_plain_member_leaving_is_silent(env):
    svc, bot, _ = env
    await _setup(env)
    u = User(ALI, "Ali", False)
    assert await W.on_member_update(bot, svc, _upd(u, ChatMemberMember(u), ChatMemberLeft(u))) is None
    assert bot.dm == []


async def test_demote_and_promote_from_telegram(env):
    svc, bot, _ = env
    await _setup(env)
    u, boss = _tomiko(), User(SARA, "Sara", False)
    assert await W.on_member_update(bot, svc, _upd(u, _admin(u), ChatMemberMember(u), actor=boss)) == "demoted"
    assert "انشال إشرافه" in bot.dm[-1][1]
    assert await W.on_member_update(bot, svc, _upd(u, ChatMemberMember(u), _admin(u), actor=boss)) == "promoted"
    assert "مشرف جديد" in bot.dm[-1][1]
    zhoo = User(BOT_ID, "Zhoo", True)
    assert await W.on_member_update(bot, svc, _upd(u, ChatMemberMember(u), _admin(u), actor=zhoo)) is None


async def test_toggle_and_fallback_to_group(env, monkeypatch):
    svc, bot, _ = env
    await _setup(env)
    assert "تعطيل" in await _say(env, CREATOR, "تعطيل تنبيه المغادرة")
    u = _tomiko()
    assert await W.on_member_update(bot, svc, _upd(u, _admin(u), ChatMemberLeft(u))) is None
    assert "تفعيل" in await _say(env, CREATOR, "تفعيل تنبيه المغادرة")
    real = bot.send_message

    async def blocked(chat_id, text, **kw):
        if chat_id > 0:
            raise Forbidden("bot can't initiate")
        return await real(chat_id, text, **kw)
    monkeypatch.setattr(bot, "send_message", blocked)
    await W.on_member_update(bot, svc, _upd(u, _admin(u), ChatMemberLeft(u)))
    to, text = bot.dm[-1]
    assert to == GROUP and "خاص زهو" in text
    await _say(env, ALI, "تعطيل تنبيه المغادرة")                      # عضو عادي ما يگدر
    assert await W.enabled(svc, GROUP)


async def test_audit_logged(env):
    svc, bot, _ = env
    await _setup(env)
    u = _tomiko()
    await W.on_member_update(bot, svc, _upd(u, _admin(u), ChatMemberLeft(u)))
    row = await svc.db.fetchone("SELECT action FROM audit_logs WHERE action = 'staff_left'")
    assert row is not None

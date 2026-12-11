"""فك الكتم/التقييد يشيل الشخص من قائمة الاستثناءات (ما ينسخ أقفال المجموعة عليه) + إصلاح القيود العالقة."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from telegram import ChatPermissions
from telegram.constants import ChatMemberStatus

from zhoo.core import moderation as mod
from zhoo.systems import cleanup
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401
from tests.test_native_locks import _setup as _perm_setup


async def test_lift_gives_full_permissions_even_when_photos_locked(env):
    bot = env[1]
    pb = await _perm_setup(env)
    pb.perms = ChatPermissions(can_send_messages=True, can_send_photos=False)     # الصور مقفولة بالمنع
    got = []

    async def restrict(chat_id, user_id, permissions, **kw):
        got.append(permissions)
    bot.restrict_chat_member = restrict
    await mod.lift(bot, GROUP, ALI, "mute")
    assert got[-1] == ChatPermissions.all_permissions()                          # فك كامل = يتبع المجموعة


def _member(status, can_send=True, until=None):
    return SimpleNamespace(status=status, can_send_messages=can_send, until_date=until)


def test_leftover_exception_rules():
    R = ChatMemberStatus.RESTRICTED
    assert cleanup.leftover_exception(_member(R, True, None))                      # عالق
    assert not cleanup.leftover_exception(_member(R, False, None))                 # مكتوم
    later = datetime.now(timezone.utc) + timedelta(hours=1)
    assert not cleanup.leftover_exception(_member(R, True, later))                 # قيد مؤقت مقصود
    assert not cleanup.leftover_exception(_member(ChatMemberStatus.MEMBER))


async def test_fix_command_only_touches_stuck_members(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await bot.get_chat_administrators(GROUP)
    for uid in (ALI, SARA, 9001):
        await svc.users.upsert(uid, f"U{uid}", None, None, False)
        await svc.db.execute("INSERT OR IGNORE INTO group_members (chat_id, user_id, rank, first_seen, last_seen) "
                             "VALUES (?, ?, 0, 1, 1)", (GROUP, uid))
    await svc.punishments.add(GROUP, SARA, "mute", CREATOR, "x", None)            # سارة مكتومة بعقوبة
    states = {ALI: _member(ChatMemberStatus.RESTRICTED, True),                     # علي: استثناء عالق
              SARA: _member(ChatMemberStatus.RESTRICTED, False),
              9001: _member(ChatMemberStatus.MEMBER)}

    async def get_chat_member(chat_id, user_id, **kw):
        if user_id in states:
            return states[user_id]
        return SimpleNamespace(status=ChatMemberStatus.ADMINISTRATOR, can_restrict_members=True,
                               can_delete_messages=True, can_pin_messages=True, can_invite_users=True,
                               can_promote_members=True, can_manage_chat=True, can_change_info=True)
    bot.get_chat_member = get_chat_member
    lifted = []

    async def restrict(chat_id, user_id, permissions, **kw):
        lifted.append(user_id)
    bot.restrict_chat_member = restrict
    env[0].command_limiter._hits.clear()
    out = await say(env, CREATOR, "اصلاح القيود")
    assert lifted == [ALI] and "<b>1</b>" in out

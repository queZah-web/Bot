"""بطاقة المجموعة للمطورة، وقبول طلب انضمامها."""
from types import SimpleNamespace

import pytest
from telegram import Chat, ChatMemberAdministrator, ChatMemberLeft, ChatMemberMember, User
from telegram.error import BadRequest

from zhoo.handlers import membership
from zhoo.systems import devaccess
from tests.test_flow import ALI, BOT_ID, CREATOR, DEV, GROUP, env, make_update, say  # noqa: F401

BOT = User(BOT_ID, "Zhoo", True)
LINK = "https://t.me/+abc"


def admin(invite):
    return ChatMemberAdministrator(BOT, False, False, True, True, True, True, False, True, invite, False, False, False)


@pytest.fixture
def cards(env, monkeypatch):
    bot, out = env[1], SimpleNamespace(sent=[], links=[], approved=[], fail=False)

    async def send_message(chat_id, text, reply_markup=None, **kw):
        url = reply_markup.inline_keyboard[0][0].url if reply_markup else None
        out.sent.append((chat_id, text, url))
        return SimpleNamespace(message_id=1)

    async def create(chat_id, **kw):
        if out.fail:
            raise BadRequest("not enough rights")
        out.links.append(kw)
        return SimpleNamespace(invite_link=LINK)

    async def approve(chat_id, user_id, **kw):
        if out.fail:
            raise BadRequest("not enough rights")
        out.approved.append((chat_id, user_id))

    async def count(chat_id, **kw):
        return 321

    async def get_chat(chat_id, **kw):
        if chat_id != GROUP:
            raise BadRequest("chat not found")
        return Chat(GROUP, Chat.SUPERGROUP, title="قديمة")
    for name, fn in (("send_message", send_message), ("create_chat_invite_link", create), ("get_chat", get_chat),
                     ("approve_chat_join_request", approve), ("get_chat_member_count", count)):
        monkeypatch.setattr(bot, name, fn, raising=False)
    devaccess._announced.clear()
    out.dev = lambda: [s for s in out.sent if s[0] == DEV]
    return out


async def change(env, old, new, username=None):
    chat = Chat(GROUP, Chat.SUPERGROUP, title="سوالف <b>", username=username)
    cmu = SimpleNamespace(chat=chat, from_user=User(CREATOR, "Creator", False), old_chat_member=old, new_chat_member=new)
    await membership.on_my_chat_member(SimpleNamespace(my_chat_member=cmu), env[2])


async def request(env, user_id, kind=Chat.SUPERGROUP):
    req = SimpleNamespace(chat=Chat(GROUP, kind, title="g"), from_user=User(user_id, "X", False))
    await devaccess.on_join_request(SimpleNamespace(chat_join_request=req), env[2])


async def test_private_group_added_as_admin(env, cards):
    await change(env, ChatMemberLeft(BOT), admin(True))
    (_, text, url), = cards.dev()
    assert url == LINK and "321" in text and "خاصة" in text and "&lt;b&gt;" in text
    assert cards.links == [{"name": "Zhoo Dev", "creates_join_request": True}]
    assert any(c == GROUP and "للعلم" in t for c, t, _ in cards.sent)            # المجموعة تعرف


async def test_added_then_promoted(env, cards):
    cards.fail = True
    await change(env, ChatMemberLeft(BOT), ChatMemberMember(BOT))
    assert cards.dev()[0][2] is None and "دعوة المستخدمين" in cards.dev()[0][1]
    cards.fail = False
    await change(env, ChatMemberMember(BOT), admin(False))
    assert len(cards.dev()) == 1
    await change(env, admin(False), admin(True))
    assert len(cards.dev()) == 2 and cards.dev()[1][2] == LINK
    await change(env, admin(True), admin(True))
    assert len(cards.dev()) == 2


async def test_public_group_uses_its_link(env, cards):
    await change(env, ChatMemberLeft(BOT), admin(True), "mygroup")
    assert cards.dev()[0][2] == "https://t.me/mygroup" and cards.links == []


async def test_only_owner_request_is_approved(env, cards):
    for uid in (ALI, CREATOR):
        await request(env, uid)
    await request(env, DEV, Chat.CHANNEL)
    assert cards.approved == [] and cards.sent == []
    await request(env, DEV)
    assert cards.approved == [(GROUP, DEV)]
    assert [c for c, *_ in cards.sent] == [GROUP] and devaccess.announced_recently(GROUP)


async def test_failed_approval_tells_owner(env, cards):
    cards.fail = True
    await request(env, DEV)
    assert len(cards.dev()) == 1 and not devaccess.announced_recently(GROUP)


async def test_enter_command_for_old_groups(env, cards):
    async def dm(uid, text):
        cards.sent.clear()
        from zhoo.handlers import router
        env[0].command_limiter._hits.clear()
        await router.on_message(make_update(env[1], uid, text, chat_type=Chat.PRIVATE), env[2])
        return cards.sent
    assert (await dm(DEV, f"دخول مجموعة {GROUP}"))[-1][2] == LINK
    assert "ما لگيت" in (await dm(DEV, "دخول مجموعة -100999"))[-1][1]
    assert "مجموعاتي" in (await dm(DEV, "دخول مجموعة شي"))[-1][1]
    assert not any(u == LINK for _, _, u in await dm(ALI, f"دخول مجموعة {GROUP}"))


async def test_entry_announced_once(env, cards):
    from telegram import Message, Update
    from zhoo.systems import protect
    dev = User(DEV, "Dev", False)

    async def joined():
        msg = Message(9, None, Chat(GROUP, Chat.SUPERGROUP, title="g"), from_user=dev, new_chat_members=[dev])
        msg.set_bot(env[1])
        await protect.on_new_members(Update(9, message=msg), env[2])
    await request(env, DEV)
    await joined()
    assert len([s for s in cards.sent if s[0] == GROUP]) == 1
    devaccess._announced.clear()
    await joined()                                     # دخل بدون طلب: ينعلن هم
    assert len([s for s in cards.sent if s[0] == GROUP]) == 2

"""الترحيب ينحذف بعد 30 ثانية من ما يشوفه صاحبه (يكتب أو يضغط الزر)، وإذا ما شافه يبقى."""
from types import SimpleNamespace

import pytest
from telegram import Chat, User

from zhoo.systems import group, welcome_seen as W
from tests.test_flow import ALI, CREATOR, GROUP, env, say  # noqa: F401
from tests.test_playroom import _setup

NEW = 4343


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    W._pending.clear()
    monkeypatch.setattr(W, "_loaded", False)
    scheduled = []
    monkeypatch.setattr(W, "_schedule", lambda bot, chat_id, mid, delay=W.DELAY: scheduled.append((chat_id, mid, delay)))
    from zhoo.systems import pictures
    monkeypatch.setattr(pictures, "welcome_image_on", lambda *a: _false())
    return scheduled


async def _false():
    return False


async def _welcome(env, uid=NEW):
    svc, bot, _ = env
    await group.send_welcome(bot, svc, Chat(GROUP, Chat.SUPERGROUP, title="مجموعة"), User(uid, "زهراء", False))
    return bot.last_kw.get("reply_markup")


async def test_off_by_default_no_button(env, fresh):
    await _setup(env)
    kb = await _welcome(env)
    assert kb is None or all("wd:" not in (b.callback_data or "") for r in kb.inline_keyboard for b in r)
    await say(env, NEW, "مرحبا")
    assert fresh == []


async def test_waits_until_member_writes(env, fresh):
    svc, bot, _ = env
    await _setup(env)
    assert "ينحذف" in await say(env, CREATOR, "تفعيل حذف الترحيب")
    kb = await _welcome(env)
    assert kb.inline_keyboard[0][0].callback_data == f"wd:{NEW}"
    await say(env, ALI, "هلا بيها")                                   # غيره يكتب: ما ينحذف
    assert fresh == []
    assert await svc.db.fetchval("SELECT COUNT(*) FROM welcome_seen") == 1
    await say(env, NEW, "شكراً")                                      # هو كتب: يبدي العد
    assert fresh == [(GROUP, 1, 30)]
    assert await svc.db.fetchval("SELECT COUNT(*) FROM welcome_seen") == 0
    await say(env, NEW, "ثاني رسالة")                                 # مرة وحدة بس
    assert len(fresh) == 1


async def test_survives_restart(env, fresh, monkeypatch):
    await _setup(env)
    await say(env, CREATOR, "تفعيل حذف الترحيب")
    await _welcome(env)
    W._pending.clear()                                                # كأن زهو انعاد تشغيلها
    monkeypatch.setattr(W, "_loaded", False)
    await say(env, NEW, "هلا")
    assert fresh == [(GROUP, 1, 30)]


async def test_button_owner_only(env, fresh):
    svc, bot, _ = env
    await _setup(env)
    await say(env, CREATOR, "تفعيل حذف الترحيب")
    await _welcome(env)
    alerts = []

    def q(uid):
        async def answer(text=None, show_alert=False):
            alerts.append(text)
        return SimpleNamespace(from_user=User(uid, "x", False), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), message_id=1)
    await W.on_button(q(ALI), msg, svc, bot, str(NEW))
    assert "مو إلك" in alerts[-1] and fresh == []
    await W.on_button(q(NEW), msg, svc, bot, str(NEW))
    assert "30" in alerts[-1] and fresh == [(GROUP, 1, 30)]


async def test_toggle_needs_rank(env, fresh):
    await _setup(env)
    assert "يحتاج رتبة" in await say(env, ALI, "تفعيل حذف الترحيب")
    await say(env, CREATOR, "تفعيل حذف الترحيب")
    assert "يبقى" in await say(env, CREATOR, "تعطيل حذف الترحيب")


async def test_instant_mode_deletes_on_first_message(env, fresh):
    await _setup(env)
    assert "بنفس اللحظة" in await say(env, CREATOR, "حذف الترحيب فوراً")
    await _welcome(env)
    await say(env, ALI, "هلا")
    assert fresh == []
    await say(env, NEW, "هلا بيكم")
    assert fresh == [(GROUP, 1, 0)]                                   # بدون انتظار

"""ملاحظات المجموعة (نص وميديا و#)، البلاغات بالأزرار، والوقت بالعالم والعد التنازلي (بدقة)."""
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest
from telegram import Chat, Message, PhotoSize, Update, User

from zhoo.handlers import router
from zhoo.systems import clock, notes
from tests.test_flow import ALI, CREATOR, GROUP, SARA, _mid, env, say  # noqa: F401

CHAT = Chat(GROUP, Chat.SUPERGROUP, title="g")


async def _setup(env):
    await env[0].groups.upsert(GROUP, "g", None)
    notes._report_limiter._hits.clear()


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


# ── الملاحظات ──
async def test_text_note_and_hashtag(env):
    svc, bot, _ = env
    await _setup(env)
    assert "رتبة" in await _say(env, ALI, "حفظ ملاحظة القوانين لا سب ولا روابط")
    assert "انحفظت" in await _say(env, CREATOR, "حفظ ملاحظة القوانين لا سب ولا روابط")
    assert await _say(env, ALI, "#القوانين") == "لا سب ولا روابط"
    assert await _say(env, ALI, "ملاحظة القوانين") == "لا سب ولا روابط"
    assert "تحدّثت" in await _say(env, CREATOR, "حفظ ملاحظة القوانين النسخة الجديدة")
    assert await _say(env, ALI, "#القوانين") == "النسخة الجديدة"
    assert "#القوانين" in await _say(env, ALI, "الملاحظات")
    assert "ما لگيت" in await _say(env, ALI, "ملاحظة شي_ما_موجود")
    assert await _say(env, ALI, "#شي_ما_موجود") is None or "ما لگيت" not in (await _say(env, ALI, "#شي_ما_موجود") or "")
    assert "انحذفت" in await _say(env, CREATOR, "حذف ملاحظة القوانين")
    assert "ماكو ملاحظات" in await _say(env, ALI, "الملاحظات")


async def test_media_note_by_reply(env):
    svc, bot, ctx = env
    await _setup(env)
    photo = Message(next(_mid), None, CHAT, from_user=User(SARA, "S", False), photo=[PhotoSize("PIC", "u", 10, 10)],
                    caption="شعار المجموعة")
    cmd = Message(next(_mid), None, CHAT, from_user=User(CREATOR, "C", False), text="حفظ ملاحظة الشعار",
                  reply_to_message=photo)
    for m in (photo, cmd):
        m.set_bot(bot)
    svc.command_limiter._hits.clear()
    bot.sent.clear()
    await router.on_message(Update(next(_mid), message=cmd), ctx)
    assert "انحفظت" in bot.sent[-1]
    row = await notes.get_note(svc, GROUP, "الشعار")
    assert row["kind"] == "photo" and row["file_id"] == "PIC"
    bot.sent.clear()
    await _say(env, ALI, "#الشعار")
    assert bot.sent[-1] == "شعار المجموعة"                               # الصورة انرسلت ويه الكابشن


# ── البلاغات ──
async def test_report_flow(env):
    svc, bot, _ = env
    await _setup(env)
    assert "بالرد" in await _say(env, ALI, "ابلاغ")
    out = await _say(env, ALI, "ابلاغ سب وكلام مو زين", reply_to=SARA)
    assert "بلاغ للإدارة" in out and "t.me/c/" in out
    kb = bot.last_kw["reply_markup"]
    data = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert data[0].startswith("rb:d:") and data[1].startswith("rb:m:")
    assert "انتظر" in await _say(env, ALI, "ابلاغ", reply_to=SARA)
    assert "ما يصير" in await _say(env, SARA, "ابلاغ", reply_to=CREATOR)   # على الإدارة: لا
    alerts, edits = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), text_html="🚨", edit_text=edit_text)
    _, act, mid, uid = data[1].split(":")
    await notes.on_report_button(SimpleNamespace(from_user=User(ALI, "A", False), answer=answer), msg, svc, bot,
                                 act, mid, uid)
    assert "رتبة" in alerts[-1]
    await notes.on_report_button(SimpleNamespace(from_user=User(CREATOR, "C", False), answer=answer), msg, svc, bot,
                                 act, mid, uid)
    assert "انكتم" in edits[-1] and await svc.punishments.is_active(GROUP, SARA, "mute")


def test_message_link():
    assert notes.message_link(-1001234567890, 55, None) == "https://t.me/c/1234567890/55"
    assert notes.message_link(-1001234567890, 55, "zhoo_group") == "https://t.me/zhoo_group/55"


# ── الوقت بالعالم (بدقة، ويا التوقيت الصيفي) ──
@pytest.mark.parametrize("tz,when,diff", [
    ("America/New_York", datetime(2026, 1, 15, 12, tzinfo=timezone.utc), -8),
    ("America/New_York", datetime(2026, 7, 15, 12, tzinfo=timezone.utc), -7),
    ("Europe/London", datetime(2026, 1, 15, 12, tzinfo=timezone.utc), -3),
    ("Europe/London", datetime(2026, 7, 15, 12, tzinfo=timezone.utc), -2),
    ("Asia/Dubai", datetime(2026, 7, 15, 12, tzinfo=timezone.utc), 1),
    ("Asia/Tehran", datetime(2026, 7, 15, 12, tzinfo=timezone.utc), 0.5),
    ("Asia/Kolkata", datetime(2026, 1, 15, 12, tzinfo=timezone.utc), 2.5),
    ("Asia/Baghdad", datetime(2026, 7, 15, 12, tzinfo=timezone.utc), 0),
])
def test_city_offsets(tz, when, diff):
    local, d = clock.city_time(tz, when)
    assert d == diff


async def test_world_commands(env):
    await _setup(env)
    out = await _say(env, ALI, "الوقت في لندن")
    assert "لندن" in out and "بغداد" in out
    assert "ما أعرف" in await _say(env, ALI, "الوقت في مدينة_خيالية")
    world = await _say(env, ALI, "الساعة بالعالم")
    assert world.count("<b>") >= 12


# ── العد التنازلي ──
def test_countdown_parsing():
    today = date(2026, 12, 10)
    assert clock.parse_target("1-1-2027", today) == date(2027, 1, 1)
    assert clock.parse_target("2027/1/1", today) == date(2027, 1, 1)
    assert clock.parse_target("25-12", today) == date(2026, 12, 25)
    assert clock.parse_target("5-12", today) == date(2027, 12, 5)        # فات هالسنة ← الجاية
    assert clock.parse_target("29-2", today) == date(2028, 2, 29)        # أقرب سنة كبيسة
    assert clock.parse_target("31-2-2027", today) is None


async def test_countdown_command(env):
    await _setup(env)
    assert "باقي" in await _say(env, ALI, "كم باقي على 1-1-2099")
    assert "صارله" in await _say(env, ALI, "كم باقي على 1-1-2000")
    assert "اكتب التاريخ" in await _say(env, ALI, "كم باقي على باچر")


def test_feb29_birthdays_move_to_march_first():
    from zhoo.systems.moments import _feb29_moved
    assert _feb29_moved(date(2027, 3, 1)) and not _feb29_moved(date(2028, 3, 1)) and not _feb29_moved(date(2027, 3, 2))

"""الزخرفة، الهمسة، النرد وأخواته، القرعة، عمري، أدوات النص، التذكيرات، وأعياد الميلاد."""
from datetime import date
from types import SimpleNamespace

import pytest
from telegram import Chat, User

from zhoo.database.db import now
from zhoo.systems import moments, tools
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401


async def _setup(env):
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    for uid in (ALI, SARA):
        await svc.users.upsert(uid, f"U{uid}", None, None, False)


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


# ── الزخرفة ──
def test_decorate_arabic_and_latin():
    ar = tools.decorate("زهو")
    assert "زهـو" in ar and len(ar) >= 10 and len(set(ar)) == len(ar)
    en = tools.decorate("Zhoo")
    assert "𝐙𝐡𝐨𝐨" in en and "ℤ𝕙𝕠𝕠" in en


async def test_decorate_command(env):
    await _setup(env)
    out = await _say(env, ALI, "زخرفة زهو")
    assert "زَخْـرَفَـة" in out and "<code>" in out
    assert "اكتب الاسم" in await _say(env, ALI, "زخرفة")


# ── الهمسة ──
async def test_whisper_flow(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "همسة موعدنا الساعة 9", reply_to=SARA)
    assert "همسة" in out and "الساعة 9" not in out                    # الكلام ما يبين بالمجموعة
    wid = bot.last_kw["reply_markup"].inline_keyboard[0][0].callback_data.split(":")[1]
    alerts, edits = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    msg = SimpleNamespace(text_html="🤫", reply_markup=None, edit_text=edit_text)
    await tools.on_whisper_button(SimpleNamespace(from_user=User(CREATOR, "C", False), answer=answer), msg, svc, wid)
    assert "مو إلك" in alerts[-1]
    await tools.on_whisper_button(SimpleNamespace(from_user=User(SARA, "S", False), answer=answer), msg, svc, wid)
    assert alerts[-1] == "موعدنا الساعة 9" and "انقرت" in edits[-1]
    await tools.on_whisper_button(SimpleNamespace(from_user=User(ALI, "A", False), answer=answer), msg, svc, wid)
    assert alerts[-1] == "موعدنا الساعة 9"                           # المرسل هم يگدر يشوفها
    assert "لعضو ثاني" in await _say(env, ALI, "همسة هلا", reply_to=ALI)
    assert "طويلة" in await _say(env, ALI, "همسة " + "ا" * 300, reply_to=SARA)


# ── النرد ──
@pytest.mark.parametrize("emoji,value,reward", [("🎰", 64, 500), ("🎯", 6, 40), ("🎲", 2, 0), ("⚽", 5, 40)])
def test_dice_results(emoji, value, reward):
    text, r = tools.dice_result(emoji, value)
    assert r == reward and text


async def test_dice_command_rewards(env, monkeypatch):
    svc, bot, _ = env
    await _setup(env)
    replies = []

    async def send_dice(chat_id, emoji=None, **kw):
        async def reply_text(text, **k):
            replies.append(text)
        return SimpleNamespace(dice=SimpleNamespace(value=64), reply_text=reply_text)
    bot.send_dice = send_dice

    async def no_sleep(_):
        return None
    monkeypatch.setattr(tools.asyncio, "sleep", no_sleep)
    tools._dice_limiter._hits.clear()
    await _say(env, ALI, "سلوت")
    assert "جاكبوت" in replies[-1] and "+500" in replies[-1]
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == 500
    assert "ثواني" in await _say(env, ALI, "سلوت")


# ── القرعة ──
async def test_draw(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "قرعة احمد، علي، سارة")
    assert any(n in out for n in ("احمد", "علي", "سارة"))
    out = await _say(env, ALI, "قرعة 1 10")
    assert "الرقم الفائز" in out
    out = await _say(env, ALI, "قرعة")
    assert "tg://user?id=" in out


# ── عمري ──
def test_age_math():
    assert tools.parse_date("12-5-2000") == date(2000, 5, 12) == tools.parse_date("2000/5/12")
    assert tools.parse_date("31-2-2000") is None
    assert tools.age_parts(date(2000, 5, 12), date(2026, 5, 11)) == (25, 11, 29)
    assert tools.age_parts(date(2000, 5, 12), date(2026, 5, 12)) == (26, 0, 0)
    assert tools.next_birthday(date(2000, 5, 12), date(2026, 5, 12)) == 0


async def test_age_and_text_tools(env):
    await _setup(env)
    assert "سنة" in await _say(env, ALI, "عمري 12-5-2000")
    assert "اكتب تاريخ" in await _say(env, ALI, "عمري بكرة")
    assert "وهز" in await _say(env, ALI, "اقلب زهو")
    assert "الكلمات: <b>2</b>" in await _say(env, ALI, "عد الحروف زهو حلوة")


# ── التذكيرات ──
async def test_reminders(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "ذكرني بعد 10د اشرب ماي")
    assert "10 دقيقة" in out or "10 دقايق" in out or "دقيقة" in out
    assert "اشرب ماي" in await _say(env, ALI, "تذكيراتي")
    assert "شلون التذكير" in await _say(env, ALI, "ذكرني بكرة")
    rid = await svc.db.fetchval("SELECT id FROM reminders WHERE user_id = ?", (ALI,))
    bot.dm.clear()
    await moments._fire(bot, svc, rid)
    assert any("اشرب ماي" in t and cid == GROUP for cid, t in bot.dm)
    assert await svc.db.fetchval("SELECT COUNT(*) FROM reminders", default=0) == 0
    for i in range(moments.MAX_REMINDERS):
        await _say(env, ALI, f"ذكرني 1س شي {i}")
    assert "تذكيرات شغّالة" in await _say(env, ALI, "ذكرني 1س زايد")
    assert "انلغت" in await _say(env, ALI, "الغاء تذكيراتي")


async def test_restore_reminders(env):
    svc, bot, ctx = env
    await svc.db.execute("INSERT INTO reminders (chat_id, user_id, text, due, created_at) VALUES (?, ?, 'x', ?, ?)",
                         (GROUP, ALI, now() + 60, now()))
    scheduled = []
    app = SimpleNamespace(bot_data={"services": svc},
                          job_queue=SimpleNamespace(run_once=lambda fn, when, data=None, name=None: scheduled.append(when)))
    assert await moments.restore_reminders(app) == 1 and 55 <= scheduled[0] <= 61


# ── أعياد الميلاد ──
def test_parse_birthday():
    assert moments.parse_birthday("12-5") == (12, 5, None)
    assert moments.parse_birthday("29-2") == (29, 2, None)
    assert moments.parse_birthday("12-5-2000") == (12, 5, 2000)
    assert moments.parse_birthday("40-5") is None


async def test_birthdays(env, monkeypatch):
    svc, bot, ctx = env
    await _setup(env)
    today = moments.datetime.now(moments.BAGHDAD).date()
    out = await _say(env, SARA, f"عيد ميلادي {today.day}-{today.month}")
    assert "اليوم عيد ميلادك" in out
    assert "🎂" in await _say(env, ALI, "عيد ميلاده", reply_to=SARA)
    assert "اليوم" in await _say(env, ALI, "اعياد الميلاد")
    bot.sent.clear()
    await moments.birthday_job(ctx)
    assert any("عِـيـد مِـيـلَاد" in (t or "") for t in bot.sent)
    assert (await svc.economy.wallet(GROUP, SARA))["balance"] == moments.BIRTHDAY_GIFT
    await _say(env, CREATOR, "تعطيل اعياد الميلاد")
    bot.sent.clear()
    await moments.birthday_job(ctx)
    assert not any("عِـيـد مِـيـلَاد" in (t or "") for t in bot.sent)

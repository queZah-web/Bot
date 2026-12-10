"""الأوسمة (درجات دقيقة من بيانات حقيقية)، المقارنة، وسجل الأسماء."""
import time

from zhoo.systems import badges
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


def test_tier_boundaries():
    lv = (10, 50, 200, 1000)
    assert badges.tier_of(0, lv) == -1
    assert badges.tier_of(9, lv) == -1
    assert badges.tier_of(10, lv) == 0          # بالضبط على الحد = ينطى
    assert badges.tier_of(49, lv) == 0
    assert badges.tier_of(50, lv) == 1
    assert badges.tier_of(999, lv) == 2
    assert badges.tier_of(1000, lv) == 3
    assert badges.tier_of(10**9, lv) == 3


def test_bar_exact():
    assert badges._bar(0, 0, 100) == "▱" * 8
    assert badges._bar(50, 0, 100) == "▰" * 4 + "▱" * 4
    assert badges._bar(100, 0, 100) == "▰" * 8
    assert badges._bar(500, 0, 100) == "▰" * 8       # ما يطلع برا الشريط
    assert all(len(b.levels) == 4 and list(b.levels) == sorted(set(b.levels)) for b in badges.BADGES)


async def test_badges_reflect_real_data(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await _say(env, ALI, "هلا")
    for _ in range(4):
        await svc.social.add_thanks(GROUP, SARA, ALI)
    await svc.db.execute("UPDATE group_members SET msg_count = 1000, first_seen = ? WHERE chat_id = ? AND user_id = ?",
                         (int(time.time()) - 200 * 86400, GROUP, ALI))
    st = await badges.stats(svc, GROUP, ALI)
    assert st["messages"] >= 1000 and st["days"] >= 199
    out = await _say(env, ALI, "اوسمتي")
    assert "الأَوْسِـمَـة" in out
    assert "🥈 💬" in out                              # 1000 رسالة = فضي بالضبط
    assert "🥈 📅" in out                              # 200 يوم = فضي (180)
    other = await _say(env, CREATOR, "اوسمته", reply_to=ALI)
    assert "🥈 💬" in other


async def test_compare(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await _say(env, ALI, "هلا")
    await _say(env, SARA, "هلا")
    await svc.db.execute("UPDATE group_members SET msg_count = 500 WHERE chat_id = ? AND user_id = ?", (GROUP, ALI))
    await svc.db.execute("UPDATE group_members SET msg_count = 20 WHERE chat_id = ? AND user_id = ?", (GROUP, SARA))
    out = await _say(env, ALI, "قارن", reply_to=SARA)
    assert "الـمُـقَـارَنَـة" in out
    msg_row = out.split("💬 الرسائل\n")[1].split("\n")[0]
    assert msg_row.strip().startswith("<b>50") and "✅" in msg_row.split("⚔️")[0]   # علي أكثر = الصح عنده
    assert "الأقوى" in out or "تعادل" in out
    assert "عضو ثاني" in await _say(env, ALI, "قارن", reply_to=ALI)
    assert "بالرد" in (await _say(env, ALI, "قارن")) or "@" in (await _say(env, ALI, "قارن"))


async def test_name_history(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await svc.users.upsert(ALI, "علي", None, "ali1", False)
    await svc.users.upsert(ALI, "علي", None, "ali1", False)       # نفس الاسم = ما يتكرر
    await svc.users.upsert(ALI, "Ali", "X", "ali1", False)
    await svc.users.upsert(ALI, "Ali", "X", None, False)           # شال اليوزر = تغيير
    rows = await svc.users.name_history(ALI)
    assert [(r["name"], r["username"]) for r in rows][:3] == [("Ali X", None), ("Ali X", "ali1"), ("علي", "ali1")]
    out = await _say(env, CREATOR, "اسماءه", reply_to=ALI)
    assert "Ali X" in out and "@ali1" in out and "علي" in out
    assert "رتبة" in await _say(env, SARA, "اسماءه", reply_to=ALI)      # العضو ما يشوف أسماء غيره
    assert "سِـجِـلّ" in await _say(env, SARA, "اسمائي")

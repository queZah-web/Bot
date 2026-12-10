"""أوامر «عني»: البرج بحدوده، اليوزر والاسم والبايو، رابط الحذف، والتسلية اللطيفة."""
from datetime import date, timedelta

import pytest

from zhoo.data import whoami_bank as bank
from zhoo.systems import whoami
from tests.test_flow import ALI, SARA, env, say  # noqa: F401


@pytest.mark.parametrize("m,d,want", [
    (3, 21, "الحمل"), (4, 19, "الحمل"), (4, 20, "الثور"), (6, 20, "الجوزاء"), (6, 21, "السرطان"),
    (8, 22, "الأسد"), (8, 23, "العذراء"), (12, 21, "القوس"), (12, 22, "الجدي"), (12, 31, "الجدي"),
    (1, 1, "الجدي"), (1, 19, "الجدي"), (1, 20, "الدلو"), (2, 29, "الحوت"), (3, 20, "الحوت"),
])
def test_zodiac_boundaries(m, d, want):
    assert whoami.zodiac(m, d)[0] == want


def test_zodiac_covers_every_day_once():
    day, seen = date(2024, 1, 1), set()
    while day.year == 2024:                                 # سنة كبيسة: كل يوم إله برج واحد
        seen.add(whoami.zodiac(day.month, day.day)[0])
        day += timedelta(days=1)
    assert seen == {z[0] for z in bank.ZODIAC}


async def test_zodiac_command(env):
    out = await say(env, ALI, "برجي 12-5")
    assert "الثور" in out and "♉" in out and "ترابي" in out
    assert "برجي 12-5" in await say(env, SARA, "برجي")        # ما محفوظ: يشرح الطريقة
    await say(env, SARA, "عيد ميلادي 1-8")
    assert "الأسد" in await say(env, SARA, "برجي")            # يستخدم عيد الميلاد المحفوظ


async def test_username_name_and_links(env):
    out = await say(env, ALI, "اسمي")
    assert "عدد الحروف" in out
    assert "يوزر" in await say(env, ALI, "يوزري") or "ما عنده يوزر" in await say(env, ALI, "يوزري")
    assert "my.telegram.org/delete" in await say(env, ALI, "رابط الحذف")
    assert "رد على" in await say(env, ALI, "نسبة الصداقة")
    out = await say(env, ALI, "نسبة الصداقة", reply_to=SARA)
    assert "%" in out and "الصداقة" in out


async def test_gestures_and_advice(env):
    assert "حضن" in await say(env, ALI, "حضن", reply_to=SARA)
    assert "وردة" in await say(env, ALI, "وردة", reply_to=SARA)
    assert "رد على" in await say(env, ALI, "حضن")
    assert "🤍" in await say(env, ALI, "حضن", reply_to=ALI)
    out = await say(env, ALI, "انصحني")
    assert any(a.split("،")[0][:10] in out for a in bank.ADVICE)


async def test_bio(env):
    assert "ما كاتب بايو" in await say(env, ALI, "البايو")

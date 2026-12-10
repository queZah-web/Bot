"""القبلة والمسافة (مقارنة بقيم منشورة)، والتاريخ المفصل، والأرقام الرومانية."""
from datetime import date, datetime, timezone

import pytest

from zhoo.core import geo, space_art
from zhoo.systems import extras, sky
from tests.test_flow import ALI, env, say  # noqa: F401
from tests.test_space_art import _decode


@pytest.mark.parametrize("place,want", [
    ((51.507, -0.128), 118.99),         # لندن
    ((40.713, -74.006), 58.48),         # نيويورك
    ((-6.208, 106.846), 295.15),        # جاكرتا
])
def test_qibla_matches_published(place, want):
    assert abs(geo.qibla(place) - want) < 0.3


def test_distance_and_bearing_math():
    assert abs(geo.distance_km((51.507, -0.128), (40.713, -74.006)) - 5570) < 15     # لندن ← نيويورك
    a, b = (33.315, 44.366), (30.508, 47.780)
    assert geo.distance_km(a, b) == pytest.approx(geo.distance_km(b, a))
    assert geo.distance_km(a, a) == 0
    assert geo.bearing((0, 0), (10, 0)) == pytest.approx(0)          # شمال
    assert geo.bearing((0, 0), (0, 10)) == pytest.approx(90)         # شرق
    assert [geo.compass_index(d) for d in (0, 44, 46, 90, 180, 225, 270, 337, 359)] == [0, 1, 1, 2, 4, 5, 6, 7, 0]


def test_qibla_view_and_compass():
    text, render = sky.qibla_view(sky.find_city("بغداد"))
    assert "199.8°" in text and "الجنوب" in text and "1,396" in text
    w, h, _ = _decode(render())
    assert (w, h) == (360, 360)
    assert sky.qibla_view(sky.find_city("مكة")) is None
    assert space_art.compass_png(10) != space_art.compass_png(200)


async def test_qibla_command(env):
    assert "199.8" in await say(env, ALI, "القبلة")
    assert "البصرة" in await say(env, ALI, "القبلة البصرة")
    assert "الكعبة نفسها" in await say(env, ALI, "القبلة مكة")
    assert "ما عندي" in await say(env, ALI, "القبلة مدينة الخيال")


def test_parse_two_cities():
    a, b = sky.parse_two_cities("بين بغداد ولندن")
    assert a[0].endswith("بغداد") and b[0].endswith("لندن")
    a, b = sky.parse_two_cities("لوس انجلوس نيويورك")
    assert a[0].endswith("لوس أنجلوس")
    assert sky.parse_two_cities("بغداد") is None and sky.parse_two_cities("") is None


def test_distance_text_timezones():
    a, b = sky.find_city("بغداد"), sky.find_city("لندن")
    winter = sky.distance_text(a, b, datetime(2026, 12, 10, tzinfo=timezone.utc))
    summer = sky.distance_text(a, b, datetime(2026, 7, 10, tzinfo=timezone.utc))
    assert "4,090" in winter and "ورا بغداد بـ 3 ساعات" in winter and "ورا بغداد بـ ساعتين" in summer
    assert "نفس الوقت" in sky.distance_text(a, sky.find_city("البصرة"), datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert "گدام بغداد" in sky.distance_text(a, sky.find_city("طوكيو"), datetime(2026, 1, 1, tzinfo=timezone.utc))


async def test_distance_command(env):
    assert "كم" in await say(env, ALI, "المسافة بين بغداد ولندن")
    assert "نفس المدينة" in await say(env, ALI, "المسافة بغداد بغداد")
    assert "مثال" in await say(env, ALI, "المسافة بين بغداد")


def test_date_text():
    t = extras.date_text(date(2026, 12, 10))
    assert "رقم <b>344</b> من <b>365</b>" in t and "الأسبوع <b>50</b>" in t and "<b>22 يوم</b>" in t
    assert "94.2%" in t and "بسيطة" in t
    t = extras.date_text(date(2028, 12, 31))
    assert "رقم <b>366</b> من <b>366</b>" in t and "كبيسة" in t and "<b>يوم</b>" in t and "100.0%" in t
    assert "<b>يومين</b>" in extras.date_text(date(2026, 12, 30))


@pytest.mark.parametrize("n,r", [(1, "I"), (4, "IV"), (9, "IX"), (14, "XIV"), (40, "XL"), (90, "XC"), (400, "CD"),
                                 (1994, "MCMXCIV"), (2026, "MMXXVI"), (3999, "MMMCMXCIX")])
def test_roman_both_ways(n, r):
    assert sky.to_roman(n) == r and sky.from_roman(r) == n and sky.from_roman(r.lower()) == n


def test_roman_rejects_bad():
    for bad in ("IIII", "VV", "IC", "MMMM", "ABC", "", "XM"):
        assert sky.from_roman(bad) is None
    assert all(sky.from_roman(sky.to_roman(n)) == n for n in range(1, 4000))


async def test_roman_command(env):
    assert "MMXXVI" in await say(env, ALI, "روماني ٢٠٢٦")
    assert "1,994" in await say(env, ALI, "روماني MCMXCIV")
    assert "مثال" in await say(env, ALI, "روماني 5000")

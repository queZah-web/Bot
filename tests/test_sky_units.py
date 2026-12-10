"""الشمس (مقارنة بأوقات حقيقية منشورة)، المجموعة الشمسية، العمر والوزن بالكواكب، وتحويل الوحدات."""
from datetime import date, datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from zhoo.core import sun, units
from zhoo.data import sky_bank as SB
from zhoo.systems import sky
from tests.test_flow import ALI, env, say  # noqa: F401
from tests.test_space_art import _decode


def _hm(dt, tz):
    t = dt.astimezone(ZoneInfo(tz))
    return t.hour * 60 + t.minute


# أوقات منشورة (timeanddate) ← لازم نطابقها بحدود دقيقتين
@pytest.mark.parametrize("lat,lon,tz,d,rise,sset", [
    (51.507, -0.128, "Europe/London", date(2024, 6, 21), "04:43", "21:21"),
    (40.713, -74.006, "America/New_York", date(2024, 6, 21), "05:25", "20:31"),
    (-33.869, 151.209, "Australia/Sydney", date(2024, 6, 21), "07:00", "16:54"),
    (59.329, 18.069, "Europe/Stockholm", date(2024, 6, 21), "03:30", "22:08"),
])
def test_sun_matches_published_times(lat, lon, tz, d, rise, sset):
    ev = sun.day_events(d, lat, lon)
    for got, want in ((ev["sunrise"], rise), (ev["sunset"], sset)):
        h, m = map(int, want.split(":"))
        assert abs(_hm(got, tz) - (h * 60 + m)) <= 2


def test_sun_physics_sanity():
    # بغداد: النهار بالصيف أطول من الشتاء، والظهر الشمسي حوالي 12:00 بتوقيت بغداد
    summer = sun.day_events(date(2026, 6, 21), 33.315, 44.366)
    winter = sun.day_events(date(2026, 12, 21), 33.315, 44.366)
    assert (summer["sunset"] - summer["sunrise"]) > (winter["sunset"] - winter["sunrise"])
    assert abs(_hm(winter["noon"], "Asia/Baghdad") - 12 * 60) <= 5
    assert summer["dawn"] < summer["sunrise"] < summer["noon"] < summer["sunset"] < summer["dusk"]
    # البصرة (شرق) تشرق قبل الرمادي (غرب)
    basra = sun.day_events(date(2026, 3, 20), 30.508, 47.780)["sunrise"]
    ramadi = sun.day_events(date(2026, 3, 20), 33.421, 43.308)["sunrise"]
    assert basra < ramadi
    # بالقطب الشمالي بالصيف ما تغيب
    assert sun.day_events(date(2026, 6, 21), 78.2, 15.6)["sunset"] is None
    assert 79 < sun.max_altitude(date(2026, 6, 21), 33.315, 44.366) < 81


def test_sun_view_text_and_image():
    for key in ("بغداد", "البصره", "اربيل", "لندن", "ستوكهولم"):
        city = sky.SUN_CITIES[__import__("zhoo.core.normalize", fromlist=["normalize"]).normalize(key)]
        for now in (datetime(2026, 12, 10, 9, tzinfo=timezone.utc), datetime(2026, 6, 21, 21, tzinfo=timezone.utc)):
            text, render = sky.sun_view(city, now)
            assert "الشروق" in text and "طول النهار" in text and "None" not in text
            w, h, raw = _decode(render())
            assert (w, h) == (720, 300)
    # شمال النرويج بالصيف: الشمس ما تغيب، والنهار 24 ساعة
    text, render = sky.sun_view(("🇳🇴 ترومسو", 69.65, 18.96, "Europe/Oslo"), datetime(2026, 6, 21, 12, tzinfo=timezone.utc))
    assert "ما تغيب اليوم" in text and "24 ساعة" in text and "ما يصير ظلام كامل" in text
    assert "ما تطلع" not in text
    assert _decode(render())[0] == 720
    # وبالشتاء: ما تطلع أبد
    text, _ = sky.sun_view(("🇳🇴 ترومسو", 69.65, 18.96, "Europe/Oslo"), datetime(2026, 12, 21, 12, tzinfo=timezone.utc))
    assert "ما تطلع اليوم" in text and "ما تغيب" not in text


def test_count_forms():
    assert [sky._hm(x) for x in (1, 2, 5, 11, 60, 125, 614)] == [
        "دقيقة", "دقيقتين", "5 دقايق", "11 دقيقة", "ساعة", "ساعتين و5 دقايق", "10 ساعات و14 دقيقة"]


async def test_sun_commands(env):
    svc, bot, _ = env
    assert "الشروق" in await say(env, ALI, "الشمس")
    assert "البصرة" in await say(env, ALI, "الشمس البصرة")
    assert "السليمانية" in await say(env, ALI, "الغروب السليمانية")
    assert "ما عندي" in await say(env, ALI, "الشمس مدينة الخيال")


# ── المجموعة الشمسية ──
def test_solar_data_is_consistent():
    assert list(SB.SOLAR) == ["mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune"]
    dists = [float(d[3].replace(",", "")) for d in SB.SOLAR.values()]
    assert dists == sorted(dists)                                   # من الأقرب للأبعد
    assert max(SB.SOLAR, key=lambda k: SB.SOLAR[k][2]) == "jupiter"
    assert min(SB.SOLAR, key=lambda k: SB.SOLAR[k][2]) == "mercury"
    assert [k for k, d in SB.SOLAR.items() if d[10]] == ["saturn"]
    periods = list(SB.ORBIT_DAYS.values())
    assert periods == sorted(periods)                               # كل ما يبعد، سنته أطول
    assert SB.GRAVITY["jupiter"] > SB.EARTH_G > SB.GRAVITY["mars"]


async def test_solar_commands_and_buttons(env):
    svc, bot, _ = env
    out = await say(env, ALI, "المجموعة الشمسية")
    assert "عطارد" in out and "نبتون" in out
    out = await say(env, ALI, "كوكب المريخ")
    assert "أوليمبوس" in out and "26" in out
    assert "أكبر من الأرض <b>11.2</b>" in sky.solar_card("jupiter")
    n = len(bot.sent)
    q = SimpleNamespace(answer=lambda *a, **k: _noop())
    msg = SimpleNamespace(chat=SimpleNamespace(id=1))
    await sky.on_solar_button(q, msg, svc, bot, "saturn")
    await sky.on_solar_button(q, msg, svc, bot, "all")
    await sky.on_solar_button(q, msg, svc, bot, "pluto")             # مو موجود: ولا شي
    assert len(bot.sent) == n + 2 and "120,536" in bot.sent[n]


async def _noop():
    return None


# ── العمر والوزن ──
def test_planet_age_math():
    text = sky.planet_age_text(date(2000, 1, 1), date(2026, 12, 10))
    days = (date(2026, 12, 10) - date(2000, 1, 1)).days
    assert f"{days:,}" in text
    assert f"{days / 686.980:,.2f}" in text                        # عمر المريخ
    assert sky.planet_age_text(date(2030, 1, 1), date(2026, 1, 1)) is None
    # يوم ميلاد عطارد بالضبط ← عيده الجاي بعد دورة كاملة (88 يوم)
    born = date(2026, 1, 1)
    assert "عيده بعد <b>87</b>" in sky.planet_age_text(born, date(2026, 1, 1) + __import__("datetime").timedelta(days=88))


def test_planet_weight_math():
    text = sky.planet_weight_text(Decimal(70))
    assert "<b>11.4</b>" in text and "<b>165.0</b>" in text and "<b>26.4</b>" in text


async def test_age_weight_commands(env):
    assert "المريخ" in await say(env, ALI, "عمري بالكواكب 12-5-2000")
    assert "مثال" in await say(env, ALI, "عمري بالكواكب")
    assert "القمر" in await say(env, ALI, "وزني بالكواكب ٧٠")
    assert "مثال" in await say(env, ALI, "وزني بالكواكب 9000")


# ── الوحدات ──
@pytest.mark.parametrize("raw,want", [
    ("5 كم ميل", "3.10686"), ("1 ميل كم", "1.60934"), ("100 فهرنهايت مئوية", "37.7778"), ("37 مئوية فهرنهايت", "98.6"),
    ("0 مئوية كلفن", "273.15"), ("1 دونم متر مربع", "2,500"), ("70 كيلو باوند", "154.324"), ("10 كيلو بالميل", "6.21371"),
    ("1 غيغابايت ميغابايت", "1,024"), ("1 ميل بحري كم", "1.852"), ("2 ساعة دقيقة", "120"), ("3 قدم سم", "91.44"),
    ("1 برميل لتر", "158.987"), ("١٠٠ كم/س م/ث", "27.7778"), ("5 كم الى ميل", "3.10686"), ("1 اونصة غرام", "28.3495"),
])
def test_unit_conversions(raw, want):
    v, a, b = units.parse(raw)
    assert units.fmt(units.convert(v, a, b)) == want


def test_units_errors():
    assert "نوعهم مختلف" in sky.units_text("5 كم لتر")
    assert "تحويل" in sky.units_text("") and "تحويل" in sky.units_text("ابد ميل")
    assert units.convert(Decimal(1), units.find_unit("متر"), units.find_unit("متر")) == 1


async def test_units_command(env):
    out = await say(env, ALI, "تحويل وحدات 5 كم ميل")
    assert "3.10686" in out and "ميل" in out
    assert "3.10686" in await say(env, ALI, "كم يساوي 5 كم ميل")
    assert "1,500" in await say(env, ALI, "تحويل وحدات 1.5 لتر مل")

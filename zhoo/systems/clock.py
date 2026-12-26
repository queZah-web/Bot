"""الوقت والتواريخ: «كم باقي على 1-1-2027» ⋅ «الوقت في لندن» ⋅ «الساعة بالعالم».

الوقت بالمدن يتحسب من قاعدة المناطق الزمنية الرسمية (IANA)، فيشمل التوقيت الصيفي والشتوي تلقائياً.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.normalize import normalize
from zhoo.systems.tools import WEEKDAYS, parse_date

S = "group"
BAGHDAD = timezone(timedelta(hours=3))
MONTHS = ("كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول",
          "تشرين الأول", "تشرين الثاني", "كانون الأول")

# المدينة ← (الاسم المعروض، المنطقة الزمنية)
CITIES: dict[str, tuple[str, str]] = {}
for _names, _shown, _tz in (
    (("بغداد", "البصرة", "الموصل", "اربيل", "أربيل", "كربلاء", "النجف", "العراق"), "🇮🇶 بغداد", "Asia/Baghdad"),
    (("الكويت",), "🇰🇼 الكويت", "Asia/Kuwait"), (("الرياض", "السعودية", "مكة", "جدة"), "🇸🇦 الرياض", "Asia/Riyadh"),
    (("دبي", "الامارات", "الإمارات", "ابوظبي", "أبوظبي"), "🇦🇪 دبي", "Asia/Dubai"),
    (("الدوحة", "قطر"), "🇶🇦 الدوحة", "Asia/Qatar"), (("المنامة", "البحرين"), "🇧🇭 المنامة", "Asia/Bahrain"),
    (("مسقط", "عمان العمانية"), "🇴🇲 مسقط", "Asia/Muscat"), (("عمان", "عمّان", "الاردن", "الأردن"), "🇯🇴 عمّان", "Asia/Amman"),
    (("بيروت", "لبنان"), "🇱🇧 بيروت", "Asia/Beirut"), (("دمشق", "سوريا"), "🇸🇾 دمشق", "Asia/Damascus"),
    (("القاهرة", "مصر"), "🇪🇬 القاهرة", "Africa/Cairo"), (("الخرطوم", "السودان"), "🇸🇩 الخرطوم", "Africa/Khartoum"),
    (("الجزائر",), "🇩🇿 الجزائر", "Africa/Algiers"), (("تونس",), "🇹🇳 تونس", "Africa/Tunis"),
    (("الرباط", "المغرب", "الدار البيضاء"), "🇲🇦 الرباط", "Africa/Casablanca"),
    (("اسطنبول", "إسطنبول", "تركيا", "انقرة", "أنقرة"), "🇹🇷 إسطنبول", "Europe/Istanbul"),
    (("طهران", "ايران", "إيران"), "🇮🇷 طهران", "Asia/Tehran"),
    (("لندن", "بريطانيا", "انكلترا"), "🇬🇧 لندن", "Europe/London"), (("باريس", "فرنسا"), "🇫🇷 باريس", "Europe/Paris"),
    (("برلين", "المانيا", "ألمانيا"), "🇩🇪 برلين", "Europe/Berlin"),
    (("امستردام", "هولندا"), "🇳🇱 أمستردام", "Europe/Amsterdam"), (("روما", "ايطاليا"), "🇮🇹 روما", "Europe/Rome"),
    (("مدريد", "اسبانيا"), "🇪🇸 مدريد", "Europe/Madrid"), (("ستوكهولم", "السويد"), "🇸🇪 ستوكهولم", "Europe/Stockholm"),
    (("اوسلو", "النرويج"), "🇳🇴 أوسلو", "Europe/Oslo"), (("كوبنهاغن", "الدنمارك"), "🇩🇰 كوبنهاغن", "Europe/Copenhagen"),
    (("هلسنكي", "فنلندا"), "🇫🇮 هلسنكي", "Europe/Helsinki"), (("اثينا", "اليونان"), "🇬🇷 أثينا", "Europe/Athens"),
    (("موسكو", "روسيا"), "🇷🇺 موسكو", "Europe/Moscow"), (("كييف", "اوكرانيا"), "🇺🇦 كييف", "Europe/Kyiv"),
    (("نيويورك", "امريكا", "أمريكا"), "🇺🇸 نيويورك", "America/New_York"),
    (("ديترويت", "مشيغان"), "🇺🇸 ديترويت", "America/Detroit"), (("شيكاغو",), "🇺🇸 شيكاغو", "America/Chicago"),
    (("لوس انجلوس", "لوس أنجلوس", "كاليفورنيا", "سان دييغو"), "🇺🇸 لوس أنجلوس", "America/Los_Angeles"),
    (("تورنتو", "كندا"), "🇨🇦 تورنتو", "America/Toronto"), (("فانكوفر",), "🇨🇦 فانكوفر", "America/Vancouver"),
    (("سيدني", "استراليا", "أستراليا"), "🇦🇺 سيدني", "Australia/Sydney"), (("ملبورن",), "🇦🇺 ملبورن", "Australia/Melbourne"),
    (("طوكيو", "اليابان"), "🇯🇵 طوكيو", "Asia/Tokyo"), (("بكين", "الصين"), "🇨🇳 بكين", "Asia/Shanghai"),
    (("سيول", "كوريا"), "🇰🇷 سيول", "Asia/Seoul"), (("دلهي", "الهند", "نيودلهي"), "🇮🇳 نيودلهي", "Asia/Kolkata"),
    (("كوالالمبور", "ماليزيا"), "🇲🇾 كوالالمبور", "Asia/Kuala_Lumpur"),
    (("جاكرتا", "اندونيسيا"), "🇮🇩 جاكرتا", "Asia/Jakarta"),
):
    for _n in _names:
        CITIES[normalize(_n)] = (_shown, _tz)
WORLD = ("🇮🇶 بغداد", "🇸🇦 الرياض", "🇦🇪 دبي", "🇹🇷 إسطنبول", "🇬🇧 لندن", "🇩🇪 برلين", "🇸🇪 ستوكهولم",
         "🇺🇸 نيويورك", "🇺🇸 ديترويت", "🇺🇸 لوس أنجلوس", "🇦🇺 سيدني", "🇯🇵 طوكيو")


def _zone(name: str):
    from zoneinfo import ZoneInfo
    return ZoneInfo(name)


def _h(dt: datetime) -> str:
    return f"{dt.hour % 12 or 12}:{dt.minute:02d} {'ص' if dt.hour < 12 else 'م'}"


def city_time(tz: str, now_utc: datetime | None = None) -> tuple[datetime, float]:
    """(الوقت هناك، الفرق ويا بغداد بالساعات)."""
    now_utc = now_utc or datetime.now(timezone.utc)
    local = now_utc.astimezone(_zone(tz))
    diff = (local.utcoffset() - timedelta(hours=3)).total_seconds() / 3600
    return local, diff


def _diff_text(diff: float) -> str:
    if diff == 0:
        return T.CLOCK_SAME
    hours = f"{abs(diff):g}"
    return (T.CLOCK_AHEAD if diff > 0 else T.CLOCK_BEHIND).format(h=hours)


@registry.command("world_time", ("الوقت في", "الوقت ب", "الساعة في", "الساعه في", "كم الساعة في"), section="tools",
                  args="text", usage="اسم المدينة أو الدولة", description="الساعة هسه بأي مدينة بالعالم 🌍",
                  where="any", order=66)
async def cmd_world_time(cx: CommandContext) -> None:
    key = normalize(cx.raw_args.strip())
    if key not in CITIES:
        await cx.reply(T.CLOCK_UNKNOWN)
        return
    shown, tz = CITIES[key]
    try:
        local, diff = city_time(tz)
    except Exception:          # قاعدة المناطق الزمنية ما موجودة بالسيرفر
        await cx.reply(T.CLOCK_NO_TZ)
        return
    await cx.reply(T.CLOCK_CITY.format(city=shown, time=_h(local), weekday=WEEKDAYS[local.weekday()],
                                       day=local.day, month=MONTHS[local.month - 1], diff=_diff_text(diff)))


@registry.command("world_clock", ("الساعة بالعالم", "الساعه بالعالم", "الوقت بالعالم", "ساعات العالم"), section="tools",
                  description="الساعة هسه بأشهر مدن العالم 🌍", where="any", order=67)
async def cmd_world_clock(cx: CommandContext) -> None:
    by_shown = {v[0]: v[1] for v in CITIES.values()}
    lines = []
    try:
        for shown in WORLD:
            local, diff = city_time(by_shown[shown])
            sign = "" if diff == 0 else f" ({diff:+g})"
            lines.append(f"{shown} ⋅ <b>{_h(local)}</b>{sign}")
    except Exception:
        await cx.reply(T.CLOCK_NO_TZ)
        return
    await cx.reply(T.CLOCK_WORLD.format(lines="\n".join(lines)))


def _next_md(d: int, m: int, today: date) -> date | None:
    for year in range(today.year, today.year + 9):      # 29 شباط ممكن يحتاج لحد 8 سنين
        try:
            candidate = date(year, m, d)
        except ValueError:
            continue
        if candidate >= today:
            return candidate
    return None


def parse_target(raw: str, today: date) -> date | None:
    """«1-1-2027» أو «2027/1/1» أو «25-12» (أقرب مرة جاية)."""
    import re
    nums = [n for n in re.split(r"[-/.\s]+", raw.strip().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
            if n.isdigit()]
    if len(nums) == 2:
        return _next_md(int(nums[0]), int(nums[1]), today)
    return parse_date(raw)


@registry.command("countdown", ("كم باقي على", "كم باقي", "باقي على", "شكد باقي على", "شكد باقي"), section="tools",
                  args="text", usage="التاريخ (يوم-شهر-سنة)", description="كم يوم باقي على أي تاريخ ⏳",
                  where="any", order=68)
async def cmd_countdown(cx: CommandContext) -> None:
    today = datetime.now(BAGHDAD).date()
    target = parse_target(cx.raw_args, today)
    if target is None or not date(1900, 1, 1) <= target <= date(2200, 12, 31):
        await cx.reply(T.COUNTDOWN_HOW)
        return
    days = (target - today).days
    when = f"{target.day} {MONTHS[target.month - 1]} {target.year} ({WEEKDAYS[target.weekday()]})"
    if days == 0:
        await cx.reply(T.COUNTDOWN_TODAY.format(when=when))
    elif days > 0:
        await cx.reply(T.COUNTDOWN_LEFT.format(when=when, days=f"{days:,}", weeks=days // 7, rest=days % 7))
    else:
        await cx.reply(T.COUNTDOWN_PAST.format(when=when, days=f"{-days:,}"))

"""السماء 🌙☀️: القمر بطوره الحقيقي، الشمس (الشروق والغروب) لكل محافظة ومدينة، المجموعة الشمسية الحقيقية،
عمرك ووزنك بالكواكب، وتحويل الوحدات. كل الأرقام محسوبة بمعادلات فلكية أو من ناسا، مو تقريب."""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from zhoo.core import geo, moon, sun, units
from zhoo.core import space_art
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.normalize import normalize
from zhoo.data import sky_bank as SB
from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup

BAGHDAD = timezone(timedelta(hours=3))
DAYS = ("الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")


def _when(dt: datetime, now: datetime) -> str:
    local = dt.astimezone(BAGHDAD)
    days = (local.date() - now.astimezone(BAGHDAD).date()).days
    rel = T.MOON_TODAY if days == 0 else T.MOON_TOMORROW if days == 1 else T.MOON_IN_DAYS.format(n=days)
    return T.MOON_WHEN.format(day=DAYS[local.weekday()], date=local.strftime("%d-%m-%Y"),
                              time=local.strftime("%H:%M"), rel=rel)


def moon_text(now: datetime) -> tuple[str, float]:
    e = moon.elongation(now)
    emoji, name = moon.phase(e)
    pct = moon.illumination(e) * 100
    full, new = moon.next_phase(180, now), moon.next_phase(0, now)
    bar = round(pct / 10)
    text = T.MOON.format(emoji=emoji, name=name, pct=f"{pct:.0f}", bar="🌕" * bar + "🌑" * (10 - bar),
                         age=f"{moon.age_days(e):.1f}", trend=T.MOON_WAXING if e < 180 else T.MOON_WANING,
                         full=_when(full, now), new=_when(new, now))
    return text, e


@registry.command("moon", ("القمر", "القمر اليوم", "طور القمر", "متى البدر"), section="space",
                  description="طور القمر الحقيقي اليوم بصورته، ومتى البدر والمحاق الجايين 🌙", order=40)
async def cmd_moon(cx: CommandContext) -> None:
    from zhoo.systems import space
    now = datetime.now(timezone.utc)
    text, e = moon_text(now)
    step = round(e / 4) % 90                          # 90 صورة بكل الدورة، كل وحدة ترتسم مرة وحدة بس
    await space._send_card(cx.bot, cx.services, cx.chat.id, f"moon{step}", lambda: space_art.moon_png(step * 4),
                           text, None, cx.message.message_id)



# ── الشمس اليوم ☀️ ───────────────────────────────────
SUN_CITIES = SB.sun_cities()
_CURVE_STEP = 4                                       # دقايق بين كل نقطتين بمسار الشمس


def _clock(dt: datetime | None, tz) -> str | None:
    if dt is None:
        return None
    t = dt.astimezone(tz)
    return f"{t.hour % 12 or 12}:{t.minute:02d} {'ص' if t.hour < 12 else 'م'}"


def counted(n: int, forms: tuple[str, str, str, str]) -> str:
    """العدد ويه الكلمة بصيغتها الصحيحة: ساعة، ساعتين، 5 ساعات، 11 ساعة."""
    one, two, few, many = forms
    return one if n == 1 else two if n == 2 else few.format(n=n) if 3 <= n % 100 <= 10 else many.format(n=n)


def _hm(minutes: float) -> str:
    m = int(round(minutes))
    h, mm = divmod(m, 60)
    if h and mm:
        return T.SUN_HM.format(h=counted(h, T.HOURS_FORMS), m=counted(mm, T.MINUTES_FORMS))
    return counted(h, T.HOURS_FORMS) if h else counted(mm, T.MINUTES_FORMS)


def _length(ev: dict) -> float | None:
    if ev["sunrise"] and ev["sunset"]:
        return (ev["sunset"] - ev["sunrise"]).total_seconds() / 60
    return None


def sun_view(city: tuple, now: datetime) -> tuple[str, object]:
    """(الكلام، دالة الصورة) للمدينة بهاللحظة."""
    from zoneinfo import ZoneInfo
    shown, lat, lon, tzname = city
    tz = ZoneInfo(tzname)
    local = now.astimezone(tz)
    today = local.date()
    ev = sun.day_events(today, lat, lon)
    length, before = _length(ev), _length(sun.day_events(today - timedelta(days=1), lat, lon))
    if length is None:
        alt_noon = sun.max_altitude(today, lat, lon)
        length_txt, change = (counted(24, T.HOURS_FORMS) if alt_noon > 0 else T.SUN_NO_DAY), ""
    else:
        length_txt = _hm(length)
        diff = length - before if before is not None else 0
        change = (T.SUN_SAME if abs(diff) < 0.5 else T.SUN_LONGER.format(m=_hm(diff)) if diff > 0
                  else T.SUN_SHORTER.format(m=_hm(-diff)))
    noon_alt = sun.max_altitude(today, lat, lon)
    low_alt = sun.altitude(ev["noon"] + timedelta(hours=12), lat, lon)     # أوطى نقطة (نص الليل الشمسي)
    no_rise = T.SUN_ALWAYS_UP if noon_alt > 0 and low_alt > -0.833 else T.SUN_ALWAYS_DOWN
    no_twilight = T.SUN_NO_DUSK if low_alt > -6 else T.SUN_NO_LIGHT
    alt = sun.altitude(now, lat, lon)
    now_line = (T.SUN_ABOVE if alt > -0.833 else T.SUN_BELOW).format(a=f"{abs(alt):.0f}")
    # الحدث الجاي (الشروق أو الغروب) اليوم أو باچر
    nxt = ""
    tomorrow = sun.day_events(today + timedelta(days=1), lat, lon)
    upcoming = sorted((t, k) for k, t in (("sunrise", ev["sunrise"]), ("sunset", ev["sunset"]),
                                          ("sunrise", tomorrow["sunrise"]), ("sunset", tomorrow["sunset"]))
                      if t and t > now)
    if upcoming:
        t, k = upcoming[0]
        nxt = (T.SUN_NEXT_RISE if k == "sunrise" else T.SUN_NEXT_SET).format(left=_hm((t - now).total_seconds() / 60))
    text = T.SUN.format(
        city=shown, day=DAYS[local.weekday()], date=local.strftime("%d-%m-%Y"),
        dawn=_clock(ev["dawn"], tz) or no_twilight, sunrise=_clock(ev["sunrise"], tz) or no_rise,
        noon=_clock(ev["noon"], tz), maxalt=f"{sun.max_altitude(today, lat, lon):.0f}",
        sunset=_clock(ev["sunset"], tz) or no_rise, dusk=_clock(ev["dusk"], tz) or no_twilight,
        length=length_txt, change=change, now=now_line, next=nxt,
    ).rstrip()

    midnight = datetime(today.year, today.month, today.day, tzinfo=tz)
    n = 24 * 60 // _CURVE_STEP + 1

    def idx(t):
        return None if t is None else max(0, min(n - 1, round((t - midnight).total_seconds() / 60 / _CURVE_STEP)))

    def render():
        curve = [sun.altitude(midnight + timedelta(minutes=k * _CURVE_STEP), lat, lon) for k in range(n)]
        return space_art.sun_png(curve, idx(now), idx(ev["sunrise"]), idx(ev["sunset"]))
    return text, render


@registry.command("sun", ("الشمس", "الشروق", "الغروب", "الشروق والغروب", "متى الغروب", "متى الشروق"),
                  section="space", args="text", usage="المدينة (اختياري، بغداد إذا ما كتبت)",
                  description="الشروق والغروب وطول النهار لأي محافظة أو مدينة، ويه صورة السماء هسه ☀️",
                  where="any", order=41)
async def cmd_sun(cx: CommandContext) -> None:
    from zhoo.systems import space
    key = normalize((cx.raw_args or "بغداد").replace("في ", "").replace("ب ", "").strip())
    city = SUN_CITIES.get(key) or (SUN_CITIES.get(key[1:]) if key.startswith("ب") else None)
    if city is None:
        await cx.reply(T.SUN_UNKNOWN)
        return
    try:
        text, render = sun_view(city, datetime.now(timezone.utc))
    except Exception:                                  # قاعدة المناطق الزمنية ما موجودة بالسيرفر
        await cx.reply(T.SUN_NO_TZ)
        return
    await space._send_card(cx.bot, cx.services, cx.chat.id, None, render, text, None, cx.message.message_id)


# ── المجموعة الشمسية 🪐 ──────────────────────────────
def _solar_args(key: str) -> dict:
    d = SB.SOLAR[key]
    return dict(palette=d[8], rings=d[10], bands=d[11], craters=d[12], glow=d[9])


def _solar_seed(key: str) -> int:
    return 90000 + list(SB.SOLAR).index(key) * 17


def find_solar(text: str) -> str | None:
    t = normalize((text or "").replace("كوكب", "").strip())
    for name, key in SB.SOLAR_ALIASES.items():
        if t == normalize(name):
            return key
    return None


def solar_card(key: str) -> str:
    d = SB.SOLAR[key]
    earth = SB.SOLAR["earth"][2]
    if key == "earth":
        ratio = T.SOLAR_RATIO_EARTH
    elif d[2] > earth:
        ratio = T.SOLAR_RATIO_BIG.format(x=f"{d[2] / earth:.1f}".rstrip("0").rstrip("."))
    else:
        ratio = T.SOLAR_RATIO_SMALL.format(x=round(d[2] / earth * 100))
    weight = "" if key == "earth" else T.SOLAR_WEIGHT.format(w=f"{70 * SB.GRAVITY[key] / SB.EARTH_G:.0f}")
    return T.SOLAR_CARD.format(head=T.title(T.SOLAR_TITLES[key], d[1]), fact=d[7], d=f"{d[2]:,}", ratio=ratio,
                               dist=d[3], day=d[4], year=d[5], temp=d[6], weight=weight)


def solar_keyboard(exclude: str | None = None) -> InlineKeyboardMarkup:
    bs = [Btn(f"{d[1]} {d[0]}", callback_data=f"ss:{k}") for k, d in SB.SOLAR.items() if k != exclude]
    rows = [bs[i:i + 4] for i in range(0, len(bs), 4)]
    if exclude:
        rows.append([Btn(T.SOLAR_BTN_ALL, callback_data="ss:all")])
    return InlineKeyboardMarkup(rows)


async def send_solar_planet(bot, svc, chat_id: int, key: str, reply_to: int | None = None) -> None:
    from zhoo.systems import space
    await space._send_card(bot, svc, chat_id, f"sol{key}",
                           lambda: space_art.planet_png(_solar_seed(key), **_solar_args(key)),
                           solar_card(key), solar_keyboard(key), reply_to)


def solar_view() -> tuple[str, object]:
    lines = [T.SOLAR_HEAD]
    for n, (k, d) in enumerate(SB.SOLAR.items(), 1):
        lines.append(T.SOLAR_LINE.format(n=n, emoji=d[1], name=d[0], d=f"{d[2]:,}", dist=d[3]))
    lines.append(T.SOLAR_FOOT)

    def render():
        tiles = [(lambda k=k: space_art.planet_rgb(_solar_seed(k), **_solar_args(k), S=170)) for k in SB.SOLAR]
        return space_art.sheet_png(tiles, 4, 170, [d[9] for d in SB.SOLAR.values()])
    return "\n".join(lines), render


async def send_solar_system(bot, svc, chat_id: int, reply_to: int | None = None) -> None:
    from zhoo.systems import space
    text, render = solar_view()
    await space._send_card(bot, svc, chat_id, "solar_all", render, text, solar_keyboard(), reply_to)


@registry.command("solar_system", ("المجموعة الشمسية", "المجموعه الشمسيه", "النظام الشمسي", "كواكب المجموعة الشمسية"),
                  section="space", description="كواكب المجموعة الشمسية الحقيقية بصورها ومعلوماتها 🪐",
                  where="any", order=42)
async def cmd_solar(cx: CommandContext) -> None:
    await send_solar_system(cx.bot, cx.services, cx.chat.id, cx.message.message_id)


async def on_solar_button(q, msg, svc, bot, key: str) -> None:
    await q.answer()
    if key == "all":
        await send_solar_system(bot, svc, msg.chat.id)
    elif key in SB.SOLAR:
        await send_solar_planet(bot, svc, msg.chat.id, key)


# ── عمري ووزني بالكواكب ──────────────────────────────
def planet_age_text(born: date, today: date) -> str | None:
    days = (today - born).days
    if days < 0:
        return None
    lines, soonest = [], None
    for key, period in SB.ORBIT_DAYS.items():
        d = SB.SOLAR[key]
        left = int(period - days % period) if days % period else 0
        left = left or int(period)
        lines.append(T.PLANET_AGE_LINE.format(emoji=d[1], name=d[0], age=f"{days / period:,.2f}", left=f"{left:,}"))
        if soonest is None or left < soonest[1]:
            soonest = (d[0], left)
    return T.PLANET_AGE.format(days=f"{days:,}", lines="\n".join(lines), soon=soonest[0], left=f"{soonest[1]:,}")


@registry.command("planet_age", ("عمري بالكواكب", "عمري على الكواكب", "عمري بالفضاء"), section="space",
                  args="text", usage="تاريخ الميلاد (يوم-شهر-سنة)",
                  description="عمرك بسنين كل كوكب، ومتى عيد ميلادك على المريخ 🎂", where="any", order=43)
async def cmd_planet_age(cx: CommandContext) -> None:
    from zhoo.systems.tools import parse_date
    born = parse_date(cx.raw_args or "")
    if born is None:
        await cx.reply(T.PLANET_AGE_HOW)
        return
    text = planet_age_text(born, datetime.now(BAGHDAD).date())
    await cx.reply(text or T.PLANET_AGE_FUTURE)


def planet_weight_text(w: Decimal) -> str:
    rows = [("mercury", None), ("venus", None), ("moon", SB.MOON), ("mars", None), ("jupiter", None),
            ("saturn", None), ("uranus", None), ("neptune", None)]
    lines = []
    for key, override in rows:
        name, emoji = override or (SB.SOLAR[key][0], SB.SOLAR[key][1])
        value = w * Decimal(str(SB.GRAVITY[key])) / Decimal(str(SB.EARTH_G))
        lines.append(T.PLANET_WEIGHT_LINE.format(emoji=emoji, name=name, w=f"{value:.1f}"))
    return T.PLANET_WEIGHT.format(w=f"{w.normalize():f}", lines="\n".join(lines))


@registry.command("planet_weight", ("وزني بالكواكب", "وزني على الكواكب", "وزني بالفضاء"), section="space",
                  args="text", usage="الوزن بالكيلو", description="شكد يصير وزنك على القمر والمريخ والمشتري ⚖️",
                  where="any", order=44)
async def cmd_planet_weight(cx: CommandContext) -> None:
    raw = (cx.raw_args or "").translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789.")).replace("كغ", "").replace(
        "كيلو", "").strip()
    try:
        w = Decimal(raw)
    except Exception:
        w = None
    if w is None or not (1 <= w <= 500):
        await cx.reply(T.PLANET_WEIGHT_HOW)
        return
    await cx.reply(planet_weight_text(w))


# ── تحويل الوحدات 📏 ─────────────────────────────────
def units_text(raw: str) -> str:
    parsed = units.parse(raw)
    if parsed is None:
        return T.UNITS_HOW
    value, a, b = parsed
    result = units.convert(value, a, b)
    if result is None:
        return T.UNITS_MISMATCH.format(a=a[2], b=b[2])
    text = T.UNITS_RESULT.format(emoji=units.KIND_EMOJI[a[0]], a=units.fmt(value), ua=a[2], b=units.fmt(result),
                                 ub=b[2])
    if "دونم" in (a[2] + b[2]) and "متر مربع" not in (a[2], b[2]):
        text += T.UNITS_NOTE_DUNAM
    if a[0] == "data" and a[2] != b[2]:
        text += T.UNITS_NOTE_DATA
    if "غالون" in (a[2] + b[2]):
        text += T.UNITS_NOTE_GALLON
    return text


@registry.command("units", ("تحويل وحدات", "تحويل وحدة", "حول وحدة", "كم يساوي"), section="group", args="text",
                  usage="الرقم + الوحدة + الوحدة الثانية",
                  description="تحويل الطول والوزن والحرارة والمساحة والسرعة… بدقة 📏", where="any", order=63)
async def cmd_units(cx: CommandContext) -> None:
    await cx.reply(units_text(cx.raw_args or ""))



# ── القبلة 🕋 ─────────────────────────────────────────
def find_city(text: str) -> tuple | None:
    key = normalize((text or "").replace("في ", "").strip())
    if not key:
        return None
    return SUN_CITIES.get(key) or (SUN_CITIES.get(key[1:]) if key[:1] in ("ب", "و", "ل") else None)


def qibla_view(city: tuple) -> tuple[str, object] | None:
    shown, lat, lon, _ = city
    km = geo.distance_km((lat, lon), geo.KAABA)
    if km < 15:
        return None
    deg = geo.qibla((lat, lon))
    text = T.QIBLA.format(city=shown, deg=f"{deg:.1f}", dir=T.DIRECTIONS[geo.compass_index(deg)], km=f"{km:,.0f}")
    return text, (lambda: space_art.compass_png(deg))


@registry.command("qibla", ("القبلة", "القبله", "اتجاه القبلة", "اتجاه القبله"), section="space", args="text",
                  usage="المدينة (اختياري، بغداد إذا ما كتبت)",
                  description="اتجاه القبلة بالدرجة لأي مدينة، ويه صورة بوصلة 🕋", where="any", order=45)
async def cmd_qibla(cx: CommandContext) -> None:
    from zhoo.systems import space
    city = find_city(cx.raw_args or "بغداد")
    if city is None:
        await cx.reply(T.QIBLA_UNKNOWN)
        return
    view = qibla_view(city)
    if view is None:
        await cx.reply(T.QIBLA_IN_MECCA)
        return
    text, render = view
    key = f"qibla{round(geo.qibla(city[1:3]) * 2)}"           # كل نص درجة إلها صورة وحدة تنحفظ
    await space._send_card(cx.bot, cx.services, cx.chat.id, key, render, text, None, cx.message.message_id)


# ── المسافة بين مدينتين 📏 ─────────────────────────────
def parse_two_cities(raw: str) -> tuple[tuple, tuple] | None:
    words = [w for w in (raw or "").replace("-", " ").replace("←", " ").split() if w not in ("بين", "و", "الى", "إلى", "لـ", "ل")]
    for i in range(1, len(words)):
        a, b = find_city(" ".join(words[:i])), find_city(" ".join(words[i:]))
        if a and b:
            return a, b
    return None


def _tz_diff(a: tuple, b: tuple, now: datetime) -> str:
    from zoneinfo import ZoneInfo
    oa = now.astimezone(ZoneInfo(a[3])).utcoffset()
    ob = now.astimezone(ZoneInfo(b[3])).utcoffset()
    diff = (ob - oa).total_seconds() / 60
    if diff == 0:
        return T.DISTANCE_TZ_SAME
    an, bn = a[0].split(" ", 1)[-1], b[0].split(" ", 1)[-1]
    return (T.DISTANCE_TZ_AHEAD if diff > 0 else T.DISTANCE_TZ_BEHIND).format(a=an, b=bn, h=_hm(abs(diff)))


def distance_text(a: tuple, b: tuple, now: datetime) -> str:
    pa, pb = (a[1], a[2]), (b[1], b[2])
    km = geo.distance_km(pa, pb)
    deg = geo.bearing(pa, pb)
    return T.DISTANCE.format(a=a[0], b=b[0], a_name=a[0].split(" ", 1)[-1], km=f"{km:,.0f}",
                             mi=f"{km / 1.609344:,.0f}", deg=f"{deg:.0f}", dir=T.DIRECTIONS[geo.compass_index(deg)],
                             tz=_tz_diff(a, b, now), light=f"{km / geo.LIGHT_KM_S * 1000:.1f}")


@registry.command("distance", ("المسافة بين", "المسافه بين", "المسافة", "المسافه", "كم المسافة بين"), section="space",
                  args="text", usage="مدينتين", description="المسافة الحقيقية والاتجاه وفرق الوقت بين أي مدينتين 📏",
                  where="any", order=46)
async def cmd_distance(cx: CommandContext) -> None:
    pair = parse_two_cities(cx.raw_args)
    if pair is None:
        await cx.reply(T.DISTANCE_HOW)
        return
    a, b = pair
    if a[0] == b[0]:
        await cx.reply(T.DISTANCE_SAME)
        return
    try:
        text = distance_text(a, b, datetime.now(timezone.utc))
    except Exception:                                  # قاعدة المناطق الزمنية ما موجودة بالسيرفر
        await cx.reply(T.SUN_NO_TZ)
        return
    await cx.reply(text)


# ── الأرقام الرومانية 🏛 ────────────────────────────────
_ROMAN = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
          (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def to_roman(n: int) -> str:
    out = []
    for v, sym in _ROMAN:
        while n >= v:
            out.append(sym)
            n -= v
    return "".join(out)


def from_roman(s: str) -> int | None:
    """يقبل بس الصيغة الصحيحة (IV مو IIII)، حتى النتيجة تكون مضبوطة."""
    s = s.upper().strip()
    if not s or any(ch not in "MDCLXVI" for ch in s):
        return None
    vals = {"M": 1000, "D": 500, "C": 100, "L": 50, "X": 10, "V": 5, "I": 1}
    total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total if 1 <= total <= 3999 and to_roman(total) == s else None


@registry.command("roman", ("روماني", "رقم روماني", "ارقام رومانية", "الأرقام الرومانية"), section="group", args="text",
                  usage="رقم أو رقم روماني", description="تحويل الأرقام للروماني وبالعكس 🏛", where="any", order=64)
async def cmd_roman(cx: CommandContext) -> None:
    raw = (cx.raw_args or "").strip().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")).replace(",", "")
    if raw.isdigit() and 1 <= int(raw) <= 3999:
        await cx.reply(T.ROMAN_TO.format(n=f"{int(raw):,}", r=to_roman(int(raw))))
        return
    n = from_roman(raw)
    await cx.reply(T.ROMAN_FROM.format(r=raw.upper(), n=f"{n:,}") if n else T.ROMAN_HOW)

"""حساب الشمس الفلكي: الشروق والغروب والظهر الشمسي والشفق، وارتفاع الشمس بأي لحظة.

المعادلات من «حسابات موقع الشمس العامة» المعتمدة (NOAA)، مع تكرار الحساب على وقت الحدث نفسه
حتى تكون الدقة بحدود دقيقة. الأوقات كلها UTC والتحويل للتوقيت المحلي يصير بره هالملف.
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone

SUNRISE_ZENITH = 90.833        # مركز الشمس تحت الأفق بنص قطرها + انكسار الضوء بالجو
CIVIL_ZENITH = 96.0            # الشفق المدني: أول نور وآخر نور


def _gamma(d: date, minutes_utc: float) -> float:
    doy = d.timetuple().tm_yday
    days = 366 if (d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)) else 365
    return 2 * math.pi / days * (doy - 1 + (minutes_utc / 60 - 12) / 24)


def eq_time_and_decl(d: date, minutes_utc: float) -> tuple[float, float]:
    """(معادلة الزمن بالدقايق، الميل بالراديان) بلحظة معينة من اليوم."""
    g = _gamma(d, minutes_utc)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    return eqt, decl


def _event(d: date, lat: float, lon: float, zenith: float, rising: bool) -> float | None:
    """دقايق UTC من بداية اليوم للحدث، أو None إذا الشمس ما توصل هالزاوية هاليوم (المناطق القطبية)."""
    t = 720 - 4 * lon + (-360 if rising else 360)           # تقدير أولي
    for _ in range(3):
        eqt, decl = eq_time_and_decl(d, t)
        phi = math.radians(lat)
        x = math.cos(math.radians(zenith)) / (math.cos(phi) * math.cos(decl)) - math.tan(phi) * math.tan(decl)
        if not -1 <= x <= 1:
            return None
        ha = math.degrees(math.acos(x))
        t = 720 - 4 * (lon + (ha if rising else -ha)) - eqt
    return t


def solar_noon(d: date, lon: float) -> float:
    t = 720 - 4 * lon
    for _ in range(2):
        eqt, _ = eq_time_and_decl(d, t)
        t = 720 - 4 * lon - eqt
    return t


def altitude(dt_utc: datetime, lat: float, lon: float) -> float:
    """ارتفاع الشمس عن الأفق بالدرجات (سالب = تحت الأفق)."""
    dt_utc = dt_utc.astimezone(timezone.utc)
    minutes = dt_utc.hour * 60 + dt_utc.minute + dt_utc.second / 60
    eqt, decl = eq_time_and_decl(dt_utc.date(), minutes)
    ha = math.radians((minutes + eqt + 4 * lon) / 4 - 180)
    phi = math.radians(lat)
    cos_z = math.sin(phi) * math.sin(decl) + math.cos(phi) * math.cos(decl) * math.cos(ha)
    return 90 - math.degrees(math.acos(max(-1.0, min(1.0, cos_z))))


def _at(d: date, minutes: float | None) -> datetime | None:
    if minutes is None:
        return None
    return datetime(d.year, d.month, d.day, tzinfo=timezone.utc) + timedelta(minutes=minutes)


def day_events(d: date, lat: float, lon: float) -> dict[str, datetime | None]:
    """أحداث اليوم (UTC). «d» هو التاريخ المحلي، والحساب حوالين الظهر المحلي حتى ما يطفر يوم."""
    return {
        "dawn": _at(d, _event(d, lat, lon, CIVIL_ZENITH, True)),
        "sunrise": _at(d, _event(d, lat, lon, SUNRISE_ZENITH, True)),
        "noon": _at(d, solar_noon(d, lon)),
        "sunset": _at(d, _event(d, lat, lon, SUNRISE_ZENITH, False)),
        "dusk": _at(d, _event(d, lat, lon, CIVIL_ZENITH, False)),
    }


def max_altitude(d: date, lat: float, lon: float) -> float:
    return altitude(_at(d, solar_noon(d, lon)), lat, lon)

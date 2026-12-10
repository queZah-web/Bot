"""طور القمر بدقة فلكية (معادلات Meeus المختصرة، دقتها دقايق) بدون إنترنت."""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

SYNODIC = 29.530588853
_J2000 = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)


def _t(dt: datetime) -> float:
    """قرون يوليانية من J2000 (TT تقريباً = UTC + ~69 ثانية، الفرق ما يأثر هنا)."""
    return ((dt - _J2000).total_seconds() / 86400 + 69 / 86400) / 36525


def elongation(dt: datetime) -> float:
    """بُعد القمر عن الشمس بالدرجات (0..360): 0 محاق، 180 بدر."""
    t = _t(dt)
    d = math.radians((297.8501921 + 445267.1114034 * t - 0.0018819 * t * t) % 360)
    m = math.radians((357.5291092 + 35999.0502909 * t - 0.0001536 * t * t) % 360)
    mp = math.radians((134.9633964 + 477198.8675055 * t + 0.0087414 * t * t) % 360)
    # زاوية الطور i (Meeus 48.4)، والاستطالة الحقيقية = 180 - i
    i = (180 - math.degrees(d) - 6.289 * math.sin(mp) + 2.100 * math.sin(m) - 1.274 * math.sin(2 * d - mp)
         - 0.658 * math.sin(2 * d) - 0.214 * math.sin(2 * mp) - 0.110 * math.sin(d))
    return (180 - i) % 360


def illumination(e: float) -> float:
    """نسبة الجزء المضيء (0..1)."""
    return (1 - math.cos(math.radians(e))) / 2


def age_days(e: float) -> float:
    return e / 360 * SYNODIC


PHASES = (("🌑", "محاق"), ("🌒", "هلال متزايد"), ("🌓", "تربيع أول"), ("🌔", "أحدب متزايد"),
          ("🌕", "بدر"), ("🌖", "أحدب متناقص"), ("🌗", "تربيع ثاني"), ("🌘", "هلال متناقص"))


def phase(e: float) -> tuple[str, str]:
    return PHASES[int(((e + 22.5) % 360) // 45)]


def next_phase(target: float, start: datetime) -> datetime:
    """أقرب وقت بعد start توصل بيه الاستطالة لـ target (0 محاق، 180 بدر)، بدقة دقيقة."""
    def off(dt: datetime) -> float:
        return (elongation(dt) - target + 180) % 360 - 180      # من -180 لـ 180
    step = timedelta(hours=6)
    a = start
    fa = off(a)
    for _ in range(int(SYNODIC * 4) + 8):
        b = a + step
        fb = off(b)
        if fa < 0 <= fb and fb - fa < 90:                        # عبر الهدف (مو قفزة الالتفاف)
            for _ in range(30):
                mid = a + (b - a) / 2
                if off(mid) < 0:
                    a = mid
                else:
                    b = mid
            return b
        a, fa = b, fb
    raise RuntimeError("ما لگيت الطور")                          # pragma: no cover

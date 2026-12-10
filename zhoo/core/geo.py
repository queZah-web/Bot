"""حسابات الأرض: المسافة على سطح الكرة (هافرساين) والاتجاه الابتدائي (السمت) من نقطة لنقطة.

نصف قطر الأرض المتوسط 6371.0088 كم (المعتمد دولياً). الخطأ بسبب تفلطح الأرض أقل من 0.5%.
"""
from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0088
KAABA = (21.422487, 39.826206)
LIGHT_KM_S = 299_792.458


def distance_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(h)))


def bearing(a: tuple[float, float], b: tuple[float, float]) -> float:
    """الاتجاه من a لـ b بالدرجات من الشمال الحقيقي مع عقارب الساعة (0 – 360)."""
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def qibla(a: tuple[float, float]) -> float:
    return bearing(a, KAABA)


def compass_index(deg: float) -> int:
    """رقم الاتجاه من 8 اتجاهات (0 = شمال، 1 = شمال شرق، … 7 = شمال غرب)."""
    return int((deg % 360 + 22.5) // 45) % 8

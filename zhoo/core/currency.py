"""العملة 💱: اسم ورمز فلوس زهو عند الكل (زهرات 🌸، دينار عراقي IQD، دولار $).

النصوص مكتوبة برمز 🌸 بعد الأرقام، وهنا يتبدل الرمز قبل الإرسال (بـ safebot)، فتغيير العملة يشمل كل البوت فوراً.
الرمز يتبدل بس إذا جاي بعد رقم (حتى 🌸 اللي للزينة يبقى مثل ما هو).
وفيها تحويل الرقم لكلمات عربية: 1,700,474 ← «مليون وسبعمئة ألف وأربعمئة وأربعة وسبعون».
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Currency:
    key: str
    name: str          # المفرد: زهرة / دينار عراقي / دولار
    plural: str        # 3–10: زهرات / دنانير عراقية / دولارات
    symbol: str        # 🌸 / IQD / $
    emoji: str


CURRENCIES: dict[str, Currency] = {
    "flower": Currency("flower", "زهرة", "زهرات", "🌸", "🌸"),
    "iqd": Currency("iqd", "دينار عراقي", "دنانير عراقية", "IQD", "🇮🇶"),
    "usd": Currency("usd", "دولار", "دولارات", "$", "💵"),
}
DEFAULT = "flower"
KEY = "currency"
_current = DEFAULT


def current() -> Currency:
    return CURRENCIES[_current]


def set_current(key: str | None) -> None:
    global _current
    _current = key if key in CURRENCIES else DEFAULT


def find(text: str) -> Currency | None:
    t = (text or "").replace("ال", "", 1).strip().lower()
    for words, key in (
        (("دينار", "دينار عراقي", "عراقي", "iqd", "دنانير"), "iqd"),
        (("دولار", "دولار امريكي", "دولار أمريكي", "usd", "$", "دولارات"), "usd"),
        (("زهرات", "زهره", "زهرة", "زهور", "🌸"), "flower"),
    ):
        for w in words:
            w2 = w.replace("ال", "", 1) if w.startswith("ال") else w
            if t == w2 or t.startswith(w2):
                return CURRENCIES[key]
    return None


# رقم (بفوارز) + وسم اختياري + مسافة + 🌸
_SYM = re.compile(r"(\d[\d,٬.]*(?:</b>|</code>|</i>)?)(\s*)🌸")
_WORD = re.compile(r"(\d[\d,٬]*(?:</b>|</code>)?)(\s+)(زهرات|زهرة|زهره)(?![ء-ي])")


def apply(text):
    """يبدّل رمز العملة بالنص الطالع حسب العملة الحالية."""
    if _current == DEFAULT or not isinstance(text, str) or "🌸" not in text and "زهر" not in text:
        return text
    c = current()
    text = _SYM.sub(lambda m: f"{m.group(1)} {c.symbol}", text)
    return _WORD.sub(lambda m: f"{m.group(1)} {c.symbol}", text)


# ── الرقم بالكلمات ────────────────────────────────────
_ONES = ("", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة",
         "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر", "ستة عشر", "سبعة عشر", "ثمانية عشر",
         "تسعة عشر")
_TENS = ("", "", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون")
_HUNDREDS = ("", "مئة", "مئتان", "ثلاثمئة", "أربعمئة", "خمسمئة", "ستمئة", "سبعمئة", "ثمانمئة", "تسعمئة")
# (المفرد، المثنى، الجمع 3–10)
_SCALES = (("", "", ""), ("ألف", "ألفان", "آلاف"), ("مليون", "مليونان", "ملايين"),
           ("مليار", "ملياران", "مليارات"), ("تريليون", "تريليونان", "تريليونات"),
           ("كوادريليون", "كوادريليونان", "كوادريليونات"))


def _below_1000(n: int) -> str:
    parts = []
    h, r = divmod(n, 100)
    if h:
        parts.append(_HUNDREDS[h])
    if r:
        if r < 20:
            parts.append(_ONES[r])
        else:
            t, o = divmod(r, 10)
            parts.append(f"{_ONES[o]} و{_TENS[t]}" if o else _TENS[t])
    return " و".join(parts)


def words(n: int) -> str:
    """رقم صحيح ← كلمات عربية فصحى."""
    if n == 0:
        return "صفر"
    if n < 0:
        return "سالب " + words(-n)
    groups = []
    i = 0
    while n:
        n, g = divmod(n, 1000)
        groups.append((i, g))
        i += 1
    if i > len(_SCALES):
        return f"{n:,}"
    out = []
    for scale, g in reversed(groups):
        if not g:
            continue
        one, two, many = _SCALES[scale]
        if scale == 0:
            out.append(_below_1000(g))
        elif g == 1:
            out.append(one)
        elif g == 2:
            out.append(two)
        elif 3 <= g <= 10:
            out.append(f"{_below_1000(g)} {many}")
        else:
            out.append(f"{_below_1000(g)} {one}")
    return " و".join(out)


def noun(n: int, c: Currency | None = None) -> str:
    """اسم العملة المناسب للعدد (زهرة / زهرتان / زهرات...)."""
    c = c or current()
    r = n % 100
    if 3 <= r <= 10:
        return c.plural
    return c.name


def amount_words(n: int, c: Currency | None = None) -> str:
    c = c or current()
    return f"{words(n)} {noun(n, c)}"

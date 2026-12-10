"""كتابة الأسماء (عربي وإنگليزي) على الصور بدون أي مكتبة خارجية.

1. تشكيل الحروف العربية: كل حرف ياخذ شكله (منفصل، أول، وسط، آخر) حسب جيرانه، و«لا» تصير حرف واحد.
2. ترتيب الاتجاه: العربي من اليمين لليسار، والإنگليزي والأرقام تبقى من اليسار لليمين داخل السطر.
3. الرسم: حروف جاهزة من zhoo/data/card_font.py (شفافية ناعمة) تنرسم بلون وظل.
الحروف اللي ما موجودة بالخط (مثل الإيموجي) تنشال بهدوء.
"""
from __future__ import annotations

import base64
import struct
import zlib
from functools import lru_cache

# الحرف ← (منفصل، آخر، أول، وسط). الحروف اللي بيها شكلين بس ما تتصل باللي بعدها.
_FORMS: dict[str, tuple[int, ...]] = {
    "ء": (0xFE80,), "آ": (0xFE81, 0xFE82), "أ": (0xFE83, 0xFE84), "ؤ": (0xFE85, 0xFE86),
    "إ": (0xFE87, 0xFE88), "ئ": (0xFE89, 0xFE8A, 0xFE8B, 0xFE8C), "ا": (0xFE8D, 0xFE8E),
    "ب": (0xFE8F, 0xFE90, 0xFE91, 0xFE92), "ة": (0xFE93, 0xFE94), "ت": (0xFE95, 0xFE96, 0xFE97, 0xFE98),
    "ث": (0xFE99, 0xFE9A, 0xFE9B, 0xFE9C), "ج": (0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0),
    "ح": (0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4), "خ": (0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8), "د": (0xFEA9, 0xFEAA),
    "ذ": (0xFEAB, 0xFEAC), "ر": (0xFEAD, 0xFEAE), "ز": (0xFEAF, 0xFEB0),
    "س": (0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4), "ش": (0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8),
    "ص": (0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC), "ض": (0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0),
    "ط": (0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4), "ظ": (0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8),
    "ع": (0xFEC9, 0xFECA, 0xFECB, 0xFECC), "غ": (0xFECD, 0xFECE, 0xFECF, 0xFED0),
    "ف": (0xFED1, 0xFED2, 0xFED3, 0xFED4), "ق": (0xFED5, 0xFED6, 0xFED7, 0xFED8),
    "ك": (0xFED9, 0xFEDA, 0xFEDB, 0xFEDC), "ل": (0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0),
    "م": (0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4), "ن": (0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8),
    "ه": (0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC), "و": (0xFEED, 0xFEEE), "ى": (0xFEEF, 0xFEF0),
    "ي": (0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4),
    "پ": (0xFB56, 0xFB57, 0xFB58, 0xFB59), "چ": (0xFB7A, 0xFB7B, 0xFB7C, 0xFB7D), "ژ": (0xFB8A, 0xFB8B),
    "ک": (0xFB8E, 0xFB8F, 0xFB90, 0xFB91), "گ": (0xFB92, 0xFB93, 0xFB94, 0xFB95),
    "ی": (0xFBFC, 0xFBFD, 0xFBFE, 0xFBFF), "ـ": (0x640, 0x640, 0x640, 0x640),
}
_LAM_ALEF = {"آ": (0xFEF5, 0xFEF6), "أ": (0xFEF7, 0xFEF8), "إ": (0xFEF9, 0xFEFA), "ا": (0xFEFB, 0xFEFC)}
_ALIASES = {"ڤ": "ف", "ڨ": "ق", "ٱ": "ا", "ۀ": "ه", "ھ": "ه", "ہ": "ه", "ے": "ي", "ێ": "ي", "ۆ": "و", "ۇ": "و",
            "ڕ": "ر", "ڵ": "ل"}


def _is_harakah(ch: str) -> bool:
    return "ً" <= ch <= "ٟ" or ch == "ٰ"


def _dual(ch: str) -> bool:
    return len(_FORMS.get(ch, ())) == 4


def _joins_prev(ch: str) -> bool:
    return len(_FORMS.get(ch, ())) >= 2


def shape(text: str) -> str:
    """يحول النص العربي لأشكال الحروف المتصلة (بالترتيب المنطقي، قبل قلب الاتجاه)."""
    chars = [_ALIASES.get(c, c) for c in text if not _is_harakah(c)]
    out, i, n = [], 0, len(chars)
    while i < n:
        c = chars[i]
        prev = chars[i - 1] if i > 0 else ""
        joined_prev = bool(prev) and _dual(prev) and _joins_prev(c)
        if c == "ل" and i + 1 < n and chars[i + 1] in _LAM_ALEF:      # لا
            iso, fin = _LAM_ALEF[chars[i + 1]]
            out.append(chr(fin if joined_prev else iso))
            i += 2
            continue
        forms = _FORMS.get(c)
        if forms is None:
            out.append(c)
            i += 1
            continue
        nxt = chars[i + 1] if i + 1 < n else ""
        joins_next = _dual(c) and _joins_prev(nxt)
        if len(forms) == 1:
            k = 0
        elif joined_prev and joins_next:
            k = 3
        elif joined_prev:
            k = 1
        elif joins_next:
            k = 2
        else:
            k = 0
        out.append(chr(forms[k]))
        i += 1
    return "".join(out)


def _dir(ch: str) -> str:
    o = ord(ch)
    if 0x0600 <= o <= 0x06FF and not 0x0660 <= o <= 0x0669 or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF:
        return "R"
    if ch.isalnum():
        return "L"
    return "N"


def visual(text: str) -> str:
    """ترتيب العرض: سطر عربي يبدي من اليمين، والكلمات الإنگليزية والأرقام تبقى بترتيبها."""
    s = shape(text)
    if not any(_dir(c) == "R" for c in s):
        return s
    runs: list[list] = []                                       # [الاتجاه، النص]
    for c in s:
        d = _dir(c)
        if runs and runs[-1][0] == d:
            runs[-1][1] += c
        else:
            runs.append([d, c])
    for k, run in enumerate(runs):                              # المحايد (مسافات ورموز) ياخذ اتجاه جيرانه
        if run[0] == "N":
            left = runs[k - 1][0] if k > 0 else "R"
            right = runs[k + 1][0] if k + 1 < len(runs) else "R"
            run[0] = left if left == right else "R"
    merged: list[list] = []
    for d, t in runs:
        if merged and merged[-1][0] == d:
            merged[-1][1] += t
        else:
            merged.append([d, t])
    return "".join(t[::-1] if d == "R" else t for d, t in reversed(merged))


# ── الخط ───────────────────────────────────────────
@lru_cache(maxsize=4)
def font(size: int) -> tuple[int, int, dict[str, tuple]]:
    from zhoo.data.card_font import FONTS
    raw = zlib.decompress(base64.b64decode("".join(FONTS[size])))
    sz, ascent, descent = struct.unpack_from("<BBB", raw, 0)
    pos, glyphs = 3, {}
    while pos < len(raw):
        cp, adv, xo, yo, w, h = struct.unpack_from("<IBbbBB", raw, pos)
        pos += struct.calcsize("<IBbbBB")
        glyphs[chr(cp)] = (adv, xo, yo, w, h, raw[pos:pos + w * h])
        pos += w * h
    return ascent, descent, glyphs


def sizes() -> tuple[int, ...]:
    from zhoo.data.card_font import FONTS
    return tuple(sorted(FONTS, reverse=True))


def supported(text: str) -> str:
    """يشيل الحروف اللي ما يگدر يرسمها (إيموجي، لغات ثانية...) ويرتب المسافات."""
    glyphs = font(sizes()[-1])[2]
    keep = []
    for c in text:
        c = _ALIASES.get(c, c)
        if c in _FORMS or c in glyphs or c == " " or _is_harakah(c):
            keep.append(c)
    return " ".join("".join(keep).split())


def measure(text: str, size: int) -> int:
    glyphs = font(size)[2]
    return sum(glyphs[c][0] for c in visual(text) if c in glyphs)


def fit(text: str, max_w: int, prefer: int) -> tuple[str, int]:
    """أكبر حجم يدخل بالمساحة، وإذا ما دخل يقص النص ويحط «..»."""
    text = supported(text)
    for size in [s for s in sizes() if s <= prefer]:
        if measure(text, size) <= max_w:
            return text, size
    size = sizes()[-1]
    while text and measure(text + "..", size) > max_w:
        text = text[:-1]
    return (text.rstrip() + ".." if text else ""), size


def draw(R, G, B, x: int, y: int, text: str, size: int, col, *, align: str = "left", shadow: float = 0.45) -> int:
    """يرسم السطر (y = أعلى السطر). align: left / right (x = الحافة). يرجع العرض."""
    ascent, _, glyphs = font(size)
    vis = visual(text)
    width = sum(glyphs[c][0] for c in vis if c in glyphs)
    cx = x - width if align == "right" else x
    H, W = len(R), len(R[0])
    for dx, dy, a_mul, c in ((2, 2, shadow, (0, 0, 0)), (0, 0, 1.0, col)):
        px = cx
        for ch in vis:
            g = glyphs.get(ch)
            if g is None:
                continue
            adv, xo, yo, w, h, alpha = g
            for gy in range(h):
                yy = y + yo + gy + dy
                if not 0 <= yy < H:
                    continue
                rr, gg, bb = R[yy], G[yy], B[yy]
                row = gy * w
                for gx in range(w):
                    a = alpha[row + gx]
                    if a:
                        xx = px + xo + gx + dx
                        if 0 <= xx < W:
                            f = a / 255 * a_mul
                            rr[xx] = rr[xx] * (1 - f) + c[0] * f
                            gg[xx] = gg[xx] * (1 - f) + c[1] * f
                            bb[xx] = bb[xx] * (1 - f) + c[2] * f
            px += adv
    return width

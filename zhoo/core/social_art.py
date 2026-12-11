"""صور التفاعل: منصة المتفاعلين 🏆 ⋅ بطاقة المستوى ⭐ ⋅ بطاقة الترحيب 🌸.

نفس الرسام البسيط (بدون مكتبات خارجية)، والكتابة العربية عبر card_text.
"""
from __future__ import annotations

import math
import random

from zhoo.core import card_text as CT
from zhoo.core.space_art import _clip, _mix, encode_png

WHITE = (255, 255, 255)
SOFT = (225, 220, 245)
GOLD, SILVER, BRONZE = (246, 200, 80), (205, 212, 228), (214, 140, 90)
THEMES = {     # (لون فوگ، لون جوه، لون اللمعة)
    "zhoo": ((52, 26, 92), (150, 60, 130), (255, 170, 215)),
    "night": ((10, 14, 40), (40, 30, 90), (150, 170, 255)),
    "rose": ((120, 40, 80), (230, 120, 150), (255, 220, 230)),
    "sea": ((8, 40, 80), (30, 120, 150), (170, 240, 255)),
    "gold": ((50, 34, 10), (130, 90, 30), (255, 215, 120)),
    "green": ((8, 44, 36), (30, 110, 80), (170, 255, 210)),
    "fire": ((60, 14, 20), (170, 60, 40), (255, 190, 120)),
}


def _canvas(W: int, H: int, theme: str, seed: int):
    top, bottom, glow = THEMES.get(theme, THEMES["zhoo"])
    rnd = random.Random(seed)
    blobs = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(W * 0.15, W * 0.35), rnd.uniform(0.10, 0.25))
             for _ in range(4)]
    R, G, B = [], [], []
    for y in range(H):
        base = _mix(top, bottom, y / (H - 1))
        r, g, b = [base[0]] * W, [base[1]] * W, [base[2]] * W
        for cx, cy, s, amp in blobs:
            fy = math.exp(-((y - cy) / s) ** 2) * amp
            if fy < 0.005:
                continue
            for x in range(W):
                f = fy * math.exp(-((x - cx) / s) ** 2)
                if f > 0.004:
                    r[x] += (glow[0] - r[x]) * f
                    g[x] += (glow[1] - g[x]) * f
                    b[x] += (glow[2] - b[x]) * f
        R.append(r)
        G.append(g)
        B.append(b)
    for _ in range(W * H // 2500):                        # نجوم صغيرة ناعمة
        x, y = rnd.randrange(W), rnd.randrange(H)
        v = rnd.uniform(0.35, 0.9)
        R[y][x] += (255 - R[y][x]) * v
        G[y][x] += (255 - G[y][x]) * v
        B[y][x] += (255 - B[y][x]) * v
    return R, G, B


def _blend(R, G, B, x: int, y: int, col, a: float) -> None:
    R[y][x] += (col[0] - R[y][x]) * a
    G[y][x] += (col[1] - G[y][x]) * a
    B[y][x] += (col[2] - B[y][x]) * a


def _rrect(R, G, B, x0, y0, x1, y1, rad, col, alpha=1.0, col2=None) -> None:
    """مستطيل بزوايا مدورة (شفاف حسب alpha، وتدرّج لـ col2 إذا موجود)."""
    H, W = len(R), len(R[0])
    for y in range(max(0, y0), min(H, y1)):
        c = _mix(col, col2, (y - y0) / max(1, y1 - y0 - 1)) if col2 else col
        for x in range(max(0, x0), min(W, x1)):
            dx = max(x0 + rad - x - 0.5, 0, x - (x1 - rad) + 0.5)
            dy = max(y0 + rad - y - 0.5, 0, y - (y1 - rad) + 0.5)
            d = math.hypot(dx, dy) - rad
            if d < 1:
                _blend(R, G, B, x, y, c, alpha * min(1.0, 1 - d))


def _circle(R, G, B, cx, cy, r, col, alpha=1.0) -> None:
    H, W = len(R), len(R[0])
    for y in range(max(0, int(cy - r - 1)), min(H, int(cy + r + 2))):
        for x in range(max(0, int(cx - r - 1)), min(W, int(cx + r + 2))):
            d = math.hypot(x - cx, y - cy) - r
            if d < 1:
                _blend(R, G, B, x, y, col, alpha * min(1.0, 1 - d))


def _ring(R, G, B, cx, cy, r, width, ratio, col, back) -> None:
    """حلقة تقدّم تبدي من فوگ وتدور مع عقارب الساعة."""
    H, W = len(R), len(R[0])
    for y in range(max(0, int(cy - r - 2)), min(H, int(cy + r + 3))):
        for x in range(max(0, int(cx - r - 2)), min(W, int(cx + r + 3))):
            d = abs(math.hypot(x - cx, y - cy) - (r - width / 2)) - width / 2
            if d < 1:
                ang = (math.atan2(x - cx, -(y - cy)) / math.tau) % 1.0
                _blend(R, G, B, x, y, col if ang <= ratio else back, min(1.0, 1 - d))


def _flower(R, G, B, cx, cy, s, petal=(255, 205, 225), core=(255, 200, 90)) -> None:
    for i in range(5):
        a = i * math.tau / 5 - math.pi / 2
        _circle(R, G, B, cx + math.cos(a) * s, cy + math.sin(a) * s, s * 0.85, petal, 0.95)
    _circle(R, G, B, cx, cy, s * 0.6, core)


def _text(R, G, B, x, y, text, max_w, prefer, col=WHITE, align="center") -> int:
    """يكتب النص بأكبر حجم يدخل. align=center: x هو النص. يرجع الحجم."""
    t, size = CT.fit(text, max_w, prefer)
    if not t:
        return size
    if align == "center":
        CT.draw(R, G, B, int(x - CT.measure(t, size) / 2), y, t, size, col)
    else:
        CT.draw(R, G, B, x, y, t, size, col, align=align)
    return size


def _png(R, G, B) -> bytes:
    H, W = len(R), len(R[0])
    pix = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        r, g, b = R[y], G[y], B[y]
        for x in range(W):
            pix[i], pix[i + 1], pix[i + 2] = _clip(r[x]), _clip(g[x]), _clip(b[x])
            i += 3
    return encode_png(W, H, pix)


# ── منصة المتفاعلين 🏆 ───────────────────────────────
def podium_png(entries: list[tuple[str, str]], heading: str, sub: str = "", theme: str = "zhoo",
               W: int = 720, H: int = 440) -> bytes:
    """entries: لحد 3 (الاسم، الرقم) بالترتيب. الأول بالنص وأعلى، الثاني يسار، الثالث يمين."""
    R, G, B = _canvas(W, H, theme, 7)
    _text(R, G, B, W // 2, 22, heading, W - 80, 34)
    if sub:
        _text(R, G, B, W // 2, 66, sub, W - 80, 18, SOFT)
    slots = ((1, W // 2, 150, GOLD), (2, W // 2 - 210, 105, SILVER), (3, W // 2 + 210, 75, BRONZE))
    base, pw = H - 26, 180
    for rank, cx, height, col in slots:
        if rank > len(entries):
            continue
        name, value = entries[rank - 1]
        top = base - height
        _rrect(R, G, B, cx - pw // 2, top, cx + pw // 2, base, 16, _mix(col, WHITE, 0.15), 0.95, _mix(col, (40, 20, 50), 0.35))
        _text(R, G, B, cx, top + height // 2 - 14, str(rank), 60, 44 if rank == 1 else 34, WHITE)
        my = top - 130
        _circle(R, G, B, cx, my + 30, 30, _mix(col, WHITE, 0.2))
        _circle(R, G, B, cx, my + 30, 24, _mix(col, (60, 30, 40), 0.25))
        _text(R, G, B, cx, my + 16, {1: "1", 2: "2", 3: "3"}[rank], 40, 28, WHITE)
        if rank == 1:                                     # تاج صغير فوگ الأول
            for k in (-14, 0, 14):
                _circle(R, G, B, cx + k, my - 6 - (6 if k == 0 else 0), 5, GOLD)
            _rrect(R, G, B, cx - 18, my - 4, cx + 18, my + 2, 2, GOLD)
        _text(R, G, B, cx, my + 68, name, pw + 20, 22)
        _text(R, G, B, cx, my + 98, value, pw, 18, _mix(col, WHITE, 0.55))
    return _png(R, G, B)


# ── بطاقة المستوى ⭐ ─────────────────────────────────
def level_png(name: str, level: int, title: str, ratio: float, xp: str, left: str, pos: int,
              label: str = "المستوى", W: int = 720, H: int = 300) -> bytes:
    R, G, B = _canvas(W, H, "night", level * 31 + len(name))
    _rrect(R, G, B, 18, 18, W - 18, H - 18, 26, (255, 255, 255), 0.07)
    cx, cy, r = W - 140, H // 2, 96                       # الحلقة يمين (العربي يبدي من اليمين)
    _ring(R, G, B, cx, cy, r, 16, max(0.0, min(1.0, ratio)), (255, 170, 215), (80, 70, 120))
    _text(R, G, B, cx, cy - 50, str(level), 140, 44)
    _text(R, G, B, cx, cy + 4, label, 140, 22, SOFT)
    _text(R, G, B, cx, cy + 32, f"{int(ratio * 100)}%", 140, 18, (255, 200, 230))
    x1 = W - 270
    _text(R, G, B, x1, 48, name, 400, 34, WHITE, align="right")
    _text(R, G, B, x1, 100, title, 400, 22, (255, 205, 230), align="right")
    bx0, bx1, by = 50, x1, 168
    _rrect(R, G, B, bx0, by, bx1, by + 18, 9, (255, 255, 255), 0.15)
    fill = bx0 + int((bx1 - bx0) * max(0.0, min(1.0, ratio)))
    if fill - bx0 >= 18:
        _rrect(R, G, B, fill and bx1 - (fill - bx0), by, bx1, by + 18, 9, (255, 150, 200), 1.0, (190, 140, 255))
    _text(R, G, B, x1, 200, f"XP {xp}", 220, 22, WHITE, align="right")
    _text(R, G, B, bx0, 200, left, 220, 18, SOFT, align="left")
    _text(R, G, B, bx0, 44, f"#{pos}", 120, 34, GOLD, align="left")
    return _png(R, G, B)


# ── بطاقة الترحيب 🌸 ─────────────────────────────────
def welcome_png(name: str, group: str, number: int | None = None, hello: str = "أهلا وسهلا",
                W: int = 720, H: int = 340) -> bytes:
    R, G, B = _canvas(W, H, "rose", sum(map(ord, name)) & 0xFFFF)
    _rrect(R, G, B, 20, 20, W - 20, H - 20, 28, (255, 255, 255), 0.10)
    rnd = random.Random(len(name) * 7 + len(group))
    for _ in range(7):                                     # ورود صغيرة متناثرة بالأطراف
        side = rnd.random() < 0.5
        x = rnd.randint(40, 120) if side else rnd.randint(W - 120, W - 40)
        _flower(R, G, B, x, rnd.randint(50, H - 50), rnd.randint(6, 11), (255, 225, 235))
    _flower(R, G, B, W // 2, 66, 16)
    _text(R, G, B, W // 2, 104, hello, W - 240, 44)
    _text(R, G, B, W // 2, 168, name, W - 240, 34, (255, 240, 200))
    _text(R, G, B, W // 2, 226, group, W - 240, 22, (255, 235, 245))
    if number:
        _text(R, G, B, W // 2, 266, f"#{number:,}", 200, 18, (255, 220, 235))
    return _png(R, G, B)


# ── بطاقة المجموعة 🏡 ────────────────────────────────
def group_png(title: str, stats: list[tuple[str, str]], W: int = 720, H: int = 400) -> bytes:
    """اسم المجموعة فوگ، وتحته مربعات أرقام (لحد 6): (العنوان، الرقم)."""
    R, G, B = _canvas(W, H, "sea", sum(map(ord, title)) & 0xFFFF)
    _rrect(R, G, B, 18, 18, W - 18, H - 18, 26, WHITE, 0.07)
    _flower(R, G, B, W // 2, 52, 13, (200, 240, 255), (255, 220, 120))
    _text(R, G, B, W // 2, 76, title, W - 100, 34)
    stats = stats[:6]
    cols = 3 if len(stats) > 4 else max(1, len(stats))
    rows = (len(stats) + cols - 1) // cols
    bw, bh, gap = (W - 80 - (cols - 1) * 16) // cols, 96, 16
    top = 140 if rows == 2 else 190
    for i, (label, value) in enumerate(stats):
        r, c = divmod(i, cols)
        c = cols - 1 - c                                  # من اليمين لليسار
        x0 = 40 + c * (bw + gap)
        y0 = top + r * (bh + gap)
        _rrect(R, G, B, x0, y0, x0 + bw, y0 + bh, 18, WHITE, 0.12)
        _text(R, G, B, x0 + bw // 2, y0 + 14, value, bw - 20, 34, WHITE)
        _text(R, G, B, x0 + bw // 2, y0 + 60, label, bw - 20, 18, (190, 235, 255))
    return _png(R, G, B)


# ── الترقية 🎉 ───────────────────────────────────────
def levelup_png(name: str, level: int, title: str, hello: str = "مبروك", W: int = 640, H: int = 300) -> bytes:
    R, G, B = _canvas(W, H, "gold", level * 13 + len(name))
    rnd = random.Random(level)
    for _ in range(40):                                    # قصاصات ملونة
        x, y = rnd.randrange(20, W - 20), rnd.randrange(14, H - 14)
        col = rnd.choice(((255, 120, 170), (120, 200, 255), (255, 220, 110), (170, 255, 190), (220, 160, 255)))
        _rrect(R, G, B, x, y, x + rnd.randint(4, 8), y + rnd.randint(8, 13), 2, col, 0.6)
    cx, cy = 130, H // 2
    _circle(R, G, B, cx, cy, 86, (255, 225, 140), 0.35)
    _circle(R, G, B, cx, cy, 70, GOLD)
    _circle(R, G, B, cx, cy, 60, (180, 125, 30))
    _text(R, G, B, cx, cy - 28, str(level), 100, 44)
    x1 = W - 40
    _text(R, G, B, x1, 58, hello, W - 280, 44, WHITE, align="right")
    _text(R, G, B, x1, 128, name, W - 280, 34, (255, 240, 200), align="right")
    _text(R, G, B, x1, 188, title, W - 280, 22, (255, 225, 160), align="right")
    return _png(R, G, B)

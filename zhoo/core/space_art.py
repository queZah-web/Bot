"""رسم صور الكواكب والمجرات بـ Python نفسه (بدون أي مكتبة خارجية وبدون إنترنت).

كل صورة تنرسم من رقم ثابت، فنفس الكوكب يطلع بنفس الصورة دائماً. الناتج PNG يقبله تيليجرام.
الرسم بكسل بكسل: إضاءة كروية حقيقية، أشرطة سطح متموجة، فوهات، هالة غلاف جوي، حلقات أمامية وخلفية،
وسديم ونجوم بالخلفية.
"""
from __future__ import annotations

import math
import random
import struct
import zlib

SIZE = 360
_LIGHT = (-0.52, -0.58, 0.63)
_LN = math.sqrt(sum(v * v for v in _LIGHT))
LX, LY, LZ = (v / _LN for v in _LIGHT)


def _star_count(n: int, S: int) -> int:
    return n if S == SIZE else max(12, n * S * S // (SIZE * SIZE))


def available() -> bool:
    return True


# ── PNG ──────────────────────────────────────────────
def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_png(w: int, h: int, pix: bytearray) -> bytes:
    stride = w * 3
    raw = b"".join(b"\x00" + bytes(pix[y * stride:(y + 1) * stride]) for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(raw, 6)) + _chunk(b"IEND", b""))


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _clip(v: float) -> int:
    return 0 if v < 0 else 255 if v > 255 else int(v)


# ── الخلفية: سديم ناعم + نجوم ────────────────────────
def _background(rnd: random.Random, tint, n_blobs: int = 4, S: int = SIZE) -> tuple[list[list[float]], ...]:
    """يرجع (R, G, B) كصفوف أرقام. السديم مجموع بقع گاوسية قابلة للفصل (صف × عمود) حتى يكون سريع."""
    base = (4.0, 6.0, 16.0)
    blobs = []
    for _ in range(n_blobs):
        cx, cy = rnd.uniform(0, S), rnd.uniform(0, S)
        s = rnd.uniform(S * 0.16, S * 0.38)
        amp = rnd.uniform(0.18, 0.42)
        col = _mix(tint, (rnd.randint(40, 120), rnd.randint(20, 90), rnd.randint(90, 200)), rnd.uniform(0, 0.5))
        row = [math.exp(-((y - cy) / s) ** 2) for y in range(S)]
        cof = [math.exp(-((x - cx) / s) ** 2) for x in range(S)]
        blobs.append((row, cof, col[0] * amp, col[1] * amp, col[2] * amp))
    R, G, B = [], [], []
    for y in range(S):
        r = [base[0]] * S
        g = [base[1]] * S
        b = [base[2]] * S
        for row, cof, cr, cg, cb in blobs:
            fy = row[y]
            if fy < 0.01:
                continue
            kr, kg, kb = cr * fy, cg * fy, cb * fy
            for x in range(S):
                f = cof[x]
                if f > 0.01:
                    r[x] += kr * f
                    g[x] += kg * f
                    b[x] += kb * f
        R.append(r)
        G.append(g)
        B.append(b)
    return R, G, B


def _stars(rnd: random.Random, R, G, B, n: int, S: int = SIZE) -> None:
    for _ in range(n):
        x, y = rnd.randrange(1, S - 1), rnd.randrange(1, S - 1)
        v = rnd.randint(110, 255)
        tint = rnd.choice(((1, 1, 1), (0.8, 0.85, 1), (1, 0.85, 0.7)))
        R[y][x] = max(R[y][x], v * tint[0])
        G[y][x] = max(G[y][x], v * tint[1])
        B[y][x] = max(B[y][x], v * tint[2])
        if rnd.random() < 0.12:            # نجمة لامعة بصليب صغير
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                R[y + dy][x + dx] = max(R[y + dy][x + dx], v * 0.55 * tint[0])
                G[y + dy][x + dx] = max(G[y + dy][x + dx], v * 0.55 * tint[1])
                B[y + dy][x + dx] = max(B[y + dy][x + dx], v * 0.55 * tint[2])


def _to_png(R, G, B) -> bytes:
    S = len(R)
    pix = bytearray(S * S * 3)
    i = 0
    for y in range(S):
        r, g, b = R[y], G[y], B[y]
        for x in range(S):
            pix[i] = _clip(r[x])
            pix[i + 1] = _clip(g[x])
            pix[i + 2] = _clip(b[x])
            i += 3
    return encode_png(S, S, pix)


# ── الكوكب ───────────────────────────────────────────
def planet_png(seed: int, palette, *, rings: bool, bands: int, craters: int, glow, kind: str | None = None,
               moons: int | None = None) -> bytes:
    return _to_png(*planet_rgb(seed, palette, rings=rings, bands=bands, craters=craters, glow=glow, kind=kind,
                               moons=moons))


def planet_rgb(seed: int, palette, *, rings: bool, bands: int, craters: int, glow, S: int = SIZE,
               kind: str | None = None, detail: int | None = None, moons: int | None = None):
    """الكوكب كصفوف ألوان (R, G, B) بالحجم S. كل رقم يطلع كوكب مختلف: سطحه، ضوءه، ميلانه، حلقاته، وأقماره."""
    from zhoo.core import planet_art as PA
    rnd = random.Random(seed)
    R, G, B = _background(rnd, glow, S=S)
    _stars(rnd, R, G, B, _star_count(170, S), S=S)

    ang = rnd.uniform(-2.6, -0.5)                         # الضوء يجي من فوگ (يسار أو يمين)
    lx, ly = math.cos(ang) * 0.75, math.sin(ang) * 0.75
    light = (lx, ly, math.sqrt(max(0.05, 1 - lx * lx - ly * ly)))
    c = S / 2
    rad = rnd.uniform(0.29, 0.34) * S
    if rings:
        rad *= 0.68                                       # حتى الحلقات تدخل كاملة بالصورة
    tilt = rnd.uniform(-0.45, 0.45)
    spin = rnd.uniform(0, math.tau)
    detail = detail or (5 if S >= 300 else 3)

    # الأقمار (تنرسم قبل الكوكب، برّا حافته)
    moon_list = []
    n_moons = rnd.choice((0, 0, 1, 1, 2)) if moons is None else min(3, moons)   # نفس عدد أقمار الكوكب (لحد 3)
    used = []
    for _ in range(n_moons):
        a = rnd.uniform(0, math.tau)
        for _try in range(8):                             # الأقمار ما تتلاصق
            if all(abs(math.remainder(a - b, math.tau)) > 0.9 for b in used):
                break
            a = rnd.uniform(0, math.tau)
        used.append(a)
        dist = rad * rnd.uniform(1.4, 1.62) * (1.2 if rings else 1)
        mr = rad * rnd.uniform(0.09, 0.15)
        mx = min(S - mr - 3, max(mr + 3, c + math.cos(a) * dist))
        my = min(S - mr - 3, max(mr + 3, c + math.sin(a) * dist * 0.8))
        moon_list.append((mx, my, mr, _mix(rnd.choice(((200, 195, 185), (170, 160, 150), (215, 205, 190))), glow, 0.15)))
    for mx, my, mr, mc in moon_list:
        PA.moon_layer(R, G, B, S, mx, my, mr, mc, light)

    ring = None
    if rings:
        ring_t = rnd.uniform(0.2, 0.34)
        ring_rot = tilt * 0.6
        ring_c = _mix(palette[1], (235, 225, 205), rnd.uniform(0.3, 0.6))
        raw = [rnd.uniform(0.2, 1.0) for _ in range(24)]
        gap = rnd.uniform(0.45, 0.7)
        bands_ = []
        for i in range(64):
            t = i / 63 * 23
            j = min(int(t), 22)
            v = raw[j] + (raw[j + 1] - raw[j]) * (t - j)
            if gap < i / 63 < gap + 0.05:
                v *= 0.12
            bands_.append(v * (0.6 + 0.4 * math.sin(i / 63 * math.pi)))
        ring = (ring_t, math.cos(ring_rot), math.sin(ring_rot), ring_c, bands_)

    def ring_pass(front: bool) -> None:
        ring_t, cr, sr, rc, rb = ring
        inv = 1 / rad
        for y in range(S):
            dy0 = (y - c) * inv
            r_, g_, b_ = R[y], G[y], B[y]
            for x in range(S):
                dx0 = (x - c) * inv
                dx = dx0 * cr + dy0 * sr
                dy = -dx0 * sr + dy0 * cr
                q2 = dx * dx + (dy / ring_t) ** 2
                if not 1.69 < q2 < 4.6:
                    continue
                is_front = dy > 0
                if is_front != front:
                    continue
                if not front and dx0 * dx0 + dy0 * dy0 < 1:
                    continue                              # الخلفي مخفي ورا الكوكب
                q = math.sqrt(q2)
                a = rb[int((q - 1.3) / 0.85 * 63)] * (0.8 if front else 0.7)
                shade = 0.5 + 0.5 * max(0.0, 1 - abs(dx) / 2.2) if front else 0.55
                r_[x] = r_[x] * (1 - a) + rc[0] * a * shade
                g_[x] = g_[x] * (1 - a) + rc[1] * a * shade
                b_[x] = b_[x] * (1 - a) + rc[2] * a * shade

    if ring:
        ring_pass(False)
    PA.planet_layer(R, G, B, S, seed, palette, glow, kind=kind, rings=rings, craters=craters, rad=rad, cx=c, cy=c,
                    light=light, tilt=tilt, spin=spin, detail=detail)
    if ring:
        ring_pass(True)
    return R, G, B


# ── المجرة ───────────────────────────────────────────
SHAPES = ("spiral", "barred", "elliptical", "ring", "edge", "irregular", "merger")


def galaxy_png(seed: int, color, shape: str = "spiral") -> bytes:
    return _to_png(*galaxy_rgb(seed, color, shape))


def galaxy_rgb(seed: int, color, shape: str = "spiral", S: int = SIZE):
    """المجرة كصفوف ألوان حسب شكلها الحقيقي: حلزونية، بقضيب، إهليلجية، حلقية، من الحافة، غير منتظمة، متصادمة."""
    rnd = random.Random(seed)
    R, G, B = _background(rnd, color, 3, S=S)
    _stars(rnd, R, G, B, _star_count(140, S), S=S)
    c = S / 2
    rot = rnd.uniform(0, math.tau)
    cs, sn = math.cos(rot), math.sin(rot)
    from zhoo.core.planet_art import _noise
    scale = S * rnd.uniform(0.40, 0.46)
    core = rnd.choice(((255, 238, 205), (255, 245, 235), (255, 215, 170), (240, 235, 255)))
    col0 = _mix(color, (rnd.randint(60, 255), rnd.randint(60, 200), rnd.randint(120, 255)), rnd.uniform(0.0, 0.3))
    knot_col = rnd.choice(((255, 120, 190), (150, 190, 255), (255, 150, 120)))
    clump = rnd.uniform(0.3, 0.8)
    nz0 = rnd.uniform(0, 200)
    dusty = rnd.random() < 0.7
    if shape == "merger":
        _merger(rnd, R, G, B, col0, core, S)
        return R, G, B
    if shape == "irregular":
        _irregular(rnd, R, G, B, col0, core, S)
        return R, G, B
    arms = rnd.choice((2, 3, 4)) if shape != "barred" else 2
    twist = rnd.uniform(2.6, 3.6)
    squash = {"edge": rnd.uniform(0.13, 0.2), "elliptical": rnd.uniform(0.6, 0.9)}.get(shape, rnd.uniform(0.55, 0.7))
    width = rnd.uniform(0.42, 0.55)
    ring_r = rnd.uniform(0.62, 0.78)
    bar_len = rnd.uniform(0.32, 0.42)
    warm = _mix(core, col0, 0.35)
    for y in range(S):
        r_, g_, b_ = R[y], G[y], B[y]
        vy = (y - c) / scale
        for x in range(S):
            vx = (x - c) / scale
            ux = vx * cs + vy * sn
            uy0 = -vx * sn + vy * cs
            uy = uy0 / squash
            r = math.sqrt(ux * ux + uy * uy)
            if r > 1.15:
                continue
            fade = (1 - (r / 1.15) ** 2) ** 2           # يختفي بنعومة عند الأطراف (بدون حافة)
            if shape == "elliptical":
                v = math.exp(-(r / 0.22) ** 0.8) * 1.25 * fade
                col = _mix(core, warm, min(1.0, r * 1.3))
                r_[x] += col[0] * v
                g_[x] += col[1] * v
                b_[x] += col[2] * v
                continue
            bulge = math.exp(-(r / 0.16) ** 2)
            t = min(1.0, r * 1.4)
            col = _mix(core, col0, t)
            if shape == "ring":
                v = (math.exp(-((r - ring_r) / 0.07) ** 2) * 1.8 + math.exp(-r * 4) * 0.25) * fade
                bulge *= 1.2
            elif shape == "edge":
                disk = math.exp(-r * 2.6) * 1.5 + math.exp(-r * 6) * 0.8
                lane = 1 - 0.85 * math.exp(-(uy0 / 0.018) ** 2) * (1 if r > 0.08 else 0.4)
                v = disk * fade * lane
                bulge = math.exp(-((ux / 0.22) ** 2 + (uy0 / 0.16) ** 2)) * lane
            else:
                th = math.atan2(uy, ux)
                ph = (th - twist * math.log(r + 0.08)) * arms / math.tau
                dist = abs(ph - round(ph)) * math.tau / arms
                arm = math.exp(-(dist / width) ** 2) * math.exp(-r * 1.7)
                arm *= (1 - clump) + clump * 1.6 * _noise(ux * 5 + nz0, uy * 5, nz0)   # تكتلات طبيعية
                if dusty and r > 0.12:                    # غبار غامق على حافة الذراع
                    side = (ph - round(ph)) * math.tau / arms
                    arm *= 1 - 0.55 * math.exp(-((side + width * 0.55) / (width * 0.22)) ** 2)
                if shape == "barred" and r < bar_len:
                    q = r / bar_len
                    arm *= q * q * (3 - 2 * q)             # الأذرع تبدي من نهاية القضيب
                disk = math.exp(-r * 3.2) * 0.35
                v = (arm * 1.9 + disk) * fade
                if shape == "barred":
                    v += math.exp(-(ux / bar_len) ** 4 - (uy / 0.09) ** 2) * 1.4
            r_[x] += col[0] * v + core[0] * bulge
            g_[x] += col[1] * v + core[1] * bulge
            b_[x] += col[2] * v + core[2] * bulge
    # عناقيد نجمية لامعة
    n = _star_count(900, S)
    for _ in range(n):
        if shape == "elliptical":
            rr, th = abs(rnd.gauss(0, 0.35)), rnd.uniform(0, math.tau)
        elif shape == "ring":
            rr, th = ring_r + rnd.gauss(0, 0.05), rnd.uniform(0, math.tau)
        elif shape == "edge":
            rr, th = rnd.random() ** 1.6 * 0.8, rnd.choice((0, math.pi)) + rnd.gauss(0, 0.3)
        else:
            t = rnd.random() ** 0.7
            rr = 0.08 + t * 0.95
            th = math.log(rr + 0.08) * twist + rnd.randrange(arms) * math.tau / arms + rnd.gauss(0, 0.18)
        ux, uy = math.cos(th) * rr, math.sin(th) * rr * squash
        px = int(c + (ux * cs - uy * sn) * scale)
        py = int(c + (ux * sn + uy * cs) * scale)
        if 0 <= px < S and 0 <= py < S:
            v = rnd.uniform(0.35, 0.9) * (0.4 if shape in ("elliptical", "edge") else 1)
            kc = knot_col if shape in ("spiral", "barred", "ring") and rnd.random() < 0.18 else (255, 245, 235)
            R[py][px] += kc[0] * v
            G[py][px] += kc[1] * v
            B[py][px] += kc[2] * v
    return R, G, B


def _blobs(R, G, B, S, blobs) -> None:
    """يضيف بقع ضوء گاوسية (x, y, نصف القطر، الشدة، اللون) بالإحداثيات من 0 لـ 1."""
    for bx, by, br, amp, col in blobs:
        x0, x1 = max(0, int((bx - br * 2.5) * S)), min(S, int((bx + br * 2.5) * S) + 1)
        y0, y1 = max(0, int((by - br * 2.5) * S)), min(S, int((by + br * 2.5) * S) + 1)
        inv = 1 / (br * S)
        for y in range(y0, y1):
            fy = ((y - by * S) * inv) ** 2
            r_, g_, b_ = R[y], G[y], B[y]
            for x in range(x0, x1):
                f = fy + ((x - bx * S) * inv) ** 2
                if f < 6:
                    v = math.exp(-f) * amp
                    r_[x] += col[0] * v
                    g_[x] += col[1] * v
                    b_[x] += col[2] * v


def _irregular(rnd, R, G, B, color, core, S) -> None:
    cx, cy = 0.5 + rnd.uniform(-0.05, 0.05), 0.5 + rnd.uniform(-0.05, 0.05)
    blobs = [(cx, cy, 0.16, 0.55, _mix(core, color, 0.5))]
    for _ in range(14):
        blobs.append((cx + rnd.gauss(0, 0.13), cy + rnd.gauss(0, 0.1), rnd.uniform(0.025, 0.07),
                      rnd.uniform(0.35, 1.0), _mix(color, (170, 200, 255), rnd.random() * 0.6)))
    for _ in range(4):                                    # مناطق ولادة نجوم وردية
        blobs.append((cx + rnd.gauss(0, 0.12), cy + rnd.gauss(0, 0.09), rnd.uniform(0.012, 0.025),
                      rnd.uniform(0.8, 1.4), (255, 120, 170)))
    _blobs(R, G, B, S, blobs)
    for _ in range(_star_count(500, S)):
        x, y = int((cx + rnd.gauss(0, 0.14)) * S), int((cy + rnd.gauss(0, 0.1)) * S)
        if 0 <= x < S and 0 <= y < S:
            v = rnd.uniform(0.3, 0.85)
            R[y][x] += 240 * v
            G[y][x] += 240 * v
            B[y][x] += 255 * v


def _merger(rnd, R, G, B, color, core, S) -> None:
    """مجرتين متصادمتين: نواتين لامعتين وذيلين طويلين من النجوم."""
    a = rnd.uniform(0, math.tau)
    d = rnd.uniform(0.08, 0.13)
    cores = [(0.5 + math.cos(a) * d, 0.5 + math.sin(a) * d), (0.5 - math.cos(a) * d, 0.5 - math.sin(a) * d)]
    blobs = []
    for k, (x, y) in enumerate(cores):
        blobs.append((x, y, 0.035, 2.2, core))
        blobs.append((x, y, 0.09, 0.6, _mix(core, color, 0.5)))
        side = 1 if k == 0 else -1
        for j in range(1, 16):                          # الذيل: قوس يطلع من كل مجرة
            t = j / 15
            ang = a + side * (math.pi / 2) + t * 2.2 * side
            rr = 0.05 + t * 0.36
            blobs.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr, 0.035 + t * 0.02,
                          0.55 * (1 - t) + 0.12, _mix(color, (180, 200, 255), t * 0.4)))
    for _ in range(5):
        blobs.append((0.5 + rnd.gauss(0, 0.05), 0.5 + rnd.gauss(0, 0.05), 0.015, 1.2, (255, 120, 170)))
    _blobs(R, G, B, S, blobs)


# ── لوحات الصور (كذا صورة صغيرة بصورة وحدة ويه أرقام) ─────
_DIGITS = {
    "0": ("111", "101", "101", "101", "111"), "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"), "3": ("111", "001", "111", "001", "111"),
    "4": ("101", "101", "111", "001", "001"), "5": ("111", "100", "111", "001", "111"),
    "6": ("111", "100", "111", "101", "111"), "7": ("111", "001", "010", "010", "010"),
    "8": ("111", "101", "111", "101", "111"), "9": ("111", "101", "111", "001", "111"),
}


def _badge(pix: bytearray, W: int, x0: int, y0: int, label: str, accent) -> None:
    """رقم صغير بمربع داكن بزاوية الصورة (خط بكسلي بدون أي خطوط خارجية)."""
    k = 3                                                  # حجم البكسل
    w = len(label) * 4 * k + k * 2
    h = 5 * k + k * 3
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            i = (y * W + x) * 3
            edge = y in (y0, y0 + h - 1) or x in (x0, x0 + w - 1)
            col = accent if edge else (12, 12, 26)
            pix[i], pix[i + 1], pix[i + 2] = (int(col[0]), int(col[1]), int(col[2]))
    for n, ch in enumerate(label):
        rows = _DIGITS.get(ch)
        if not rows:
            continue
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit != "1":
                    continue
                for yy in range(k):
                    for xx in range(k):
                        x = x0 + k + 1 + n * 4 * k + rx * k + xx
                        y = y0 + k + 1 + ry * k + yy
                        i = (y * W + x) * 3
                        pix[i], pix[i + 1], pix[i + 2] = 255, 255, 255


def sheet_png(tiles, cols: int, tile: int, accents=None) -> bytes:
    """tiles: قائمة دوال كل وحدة ترجع (R, G, B) بحجم tile. يرسمها بشبكة ويحط رقم لكل وحدة (1، 2، 3...)."""
    gap = 6
    n = len(tiles)
    rows = max(1, (n + cols - 1) // cols)
    W = cols * tile + (cols + 1) * gap
    H = rows * tile + (rows + 1) * gap
    pix = bytearray(bytes((7, 9, 20)) * (W * H))
    for k, make in enumerate(tiles):
        R, G, B = make()
        col, row = k % cols, k // cols
        ox, oy = gap + col * (tile + gap), gap + row * (tile + gap)
        for y in range(tile):
            i = ((oy + y) * W + ox) * 3
            r, g, b = R[y], G[y], B[y]
            for x in range(tile):
                pix[i] = _clip(r[x])
                pix[i + 1] = _clip(g[x])
                pix[i + 2] = _clip(b[x])
                i += 3
        accent = accents[k] if accents else (255, 150, 200)
        _badge(pix, W, ox + 4, oy + 4, str(k + 1), accent)
    return encode_png(W, H, pix)


# ── القمر ────────────────────────────────────────────
def moon_png(elongation: float, S: int = SIZE) -> bytes:
    """القمر بطوره الحقيقي. elongation بالدرجات: 0 محاق، 90 تربيع أول، 180 بدر، 270 تربيع ثاني."""
    rnd = random.Random(1969)
    R, G, B = _background(rnd, (40, 50, 90), 2, S=S)
    _stars(rnd, R, G, B, _star_count(150, S), S=S)
    e = math.radians(elongation)
    lx, lz = math.sin(e), -math.cos(e)              # الشمس: يمين = متزايد، قدامنا = بدر
    c, rad = S / 2, S * 0.36
    maria = [(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.5), rnd.uniform(0.15, 0.32)) for _ in range(7)]
    craters = [(rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(0.02, 0.07)) for _ in range(40)]
    inv = 1 / rad
    for y in range(S):
        dy = (y - c) * inv
        r_, g_, b_ = R[y], G[y], B[y]
        for x in range(S):
            dx = (x - c) * inv
            d2 = dx * dx + dy * dy
            if d2 >= 1.0:
                if d2 < 1.25:                       # توهج خفيف حول القمر حسب نوره
                    h = (1 - (math.sqrt(d2) - 1) / 0.118) ** 2 * 0.18 * (1 + math.cos(e + math.pi)) / 2
                    if h > 0:
                        r_[x] += 220 * h
                        g_[x] += 220 * h
                        b_[x] += 235 * h
                continue
            nz = math.sqrt(1 - d2)
            base = 200.0
            for mx, my, mr in maria:
                ex, ey = dx - mx, dy - my
                e2 = (ex * ex + ey * ey) / (mr * mr)
                if e2 < 1:
                    base -= 70 * (1 - e2) ** 1.5
            for cx_, cy_, cr in craters:
                ex, ey = dx - cx_, dy - cy_
                e2 = (ex * ex + ey * ey) / (cr * cr)
                if e2 < 1:
                    base += -28 if e2 > 0.55 else 14
            lam = dx * lx + nz * lz
            # حد الظل ناعم شوية (مثل القمر الحقيقي)، والنص المظلم بيه ضوء الأرض الخافت
            lit = 0.035 + 0.965 * (min(1.0, max(0.0, lam * 4 + 0.5)) * (0.35 + 0.65 * max(0.0, lam)))
            v = base * lit
            edge = (1 - d2) * rad * 0.5
            pr, pg, pb = v, v * 0.98, v * 0.93
            if edge < 1:
                pr = r_[x] * (1 - edge) + pr * edge
                pg = g_[x] * (1 - edge) + pg * edge
                pb = b_[x] * (1 - edge) + pb * edge
            r_[x], g_[x], b_[x] = pr, pg, pb
    return _to_png(R, G, B)


# ── الشمس اليوم: السماء ومسار الشمس ────────────────────
def _sky_colors(alt: float):
    """لون السماء (فوق، تحت) حسب ارتفاع الشمس."""
    night = ((8, 12, 35), (22, 30, 64))
    dusk = ((38, 46, 105), (245, 140, 85))
    day = ((55, 125, 215), (175, 212, 245))
    if alt <= -8:
        return night
    if alt <= 2:
        t = (alt + 8) / 10
        return _mix(night[0], dusk[0], t), _mix(night[1], dusk[1], t)
    if alt <= 12:
        t = (alt - 2) / 10
        return _mix(dusk[0], day[0], t), _mix(dusk[1], day[1], t)
    return day


def sun_png(curve: list[float], now_i: int, rise_i: int | None, set_i: int | None) -> bytes:
    """curve: ارتفاع الشمس (درجات) لكل نقطة من اليوم المحلي من 12 بالليل لـ 12 بالليل.
    now_i: مكان هسه ⋅ rise_i/set_i: الشروق والغروب (أو None)."""
    W, H, top = 720, 300, 20
    horizon = 205
    n = len(curve)
    alt_now = curve[now_i]
    up, low = _sky_colors(alt_now)
    pix = bytearray(W * H * 3)

    def put(x, y, col, a=1.0):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            pix[i] = _clip(pix[i] * (1 - a) + col[0] * a)
            pix[i + 1] = _clip(pix[i + 1] * (1 - a) + col[1] * a)
            pix[i + 2] = _clip(pix[i + 2] * (1 - a) + col[2] * a)

    for y in range(H):
        if y < horizon:
            c = _mix(up, low, (y / horizon) ** 1.4)
        else:
            c = _mix((26, 30, 40), (10, 12, 18), (y - horizon) / (H - horizon))
        row = bytes((_clip(c[0]), _clip(c[1]), _clip(c[2]))) * W
        pix[y * W * 3:(y + 1) * W * 3] = row
    if alt_now < -4:                                         # نجوم بالليل
        rnd = random.Random(7)
        for _ in range(220):
            x, y = rnd.randrange(W), rnd.randrange(horizon - 4)
            v = rnd.randint(120, 255)
            put(x, y, (v, v, v + 0 if v > 250 else v), min(1.0, (-4 - alt_now) / 8))
    scale = (horizon - top - 10) / 90

    def ypos(a):
        return int(horizon - max(-22.0, a) * scale)
    # مسار الشمس (فوق الأفق ذهبي، تحته باهت ومنقط)
    prev = None
    for k in range(n):
        x = int(k * (W - 1) / (n - 1))
        y = ypos(curve[k])
        above = curve[k] > -0.833
        if prev and (above or k % 3 == 0):
            px, py = prev
            steps = max(abs(x - px), abs(y - py), 1)
            for s_ in range(steps + 1):
                xx = px + (x - px) * s_ // steps
                yy = py + (y - py) * s_ // steps
                for dy in (-1, 0, 1):
                    put(xx, yy + dy, (255, 214, 110) if above else (150, 150, 185), 0.9 if above else 0.45)
        prev = (x, y)
    # الأفق
    for x in range(W):
        put(x, horizon, (210, 200, 190), 0.6)
    # علامات الساعات: 0، 3، 6 … 24 ⋅ والأرقام 6 و12 و18
    for h in range(0, 25, 3):
        x = min(W - 1, int(h / 24 * (W - 1)))
        for y in range(horizon + 1, horizon + (10 if h % 6 == 0 else 5)):
            put(x, y, (200, 200, 210), 0.7)
        if h in (6, 12, 18):
            label = str(h)
            for nch, ch in enumerate(label):
                for ry, rowbits in enumerate(_DIGITS[ch]):
                    for rx, bit in enumerate(rowbits):
                        if bit == "1":
                            for yy in range(2):
                                for xx in range(2):
                                    put(x - len(label) * 4 + nch * 8 + rx * 2 + xx, horizon + 16 + ry * 2 + yy,
                                        (220, 220, 230))
    # الشروق والغروب: مثلث صغير على الأفق
    for idx in (rise_i, set_i):
        if idx is None:
            continue
        x = int(idx * (W - 1) / (n - 1))
        for k in range(7):
            for dx in range(-k, k + 1):
                put(x + dx, horizon - 8 + k, (255, 150, 70), 0.95)
    # الشمس هسه ويه هالة
    sx, sy = int(now_i * (W - 1) / (n - 1)), ypos(alt_now)
    bright = 1.0 if alt_now > -0.833 else 0.45
    for y in range(sy - 46, sy + 47):
        for x in range(sx - 46, sx + 47):
            d = math.hypot(x - sx, y - sy)
            if d <= 11:
                put(x, y, _mix((255, 250, 225), (255, 200, 90), d / 11), bright)
            elif d < 46:
                put(x, y, (255, 205, 110), ((46 - d) / 35) ** 2 * 0.55 * bright)
    return encode_png(W, H, pix)


# ── البوصلة: اتجاه القبلة ─────────────────────────────
def compass_png(bearing: float) -> bytes:
    """بوصلة بشمال أحمر، وسهم ذهبي باتجاه القبلة، والكعبة برأس السهم، والدرجة بالنص."""
    W = 360
    c = W / 2
    pix = bytearray(W * W * 3)

    def put(x, y, col, a=1.0):
        if 0 <= x < W and 0 <= y < W:
            i = (y * W + x) * 3
            pix[i] = _clip(pix[i] * (1 - a) + col[0] * a)
            pix[i + 1] = _clip(pix[i + 1] * (1 - a) + col[1] * a)
            pix[i + 2] = _clip(pix[i + 2] * (1 - a) + col[2] * a)

    for y in range(W):
        for x in range(W):
            d = math.hypot(x - c, y - c) / c
            v = max(0.0, 1 - d * 0.8)
            put(x, y, (14 + 22 * v, 18 + 26 * v, 34 + 40 * v))
    R = 150
    # الحلقة
    for y in range(W):
        for x in range(W):
            d = math.hypot(x - c, y - c)
            if abs(d - R) < 2.2:
                put(x, y, (215, 200, 170), 1 - abs(d - R) / 2.2)
            elif d < R - 2:
                put(x, y, (30, 36, 62), 0.35)

    def ray(deg, r0, r1, col, width=1.0, a=1.0):
        t = math.radians(deg)
        dx, dy = math.sin(t), -math.cos(t)
        steps = int((r1 - r0) * 2) + 1
        for k in range(steps):
            r = r0 + (r1 - r0) * k / max(1, steps - 1)
            x0, y0 = c + dx * r, c + dy * r
            w = int(math.ceil(width))
            for oy in range(-w, w + 1):
                for ox in range(-w, w + 1):
                    if ox * ox + oy * oy <= width * width:
                        put(int(x0 + ox), int(y0 + oy), col, a)

    for deg in range(0, 360, 10):                       # التدريجات
        long_ = deg % 90 == 0
        mid = deg % 30 == 0
        ray(deg, R - (18 if long_ else 12 if mid else 7), R - 3, (225, 215, 195), 1.2 if long_ else 0.6,
            0.95 if mid else 0.6)

    def tri(deg, r_tip, r_base, half, col):
        t = math.radians(deg)
        tip = (c + math.sin(t) * r_tip, c - math.cos(t) * r_tip)
        bl = (c + math.sin(t - half) * r_base, c - math.cos(t - half) * r_base)
        br = (c + math.sin(t + half) * r_base, c - math.cos(t + half) * r_base)
        xs, ys = [p[0] for p in (tip, bl, br)], [p[1] for p in (tip, bl, br)]
        for y in range(int(min(ys)), int(max(ys)) + 2):
            for x in range(int(min(xs)), int(max(xs)) + 2):
                s1 = (bl[0] - tip[0]) * (y - tip[1]) - (bl[1] - tip[1]) * (x - tip[0])
                s2 = (br[0] - bl[0]) * (y - bl[1]) - (br[1] - bl[1]) * (x - bl[0])
                s3 = (tip[0] - br[0]) * (y - br[1]) - (tip[1] - br[1]) * (x - br[0])
                if (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0):
                    put(x, y, col)

    tri(0, R + 16, R + 2, 0.07, (235, 70, 70))           # الشمال
    for deg in (90, 180, 270):
        tri(deg, R + 12, R + 2, 0.05, (200, 200, 215))
    # سهم القبلة
    ray(bearing, 0, R - 40, (240, 195, 90), 3.0)
    ray(bearing + 180, 0, 34, (150, 140, 120), 2.0, 0.8)
    tri(bearing, R - 22, R - 46, 0.12, (250, 205, 100))
    # الكعبة برأس السهم
    t = math.radians(bearing)
    kx, ky = c + math.sin(t) * (R - 4), c - math.cos(t) * (R - 4)
    for y in range(int(ky) - 11, int(ky) + 12):
        for x in range(int(kx) - 11, int(kx) + 12):
            if abs(x - kx) <= 10 and abs(y - ky) <= 10:
                band = -5 <= y - ky <= -2
                put(x, y, (220, 175, 70) if band else (12, 12, 14))
                if abs(x - kx) > 9 or abs(y - ky) > 9:
                    put(x, y, (220, 175, 70))
    # النص
    for y in range(int(c) - 9, int(c) + 10):
        for x in range(int(c) - 9, int(c) + 10):
            if (x - c) ** 2 + (y - c) ** 2 <= 64:
                put(x, y, (250, 225, 160))
    label = str(int(round(bearing)) % 360)
    k = 3
    width = len(label) * 4 * k
    x0, y0 = int(c - width / 2), int(c + 36)
    for n, ch in enumerate(label):
        for ry, rowbits in enumerate(_DIGITS[ch]):
            for rx, bit in enumerate(rowbits):
                if bit == "1":
                    for yy in range(k):
                        for xx in range(k):
                            put(x0 + n * 4 * k + rx * k + xx, y0 + ry * k + yy, (245, 235, 215))
    dx = x0 + width + 2                                   # علامة الدرجة °
    for y in range(y0 - 1, y0 + 6):
        for x in range(dx, dx + 7):
            d = math.hypot(x - dx - 3, y - y0 - 2)
            if 1.6 < d < 3.2:
                put(x, y, (245, 235, 215))
    return encode_png(W, W, pix)


# ── وردة المشنقة 🌸 (كل غلط توگع ورقة) ─────────────────
def flower_png(petals_left: int, total: int = 6, won: bool = False, W: int = 480, H: int = 360) -> bytes:
    """وردة بأوراقها الباقية، والأوراق اللي وگعت على الگاع. الفوز: وردة كاملة ويه لمعات."""
    rnd = random.Random(petals_left * 31 + (7 if won else 0))
    top, bot = ((255, 232, 240), (236, 220, 255)) if petals_left or won else ((215, 215, 225), (190, 190, 205))
    R = [[0.0] * W for _ in range(H)]
    G = [[0.0] * W for _ in range(H)]
    B = [[0.0] * W for _ in range(H)]
    ground = int(H * 0.82)
    for y in range(H):
        t = y / H
        col = _mix(top, bot, t) if y < ground else _mix((205, 230, 200), (170, 205, 165), (y - ground) / (H - ground))
        R[y] = [col[0]] * W
        G[y] = [col[1]] * W
        B[y] = [col[2]] * W

    def disc(cx, cy, rx, ry, col, a=1.0, rot=0.0):
        cr, sr = math.cos(rot), math.sin(rot)
        ext = int(max(rx, ry)) + 2
        for y in range(max(0, int(cy) - ext), min(H, int(cy) + ext + 1)):
            for x in range(max(0, int(cx) - ext), min(W, int(cx) + ext + 1)):
                dx, dy = x - cx, y - cy
                u, v = (dx * cr + dy * sr) / rx, (-dx * sr + dy * cr) / ry
                d = u * u + v * v
                if d < 1:
                    k = a * min(1.0, (1 - d) * max(rx, ry) * 0.5)
                    shade = 0.85 + 0.15 * (1 - d)
                    R[y][x] = R[y][x] * (1 - k) + col[0] * shade * k
                    G[y][x] = G[y][x] * (1 - k) + col[1] * shade * k
                    B[y][x] = B[y][x] * (1 - k) + col[2] * shade * k

    cx, cy = W * 0.5, H * 0.36
    wilt = 0 if petals_left or won else 1
    stem = (80, 150, 85) if not wilt else (130, 140, 100)
    # الساق تنحني إذا ذبلت
    for i in range(int(ground - cy)):
        t = i / (ground - cy)
        x = cx + math.sin(t * 2.2) * 6 + wilt * (1 - t) ** 2 * 40
        disc(x, cy + i, 4.2, 4.2, stem)
    disc(cx - 26, cy + 85, 26, 10, (95, 170, 95), rot=-0.5)                  # ورقتين خضر
    disc(cx + 28, cy + 115, 26, 10, (95, 170, 95), rot=0.5)
    pot_top = ground - 6
    for y in range(pot_top, min(H, pot_top + 58)):                           # السندانة
        half = 46 - (y - pot_top) * 0.25
        for x in range(int(cx - half), int(cx + half)):
            R[y][x], G[y][x], B[y][x] = 200, 120, 95
    for y in range(pot_top - 8, pot_top + 4):
        for x in range(int(cx - 54), int(cx + 54)):
            R[y][x], G[y][x], B[y][x] = 215, 135, 108

    petal = (255, 140, 185) if not won else (255, 120, 175)
    hx = cx + wilt * 40
    for k in range(total):
        ang = -math.pi / 2 + k * math.tau / total
        if k < petals_left or won:
            px, py = hx + math.cos(ang) * 34, cy + math.sin(ang) * 34
            disc(px, py, 30, 17, petal, rot=ang)
        else:                                                                 # ورقة وگعت
            side = -1 if k % 2 == 0 else 1                                    # يمين ويسار السندانة
            fx = cx + side * (85 + (k // 2) * 48) + rnd.uniform(-8, 8)
            disc(fx, ground + 18 + rnd.uniform(-4, 8), 18, 9, _mix(petal, (150, 110, 120), 0.35),
                 rot=rnd.uniform(-0.6, 0.6))
    disc(hx, cy + wilt * 10, 20, 20, (255, 205, 80) if not wilt else (160, 140, 100))
    if won:
        for _ in range(26):                                                  # لمعات الفوز
            sx, sy = rnd.uniform(20, W - 20), rnd.uniform(15, H * 0.7)
            s = rnd.uniform(3, 7)
            disc(sx, sy, s, s * 0.35, (255, 220, 120))
            disc(sx, sy, s * 0.35, s, (255, 220, 120))
    pix = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        r, g, b = R[y], G[y], B[y]
        for x in range(W):
            pix[i], pix[i + 1], pix[i + 2] = _clip(r[x]), _clip(g[x]), _clip(b[x])
            i += 3
    return encode_png(W, H, pix)


# ── البطاقة البنكية 💳 ─────────────────────────────────
CARD_STYLES = {           # (لون 1، لون 2، لون اللمعة)
    "zhoo": ((120, 70, 200), (235, 110, 170), (255, 220, 240)),
    "gold": ((150, 105, 25), (245, 205, 95), (255, 245, 200)),
    "diamond": ((40, 70, 120), (150, 210, 240), (235, 250, 255)),
    "rose": ((215, 90, 130), (255, 190, 205), (255, 240, 245)),
    "night": ((12, 16, 48), (70, 40, 120), (190, 170, 255)),
    "emerald": ((10, 90, 70), (60, 190, 140), (210, 255, 235)),
    "ocean": ((10, 60, 130), (40, 170, 210), (210, 245, 255)),
    "sunset": ((230, 90, 60), (250, 190, 90), (255, 240, 210)),
    "black": ((18, 18, 22), (60, 60, 70), (200, 200, 210)),
}


_LETTERS = {
    "Z": ("111", "001", "010", "100", "111"), "H": ("101", "101", "111", "101", "101"),
    "O": ("111", "101", "101", "101", "111"), "B": ("110", "101", "110", "101", "110"),
    "A": ("010", "101", "111", "101", "101"), "N": ("1001", "1101", "1011", "1001", "1001"),
    "K": ("1001", "1010", "1100", "1010", "1001"),
}


def _digits(R, G, B, x0: int, y0: int, text: str, k: int, col) -> None:
    x = x0
    for ch in text:
        rows = _DIGITS.get(ch) or _LETTERS.get(ch)
        if rows:
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        for yy in range(k):
                            for xx in range(k):
                                yy0, xx0 = y0 + ry * k + yy, x + rx * k + xx
                                # ظل خفيف حتى الأرقام تبين محفورة
                                R[yy0 + 1][xx0 + 1] *= 0.75
                                G[yy0 + 1][xx0 + 1] *= 0.75
                                B[yy0 + 1][xx0 + 1] *= 0.75
                                R[yy0][xx0], G[yy0][xx0], B[yy0][xx0] = col
        x += (len(rows[0]) + 1) * k if rows else 3 * k


def card_png(style: str, number: str, W: int = 640, H: int = 404, *, name: str | None = None,
             username: str | None = None, uid: int | None = None, title: str | None = None,
             show_number: bool = True) -> bytes:
    c1, c2, shine = CARD_STYLES.get(style, CARD_STYLES["zhoo"])
    rnd = random.Random(number)
    bg = (14, 12, 24)
    R = [[bg[0]] * W for _ in range(H)]
    G = [[bg[1]] * W for _ in range(H)]
    B = [[bg[2]] * W for _ in range(H)]
    m, rad = 22, 28
    x0, y0, x1, y1 = m, m, W - m, H - m
    phase = rnd.uniform(0, math.tau)
    for y in range(y0, y1):
        for x in range(x0, x1):
            # زوايا مدورة
            cx = min(max(x, x0 + rad), x1 - rad - 1)
            cy = min(max(y, y0 + rad), y1 - rad - 1)
            d = math.hypot(x - cx, y - cy)
            if d > rad:
                continue
            a = min(1.0, rad - d)
            t = ((x - x0) / (x1 - x0) * 0.6 + (y - y0) / (y1 - y0) * 0.4)
            col = _mix(c1, c2, t)
            wave = 0.5 + 0.5 * math.sin((x - x0) / 46 + math.sin((y - y0) / 60 + phase) * 1.4)
            col = _mix(col, shine, wave * 0.10)
            gl = max(0.0, 1 - abs((x - x0) - (y - y0) * 1.6 - 180) / 120) * 0.18     # لمعة مائلة
            col = _mix(col, (255, 255, 255), gl)
            R[y][x] = bg[0] * (1 - a) + col[0] * a
            G[y][x] = bg[1] * (1 - a) + col[1] * a
            B[y][x] = bg[2] * (1 - a) + col[2] * a
    # الشريحة الذهبية
    chx, chy, cw, chh = x0 + 52, y0 + 120, 74, 56
    for y in range(chy, chy + chh):
        for x in range(chx, chx + cw):
            line = (x - chx) in (24, 50) or (y - chy) in (18, 38)
            col = (205, 170, 85) if line else _mix((235, 205, 120), (190, 150, 60), (y - chy) / chh)
            R[y][x], G[y][x], B[y][x] = col
    # موجات الدفع بدون تلامس
    wx, wy = chx + cw + 36, chy + chh // 2
    for k in range(3):
        r0 = 12 + k * 11
        for i in range(-40, 41):
            ang = i / 100
            for w in (0, 1, 2):
                x = int(wx + math.cos(ang) * (r0 + w))
                y = int(wy + math.sin(ang) * (r0 + w))
                R[y][x], G[y][x], B[y][x] = shine
    # وردة زهو (شعار) بالزاوية
    lx, ly = x1 - 70, y0 + 62
    for p in range(5):
        a = p * math.tau / 5 - math.pi / 2
        px, py = lx + math.cos(a) * 15, ly + math.sin(a) * 15
        for y in range(int(py - 12), int(py + 13)):
            for x in range(int(px - 12), int(px + 13)):
                d = math.hypot(x - px, y - py) / 12
                if d < 1:
                    f = min(1.0, (1 - d) * 6) * 0.9
                    R[y][x] = R[y][x] * (1 - f) + 255 * f
                    G[y][x] = G[y][x] * (1 - f) + 235 * f
                    B[y][x] = B[y][x] * (1 - f) + 245 * f
    for y in range(ly - 7, ly + 8):
        for x in range(lx - 7, lx + 8):
            if math.hypot(x - lx, y - ly) < 7:
                R[y][x], G[y][x], B[y][x] = 255, 200, 90
    if style == "night":                                  # نجوم على البطاقة الليلية
        for _ in range(140):
            sx, sy = rnd.randrange(x0 + 10, x1 - 10), rnd.randrange(y0 + 10, y1 - 10)
            v = rnd.uniform(0.4, 1.0)
            R[sy][sx] = max(R[sy][sx], 255 * v)
            G[sy][sx] = max(G[sy][sx], 245 * v)
            B[sy][sx] = max(B[sy][sx], 255 * v)
    white = (255, 255, 255)
    if show_number:                                       # رقم الحساب
        digits = "".join(ch for ch in number if ch.isdigit())[:16]
        groups = " ".join(digits[i:i + 4] for i in range(0, len(digits), 4))
        _digits(R, G, B, x0 + 52, y0 + 215, groups, 6, white)
    _digits(R, G, B, x0 + 52, y0 + 44, "ZHOO BANK", 5, white)
    from zhoo.core import card_text as CT
    if title:                                             # نص يختاره صاحب البطاقة
        t, sz = CT.fit(title, 300, 22)
        if t:
            CT.draw(R, G, B, x1 - 40, y0 + 112, t, sz, white, align="right", shadow=0.6)
    base = y1 - 98
    if name:
        t, sz = CT.fit(name, 380, 34)
        if t:
            CT.draw(R, G, B, x0 + 50, base, t, sz, white)
    if username:
        CT.draw(R, G, B, x0 + 52, base + 46, CT.fit("@" + username, 330, 22)[0], 22, _mix(white, shine, 0.4))
    if uid is not None:
        CT.draw(R, G, B, x1 - 40, base + 46, f"ID {uid}", 22, _mix(white, shine, 0.4), align="right")
    pix = bytearray(W * H * 3)
    i = 0
    for y in range(H):
        r, g, b = R[y], G[y], B[y]
        for x in range(W):
            pix[i], pix[i + 1], pix[i + 2] = _clip(r[x]), _clip(g[x]), _clip(b[x])
            i += 3
    return encode_png(W, H, pix)

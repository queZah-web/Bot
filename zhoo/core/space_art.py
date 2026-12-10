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
def planet_png(seed: int, palette, *, rings: bool, bands: int, craters: int, glow) -> bytes:
    return _to_png(*planet_rgb(seed, palette, rings=rings, bands=bands, craters=craters, glow=glow))


def planet_rgb(seed: int, palette, *, rings: bool, bands: int, craters: int, glow, S: int = SIZE):
    """الكوكب كصفوف ألوان (R, G, B) بالحجم S، حتى نگدر نجمع كذا كوكب بلوحة وحدة."""
    rnd = random.Random(seed)
    R, G, B = _background(rnd, glow, S=S)
    _stars(rnd, R, G, B, _star_count(170, S), S=S)

    c = S / 2
    rad = rnd.uniform(0.30, 0.35) * S
    if rings:
        rad *= 0.68                      # حتى الحلقات تدخل كاملة بالصورة
    p0, p1 = palette
    # جدول ألوان الأشرطة حسب خط العرض
    nb = max(2, bands * 2)
    stops = [_mix(p0, p1, rnd.random()) for _ in range(nb + 1)]
    table = []
    for k in range(256):
        t = k / 255 * nb
        i = min(int(t), nb - 1)
        f = t - i
        f = f * f * (3 - 2 * f)
        table.append(_mix(stops[i], stops[i + 1], f))
    phase, amp, freq = rnd.uniform(0, math.tau), rnd.uniform(0.03, 0.08), rnd.uniform(4, 9)
    wob = [amp * math.sin((x - c) / rad * freq + phase) for x in range(S)]
    tilt = rnd.uniform(-0.25, 0.25)
    spots = [(rnd.uniform(-0.75, 0.75), rnd.uniform(-0.75, 0.75), rnd.uniform(0.05, 0.14), rnd.uniform(0.18, 0.38))
             for _ in range(craters)]
    ring_t = rnd.uniform(0.22, 0.34)
    ring_c = _mix(p1, (235, 225, 205), 0.45)
    raw_bands = [rnd.uniform(0.2, 1.0) for _ in range(24)]
    ring_bands = []
    for i in range(64):                  # أشرطة ناعمة (متداخلة) مع فراغ «كاسيني» بالنص
        t = i / 63 * 23
        j = min(int(t), 22)
        v = raw_bands[j] + (raw_bands[j + 1] - raw_bands[j]) * (t - j)
        if 0.55 < i / 63 < 0.6:
            v *= 0.15
        ring_bands.append(v * (0.6 + 0.4 * math.sin(i / 63 * math.pi)))
    gr, gg, gb = glow

    inv = 1 / rad
    for y in range(S):
        dy = (y - c) * inv
        r_, g_, b_ = R[y], G[y], B[y]
        for x in range(S):
            dx = (x - c) * inv
            d2 = dx * dx + dy * dy
            ring_front = False
            if rings:
                q2 = dx * dx + (dy / ring_t) ** 2
                if 1.69 < q2 < 4.6:
                    q = math.sqrt(q2)
                    a = ring_bands[int((q - 1.3) / 0.85 * 63)] * 0.75
                    if dy > 0 or d2 >= 1:     # النص الأمامي، أو الخلفي اللي ما يغطيه الكوكب
                        if dy > 0:
                            ring_front = True
                        rf = (ring_c[0] * a, ring_c[1] * a, ring_c[2] * a)
                        if not ring_front:
                            r_[x] = r_[x] * (1 - a) + rf[0]
                            g_[x] = g_[x] * (1 - a) + rf[1]
                            b_[x] = b_[x] * (1 - a) + rf[2]
            if d2 < 1.0:
                nz = math.sqrt(1 - d2)
                lam = dx * LX + dy * LY + nz * LZ
                light = 0.07 + 0.93 * (lam if lam > 0 else 0)
                lat = dy * math.cos(tilt) + dx * math.sin(tilt) + wob[x] * nz
                k = int((lat + 1) * 127.5)
                col = table[0 if k < 0 else 255 if k > 255 else k]
                cr, cg, cb = col
                for sx, sy, sr, depth in spots:
                    ex, ey = dx - sx, dy - sy
                    e2 = ex * ex + ey * ey
                    if e2 < sr * sr:
                        f = depth * (1 - e2 / (sr * sr))
                        cr, cg, cb = cr * (1 - f), cg * (1 - f), cb * (1 - f)
                rim = (1 - nz) ** 3
                pr = cr * light + gr * rim * 0.8
                pg = cg * light + gg * rim * 0.8
                pb = cb * light + gb * rim * 0.8
                edge = (1 - d2) * rad * 0.5                  # تنعيم الحافة (antialias)
                if edge < 1:
                    pr = r_[x] * (1 - edge) + pr * edge
                    pg = g_[x] * (1 - edge) + pg * edge
                    pb = b_[x] * (1 - edge) + pb * edge
                r_[x], g_[x], b_[x] = pr, pg, pb
            elif d2 < 1.35:                                 # هالة الغلاف الجوي
                h = (1 - (math.sqrt(d2) - 1) / 0.162) ** 2 * 0.55
                if h > 0:
                    r_[x] += gr * h
                    g_[x] += gg * h
                    b_[x] += gb * h
            if ring_front:
                q = math.sqrt(dx * dx + (dy / ring_t) ** 2)
                a = ring_bands[int((q - 1.3) / 0.85 * 63)] * 0.8
                shade = 0.55 + 0.45 * (1 - min(1.0, abs(dx) / 2.2))
                r_[x] = r_[x] * (1 - a) + ring_c[0] * a * shade
                g_[x] = g_[x] * (1 - a) + ring_c[1] * a * shade
                b_[x] = b_[x] * (1 - a) + ring_c[2] * a * shade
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
    scale = S * 0.44
    core = (255, 238, 205)
    col0 = color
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
            R[py][px] += 255 * v
            G[py][px] += 245 * v
            B[py][px] += 235 * v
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

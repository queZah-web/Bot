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
def _background(rnd: random.Random, tint, n_blobs: int = 4) -> tuple[list[list[float]], ...]:
    """يرجع (R, G, B) كصفوف أرقام. السديم مجموع بقع گاوسية قابلة للفصل (صف × عمود) حتى يكون سريع."""
    base = (4.0, 6.0, 16.0)
    blobs = []
    for _ in range(n_blobs):
        cx, cy = rnd.uniform(0, SIZE), rnd.uniform(0, SIZE)
        s = rnd.uniform(SIZE * 0.16, SIZE * 0.38)
        amp = rnd.uniform(0.18, 0.42)
        col = _mix(tint, (rnd.randint(40, 120), rnd.randint(20, 90), rnd.randint(90, 200)), rnd.uniform(0, 0.5))
        row = [math.exp(-((y - cy) / s) ** 2) for y in range(SIZE)]
        cof = [math.exp(-((x - cx) / s) ** 2) for x in range(SIZE)]
        blobs.append((row, cof, col[0] * amp, col[1] * amp, col[2] * amp))
    R, G, B = [], [], []
    for y in range(SIZE):
        r = [base[0]] * SIZE
        g = [base[1]] * SIZE
        b = [base[2]] * SIZE
        for row, cof, cr, cg, cb in blobs:
            fy = row[y]
            if fy < 0.01:
                continue
            kr, kg, kb = cr * fy, cg * fy, cb * fy
            for x in range(SIZE):
                f = cof[x]
                if f > 0.01:
                    r[x] += kr * f
                    g[x] += kg * f
                    b[x] += kb * f
        R.append(r)
        G.append(g)
        B.append(b)
    return R, G, B


def _stars(rnd: random.Random, R, G, B, n: int) -> None:
    for _ in range(n):
        x, y = rnd.randrange(1, SIZE - 1), rnd.randrange(1, SIZE - 1)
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
    pix = bytearray(SIZE * SIZE * 3)
    i = 0
    for y in range(SIZE):
        r, g, b = R[y], G[y], B[y]
        for x in range(SIZE):
            pix[i] = _clip(r[x])
            pix[i + 1] = _clip(g[x])
            pix[i + 2] = _clip(b[x])
            i += 3
    return encode_png(SIZE, SIZE, pix)


# ── الكوكب ───────────────────────────────────────────
def planet_png(seed: int, palette, *, rings: bool, bands: int, craters: int, glow) -> bytes:
    rnd = random.Random(seed)
    R, G, B = _background(rnd, glow)
    _stars(rnd, R, G, B, 170)

    c = SIZE / 2
    rad = rnd.uniform(0.30, 0.35) * SIZE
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
    wob = [amp * math.sin((x - c) / rad * freq + phase) for x in range(SIZE)]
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
    for y in range(SIZE):
        dy = (y - c) * inv
        r_, g_, b_ = R[y], G[y], B[y]
        for x in range(SIZE):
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
    return _to_png(R, G, B)


# ── المجرة ───────────────────────────────────────────
def galaxy_png(seed: int, color) -> bytes:
    rnd = random.Random(seed)
    R, G, B = _background(rnd, color, 3)
    _stars(rnd, R, G, B, 140)
    c = SIZE / 2
    arms = rnd.choice((2, 3, 4))
    twist = rnd.uniform(2.6, 3.6)
    squash = rnd.uniform(0.55, 0.7)
    rot = rnd.uniform(0, math.tau)
    width = rnd.uniform(0.42, 0.55)
    scale = SIZE * 0.44
    core = (255, 238, 205)
    cr_, cg_, cb_ = color
    for y in range(SIZE):
        r_, g_, b_ = R[y], G[y], B[y]
        vy = (y - c) / scale
        for x in range(SIZE):
            vx = (x - c) / scale
            ux = vx * math.cos(rot) + vy * math.sin(rot)
            uy = (-vx * math.sin(rot) + vy * math.cos(rot)) / squash
            r = math.sqrt(ux * ux + uy * uy)
            if r > 1.15:
                continue
            th = math.atan2(uy, ux)
            # بُعد الزاوية عن أقرب ذراع حلزوني
            ph = (th - twist * math.log(r + 0.08)) * arms / math.tau
            dist = abs(ph - round(ph)) * math.tau / arms
            arm = math.exp(-(dist / width) ** 2) * math.exp(-r * 1.7)
            bulge = math.exp(-(r / 0.16) ** 2)
            disk = math.exp(-r * 3.2) * 0.35
            t = min(1.0, r * 1.4)
            col = _mix(core, (cr_, cg_, cb_), t)
            fade = (1 - (r / 1.15) ** 2) ** 2           # يختفي بنعومة عند الأطراف (بدون حافة)
            v = (arm * 1.9 + disk) * fade
            r_[x] += col[0] * v + core[0] * bulge
            g_[x] += col[1] * v + core[1] * bulge
            b_[x] += col[2] * v + core[2] * bulge
    # عناقيد نجمية لامعة على الأذرع
    for _ in range(900):
        t = rnd.random() ** 0.7
        arm = rnd.randrange(arms)
        r = 0.08 + t * 0.95
        th = math.log(r + 0.08) * twist + arm * math.tau / arms + rnd.gauss(0, 0.18)
        ux, uy = math.cos(th) * r, math.sin(th) * r * squash
        x = int(c + (ux * math.cos(rot) - uy * math.sin(rot)) * scale)
        y = int(c + (ux * math.sin(rot) + uy * math.cos(rot)) * scale)
        if 0 <= x < SIZE and 0 <= y < SIZE:
            v = rnd.uniform(0.35, 0.9)
            R[y][x] += 255 * v
            G[y][x] += 245 * v
            B[y][x] += 235 * v
    return _to_png(R, G, B)


# ── القمر ────────────────────────────────────────────
def moon_png(elongation: float) -> bytes:
    """القمر بطوره الحقيقي. elongation بالدرجات: 0 محاق، 90 تربيع أول، 180 بدر، 270 تربيع ثاني."""
    rnd = random.Random(1969)
    R, G, B = _background(rnd, (40, 50, 90), 2)
    _stars(rnd, R, G, B, 150)
    e = math.radians(elongation)
    lx, lz = math.sin(e), -math.cos(e)              # الشمس: يمين = متزايد، قدامنا = بدر
    c, rad = SIZE / 2, SIZE * 0.36
    maria = [(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.5), rnd.uniform(0.15, 0.32)) for _ in range(7)]
    craters = [(rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(0.02, 0.07)) for _ in range(40)]
    inv = 1 / rad
    for y in range(SIZE):
        dy = (y - c) * inv
        r_, g_, b_ = R[y], G[y], B[y]
        for x in range(SIZE):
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

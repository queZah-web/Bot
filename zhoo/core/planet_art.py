"""رسم الكواكب (الجيل الثاني): كل كوكب إله سطح حقيقي مختلف عن غيره.

السطح مرسوم بضوضاء ثلاثية الأبعاد على الكرة نفسها (مو صورة ملصوقة)، فالقارات والغيوم والشقوق تلتف
ويه الكوكب بشكل طبيعي. كل نوع إله طبيعته:
  صخري/معدني/صحراوي  تضاريس وفوهات          محيطي/أخضر    قارات ومحيطات وغيوم وقطبين
  جليدي              شقوق زرقاء وقطبين         بركاني/سام    قشرة غامقة وشقوق تضوي
  غازي/عاصف/ذهبي     أشرطة مضطربة وعاصفة       بلازما/شفقي   دوامات تضوي
  كريستالي           بلّورات بأوجه لامعة        مظلم          عروق خافتة تضوي
والإضاءة واتجاه المحور والأقمار تتغير من كوكب لكوكب، فما يتشابه كوكبين أبداً.
"""
from __future__ import annotations

import math
import random

# ── ضوضاء ثلاثية الأبعاد (value noise) ───────────────
_rng = random.Random(1337)
_PERM = list(range(256))
_rng.shuffle(_PERM)
_PERM += _PERM
_VAL = [_rng.random() for _ in range(256)]


def _noise(x: float, y: float, z: float) -> float:
    xf, yf, zf = math.floor(x), math.floor(y), math.floor(z)
    xi, yi, zi = int(xf) & 255, int(yf) & 255, int(zf) & 255
    fx, fy, fz = x - xf, y - yf, z - zf
    u = fx * fx * (3 - 2 * fx)
    v = fy * fy * (3 - 2 * fy)
    w = fz * fz * (3 - 2 * fz)
    P, V = _PERM, _VAL
    a, b = P[xi] + yi, P[xi + 1] + yi
    aa, ab, ba, bb = P[a] + zi, P[a + 1] + zi, P[b] + zi, P[b + 1] + zi
    x1 = V[P[aa]] + (V[P[ba]] - V[P[aa]]) * u
    x2 = V[P[ab]] + (V[P[bb]] - V[P[ab]]) * u
    y1 = x1 + (x2 - x1) * v
    x1 = V[P[aa + 1]] + (V[P[ba + 1]] - V[P[aa + 1]]) * u
    x2 = V[P[ab + 1]] + (V[P[bb + 1]] - V[P[ab + 1]]) * u
    y2 = x1 + (x2 - x1) * v
    return y1 + (y2 - y1) * w


def _fbm(x: float, y: float, z: float, octaves: int, off) -> float:
    total, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        ox, oy, oz = off[o]
        total += amp * _noise(x + ox, y + oy, z + oz)
        norm += amp
        amp *= 0.5
        x, y, z = x * 2.03, y * 2.03, z * 2.03
    return total / norm


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _ramp(stops):
    """جدول ألوان من 256 خانة من نقاط [(الموقع، اللون)]."""
    out = []
    for k in range(256):
        t = k / 255
        for i in range(len(stops) - 1):
            (t0, c0), (t1, c1) = stops[i], stops[i + 1]
            if t <= t1 or i == len(stops) - 2:
                f = 0 if t1 == t0 else max(0.0, min(1.0, (t - t0) / (t1 - t0)))
                out.append(_mix(c0, c1, f))
                break
    return out


STYLES = {
    "rock": "terrain", "metal": "terrain", "desert": "terrain",
    "ocean": "earthy", "forest": "earthy",
    "ice": "ice", "lava": "molten", "toxic": "molten",
    "gas": "banded", "storm": "banded", "gold": "banded",
    "plasma": "glow", "aurora": "glow", "crystal": "crystal", "dark": "veins",
}


def _style_tables(style: str, kind: str, palette, rnd: random.Random):
    p0, p1 = palette
    j = lambda c, a=26: tuple(max(0, min(255, v + rnd.uniform(-a, a))) for v in c)   # noqa: E731
    p0, p1 = j(p0), j(p1)
    if style == "terrain":
        tint = rnd.choice(((150, 70, 45), (95, 95, 105), (200, 170, 110), (120, 135, 100), (160, 120, 150)))
        p0, p1 = _mix(p0, tint, rnd.uniform(0.15, 0.45)), _mix(p1, tint, rnd.uniform(0.0, 0.3))
        return _ramp([(0, _mix(p0, (0, 0, 0), 0.35)), (0.45, p0), (0.7, p1), (1, _mix(p1, (255, 255, 255), 0.3))])
    if style == "earthy":
        if kind == "forest":
            land = [(0, (70, 120, 50)), (0.4, p0), (0.75, (120, 110, 70)), (1, (235, 235, 230))]
            sea = (20, 55, 120)
        else:
            land = [(0, (190, 170, 110)), (0.35, (90, 140, 70)), (0.8, (110, 95, 70)), (1, (240, 240, 240))]
            sea = p0
        return _ramp(land), sea, _mix(sea, p1, 0.6)
    if style == "ice":
        return _ramp([(0, _mix(p1, (20, 40, 90), 0.4)), (0.5, p1), (1, p0)])
    if style == "molten":
        crust = _mix(p0, (15, 10, 10), 0.6)
        return _ramp([(0, _mix(crust, (0, 0, 0), 0.4)), (1, crust)]), p1
    if style == "banded":
        stops = []
        n = rnd.randint(5, 9)
        for i in range(n + 1):
            stops.append((i / n, _mix(p0, p1, rnd.random())))
        return _ramp(stops)
    if style == "glow":
        return _ramp([(0, _mix(p0, (0, 0, 0), 0.5)), (0.5, p0), (1, p1)]), p1
    if style == "crystal":
        return [p0, p1, _mix(p0, p1, 0.5), _mix(p1, (255, 255, 255), 0.4), _mix(p0, (40, 0, 60), 0.4)]
    return _ramp([(0, (8, 8, 14)), (1, p0)]), p1                          # veins


def planet_layer(R, G, B, S: int, seed: int, palette, glow, *, kind: str | None, rings: bool, craters: int,
                 rad: float, cx: float, cy: float, light, tilt: float, spin: float, detail: int) -> None:
    """يرسم جسم الكوكب فوق الخلفية (R, G, B) بالمركز (cx, cy) ونصف القطر rad بالبكسل."""
    rnd = random.Random(seed * 7919 + 13)
    style = STYLES.get(kind or "", "terrain" if craters >= 6 else "banded")
    tables = _style_tables(style, kind or "", palette, rnd)
    offs = [(rnd.uniform(0, 200), rnd.uniform(0, 200), rnd.uniform(0, 200)) for _ in range(6)]
    offs2 = [(rnd.uniform(0, 200), rnd.uniform(0, 200), rnd.uniform(0, 200)) for _ in range(6)]
    freq = rnd.uniform(1.6, 2.6)
    sea_level = rnd.uniform(0.44, 0.56)
    cloud_amt = rnd.uniform(0.25, 0.6)
    band_freq = rnd.uniform(3.0, 6.5)
    warp = rnd.uniform(0.08, 0.22)
    storm = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.45, 0.45), rnd.uniform(0.12, 0.22)) if rnd.random() < 0.6 else None
    storm_col = _mix(palette[1], (255, 240, 230), 0.35) if storm else None
    spots = [(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(0.04, 0.13)) for _ in range(craters)]
    polar = rnd.uniform(0.78, 0.9)
    LX, LY, LZ = light
    ct, st, cs, ss = math.cos(tilt), math.sin(tilt), math.cos(spin), math.sin(spin)
    gr, gg, gb = glow
    oct_main = detail
    inv = 1 / rad
    y0, y1 = max(0, int(cy - rad * 1.4)), min(S, int(cy + rad * 1.4) + 1)
    x0, x1 = max(0, int(cx - rad * 1.4)), min(S, int(cx + rad * 1.4) + 1)
    for y in range(y0, y1):
        dy = (y - cy) * inv
        r_, g_, b_ = R[y], G[y], B[y]
        for x in range(x0, x1):
            dx = (x - cx) * inv
            d2 = dx * dx + dy * dy
            if d2 >= 1.0:
                if d2 < 1.35:                                              # هالة الغلاف الجوي
                    h = (1 - (math.sqrt(d2) - 1) / 0.162) ** 2 * 0.5
                    if h > 0:
                        lam = max(0.15, dx * LX + dy * LY + 0.3)
                        r_[x] += gr * h * lam
                        g_[x] += gg * h * lam
                        b_[x] += gb * h * lam
                continue
            nz = math.sqrt(1 - d2)
            # نقطة على الكرة بعد الميلان والدوران
            px = dx * ct - dy * st
            py = dx * st + dy * ct
            qx = px * cs + nz * ss
            qz = -px * ss + nz * cs
            lat = py
            fx, fy, fz = qx * freq, py * freq, qz * freq
            emis = (0.0, 0.0, 0.0)
            if style == "terrain":
                n = _fbm(fx, fy, fz, oct_main, offs)
                col = tables[int(min(0.999, max(0.0, (n - 0.2) / 0.6)) * 255)]
                for sx, sy, sr in spots:
                    ex, ey = qx - sx, py - sy
                    e2 = ex * ex + ey * ey
                    if e2 < sr * sr:
                        t = e2 / (sr * sr)
                        f = 0.45 * (1 - t) if t < 0.75 else -0.25 * (1 - abs(t - 0.87) / 0.13)
                        col = (col[0] * (1 - f), col[1] * (1 - f), col[2] * (1 - f))
            elif style == "earthy":
                land, sea, shallow = tables
                n = _fbm(fx, fy, fz, oct_main, offs)
                if n > sea_level:
                    col = land[int(min(0.999, (n - sea_level) / (1 - sea_level) * 1.6) * 255)]
                else:
                    t = max(0.0, (sea_level - n) / sea_level * 3)
                    col = _mix(shallow, sea, min(1.0, t))
                if abs(lat) > polar:
                    f = min(1.0, (abs(lat) - polar) / 0.06)
                    col = _mix(col, (240, 245, 250), f)
                c = _fbm(fx * 1.3 + 9, fy * 2.2, fz * 1.3, max(2, oct_main - 1), offs2)
                if c > 1 - cloud_amt * 0.8:
                    f = min(0.85, (c - (1 - cloud_amt * 0.8)) * 4)
                    col = _mix(col, (250, 250, 252), f)
            elif style == "ice":
                n = _fbm(fx, fy, fz, oct_main, offs)
                col = tables[int(min(0.999, max(0.0, n)) * 255)]
                r = _fbm(fx * 1.7, fy * 1.7, fz * 1.7, 3, offs2)
                crack = 1 - abs(2 * r - 1)
                if crack > 0.9:
                    col = _mix(col, (40, 90, 170), (crack - 0.9) * 6)
                if abs(lat) > polar:
                    col = _mix(col, (250, 252, 255), min(1.0, (abs(lat) - polar) / 0.05))
            elif style == "molten":
                crust, hot = tables
                n = _fbm(fx, fy, fz, oct_main, offs)
                col = crust[int(min(0.999, max(0.0, n)) * 255)]
                r = _fbm(fx * 1.4, fy * 1.4, fz * 1.4, 3, offs2)
                crack = 1 - abs(2 * r - 1)
                if crack > 0.82:
                    f = (crack - 0.82) / 0.18
                    emis = (hot[0] * f, hot[1] * f * 0.9, hot[2] * f * 0.6)
            elif style == "banded":
                n = _fbm(fx * 0.8, fy * 0.8, fz * 0.8, 3, offs)
                b = (lat * band_freq + (n - 0.5) * warp * 14) * 0.5
                col = tables[int((b - math.floor(b)) * 255)]
                if storm is not None:
                    sx, sy, sr = storm
                    ex, ey = (qx - sx) / (sr * 1.6), (py - sy) / sr
                    e2 = ex * ex + ey * ey
                    if e2 < 1:
                        swirl = 0.5 + 0.5 * math.sin(e2 * 9 + math.atan2(ey, ex) * 2)
                        col = _mix(col, storm_col, (1 - e2) * (0.55 + 0.35 * swirl))
            elif style == "glow":
                base, hot = tables
                n = _fbm(fx, fy, fz, oct_main, offs)
                m = _fbm(fx + n * 2, fy + n * 2, fz, 3, offs2)
                col = base[int(min(0.999, m) * 255)]
                if m > 0.62:
                    f = (m - 0.62) * 2.2
                    emis = (hot[0] * f, hot[1] * f, hot[2] * f)
            elif style == "crystal":
                cells = tables
                n = _fbm(fx * 1.6, fy * 1.6, fz * 1.6, 2, offs)
                k = int(n * 9) % len(cells)
                col = cells[k]
                edge = (n * 9) % 1
                if edge < 0.06 or edge > 0.94:
                    emis = (60, 50, 70)
            else:                                                       # veins
                base, hot = tables
                n = _fbm(fx, fy, fz, oct_main, offs)
                col = base[int(min(0.999, n) * 255)]
                r = _fbm(fx * 1.5, fy * 1.5, fz * 1.5, 3, offs2)
                crack = 1 - abs(2 * r - 1)
                if crack > 0.9:
                    f = (crack - 0.9) * 8
                    emis = (hot[0] * f, hot[1] * f, hot[2] * f)
            lam = dx * LX + dy * LY + nz * LZ
            light_v = 0.05 + 0.95 * (lam if lam > 0 else 0)
            spec = (lam ** 24) * 0.35 if lam > 0 and style in ("earthy", "ice", "crystal") else 0.0
            rim = (1 - nz) ** 3
            pr = col[0] * light_v + emis[0] + gr * rim * 0.7 + 255 * spec
            pg = col[1] * light_v + emis[1] + gg * rim * 0.7 + 255 * spec
            pb = col[2] * light_v + emis[2] + gb * rim * 0.7 + 255 * spec
            edge = (1 - d2) * rad * 0.5
            if edge < 1:
                pr = r_[x] * (1 - edge) + pr * edge
                pg = g_[x] * (1 - edge) + pg * edge
                pb = b_[x] * (1 - edge) + pb * edge
            r_[x], g_[x], b_[x] = pr, pg, pb


def moon_layer(R, G, B, S: int, cx: float, cy: float, rad: float, col, light) -> None:
    """قمر صغير مضاء بنفس اتجاه الضوء."""
    LX, LY, LZ = light
    for y in range(max(0, int(cy - rad - 1)), min(S, int(cy + rad + 2))):
        dy = (y - cy) / rad
        for x in range(max(0, int(cx - rad - 1)), min(S, int(cx + rad + 2))):
            dx = (x - cx) / rad
            d2 = dx * dx + dy * dy
            if d2 >= 1:
                continue
            nz = math.sqrt(1 - d2)
            lam = dx * LX + dy * LY + nz * LZ
            v = 0.06 + 0.94 * (lam if lam > 0 else 0)
            spot = 0.85 + 0.15 * _noise(dx * 3 + cx, dy * 3 + cy, nz * 3)
            a = min(1.0, (1 - d2) * rad * 0.6)
            R[y][x] = R[y][x] * (1 - a) + col[0] * v * spot * a
            G[y][x] = G[y][x] * (1 - a) + col[1] * v * spot * a
            B[y][x] = B[y][x] * (1 - a) + col[2] * v * spot * a

"""رسم أغراض التجار 🧿 — كل نوع إله رسمة، ولونها من مادته، ولمعتها من ندرته.

نفس الرسام البسيط (بدون مكتبات): مضلعات بحواف ناعمة، دوائر، خطوط، وتدرّج ضوء من فوگ يسار.
الإحداثيات من 0 لـ 100 داخل مربع الغرض، والقلم يحولها لبكسلات.
"""
from __future__ import annotations

import math
import random

from zhoo.core import card_text as CT
from zhoo.core.social_art import _blend, _canvas, _circle, _png, _rrect, _text
from zhoo.core.space_art import _mix

WHITE = (255, 255, 255)
DARK = (22, 18, 34)
WOOD = (128, 84, 52)
LEATHER = (92, 60, 46)
PARCH = (238, 222, 182)
METAL = {"common": (178, 184, 196), "rare": (210, 218, 236), "epic": (196, 176, 236),
         "legendary": (250, 206, 96), "mythic": (255, 168, 150)}


def _light(c, k: float):
    return _mix(c, WHITE, k)


def _dark(c, k: float):
    return _mix(c, (0, 0, 0), k)


class Pen:
    """قلم يرسم داخل مربع (ox, oy) بحجم size، ويگدر يدوّر الرسمة حول نصها."""

    def __init__(self, R, G, B, ox: float, oy: float, size: float, angle: float = 0.0):
        self.R, self.G, self.B = R, G, B
        self.ox, self.oy, self.k = ox, oy, size / 100.0
        self.ca, self.sa = math.cos(angle), math.sin(angle)
        self.H, self.W = len(R), len(R[0])

    def pt(self, u: float, v: float) -> tuple[float, float]:
        u, v = u - 50, v - 50
        u, v = u * self.ca - v * self.sa, u * self.sa + v * self.ca
        return self.ox + (u + 50) * self.k, self.oy + (v + 50) * self.k

    def grad(self, c1, c2, u0, v0, u1, v1):
        """تدرّج خطي من (u0,v0) بلون c1 لـ (u1,v1) بلون c2."""
        x0, y0 = self.pt(u0, v0)
        x1, y1 = self.pt(u1, v1)
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy or 1.0
        return lambda x, y: _mix(c1, c2, min(1.0, max(0.0, ((x - x0) * dx + (y - y0) * dy) / L)))

    def _paint(self, x: int, y: int, col, a: float) -> None:
        c = col(x + 0.5, y + 0.5) if callable(col) else col
        _blend(self.R, self.G, self.B, x, y, c, a)

    def poly(self, pts, col, alpha: float = 1.0) -> None:
        P = [self.pt(u, v) for u, v in pts]
        ys = [p[1] for p in P]
        y0, y1 = max(0, int(min(ys))), min(self.H - 1, int(max(ys)) + 1)
        n = len(P)
        for y in range(y0, y1 + 1):
            cov: dict[int, float] = {}
            for s in range(4):
                sy = y + (s + 0.5) / 4
                xs = []
                for i in range(n):
                    ax, ay = P[i]
                    bx, by = P[(i + 1) % n]
                    if (ay <= sy < by) or (by <= sy < ay):
                        xs.append(ax + (sy - ay) * (bx - ax) / (by - ay))
                xs.sort()
                for j in range(0, len(xs) - 1, 2):
                    a, b = xs[j], xs[j + 1]
                    for x in range(max(0, int(a)), min(self.W - 1, int(b)) + 1):
                        o = min(b, x + 1) - max(a, x)
                        if o > 0:
                            cov[x] = cov.get(x, 0.0) + o / 4
            for x, c in cov.items():
                self._paint(x, y, col, alpha * min(1.0, c))

    def ell(self, u, v, ru, rv, col, alpha: float = 1.0) -> None:
        """قطع ناقص (بدون تدوير)."""
        cx, cy = self.pt(u, v)
        rx, ry = ru * self.k, rv * self.k
        for y in range(max(0, int(cy - ry - 1)), min(self.H, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.W, int(cx + rx + 2))):
                dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = (math.sqrt(dx * dx + dy * dy) - 1) * min(rx, ry)
                if d < 1:
                    self._paint(x, y, col, alpha * min(1.0, 1 - d))

    def disc(self, u, v, r, col, alpha: float = 1.0) -> None:
        self.ell(u, v, r, r, col, alpha)

    def ring(self, u, v, r, w, col, alpha: float = 1.0) -> None:
        cx, cy = self.pt(u, v)
        R, W = r * self.k, w * self.k
        for y in range(max(0, int(cy - R - W - 1)), min(self.H, int(cy + R + W + 2))):
            for x in range(max(0, int(cx - R - W - 1)), min(self.W, int(cx + R + W + 2))):
                d = abs(math.hypot(x + 0.5 - cx, y + 0.5 - cy) - R) - W / 2
                if d < 1:
                    self._paint(x, y, col, alpha * min(1.0, 1 - d))

    def line(self, u0, v0, u1, v1, w, col, alpha: float = 1.0) -> None:
        """خط سميج بأطراف مدورة."""
        x0, y0 = self.pt(u0, v0)
        x1, y1 = self.pt(u1, v1)
        r = w * self.k / 2
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy or 1e-9
        for y in range(max(0, int(min(y0, y1) - r - 1)), min(self.H, int(max(y0, y1) + r + 2))):
            for x in range(max(0, int(min(x0, x1) - r - 1)), min(self.W, int(max(x0, x1) + r + 2))):
                px, py = x + 0.5, y + 0.5
                t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L))
                d = math.hypot(px - x0 - t * dx, py - y0 - t * dy) - r
                if d < 1:
                    self._paint(x, y, col, alpha * min(1.0, 1 - d))

    def path(self, pts, w, col, alpha: float = 1.0) -> None:
        for (a, b), (c, d) in zip(pts, pts[1:]):
            self.line(a, b, c, d, w, col, alpha)

    def gem(self, u, v, r, col) -> None:
        """جوهرة بوجوه (ماسة صغيرة)."""
        self.poly([(u, v - r), (u + r, v), (u, v + r), (u - r, v)], self.grad(_light(col, 0.5), _dark(col, 0.35),
                                                                          u - r, v - r, u + r, v + r))
        self.poly([(u, v - r), (u + r * 0.45, v - r * 0.1), (u, v + r * 0.2), (u - r * 0.45, v - r * 0.1)],
                  _light(col, 0.65), 0.8)
        self.disc(u - r * 0.3, v - r * 0.4, r * 0.18, WHITE, 0.9)

    def sparkle(self, u, v, r, col, alpha: float = 1.0) -> None:
        self.poly([(u, v - r), (u + r * 0.22, v - r * 0.22), (u + r, v), (u + r * 0.22, v + r * 0.22),
                   (u, v + r), (u - r * 0.22, v + r * 0.22), (u - r, v), (u - r * 0.22, v - r * 0.22)], col, alpha)


def _circle_pts(u, v, r, a0, a1, n=24, rv=None):
    rv = r if rv is None else rv
    return [(u + r * math.cos(a0 + (a1 - a0) * i / n), v + rv * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# ── الرسمات (كل وحدة: pen, لون المادة m, لون المعدن g) ──
def _blade(p: Pen, m, g, top: float, base: float, half: float, guard: float, grip: float) -> None:
    steel = _mix(g, m, 0.35)
    p.poly([(50, top), (50 + half, top + 10), (50 + half, base), (50 - half, base), (50 - half, top + 10)],
           p.grad(_light(steel, 0.55), _dark(steel, 0.25), 40, top, 60, base))
    p.poly([(50, top), (50 + half, top + 10), (50 + half, base), (50, base)], _dark(steel, 0.18), 0.5)
    p.line(50, top + 12, 50, base - 4, 1.6, _light(m, 0.3), 0.85)
    p.poly([(50 - guard, base), (50 + guard, base), (50 + guard - 3, base + 6), (50 - guard + 3, base + 6)],
           p.grad(_light(g, 0.4), _dark(g, 0.3), 40, base, 60, base + 6))
    p.disc(50 - guard, base + 3, 3.4, g)
    p.disc(50 + guard, base + 3, 3.4, g)
    p.poly([(46, base + 6), (54, base + 6), (54, base + 6 + grip), (46, base + 6 + grip)],
           p.grad(_light(LEATHER, 0.25), _dark(LEATHER, 0.35), 46, 0, 54, 0))
    for i in range(1, 4):
        y = base + 6 + grip * i / 4
        p.line(46, y, 54, y - 2, 1.2, _dark(LEATHER, 0.45))
    p.disc(50, base + 10 + grip, 5, g)
    p.gem(50, base + 10 + grip, 3.4, m)


def _sword(p, m, g):
    _blade(p, m, g, 4, 62, 6, 17, 16)


def _dagger(p, m, g):
    _blade(p, m, g, 20, 62, 6.5, 13, 12)


def _spear(p, m, g):
    p.line(50, 26, 50, 97, 5.5, p.grad(_light(WOOD, 0.3), _dark(WOOD, 0.3), 46, 0, 54, 0))
    for y in (34, 60, 84):
        p.line(46, y, 54, y, 2.6, g)
    steel = _mix(g, m, 0.4)
    p.poly([(50, 1), (61, 17), (54, 30), (46, 30), (39, 17)],
           p.grad(_light(steel, 0.5), _dark(steel, 0.3), 40, 0, 62, 30))
    p.poly([(50, 1), (61, 17), (54, 30), (50, 30)], _dark(steel, 0.2), 0.5)
    p.line(50, 6, 50, 26, 1.4, _light(m, 0.35))
    p.poly([(44, 30), (56, 30), (52, 36), (48, 36)], g)
    p.disc(50, 33, 2.4, m)


def _bow(p, m, g):
    arc = [(38 + 30 * math.sin(math.pi * i / 20), 6 + 88 * i / 20) for i in range(21)]
    p.path(arc, 6, p.grad(_light(WOOD, 0.35), _dark(WOOD, 0.25), 30, 0, 70, 0))
    p.path(arc, 2.2, _light(m, 0.25), 0.8)
    p.line(38, 6, 38, 94, 1.3, _light(g, 0.4))
    p.line(30, 50, 86, 50, 2.0, _light(WOOD, 0.2))
    p.poly([(92, 50), (84, 45), (84, 55)], _mix(g, m, 0.4))
    p.poly([(30, 50), (24, 45), (21, 45), (26, 50), (21, 55), (24, 55)], m)
    p.line(65, 46, 67, 54, 3.2, g)
    p.gem(68, 50, 3.6, m)


def _axe(p, m, g):
    p.line(50, 10, 50, 95, 6, p.grad(_light(WOOD, 0.3), _dark(WOOD, 0.3), 46, 0, 54, 0))
    steel = _mix(g, m, 0.3)
    head = [(53, 14), (70, 8)] + _circle_pts(62, 30, 22, -1.25, 1.25, 12) + [(70, 52), (53, 44)]
    p.poly(head, p.grad(_light(steel, 0.5), _dark(steel, 0.3), 50, 10, 85, 50))
    p.path(_circle_pts(62, 30, 22, -1.2, 1.2, 12), 2.2, _light(m, 0.35))
    p.poly([(47, 18), (34, 24), (31, 30), (47, 38)], _dark(steel, 0.15))
    p.line(46, 22, 54, 22, 2.6, g)
    p.line(46, 40, 54, 40, 2.6, g)
    p.gem(50, 31, 3.6, m)


def _staff(p, m, g):
    p.line(50, 30, 50, 97, 5, p.grad(_light(WOOD, 0.3), _dark(WOOD, 0.3), 46, 0, 54, 0))
    p.path([(50, 34), (40, 28), (37, 18), (42, 8)], 3, g)
    p.path([(50, 34), (60, 28), (63, 18), (58, 8)], 3, g)
    p.disc(50, 19, 18, m, 0.22)
    p.disc(50, 19, 12, p.grad(_light(m, 0.6), _dark(m, 0.25), 42, 10, 58, 28))
    p.disc(46, 15, 3.4, WHITE, 0.85)
    for y in (48, 70):
        p.line(46, y, 54, y, 2.4, g)


def _armor(p, m, g):
    body = [(20, 22), (37, 13), (50, 21), (63, 13), (80, 22), (75, 50), (69, 84), (50, 93), (31, 84), (25, 50)]
    p.poly(body, p.grad(_light(g, 0.4), _dark(g, 0.3), 20, 10, 80, 93))
    p.poly([(36, 30), (64, 30), (61, 74), (50, 82), (39, 74)], p.grad(_light(m, 0.35), _dark(m, 0.3), 36, 30, 64, 82))
    p.poly([(37, 13), (50, 21), (63, 13), (58, 24), (42, 24)], _dark(g, 0.4))
    p.line(50, 30, 50, 80, 1.6, _light(m, 0.45))
    p.line(36, 54, 64, 54, 1.4, _dark(m, 0.35))
    p.gem(50, 42, 5.5, _light(m, 0.15))
    for u, v in ((26, 26), (74, 26), (30, 70), (70, 70)):
        p.disc(u, v, 2, _light(g, 0.5))


def _helmet(p, m, g):
    p.poly([(28, 18), (50, 2), (72, 18), (66, 22), (50, 12), (34, 22)], p.grad(_light(m, 0.4), _dark(m, 0.3), 30, 0, 70, 22))
    dome = _circle_pts(50, 54, 30, math.pi, 2 * math.pi, 20) + [(80, 80), (63, 84), (60, 64), (40, 64), (37, 84), (20, 80)]
    p.poly(dome, p.grad(_light(g, 0.45), _dark(g, 0.3), 25, 22, 75, 84))
    p.poly([(30, 52), (70, 52), (68, 60), (32, 60)], DARK)
    p.line(33, 56, 67, 56, 1.4, _light(m, 0.3), 0.9)
    p.line(50, 25, 50, 52, 3, _light(g, 0.25))
    p.gem(50, 40, 4, m)


def _shield(p, m, g):
    outer = [(18, 12), (82, 12), (82, 46)] + _circle_pts(50, 46, 32, 0, math.pi, 14)[1:-1] + [(18, 46)]
    outer = [(18, 12), (82, 12), (82, 46), (72, 70), (50, 95), (28, 70), (18, 46)]
    inner = [(24, 18), (76, 18), (76, 46), (67, 67), (50, 88), (33, 67), (24, 46)]
    p.poly(outer, p.grad(_light(g, 0.4), _dark(g, 0.35), 18, 12, 82, 95))
    p.poly(inner, p.grad(_light(m, 0.3), _dark(m, 0.35), 24, 18, 76, 88))
    p.poly([(50, 18), (76, 18), (76, 46), (67, 67), (50, 88)], (0, 0, 0), 0.12)
    p.line(50, 22, 50, 82, 4, g)
    p.line(29, 40, 71, 40, 4, g)
    p.gem(50, 40, 7, _light(m, 0.2))


def _cloak(p, m, g):
    p.poly([(36, 24), (64, 24), (84, 94), (16, 94)], p.grad(_light(m, 0.2), _dark(m, 0.55), 30, 20, 70, 94))
    p.poly([(44, 30), (56, 30), (62, 94), (38, 94)], _dark(m, 0.45), 0.7)
    for u in (28, 72):
        p.line(u, 60, u + (3 if u < 50 else -3), 92, 1.3, _dark(m, 0.4))
    p.disc(50, 22, 15, p.grad(_light(m, 0.25), _dark(m, 0.4), 40, 8, 60, 36))
    p.ell(50, 25, 9, 10, DARK)
    p.disc(46.5, 25, 1.4, _light(m, 0.7))
    p.disc(53.5, 25, 1.4, _light(m, 0.7))
    p.line(38, 37, 62, 37, 2.2, g)
    p.gem(50, 37, 4, _light(g, 0.1))


def _flask(p, m, g, cx: float, cy: float, r: float, neck_top: float):
    glass = (210, 230, 250)
    p.poly([(cx - 7, neck_top), (cx + 7, neck_top), (cx + 7, cy - r + 4), (cx - 7, cy - r + 4)], glass, 0.35)
    p.disc(cx, cy, r, glass, 0.3)
    lvl = cy - r * 0.25
    a = math.asin((lvl - cy) / r)
    liquid = _circle_pts(cx, cy, r - 2, a, math.pi - a, 24)
    p.poly(liquid, p.grad(_light(m, 0.35), _dark(m, 0.3), cx, lvl, cx, cy + r))
    p.line(cx - math.cos(a) * (r - 3), lvl, cx + math.cos(a) * (r - 3), lvl, 1.6, _light(m, 0.6))
    for i in range(3):
        p.disc(cx - 6 + i * 6, cy + 4 - i * 4, 1.6 + i * 0.4, _light(m, 0.7), 0.8)
    p.ring(cx, cy, r, 1.6, _light(glass, 0.3), 0.8)
    p.ell(cx - r * 0.45, cy - r * 0.4, r * 0.14, r * 0.28, WHITE, 0.75)
    p.poly([(cx - 9, neck_top - 9), (cx + 9, neck_top - 9), (cx + 8, neck_top + 1), (cx - 8, neck_top + 1)],
           p.grad(_light(WOOD, 0.3), _dark(WOOD, 0.3), cx - 9, 0, cx + 9, 0))
    p.line(cx - 8, neck_top + 2, cx + 8, neck_top + 2, 2.2, g)


def _potion(p, m, g):
    _flask(p, m, g, 50, 64, 28, 22)


def _elixir(p, m, g):
    glass = (210, 230, 250)
    body = [(36, 34), (64, 34), (66, 90), (34, 90)]
    p.poly(body, glass, 0.3)
    p.poly([(36, 52), (64, 52), (66, 90), (34, 90)], p.grad(_light(m, 0.35), _dark(m, 0.3), 0, 52, 0, 90))
    p.line(36, 52, 64, 52, 1.6, _light(m, 0.6))
    p.poly([(44, 20), (56, 20), (56, 34), (44, 34)], glass, 0.35)
    p.path([(36, 34), (34, 90), (66, 90), (64, 34)], 1.6, _light(glass, 0.3), 0.8)
    p.line(41, 40, 41, 82, 2.4, WHITE, 0.6)
    p.line(42, 20, 58, 20, 2.6, g)
    p.gem(50, 12, 7, m)


def _book(p, m, g):
    p.poly([(28, 16), (80, 12), (82, 84), (30, 90)], (245, 236, 210))
    p.poly([(20, 16), (74, 12), (76, 84), (22, 90)], p.grad(_light(m, 0.15), _dark(m, 0.5), 20, 12, 76, 90))
    p.line(24, 16, 26, 88, 3.4, _dark(m, 0.6))
    for i in range(4):
        p.line(76 + i * 1.2, 14 + i * 0.4, 78 + i * 1.2, 84 - i * 0.5, 0.9, _dark(PARCH, 0.15 + i * 0.05))
    p.disc(49, 50, 15, g)
    p.disc(49, 50, 11.5, _dark(m, 0.35))
    p.gem(49, 50, 7, _light(m, 0.25))
    for u, v in ((22, 17), (72, 13), (74, 82), (24, 88)):
        p.disc(u, v, 3.4, g)


def _scroll(p, m, g):
    p.poly([(28, 20), (72, 20), (72, 80), (28, 80)], p.grad(_light(PARCH, 0.3), _dark(PARCH, 0.12), 28, 20, 72, 80))
    for i in range(6):
        y = 30 + i * 7
        p.line(34, y, 66 - (i % 3) * 6, y, 1.4, _dark(m, 0.45), 0.85)
    for y in (18, 82):
        p.poly([(22, y - 5), (78, y - 5), (78, y + 5), (22, y + 5)], p.grad(_light(WOOD, 0.35), _dark(WOOD, 0.35), 0, y - 5, 0, y + 5))
        p.disc(20, y, 5, g)
        p.disc(80, y, 5, g)
    p.disc(50, 72, 7.5, _dark(m, 0.15))
    p.ring(50, 72, 5, 1.2, _light(m, 0.4))


def _crown(p, m, g):
    spikes = [(18, 62), (16, 28), (32, 46), (40, 18), (50, 40), (60, 18), (68, 46), (84, 28), (82, 62)]
    p.poly(spikes, p.grad(_light(g, 0.5), _dark(g, 0.35), 20, 15, 80, 62))
    p.poly([(18, 58), (82, 58), (82, 76), (18, 76)], p.grad(_light(g, 0.3), _dark(g, 0.4), 0, 58, 0, 76))
    for u, v in ((16, 26), (40, 16), (60, 16), (84, 26)):
        p.disc(u, v, 3.6, _light(m, 0.4))
    p.gem(50, 67, 6, m)
    p.gem(33, 67, 4, _light(m, 0.2))
    p.gem(67, 67, 4, _light(m, 0.2))
    p.line(20, 60, 80, 60, 1.2, _light(g, 0.6))


def _ring(p, m, g):
    p.ring(50, 62, 24, 8, p.grad(_light(g, 0.5), _dark(g, 0.35), 26, 38, 74, 86))
    p.ring(50, 62, 27.5, 1.2, _light(g, 0.6), 0.6)
    p.poly([(40, 40), (60, 40), (56, 30), (44, 30)], g)
    p.gem(50, 24, 12, m)


def _amulet(p, m, g):
    chain = _circle_pts(50, 6, 34, 0.15, math.pi - 0.15, 18, rv=40)
    for u, v in chain:
        p.disc(u, v, 1.8, g)
    p.poly([(50, 44), (66, 60), (50, 94), (34, 60)], p.grad(_light(g, 0.45), _dark(g, 0.35), 34, 44, 66, 94))
    p.poly([(50, 50), (61, 61), (50, 86), (39, 61)], _dark(g, 0.45))
    p.gem(50, 64, 9, m)
    p.disc(50, 44, 3.6, g)


def _mirror(p, m, g):
    p.poly([(45, 64), (55, 64), (56, 94), (44, 94)], p.grad(_light(g, 0.35), _dark(g, 0.35), 44, 0, 56, 0))
    p.disc(50, 95, 4, g)
    p.ell(50, 36, 26, 32, p.grad(_light(g, 0.45), _dark(g, 0.35), 24, 4, 76, 68))
    p.ell(50, 36, 20, 26, p.grad(_light(m, 0.55), _dark(m, 0.15), 30, 10, 70, 62))
    p.poly([(36, 24), (44, 16), (48, 20), (38, 32)], WHITE, 0.55)
    p.poly([(56, 46), (62, 40), (64, 44), (58, 50)], WHITE, 0.4)
    p.gem(50, 6, 4, m)


def _hourglass(p, m, g):
    glass = (215, 232, 250)
    p.poly([(28, 14), (72, 14), (52, 50), (72, 86), (28, 86), (48, 50)], glass, 0.3)
    p.poly([(36, 86), (64, 86), (52, 66), (48, 66)], p.grad(_light(m, 0.3), _dark(m, 0.25), 0, 66, 0, 86))
    p.poly([(38, 26), (62, 26), (51, 46), (49, 46)], p.grad(_light(m, 0.3), _dark(m, 0.2), 0, 26, 0, 46))
    p.line(50, 46, 50, 72, 1.2, _light(m, 0.3))
    for y in (10, 90):
        p.poly([(20, y - 5), (80, y - 5), (80, y + 5), (20, y + 5)], p.grad(_light(g, 0.4), _dark(g, 0.35), 0, y - 5, 0, y + 5))
    p.line(24, 14, 24, 86, 3, _dark(g, 0.15))
    p.line(76, 14, 76, 86, 3, _dark(g, 0.15))
    p.line(34, 18, 46, 42, 1.6, WHITE, 0.6)


def _prism(p, cx, base, top, w, col):
    p.poly([(cx - w, base), (cx - w, top + w), (cx, top), (cx + w, top + w), (cx + w, base)],
           p.grad(_light(col, 0.45), _dark(col, 0.3), cx - w, top, cx + w, base))
    p.poly([(cx, top), (cx + w, top + w), (cx + w, base), (cx, base)], _dark(col, 0.25), 0.55)
    p.line(cx - w * 0.5, top + w * 1.2, cx - w * 0.5, base - 4, 1.2, WHITE, 0.55)


def _crystal(p, m, g):
    p.ell(50, 90, 34, 6, _dark(m, 0.6), 0.6)
    _prism(p, 33, 90, 40, 8, _mix(m, WHITE, 0.1))
    _prism(p, 68, 90, 34, 9, _mix(m, (0, 0, 0), 0.05))
    _prism(p, 50, 92, 8, 12, m)
    p.sparkle(62, 20, 6, WHITE, 0.9)


def _orb(p, m, g):
    p.poly([(30, 88), (70, 88), (62, 74), (38, 74)], p.grad(_light(g, 0.35), _dark(g, 0.35), 30, 0, 70, 0))
    p.line(28, 90, 72, 90, 3, _dark(g, 0.2))
    p.disc(50, 44, 36, m, 0.18)
    p.disc(50, 44, 30, p.grad(_light(m, 0.45), _dark(m, 0.45), 30, 20, 70, 72))
    for i in range(3):
        a = i * 2.1
        pts = [(50 + (8 + 5 * t) * math.cos(a + t * 1.6), 44 + (8 + 5 * t) * math.sin(a + t * 1.6)) for t in
               [j / 6 for j in range(7)]]
        p.path(pts, 2, _light(m, 0.65), 0.7)
    p.ell(39, 32, 7, 10, WHITE, 0.55)


def _herb(p, m, g):
    leaf = _mix(m, (70, 170, 90), 0.55)
    stem = [(50, 96), (48, 80), (50, 62), (53, 44), (50, 26)]
    p.path(stem, 3, _dark(leaf, 0.3))
    for u, v, s in ((50, 76, -1), (51, 60, 1), (52, 46, -1), (50, 34, 1)):
        tip = (u + 24 * s, v - 10)
        p.poly([(u, v), ((u + tip[0]) / 2, v - 12), tip, ((u + tip[0]) / 2, v + 2)],
               p.grad(_light(leaf, 0.35), _dark(leaf, 0.3), u, v - 12, tip[0], v))
        p.line(u, v, tip[0], tip[1], 1, _dark(leaf, 0.4), 0.8)
    for i in range(6):
        a = i * math.tau / 6
        p.disc(50 + 7 * math.cos(a), 18 + 7 * math.sin(a), 5.5, _light(m, 0.3))
    p.disc(50, 18, 4.5, (255, 215, 110))


def _feather(p, m, g):
    p.angle = 0
    p.poly([(50, 4), (64, 22), (66, 50), (58, 78), (50, 84), (40, 70), (36, 44), (40, 20)],
           p.grad(_light(m, 0.5), _dark(m, 0.35), 40, 4, 62, 84))
    for i in range(9):
        y = 14 + i * 7.5
        p.line(50, y + 6, 38 + i * 0.4, y, 0.9, _dark(m, 0.3), 0.7)
        p.line(50, y + 6, 63 - i * 0.6, y, 0.9, _dark(m, 0.3), 0.7)
    p.line(50, 8, 50, 97, 2.2, _light(m, 0.7))
    p.poly([(58, 60), (66, 56), (62, 66)], (0, 0, 0), 0.0)


def _ingot(p, m, g):
    col = _mix(m, g, 0.45)
    p.poly([(26, 42), (74, 42), (88, 76), (12, 76)], p.grad(_light(col, 0.15), _dark(col, 0.35), 0, 42, 0, 76))
    p.poly([(30, 30), (70, 30), (74, 42), (26, 42)], _light(col, 0.45))
    p.poly([(70, 30), (84, 64), (88, 76), (74, 42)], _dark(col, 0.3))
    p.line(32, 36, 64, 36, 1.4, WHITE, 0.6)
    p.poly([(40, 52), (60, 52), (62, 64), (38, 64)], _dark(col, 0.15), 0.6)


def _egg(p, m, g):
    p.ell(50, 90, 26, 5, (0, 0, 0), 0.3)
    p.ell(50, 52, 25, 34, p.grad(_light(m, 0.5), _dark(m, 0.35), 30, 18, 70, 86))
    rnd = random.Random(int(m[0] * 7 + m[1] * 3 + m[2]))
    for _ in range(7):
        p.ell(rnd.uniform(36, 64), rnd.uniform(34, 76), rnd.uniform(2, 4.5), rnd.uniform(2, 3.5), _dark(m, 0.3), 0.6)
    p.path([(36, 44), (42, 50), (46, 44), (52, 52), (58, 46), (64, 52)], 1.3, _light(m, 0.7), 0.8)
    p.ell(40, 34, 5, 9, WHITE, 0.5)


def _chest(p, m, g):
    p.poly([(16, 48), (84, 48), (84, 88), (16, 88)], p.grad(_light(WOOD, 0.25), _dark(WOOD, 0.35), 0, 48, 0, 88))
    lid = [(16, 48)] + _circle_pts(50, 48, 34, math.pi, 2 * math.pi, 16, rv=20)[1:-1] + [(84, 48)]
    p.poly(lid, p.grad(_light(WOOD, 0.35), _dark(WOOD, 0.2), 0, 28, 0, 48))
    for i in range(1, 4):
        p.line(18, 48 + i * 10, 82, 48 + i * 10, 0.9, _dark(WOOD, 0.4), 0.7)
    for u in (24, 76):
        p.line(u, 30, u, 88, 5, g)
    p.line(16, 48, 84, 48, 4, _dark(g, 0.15))
    p.poly([(43, 44), (57, 44), (57, 62), (43, 62)], g)
    p.gem(50, 52, 4.5, m)
    for u, v in ((24, 36), (76, 36), (24, 80), (76, 80)):
        p.disc(u, v, 1.8, _light(g, 0.5))


# ── الغرائب 🌀 ──────────────────────────────────────
def _jar(p, m, g):
    glass = (210, 228, 248)
    p.poly([(28, 40), (72, 40), (78, 56), (78, 84), (70, 92), (30, 92), (22, 84), (22, 56)], glass, 0.28)
    p.poly([(26, 62), (74, 62), (76, 84), (69, 90), (31, 90), (24, 84)], p.grad(_light(m, 0.4), _dark(m, 0.3), 0, 60, 0, 92), 0.85)
    for u, v, r in ((38, 72, 3), (58, 78, 2.2), (50, 68, 1.6), (64, 70, 2.6)):
        p.sparkle(u, v, r * 1.6, _light(m, 0.7), 0.9)
    p.poly([(36, 26), (64, 26), (64, 40), (36, 40)], glass, 0.35)
    p.poly([(33, 14), (67, 14), (67, 28), (33, 28)], p.grad(_light(WOOD, 0.3), _dark(WOOD, 0.3), 0, 14, 0, 28))
    p.poly([(30, 26), (70, 26), (68, 34), (32, 34)], (170, 40, 50), 0.9)
    p.line(30, 50, 30, 82, 2.4, WHITE, 0.5)


def _watch(p, m, g):
    p.ring(50, 14, 7, 3, g)
    p.poly([(46, 18), (54, 18), (55, 26), (45, 26)], _dark(g, 0.15))
    p.disc(50, 58, 34, p.grad(_light(g, 0.45), _dark(g, 0.4), 20, 26, 80, 92))
    p.disc(50, 58, 28, (246, 240, 226))
    p.ring(50, 58, 28, 1.5, _dark(g, 0.3))
    for k in range(12):
        a = k * math.pi / 6
        p.line(50 + 23 * math.sin(a), 58 - 23 * math.cos(a), 50 + 26 * math.sin(a), 58 - 26 * math.cos(a), 1.6, DARK)
    p.line(50, 58, 50 + 14 * math.sin(-0.9), 58 - 14 * math.cos(-0.9), 2.4, DARK)
    p.line(50, 58, 50 + 20 * math.sin(2.3), 58 - 20 * math.cos(2.3), 1.6, m)
    p.disc(50, 58, 3, m)
    p.ell(38, 44, 8, 5, WHITE, 0.4)


def _key(p, m, g):
    p.ring(30, 30, 16, 6, p.grad(_light(g, 0.45), _dark(g, 0.35), 14, 14, 46, 46))
    p.gem(30, 30, 6, m)
    p.line(41, 41, 82, 82, 7, p.grad(_light(g, 0.4), _dark(g, 0.35), 40, 40, 82, 82))
    for d in (62, 74):
        p.poly([(d, d), (d + 6, d - 6), (d + 14, d + 2), (d + 8, d + 8)], _dark(g, 0.1))
    p.line(44, 40, 76, 72, 1.4, WHITE, 0.5)


def _compass(p, m, g):
    p.disc(50, 52, 38, p.grad(_light(g, 0.4), _dark(g, 0.4), 12, 14, 88, 90))
    p.disc(50, 52, 31, (30, 34, 54))
    p.ring(50, 52, 31, 1.4, _light(g, 0.4))
    for k in range(8):
        a = k * math.pi / 4
        p.line(50 + 26 * math.sin(a), 52 - 26 * math.cos(a), 50 + 30 * math.sin(a), 52 - 30 * math.cos(a), 1.4, _light(g, 0.5))
    a = 2.4
    tip = (50 + 26 * math.sin(a), 52 - 26 * math.cos(a))
    tail = (50 - 20 * math.sin(a), 52 + 20 * math.cos(a))
    side = (50 + 5 * math.cos(a), 52 + 5 * math.sin(a))
    side2 = (50 - 5 * math.cos(a), 52 - 5 * math.sin(a))
    p.poly([tip, side, side2], m)
    p.poly([tail, side, side2], (230, 230, 240))
    p.disc(50, 52, 3.5, g)
    p.ring(50, 10, 6, 2.6, g)
    p.ell(38, 38, 9, 6, WHITE, 0.25)


def _seed(p, m, g):
    p.disc(50, 56, 34, m, 0.18)
    p.disc(50, 56, 24, m, 0.18)
    p.ell(50, 60, 18, 24, p.grad(_light(m, 0.45), _dark(m, 0.4), 32, 36, 68, 84))
    p.path([(50, 38), (48, 52), (52, 66), (50, 80)], 1.6, _dark(m, 0.3), 0.7)
    p.path([(50, 38), (46, 28), (40, 20)], 2.4, (90, 190, 110))
    p.ell(38, 20, 8, 4, (110, 210, 120))
    p.ell(42, 52, 4, 8, WHITE, 0.45)


def _eye(p, m, g):
    p.disc(50, 50, 40, m, 0.15)
    p.poly([(10, 50)] + [(50 + 40 * math.cos(t), 50 - 24 * math.sin(t)) for t in [k * math.pi / 12 for k in range(13)]]
           + [(50 + 40 * math.cos(t), 50 + 24 * math.sin(t)) for t in [math.pi - k * math.pi / 12 for k in range(13)]],
           (244, 240, 236))
    p.disc(50, 50, 18, p.grad(_light(m, 0.4), _dark(m, 0.45), 34, 34, 66, 66))
    p.disc(50, 50, 8, DARK)
    p.disc(44, 44, 4, WHITE, 0.9)
    p.path([(50 + 40 * math.cos(t), 50 - 24 * math.sin(t)) for t in [k * math.pi / 12 for k in range(13)]], 2.4, _dark(g, 0.3))


def _candle(p, m, g):
    p.ell(50, 88, 30, 6, _dark(g, 0.2))
    p.ell(50, 85, 26, 5, p.grad(_light(g, 0.4), _dark(g, 0.3), 24, 0, 76, 0))
    p.poly([(38, 84), (62, 84), (62, 40), (38, 40)], p.grad(_light(m, 0.5), _dark(m, 0.2), 38, 0, 62, 0))
    p.ell(50, 40, 12, 3, _light(m, 0.6))
    p.poly([(38, 46), (42, 46), (42, 58), (38, 56)], _light(m, 0.6), 0.9)
    p.line(50, 40, 50, 34, 1.4, DARK)
    p.disc(50, 22, 14, (255, 200, 90), 0.2)
    p.poly([(50, 8), (57, 24), (50, 34), (43, 24)], (255, 190, 70))
    p.poly([(50, 16), (54, 26), (50, 32), (46, 26)], (255, 245, 200))


def _map(p, m, g):
    p.poly([(14, 22), (36, 16), (64, 24), (86, 18), (86, 80), (64, 86), (36, 78), (14, 84)], PARCH)
    p.poly([(36, 16), (64, 24), (64, 86), (36, 78)], _dark(PARCH, 0.08))
    p.path([(22, 70), (32, 56), (44, 60), (54, 44), (68, 50), (74, 34)], 1.6, (150, 60, 50), 0.9)
    p.line(70, 30, 78, 38, 2.2, (190, 40, 40))
    p.line(78, 30, 70, 38, 2.2, (190, 40, 40))
    p.ell(30, 36, 9, 6, m, 0.6)
    p.ell(56, 68, 7, 5, m, 0.5)
    for x in (36, 64):
        p.line(x, 18 if x == 36 else 24, x, 78 if x == 36 else 86, 1, _dark(PARCH, 0.25), 0.6)


def _shell(p, m, g):
    pts = []
    for k in range(60):
        t = k / 59 * 4.2 * math.pi
        r = 4 + t * 2.6
        pts.append((52 + r * math.cos(t), 54 + r * math.sin(t) * 0.92))
    p.disc(52, 54, 36, p.grad(_light(m, 0.5), _dark(m, 0.35), 20, 20, 84, 88))
    p.path(pts, 2.2, _dark(m, 0.35), 0.8)
    p.ell(40, 40, 8, 5, WHITE, 0.45)
    p.disc(52, 54, 5, _light(m, 0.7))


def _stone(p, m, g):
    rnd = random.Random(7)
    pts = [(50 + (32 + rnd.uniform(-4, 4)) * math.cos(a), 54 + (28 + rnd.uniform(-4, 4)) * math.sin(a))
           for a in [k * math.pi / 8 for k in range(16)]]
    p.poly(pts, p.grad(_light((120, 118, 124), 0.3), _dark((90, 88, 96), 0.4), 20, 26, 80, 84))
    for (u0, v0, u1, v1) in ((36, 44, 46, 52), (52, 40, 62, 48), (40, 62, 54, 60), (58, 58, 66, 68)):
        p.line(u0, v0, u1, v1, 2.4, m)
        p.line(u0, v0, u1, v1, 5, m, 0.25)
    p.ell(38, 38, 8, 4, WHITE, 0.25)


def _mask(p, m, g):
    p.poly([(50, 12), (74, 20), (82, 44), (74, 74), (50, 92), (26, 74), (18, 44), (26, 20)],
           p.grad(_light(m, 0.55), _dark(m, 0.3), 18, 12, 82, 92))
    p.ell(36, 46, 9, 6, DARK)
    p.ell(64, 46, 9, 6, DARK)
    p.path([(40, 72), (50, 76), (60, 72)], 2.4, _dark(m, 0.4))
    p.path([(50, 22), (46, 34), (54, 34), (50, 22)], 1.6, g, 0.9)
    p.path([(20, 40), (8, 34)], 2, g)
    p.path([(80, 40), (92, 34)], 2, g)
    p.ell(34, 28, 8, 4, WHITE, 0.35)


def _lantern(p, m, g):
    p.ring(50, 10, 7, 2.6, g)
    p.poly([(34, 18), (66, 18), (72, 28), (28, 28)], p.grad(_light(g, 0.4), _dark(g, 0.35), 28, 0, 72, 0))
    p.disc(50, 56, 30, m, 0.25)
    p.poly([(32, 28), (68, 28), (68, 82), (32, 82)], _light(m, 0.35), 0.7)
    p.disc(50, 56, 10, (255, 236, 170))
    p.disc(50, 56, 5, WHITE)
    for x in (32, 50, 68):
        p.line(x, 28, x, 82, 2.4, _dark(g, 0.2))
    p.poly([(28, 82), (72, 82), (66, 92), (34, 92)], p.grad(_light(g, 0.4), _dark(g, 0.35), 28, 0, 72, 0))


def _cube(p, m, g):
    top = [(50, 14), (84, 30), (50, 46), (16, 30)]
    left = [(16, 30), (50, 46), (50, 88), (16, 72)]
    right = [(50, 46), (84, 30), (84, 72), (50, 88)]
    p.poly(top, _light(m, 0.45))
    p.poly(left, m)
    p.poly(right, _dark(m, 0.35))
    for face in (top, left, right):
        p.path(face + [face[0]], 1.6, _light(g, 0.3), 0.9)
    p.sparkle(50, 30, 6, WHITE)
    p.path([(26, 50), (40, 56), (40, 70)], 1.4, _light(m, 0.7), 0.8)
    p.path([(60, 56), (74, 50), (74, 64)], 1.4, _light(m, 0.4), 0.8)


def _bell(p, m, g):
    p.ring(50, 12, 6, 2.6, g)
    pts = [(50, 18), (64, 24), (70, 44), (74, 68), (86, 78), (14, 78), (26, 68), (30, 44), (36, 24)]
    p.poly(pts, p.grad(_light(m, 0.5), _dark(m, 0.35), 20, 18, 80, 80))
    p.ell(50, 78, 36, 5, _dark(m, 0.3))
    p.disc(50, 86, 6, g)
    p.path([(28, 64), (72, 64)], 1.6, _light(g, 0.4), 0.9)
    p.ell(40, 40, 5, 12, WHITE, 0.4)
    for u, v in ((16, 40), (84, 40)):
        p.path([(u, v - 6), (u + (4 if u < 50 else -4), v), (u, v + 6)], 1.6, _light(m, 0.6), 0.8)


DRAW = {
    "sword": (_sword, -0.7), "dagger": (_dagger, -0.6), "spear": (_spear, -0.7), "bow": (_bow, 0.0),
    "axe": (_axe, -0.45), "staff": (_staff, -0.3), "armor": (_armor, 0.0), "helmet": (_helmet, 0.0),
    "shield": (_shield, 0.0), "cloak": (_cloak, 0.0), "potion": (_potion, 0.0), "elixir": (_elixir, 0.0),
    "book": (_book, 0.0), "scroll": (_scroll, 0.0), "crown": (_crown, 0.0), "ring": (_ring, 0.0),
    "amulet": (_amulet, 0.0), "mirror": (_mirror, 0.0), "hourglass": (_hourglass, 0.0), "crystal": (_crystal, 0.0),
    "orb": (_orb, 0.0), "herb": (_herb, 0.0), "feather": (_feather, 0.45), "ingot": (_ingot, 0.0),
    "egg": (_egg, 0.0), "chest": (_chest, 0.0),
    "jar": (_jar, 0.0), "watch": (_watch, 0.0), "key": (_key, 0.0), "compass": (_compass, 0.0),
    "seed": (_seed, 0.0), "eye": (_eye, 0.0), "candle": (_candle, 0.0), "map": (_map, 0.0),
    "shell": (_shell, 0.0), "stone": (_stone, 0.0), "mask": (_mask, 0.0), "lantern": (_lantern, 0.0),
    "cube": (_cube, 0.0), "bell": (_bell, 0.0),
}


def draw_item(R, G, B, item, ox: float, oy: float, size: float, glow: bool = True) -> None:
    """يرسم الغرض بمربع (ox, oy, size) ويه لمعة الندرة وراه."""
    rc = item.rarity_color
    cx, cy = ox + size / 2, oy + size / 2
    if glow:
        strength = {"common": 0.18, "rare": 0.28, "epic": 0.36, "legendary": 0.46, "mythic": 0.55}[item.rarity]
        rad = size * 0.48
        H, W = len(R), len(R[0])
        for y in range(max(0, int(cy - rad)), min(H, int(cy + rad))):
            for x in range(max(0, int(cx - rad)), min(W, int(cx + rad))):
                d = math.hypot(x - cx, y - cy) / rad
                if d < 1:
                    _blend(R, G, B, x, y, rc, strength * (1 - d) ** 1.6)
    fn, angle = DRAW.get(item.shape, (_orb, 0.0))
    pen = Pen(R, G, B, ox + size * 0.1, oy + size * 0.1, size * 0.8, angle)
    metal = METAL[item.rarity]
    fn(pen, item.color, metal)
    if item.rarity in ("legendary", "mythic"):
        rnd = random.Random(item.code)
        top = Pen(R, G, B, ox, oy, size)
        for _ in range(4 if item.rarity == "legendary" else 7):
            top.sparkle(rnd.uniform(8, 92), rnd.uniform(8, 92), rnd.uniform(2.5, 5), _light(rc, 0.5), 0.9)


# ── الصور الكاملة ────────────────────────────────────
def icon_png(item, S: int = 256) -> bytes:
    R, G, B = _canvas(S, S, "night", hash(item.code) & 0xFFFF)
    draw_item(R, G, B, item, 0, 0, S)
    return _png(R, G, B)


def _coin(R, G, B, cx, cy, r) -> None:
    _circle(R, G, B, cx, cy, r, (200, 150, 40))
    _circle(R, G, B, cx, cy, r * 0.78, (255, 210, 90))
    _circle(R, G, B, cx - r * 0.25, cy - r * 0.25, r * 0.25, (255, 245, 200), 0.8)


def _merchant(R, G, B, x, y, s, eye) -> None:
    """التاجر الغامض: عباءة بقلنسوة وعيون تضوي."""
    p = Pen(R, G, B, x, y, s)
    cloak = (58, 40, 92)
    p.poly([(30, 34), (70, 34), (96, 100), (4, 100)], p.grad(_light(cloak, 0.15), _dark(cloak, 0.5), 30, 30, 70, 100))
    p.poly([(44, 40), (56, 40), (62, 100), (38, 100)], _dark(cloak, 0.45), 0.8)
    p.disc(50, 30, 22, p.grad(_light(cloak, 0.2), _dark(cloak, 0.45), 36, 8, 64, 52))
    p.ell(50, 34, 14, 15, (10, 8, 18))
    p.disc(44, 33, 2.4, eye)
    p.disc(56, 33, 2.4, eye)
    p.disc(44, 33, 5, eye, 0.25)
    p.disc(56, 33, 5, eye, 0.25)
    p.line(30, 56, 22, 74, 5, _dark(cloak, 0.2))
    p.line(22, 74, 22, 92, 1.4, (200, 170, 90))
    p.disc(22, 96, 6, (255, 200, 90), 0.35)
    p.disc(22, 96, 3.6, (255, 220, 120))
    p.gem(50, 52, 4, eye)


def _card(R, G, B, item, x0, y0, w, h, num: int | None = None, badge: str = "") -> None:
    rc = item.rarity_color
    _rrect(R, G, B, x0, y0, x0 + w, y0 + h, 16, rc, 0.85)
    _rrect(R, G, B, x0 + 3, y0 + 3, x0 + w - 3, y0 + h - 3, 14, (26, 20, 44), 0.96, (14, 12, 26))
    _rrect(R, G, B, x0 + 3, y0 + 3, x0 + w - 3, y0 + 32, 14, rc, 0.22)
    _text(R, G, B, x0 + w - 14, y0 + 7, item.rarity_name, w // 2, 18, _light(rc, 0.3), align="right")
    if num is not None:
        _circle(R, G, B, x0 + 20, y0 + 18, 13, rc, 0.95)
        _text(R, G, B, x0 + 20, y0 + 8, str(num), 30, 18, (20, 14, 30))
    isz = min(w - 30, h - 130)
    draw_item(R, G, B, item, x0 + (w - isz) / 2, y0 + 34, isz)
    ty = y0 + 40 + isz
    _text(R, G, B, x0 + w / 2, ty, item.type_name, w - 18, 22)
    _text(R, G, B, x0 + w / 2, ty + 26, item.tail, w - 18, 18, (210, 200, 235))
    if badge:
        _rrect(R, G, B, x0 + 10, y0 + h - 36, x0 + w - 10, y0 + h - 10, 10, (255, 255, 255), 0.08)
        _text(R, G, B, x0 + w / 2, y0 + h - 34, badge, w - 30, 18, (255, 225, 150))
    else:
        price = f"{item.price:,}"
        tw = CT.measure(CT.fit(price, w, 22)[0], CT.fit(price, w, 22)[1])
        _rrect(R, G, B, x0 + 10, y0 + h - 36, x0 + w - 10, y0 + h - 10, 10, (255, 210, 90), 0.12)
        _coin(R, G, B, x0 + w / 2 - tw / 2 - 12, y0 + h - 23, 9)
        _text(R, G, B, x0 + w / 2 + 8, y0 + h - 35, price, w - 40, 22, (255, 225, 150))


def grid_png(items, heading: str, sub: str, *, badges: list[str] | None = None, merchant: bool = True,
             greet: str = "", theme: str = "night", seed: int = 0, footer: str = "ZHOO ⋅ متجر الأبعاد") -> bytes:
    """واجهة متجر (أو حقيبة): عنوان، تاجر، ولحد 8 بطاقات بصفين."""
    cols, cw, ch, gap, top = 4, 222, 278, 14, 176
    W = cols * cw + (cols + 1) * gap
    rows = max(1, (len(items) + cols - 1) // cols)
    H = top + rows * (ch + gap) + 40
    R, G, B = _canvas(W, H, theme, seed)
    _rrect(R, G, B, gap, 14, W - gap, top - 14, 20, (255, 255, 255), 0.06)
    if merchant:
        _merchant(R, G, B, gap + 8, 18, top - 40, (255, 200, 90))
    _text(R, G, B, W - 40, 26, heading, W - 300, 44, (255, 226, 160), align="right")
    _text(R, G, B, W - 40, 84, sub, W - 300, 28, (220, 210, 250), align="right")
    if greet:
        _rrect(R, G, B, 190, 124, W - 36, 154, 12, (255, 255, 255), 0.1)
        _text(R, G, B, W - 50, 128, greet, W - 260, 18, (240, 235, 255), align="right")
    for i, it in enumerate(items[:8]):
        r, c = divmod(i, cols)
        x0 = W - gap - (c + 1) * cw - c * gap           # من اليمين لليسار
        y0 = top + r * (ch + gap)
        _card(R, G, B, it, x0, y0, cw, ch, num=i + 1, badge=(badges[i] if badges else ""))
    _text(R, G, B, W / 2, H - 32, footer, W, 18, (190, 180, 220))
    return _png(R, G, B)


def item_png(item, lines: list[str], W: int = 760, H: int = 400) -> bytes:
    """بطاقة غرض كبيرة: الصورة يسار، والتفاصيل يمين."""
    R, G, B = _canvas(W, H, "night", sum(map(ord, item.code)))
    rc = item.rarity_color
    _rrect(R, G, B, 12, 12, W - 12, H - 12, 24, rc, 0.8)
    _rrect(R, G, B, 16, 16, W - 16, H - 16, 21, (22, 18, 40), 0.95, (12, 10, 24))
    _rrect(R, G, B, 32, 40, 352, 360, 22, rc, 0.08)
    draw_item(R, G, B, item, 32, 40, 320)
    x = W - 40
    _rrect(R, G, B, W - 190, 36, W - 36, 74, 18, rc, 0.3)
    _text(R, G, B, W - 113, 42, item.rarity_name, 140, 22, _light(rc, 0.4))
    _text(R, G, B, x, 90, item.type_name, W - 420, 44, WHITE, align="right")
    _text(R, G, B, x, 146, item.tail, W - 420, 28, (225, 215, 250), align="right")
    y = 200
    for ln in lines[:4]:
        _text(R, G, B, x, y, ln, W - 420, 22, (205, 198, 235), align="right")
        y += 34
    price = f"{item.price:,}"
    _rrect(R, G, B, 390, H - 74, W - 36, H - 34, 14, (255, 210, 90), 0.13)
    _coin(R, G, B, W - 64, H - 54, 12)
    _text(R, G, B, W - 86, H - 69, price, 300, 28, (255, 225, 150), align="right")
    _text(R, G, B, 410, H - 66, item.code, 160, 18, (170, 160, 200), align="left")
    return _png(R, G, B)

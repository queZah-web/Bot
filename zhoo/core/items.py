"""مولّد أغراض التجار 🧿 — كل غرض إله رمز ثابت، ومنه يطلع اسمه ووصفه وندرته وسعره وصورته.

الرمز يحمل كل شي (النوع، المصدر، المادة، الصفة، الندرة، النسخة)، فما نحتاج نخزن غير الرمز والعدد.
- أغراض عادية: Z + أرقام بأساس 36  ⋅ أكثر من 700 مليون غرض مختلف.
- كنوز الكواكب: X + أرقام ⋅ لكل كوكب 3 كنوز ثابتة باسمه، ما تنباع بأي مكان ثاني.

المتاجر تتجدد كل 6 ساعات، ونفس الوقت يطلع نفس المخزون للكل (ما يعتمد على حظ الشخص).
"""
from __future__ import annotations

import hashlib
import random
import time
from dataclasses import dataclass

from zhoo.data import items_bank as B
from zhoo.data import oddities_bank as O

PERIOD = 6 * 3600
PER_CAT = 6
FEATURED = 8

TYPE_KEYS = tuple(B.TYPES)                 # ⚠️ لا تتجاوز 32 (رموز Z تعتمد على الترتيب)
CAT_KEYS = tuple(c for c in B.CATEGORIES if c != "oddity")   # أقسام البضاعة العادية
ALL_TYPES = {**B.TYPES, **O.ODD_TYPES}
ALL_CATS = CAT_KEYS + ("oddity",)
# جنس اسم النوع (حتى الصفة تطابقه بكنوز الكواكب، والفعل يطابقه بالوصف)
FEMININE = {"axe", "staff", "helmet", "cloak", "potion", "scroll", "amulet", "mirror", "hourglass",
            "crystal", "orb", "herb", "feather", "ingot", "egg"} | O.ODD_FEMININE

# المصادر: أنواع الكواكب، ثم الأبعاد، ثم العام
SOURCES: tuple[tuple[str, str], ...] = (
    tuple(("p", k) for k in B.PLANET_MATERIALS) + tuple(("d", k) for k in B.DIM_MATERIALS) + (("c", "common"),)
)
SOURCE_INDEX = {s: i for i, s in enumerate(SOURCES)}


def _materials(src: tuple[str, str]):
    kind, key = src
    if kind == "p":
        return B.PLANET_MATERIALS[key]
    if kind == "d":
        return B.DIM_MATERIALS[key]
    return B.COMMON_MATERIALS


_B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _to36(n: int) -> str:
    s = ""
    while True:
        n, r = divmod(n, 36)
        s = _B36[r] + s
        if not n:
            return s


def _from36(s: str) -> int | None:
    n = 0
    for ch in s:
        i = _B36.find(ch)
        if i < 0:
            return None
        n = n * 36 + i
    return n


@dataclass(frozen=True)
class Item:
    code: str
    type: str
    rarity: str
    name: str
    mat_word: str
    color: tuple[int, int, int]
    source: tuple[str, str]
    epithet: int
    variant: int
    planet: str | None = None           # كنز كوكب: رمز الكوكب
    lore: str = ""                      # الغرائب: قصتها المكتوبة
    place: str = ""                     # الغرائب: وين انلگت

    # ── الصفات المحسوبة ──
    @property
    def type_name(self) -> str:
        return ALL_TYPES[self.type][0]

    @property
    def category(self) -> str:
        return ALL_TYPES[self.type][1]

    @property
    def shape(self) -> str:
        return ALL_TYPES[self.type][2]

    @property
    def rarity_name(self) -> str:
        return B.RARITIES[self.rarity][0]

    @property
    def rarity_color(self) -> tuple[int, int, int]:
        return B.RARITIES[self.rarity][1]

    @property
    def rarity_icon(self) -> str:
        return B.RARITY_ICON[self.rarity]

    @property
    def tail(self) -> str:
        """كل الاسم بعد النوع (للسطر الثاني بالصور)."""
        return self.name[len(self.type_name):].strip()

    @property
    def power(self) -> int:
        lo = {"common": 1, "rare": 6, "epic": 16, "legendary": 41, "mythic": 101}[self.rarity]
        hi = {"common": 5, "rare": 15, "epic": 40, "legendary": 100, "mythic": 250}[self.rarity]
        return lo + (hi - lo) * self.variant // 1023

    @property
    def price(self) -> int:
        _, _, _, lo, hi, _ = B.RARITIES[self.rarity]
        f = (self.variant / 1023) ** 1.6
        raw = (lo + (hi - lo) * f) * ALL_TYPES[self.type][3] * (1.25 if self.planet else 1.0)
        step = 10 if raw < 2_000 else 50 if raw < 20_000 else 500 if raw < 200_000 else 5_000
        return max(step, int(round(raw / step)) * step)

    @property
    def sell_price(self) -> int:
        return self.price * 60 // 100

    @property
    def effect(self) -> str:
        return ALL_TYPES[self.type][5].format(n=self.power)

    @property
    def origin(self) -> str:
        kind, key = self.source
        if self.place:
            return self.place
        if self.planet:
            return f"كوكب {self.mat_word} ({self.planet})"
        if kind == "p":
            return f"الكواكب ال{_PLANET_ADJ.get(key, key)}"
        if kind == "d":
            from zhoo.data.dims_bank import DIMENSIONS
            return next((d[1] for d in DIMENSIONS if d[0] == key), key)
        return "كل الأكوان"

    @property
    def description(self) -> str:
        rnd = random.Random(f"desc:{self.code}")
        if self.lore:
            return f"{self.lore} {rnd.choice(B.LORE[self.rarity])}"
        fem = self.type in FEMININE
        mat = self.mat_word
        bare = mat[2:] if mat.startswith("ال") else mat
        desc = B.TYPES[self.type][4]
        options = [t for t in _CRAFT if bare not in t[0] and t[0].split()[0] not in desc] or list(_CRAFT)
        verb = rnd.choice(options)[1 if fem else 0]
        return f"{desc}، {verb.format(mat=mat)}. {rnd.choice(B.LORE[self.rarity])}"


_PLANET_ADJ = {"rock": "صخرية", "gas": "غازية", "ice": "جليدية", "lava": "بركانية", "ocean": "محيطية",
               "desert": "صحراوية", "forest": "خضراء", "crystal": "بلورية", "gold": "ذهبية", "plasma": "بلازمية",
               "metal": "معدنية", "toxic": "سامة", "storm": "عاصفة", "aurora": "شفقية", "dark": "مظلمة"}

# (مذكر، مؤنث) — {mat} المادة أو اسم الكوكب
_CRAFT: tuple[tuple[str, str], ...] = (
    ("تشبّع بروح {mat} لسنين طويلة", "تشبّعت بروح {mat} لسنين طويلة"),
    ("يحمل أثر {mat} بكل تفصيلة بيه", "تحمل أثر {mat} بكل تفصيلة بيها"),
    ("مختوم بختم {mat} القديم", "مختومة بختم {mat} القديم"),
    ("ينبض بطاقة {mat} لما تلمسه", "تنبض بطاقة {mat} لما تلمسها"),
    ("انصنع على ضوء {mat} بإيد حرفي ماهر", "انصنعت على ضوء {mat} بإيد حرفي ماهر"),
    ("يحرسه سرّ {mat} من الطامعين", "يحرسها سرّ {mat} من الطامعين"),
    ("لونه مأخوذ من {mat} نفسه", "لونها مأخوذ من {mat} نفسه"),
    ("جابه التجار من قلب {mat}", "جابوها التجار من قلب {mat}"),
)


# ── الترميز ─────────────────────────────────────────
def _pack(t: int, src: int, mat: int, epi: int, rar: int, var: int) -> str:
    n = ((((var * 8 + rar) * 64 + epi) * 16 + mat) * 32 + src) * 32 + t
    return "Z" + _to36(n)


def make(type_key: str, src: tuple[str, str], mat: int, epi: int, rarity: str, variant: int) -> Item:
    mats = _materials(src)
    word, gender, color = mats[mat]
    ep = B.EPITHETS[epi][1 if gender == "f" else 0]
    code = _pack(TYPE_KEYS.index(type_key), SOURCE_INDEX[src], mat, epi, B.RARITY_ORDER.index(rarity), variant)
    return Item(code, type_key, rarity, f"{B.TYPES[type_key][0]} {word} {ep}", word, color, src, epi, variant)


_SIG_RARITY = {"common": "rare", "rare": "epic", "epic": "legendary", "legendary": "mythic"}


def signature(gnum: int, idx: int, k: int) -> Item | None:
    """كنز الكوكب رقم k (0..2): نوع وصفة ثابتين، واسمه من اسم الكوكب."""
    from zhoo.core import universe as U
    p = U.planet(gnum, idx)
    if p is None or not 0 <= k < 3:
        return None
    rnd = random.Random(f"sig:{p.code}")
    types = rnd.sample(TYPE_KEYS, 3)
    t = types[k]
    epi = rnd.randrange(len(B.EPITHETS))
    variant = rnd.randrange(400, 1024)
    rarity = _SIG_RARITY.get(p.rarity, "rare")
    ep = B.EPITHETS[epi][1 if t in FEMININE else 0]
    mats = B.PLANET_MATERIALS.get(p.kind) or B.COMMON_MATERIALS
    color = mats[rnd.randrange(len(mats))][2]
    code = "X" + _to36(((gnum * 16384 + idx) * 4 + k))
    return Item(code, t, rarity, f"{B.TYPES[t][0]} {p.name} {ep}", p.name, color,
                ("p", p.kind if p.kind in B.PLANET_MATERIALS else "rock"), epi, variant, planet=p.code)


# ── الغرائب 🌀 (رموز W) ──────────────────────────────
ODD_DIMS = tuple(O.DIM_ODDITIES)
_ODD_GLOW = ((150, 90, 230), (60, 200, 210), (240, 120, 180), (250, 190, 70), (110, 220, 140), (120, 150, 255))


def _odd_code(n: int, kind: int) -> str:
    return "W" + _to36(n * 4 + kind)


def _odd_variant(code: str) -> int:
    return random.Random(f"oddv:{code}").randrange(300, 1024)


def dim_oddity(dim: str, slot: int) -> Item | None:
    rows = O.DIM_ODDITIES.get(dim)
    if not rows or not 0 <= slot < len(rows):
        return None
    t, name, lore, rarity = rows[slot]
    code = _odd_code(ODD_DIMS.index(dim) * 8 + slot, 0)
    from zhoo.data.dims_bank import DIMENSIONS
    place = next((d[1] for d in DIMENSIONS if d[0] == dim), dim)
    color = B.DIM_MATERIALS[dim][slot % len(B.DIM_MATERIALS[dim])][2]
    return Item(code, t, rarity, name, "", color, ("d", dim), 0, _odd_variant(code),
                lore=f"{O.ODD_TYPES[t][4]}. {lore}", place=place)


def _galaxy_pairs() -> list[tuple[str, int]]:
    pairs = [(t, q) for t in O.ODD_KEYS for q in range(len(O.QUALITIES))]
    random.Random("zhoo-oddities-v1").shuffle(pairs)
    return pairs


_PAIRS = _galaxy_pairs()


def galaxy_oddity(gnum: int, slot: int) -> Item | None:
    from zhoo.core import universe as U
    g = U.galaxy(gnum)
    if g is None or not 0 <= slot < O.GALAXY_ODDITIES:
        return None
    t, q = _PAIRS[((gnum - 1) * O.GALAXY_ODDITIES + slot) % len(_PAIRS)]
    m, f, why = O.QUALITIES[q]
    code = _odd_code(gnum * 8 + slot, 1)
    color = _ODD_GLOW[(gnum + slot) % len(_ODD_GLOW)]
    return Item(code, t, O.GALAXY_RARITIES[slot], f"{O.ODD_TYPES[t][0]} {f if t in FEMININE else m}", "", color,
                ("c", "common"), 0, _odd_variant(code),
                lore=f"{O.ODD_TYPES[t][4]}. {why}. ما تنلگى إلا بمجرة {g.name}.", place=f"مجرة {g.name}")


def planet_oddity(gnum: int, idx: int, k: int) -> Item | None:
    from zhoo.core import universe as U
    p = U.planet(gnum, idx)
    if p is None or not 0 <= k < O.PLANET_ODDITIES:
        return None
    kind = p.kind if p.kind in O.PHENOMENA else "rock"
    rnd = random.Random(f"oddp:{p.code}")
    phen = rnd.sample(O.PHENOMENA[kind], O.PLANET_ODDITIES)[k]
    t = rnd.sample(sorted(O.CONTAINERS), O.PLANET_ODDITIES)[k]
    code = _odd_code((gnum * 16384 + idx) * 2 + k, 2)
    mats = B.PLANET_MATERIALS.get(kind) or B.COMMON_MATERIALS
    color = mats[(idx + k) % len(mats)][2]
    return Item(code, t, _SIG_RARITY.get(p.rarity, "rare"), f"{O.ODD_TYPES[t][0]} {O.CONTAINERS[t]} {phen[0]}", "",
                color, ("p", kind if kind in B.PLANET_MATERIALS else "rock"), 0, _odd_variant(code), planet=p.code,
                lore=(f"{O.ODD_TYPES[t][4]}، {O.CONTAINERS[t]} {phen[0]}: {phen[1]}. "
                      f"{'انلگت' if t in FEMININE else 'انلگى'} بكوكب {p.name} بس، وما {'إلها' if t in FEMININE else 'إله'} مثيل."),
                place=f"كوكب {p.name} ({p.code})")


def galaxy_oddities(gnum: int) -> list[Item]:
    return [o for s in range(O.GALAXY_ODDITIES) if (o := galaxy_oddity(gnum, s))]


def dim_oddities(dim: str) -> list[Item]:
    return [o for s in range(len(O.DIM_ODDITIES.get(dim, ()))) if (o := dim_oddity(dim, s))]


def planet_oddities(gnum: int, idx: int) -> list[Item]:
    return [o for k in range(O.PLANET_ODDITIES) if (o := planet_oddity(gnum, idx, k))]


def _odd_from(n: int) -> Item | None:
    kind, n = n % 4, n // 4
    if kind == 0:
        d, slot = divmod(n, 8)
        return dim_oddity(ODD_DIMS[d], slot) if d < len(ODD_DIMS) else None
    if kind == 1:
        gnum, slot = divmod(n, 8)
        return galaxy_oddity(gnum, slot)
    if kind == 2:
        n, k = divmod(n, 2)
        gnum, idx = divmod(n, 16384)
        return planet_oddity(gnum, idx, k)
    return None


def total_oddities() -> int:
    from zhoo.core import universe as U
    return (sum(len(v) for v in O.DIM_ODDITIES.values()) + len(U.GALAXIES) * O.GALAXY_ODDITIES
            + U.total_planets() * O.PLANET_ODDITIES)


def from_code(code: str) -> Item | None:
    code = (code or "").strip().upper().lstrip("#")
    if len(code) < 2 or len(code) > 12:
        return None
    n = _from36(code[1:])
    if n is None:
        return None
    if code[0] == "X":
        k, n = n % 4, n // 4
        gnum, idx = divmod(n, 16384)
        it = signature(gnum, idx, k)
        return it if it and it.code == code else None
    if code[0] == "W":
        it = _odd_from(n)
        return it if it and it.code == code else None
    if code[0] != "Z":
        return None
    n, t = divmod(n, 32)
    n, src = divmod(n, 32)
    n, mat = divmod(n, 16)
    n, epi = divmod(n, 64)
    var, rar = divmod(n, 8)
    if (t >= len(TYPE_KEYS) or src >= len(SOURCES) or epi >= len(B.EPITHETS)
            or rar >= len(B.RARITY_ORDER) or var > 1023 or mat >= len(_materials(SOURCES[src]))):
        return None
    it = make(TYPE_KEYS[t], SOURCES[src], mat, epi, B.RARITY_ORDER[rar], var)
    return it if it.code == code else None


def total_variety() -> int:
    """كم غرض مختلف ممكن يطلع (بدون كنوز الكواكب)."""
    mats = sum(len(_materials(s)) for s in SOURCES)
    return len(TYPE_KEYS) * mats * len(B.EPITHETS) * len(B.RARITY_ORDER) * 1024


# ── المتاجر ─────────────────────────────────────────
def period(t: float | None = None) -> int:
    return int((time.time() if t is None else t) // PERIOD)


def period_left(t: float | None = None) -> int:
    t = time.time() if t is None else t
    return int((period(t) + 1) * PERIOD - t)


def _rarity(rnd: random.Random, boost: int) -> str:
    order = B.RARITY_ORDER
    weights = [B.RARITIES[r][2] for r in order]
    for _ in range(boost):                     # كل درجة تنقل وزن من الشائع للأعلى
        weights[0] *= 0.7
        weights[2] *= 1.3
        weights[3] *= 1.5
        weights[4] *= 1.6
    return rnd.choices(order, weights)[0]


def _seed(*parts) -> int:
    return int.from_bytes(hashlib.sha1(":".join(map(str, parts)).encode()).digest()[:8], "big")


@dataclass(frozen=True)
class Shop:
    key: str            # d.time ⋅ p.2-1250
    kind: str           # d / p
    ref: str            # البعد أو رمز الكوكب
    source: tuple[str, str]
    boost: int

    @property
    def planet(self):
        if self.kind != "p":
            return None
        from zhoo.core import universe as U
        return U.parse_code(self.ref)


def dim_shop(dim: str) -> Shop | None:
    if dim not in B.DIM_MATERIALS:
        return None
    boost = {"earth": 0, "mirror": 1, "time": 1, "shadow": 2, "dream": 1, "crystal": 2, "phoenix": 3}.get(dim, 0)
    return Shop(f"d.{dim}", "d", dim, ("d", dim), boost)


def planet_shop(gnum: int, idx: int) -> Shop | None:
    from zhoo.core import universe as U
    p = U.planet(gnum, idx)
    if p is None:
        return None
    kind = p.kind if p.kind in B.PLANET_MATERIALS else "rock"
    boost = {"common": 0, "rare": 1, "epic": 2, "legendary": 3}.get(p.rarity, 0)
    return Shop(f"p.{p.code}", "p", p.code, ("p", kind), boost)


def shop_from_key(key: str) -> Shop | None:
    kind, _, ref = (key or "").partition(".")
    if kind == "d":
        return dim_shop(ref)
    if kind == "p":
        from zhoo.core import universe as U
        p = U.parse_code(ref)
        return planet_shop(p.galaxy, p.idx) if p else None
    return None


def category_stock(shop: Shop, per: int, cat: str) -> list[Item]:
    rnd = random.Random(_seed(shop.key, per, cat))
    types = [t for t in TYPE_KEYS if B.TYPES[t][1] == cat]
    local = len(_materials(shop.source))
    out: list[Item] = []
    seen: set[str] = set()
    while len(out) < PER_CAT:
        t = rnd.choice(types)
        if rnd.random() < 0.72:
            src, mat = shop.source, rnd.randrange(local)
        else:
            src, mat = ("c", "common"), rnd.randrange(len(B.COMMON_MATERIALS))
        it = make(t, src, mat, rnd.randrange(len(B.EPITHETS)), _rarity(rnd, shop.boost), rnd.randrange(1024))
        if it.code not in seen:
            seen.add(it.code)
            out.append(it)
    return sorted(out, key=lambda i: (B.RARITY_ORDER.index(i.rarity), i.price))


def signatures(shop: Shop) -> list[Item]:
    p = shop.planet
    if p is None:
        return []
    return [s for k in range(3) if (s := signature(p.galaxy, p.idx, k))]


def featured(shop: Shop, per: int) -> list[Item]:
    """الواجهة: كنوز الكوكب أول، وبعدها أغلى غرض من كل قسم."""
    out = signatures(shop)
    pool = [category_stock(shop, per, c) for c in CAT_KEYS]
    picks = sorted((stock[-1] for stock in pool), key=lambda i: -i.price)
    picks += sorted((stock[-2] for stock in pool), key=lambda i: -i.price)
    for it in picks:
        if len(out) >= FEATURED:
            break
        out.append(it)
    return out


def odd_stock(shop: Shop, per: int) -> list[Item]:
    """غرائب المتجر: البعد يبيع غرائبه الثمانية، والكوكب غريبتيه + 4 من غرائب مجرته (تتبدل كل فترة)."""
    if shop.kind == "d":
        return dim_oddities(shop.ref)
    p = shop.planet
    if p is None:
        return []
    rnd = random.Random(_seed(shop.key, per, "odd"))
    return planet_oddities(p.galaxy, p.idx) + rnd.sample(galaxy_oddities(p.galaxy), 4)


def stock(shop: Shop, per: int, view: str = "all") -> list[Item]:
    if view == "all":
        return featured(shop, per)
    if view == "oddity":
        return odd_stock(shop, per)
    return category_stock(shop, per, view)


def in_stock(shop: Shop, per: int, code: str) -> Item | None:
    for it in signatures(shop) + odd_stock(shop, per):
        if it.code == code:
            return it
    for c in CAT_KEYS:
        for it in category_stock(shop, per, c):
            if it.code == code:
                return it
    return None


def random_item(rnd: random.Random, rarities: tuple[str, ...] = ("common", "rare"),
                exclude: tuple[str, ...] = ("chest",)) -> Item:
    """غرض عشوائي من أي مكان (للهدايا وفتح الصناديق)."""
    t = rnd.choice([k for k in TYPE_KEYS if k not in exclude])
    src = rnd.choice(SOURCES)
    weights = [B.RARITIES[r][2] for r in rarities]
    return make(t, src, rnd.randrange(len(_materials(src))), rnd.randrange(len(B.EPITHETS)),
                rnd.choices(rarities, weights)[0], rnd.randrange(1024))

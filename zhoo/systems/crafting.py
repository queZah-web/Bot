"""الصناعة ⚒: تجمع موارد الأبعاد وتدفع أجرة الحداد، وتطلع غرض جديد لحقيبتك (وأحياناً تحفة أندر).

السعر محسوب بحيث المعدل المتوقع لبيع الناتج (حتى بأغلى طريقة بيع) أقل من الكلفة،
فالصناعة متعة وجمع، مو طريقة لطبع الفلوس.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup

from zhoo.core import items as I
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.normalize import normalize
from zhoo.core.scope import GLOBAL
from zhoo.data import items_bank as B
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import economy

S = "space"
BEST_SELL = 0.88          # أغلى بيع ممكن (85% + 3% زبون كريم)
MARGIN = 1.15             # الكلفة أعلى من معدل أغلى بيع بـ 15% على الأقل


@dataclass(frozen=True)
class Recipe:
    key: str
    name: str
    emoji: str
    inputs: tuple[tuple[str, int], ...]
    cat: str                       # قسم الناتج، أو "oddity" لغرائب المجرات
    rarity: str
    up: str                        # الندرة إذا طلعت تحفة
    up_chance: float
    about: str

    def outcomes(self) -> list[I.Item]:
        if self.cat == "oddity":
            from zhoo.core import universe as U
            return [o for g in U.GALAXIES for o in I.galaxy_oddities(g.num)]
        return []

    def expected_best(self) -> float:
        """معدل أغلى سعر بيع للناتج (حساب دقيق على كل الاحتمالات)."""
        outs = self.outcomes()
        if outs:
            return BEST_SELL * sum(o.price for o in outs) / len(outs)
        types = [t for t in I.TYPE_KEYS if B.TYPES[t][1] == self.cat and t != "chest"]

        def avg(rar: str) -> float:
            total = 0
            for t in types:
                for v in range(0, 1024, 8):
                    total += I.make(t, ("c", "common"), 0, 0, rar, v).price
            return total / (len(types) * 128)
        return BEST_SELL * ((1 - self.up_chance) * avg(self.rarity) + self.up_chance * avg(self.up))

    @property
    def res_value(self) -> int:
        from zhoo.systems import dims
        return sum(dims.RES[r].base * q for r, q in self.inputs)

    @property
    def fee(self) -> int:
        if self.key in _FEES:
            return _FEES[self.key]
        need = self.expected_best() * MARGIN - self.res_value
        step = 500 if need < 50_000 else 5_000
        _FEES[self.key] = max(step, int(math.ceil(need / step)) * step)
        return _FEES[self.key]


_FEES: dict[str, int] = {}


RECIPES: tuple[Recipe, ...] = (
    Recipe("blade", "سيف الظلال", "⚔️", (("shadowsilk", 6), ("stardust", 10)), "weapon", "epic", "legendary", 0.15,
           "حرير الظل ينطوي على غبار النجوم، ويطلع سلاح ما يلمع إلا بالليل"),
    Recipe("armor", "درع الكريستال", "🛡", (("crystalheart", 4), ("mirrorglass", 6)), "armor", "epic", "legendary", 0.15,
           "قلب الكريستال يتغلف بزجاج المرايا، فأي ضربة ترجع لصاحبها"),
    Recipe("elixir", "إكسير الزمن", "🧪", (("timesand", 8), ("moonwater", 8)), "potion", "rare", "epic", 0.2,
           "رمل الزمن يذوب بماي القمر، ويطلع شراب يرجّع دقيقة من عمرك"),
    Recipe("tome", "المخطوطة السومرية", "📜", (("tablet", 5), ("dreamfeather", 4)), "book", "epic", "legendary", 0.15,
           "تنكتب بريشة الأحلام على ألواح سومر، وتحفظ أسرار ما انقرت"),
    Recipe("crown", "تاج العنقاء", "👑", (("phoenixash", 5), ("starcore", 2)), "treasure", "legendary", "mythic", 0.1,
           "رماد العنقاء ونواة نجم بنار ما تنطفي، ويطلع كنز يليق بالملوك"),
    Recipe("egg", "بيضة التنين", "🥚", (("dragonscale", 4), ("voidpearl", 4)), "creature", "legendary", "mythic", 0.1,
           "حراشف التنين تحضن لؤلؤة العدم، وبعد ليلة كاملة تفقس بيضة"),
    Recipe("dust", "مادة الأحلام", "💠", (("stardust", 20), ("moonwater", 10)), "material", "rare", "epic", 0.2,
           "غبار نجوم وماي قمر بنسبة ما يعرفها إلا الحدادين"),
    Recipe("odd", "غريبة مصنوعة", "🌀", (("voidpearl", 3), ("dreamfeather", 3), ("starcore", 1)), "oddity", "rare",
           "rare", 0.0, "تخلط العدم بالأحلام، وما تدري شنو راح يطلع: غريبة من أي مجرة بالكون"),
)
RECIPE_MAP = {r.key: r for r in RECIPES}


def find(text: str) -> Recipe | None:
    t = normalize((text or "").strip())
    if not t:
        return None
    if t.isdigit():
        n = int(t)
        return RECIPES[n - 1] if 1 <= n <= len(RECIPES) else None
    for r in RECIPES:
        if t == normalize(r.name) or t in normalize(r.name):
            return r
    return None


def roll(recipe: Recipe, rnd: random.Random) -> tuple[I.Item, bool]:
    outs = recipe.outcomes()
    if outs:
        return rnd.choice(outs), False
    master = rnd.random() < recipe.up_chance
    types = [t for t in I.TYPE_KEYS if B.TYPES[t][1] == recipe.cat and t != "chest"]
    src = rnd.choice(I.SOURCES)
    it = I.make(rnd.choice(types), src, rnd.randrange(len(I._materials(src))), rnd.randrange(len(B.EPITHETS)),
                recipe.up if master else recipe.rarity, rnd.randrange(1024))
    return it, master


async def missing(svc: Services, user_id: int, recipe: Recipe) -> list[tuple[str, int, int]]:
    from zhoo.systems import dims
    have = await dims.cargo(svc, GLOBAL, user_id)
    return [(r, q, have.get(r, (0, 0))[0]) for r, q in recipe.inputs if have.get(r, (0, 0))[0] < q]


async def craft(svc: Services, user_id: int, recipe: Recipe, rnd: random.Random | None = None):
    """يرجع (النتيجة، الغرض، تحفة؟) ⋅ النتيجة: ok / res / funds / full."""
    from zhoo.systems import bazaar
    if await missing(svc, user_id, recipe):
        return "res", None, False
    item, master = roll(recipe, rnd or random.Random())
    try:
        async with svc.db.transaction() as conn:
            await svc.economy.change_in(conn, GLOBAL, user_id, -recipe.fee, "craft", recipe.key)
            for r, q in recipe.inputs:
                cur = await conn.execute("UPDATE dim_cargo SET paid = paid - paid * ? / qty, qty = qty - ? "
                                         "WHERE chat_id = ? AND user_id = ? AND res = ? AND qty >= ?",
                                         (q, q, GLOBAL, user_id, r, q))
                if cur.rowcount != 1:
                    raise _Abort("res")
            if not await bazaar._add(conn, user_id, item.code, 1, recipe.fee + recipe.res_value):
                raise _Abort("full")
    except InsufficientFunds:
        return "funds", None, False
    except _Abort as e:
        return e.args[0], None, False
    await svc.audit.log("craft", actor_id=user_id, details={"recipe": recipe.key, "item": item.code})
    return "ok", item, master


class _Abort(Exception):
    pass


async def recipes_view(svc: Services, user_id: int):
    from zhoo.systems import dims
    have = await dims.cargo(svc, GLOBAL, user_id)
    cash = (await svc.economy.wallet(GLOBAL, user_id))["balance"]
    lines = [T.CR_HEAD, T.LINE]
    btns = []
    for n, r in enumerate(RECIPES, 1):
        parts = []
        ready = cash >= r.fee
        for res, q in r.inputs:
            got = have.get(res, (0, 0))[0]
            ready = ready and got >= q
            parts.append(T.CR_PART.format(mark="✅" if got >= q else "▫️", res=dims.RES[res].label, q=q, got=got))
        out = B.CATEGORIES[r.cat][0]
        rar = f"{B.RARITY_ICON[r.rarity]} {B.RARITIES[r.rarity][0]}"
        if r.up_chance:
            rar += T.CR_UP.format(icon=B.RARITY_ICON[r.up], pct=int(r.up_chance * 100))
        lines.append(T.CR_LINE.format(n=n, emoji=r.emoji, name=r.name, out=out, rarity=rar, fee=f"{r.fee:,}",
                                      ready=" ⚒" if ready else ""))
        lines.append("   " + " ⋅ ".join(parts))
        btns.append(Btn(f"{'⚒' if ready else '🔒'} {n}. {r.name}", callback_data=f"it:C:{n}:{user_id}"))
    lines += [T.LINE, T.CR_TIP.format(cash=f"{cash:,}")]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([Btn(T.CR_BTN_DIMS, callback_data="dm:h:0"), Btn(T.IT_BTN_BAG, callback_data=f"it:B:{user_id}:1")])
    return "\n".join(lines), InlineKeyboardMarkup(rows)


def fail_text(svc_result: str, recipe: Recipe, miss=None) -> str:
    from zhoo.systems import dims
    if svc_result == "res":
        need = "، ".join(f"{dims.RES[r].label} {got}/{q}" for r, q, got in (miss or []))
        return T.CR_NO_RES.format(need=need or "—")
    if svc_result == "funds":
        return T.CR_NO_FUNDS.format(fee=f"{recipe.fee:,}")
    return T.IT_A_FULL


@registry.command("craft_list", ("الصناعة", "الحداد", "وصفات الصناعة", "الوصفات"), section=S,
                  description="الحداد ⚒: تصنع أغراض من موارد الأبعاد", order=64)
async def cmd_recipes(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    text, kb = await recipes_view(cx.services, cx.user.id)
    await cx.reply(text, reply_markup=kb)


@registry.command("craft", ("اصنع", "صناعة", "صنع"), section=S, args="text", usage="رقم الوصفة أو اسمها",
                  description="تصنع غرض: اصنع 1 أو اصنع تاج العنقاء ⚒", order=65)
async def cmd_craft(cx: CommandContext) -> None:
    if not await economy._guard(cx):
        return
    recipe = find(cx.raw_args)
    if recipe is None:
        text, kb = await recipes_view(cx.services, cx.user.id)
        await cx.reply(T.CR_PICK + "\n\n" + text, reply_markup=kb)
        return
    await do_craft_reply(cx, recipe)


async def do_craft_reply(cx: CommandContext, recipe: Recipe) -> None:
    from zhoo.systems import bazaar
    svc, uid = cx.services, cx.user.id
    miss = await missing(svc, uid, recipe)
    result, item, master = await craft(svc, uid, recipe)
    if result != "ok":
        await cx.reply(fail_text(result, recipe, miss))
        return
    await bazaar._send(cx, await bazaar.bag_item_view(svc, uid, item, crafted_note(recipe, item, master)))


def crafted_note(recipe: Recipe, item: I.Item, master: bool) -> str:
    return (T.CR_MASTER if master else T.CR_DONE).format(recipe=recipe.name, name=item.name, fee=f"{recipe.fee:,}")

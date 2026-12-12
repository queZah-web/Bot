"""الغرائب 🌀: لكل بعد ومجرة وكوكب أشياء غريبة تخصه، بأسماء وقصص وصور، وتنباع وتنجمع."""
import pytest

from zhoo.core import item_art as A
from zhoo.core import items as I
from zhoo.core import universe as U
from zhoo.core.scope import GLOBAL
from zhoo.data import oddities_bank as O
from zhoo.systems import bazaar as Z
from zhoo.systems import space
from tests.test_bazaar import _data, _give_item, _press, _rich, shots  # noqa: F401
from tests.test_devgive import _books_ok
from tests.test_flow import ALI, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


def _all_text(it):
    return [it.name, it.description, it.effect, it.origin, it.tail]


def test_dim_oddities_written_and_roundtrip():
    from zhoo.data.dims_bank import DIMENSIONS
    assert set(O.DIM_ODDITIES) == {d[0] for d in DIMENSIONS}
    for dim in I.ODD_DIMS:
        items = I.dim_oddities(dim)
        assert len(items) == 8 and len({i.name for i in items}) == 8
        for it in items:
            assert it.name.startswith(it.type_name) and it.tail, it.name
            assert I.from_code(it.code) == it and I.from_code(it.code.lower()) == it
            assert it.category == "oddity" and all(_all_text(it)) and "{" not in it.description
            assert 0 < it.sell_price < it.price


def test_galaxy_oddities_unique_across_universe():
    names, codes = set(), set()
    for g in U.GALAXIES:
        items = I.galaxy_oddities(g.num)
        assert len(items) == O.GALAXY_ODDITIES
        assert [i.rarity for i in items] == list(O.GALAXY_RARITIES)
        for it in items:
            assert I.from_code(it.code) == it and g.name in it.description and g.name in it.origin
            names.add(it.name)
            codes.add(it.code)
    total = len(U.GALAXIES) * O.GALAXY_ODDITIES
    assert len(names) == total and len(codes) == total          # ما تتكرر غريبة بمجرتين


def test_planet_oddities_follow_planet_kind():
    for g in U.GALAXIES[::5]:
        for idx in (1, g.count // 2, g.count):
            p = U.planet(g.num, idx)
            items = I.planet_oddities(g.num, idx)
            assert len(items) == 2 and items[0].type != items[1].type
            phen = {x[0] for x in O.PHENOMENA.get(p.kind, O.PHENOMENA["rock"])}
            for it in items:
                assert I.from_code(it.code) == it and p.name in it.description and it.planet == p.code
                assert any(ph in it.name for ph in phen)
    assert I.planet_oddities(1, 0) == [] and I.planet_oddities(999, 1) == []


def test_bad_oddity_codes_rejected():
    for bad in ("W", "WZZZZZZZZZZ", "W3", "W!!", "W" + I._to36(7 * 8 * 4)):
        assert I.from_code(bad) is None


def test_total_and_type_keys_untouched():
    assert I.total_oddities() > 200_000
    assert len(I.TYPE_KEYS) <= 32 and not set(I.TYPE_KEYS) & set(O.ODD_TYPES)


def test_every_oddity_shape_draws():
    for t in O.ODD_KEYS:
        it = next(o for g in U.GALAXIES for o in I.galaxy_oddities(g.num) if o.type == t)
        assert A.icon_png(it, 96)[:8] == b"\x89PNG\r\n\x1a\n"
    assert A.grid_png(I.dim_oddities("time"), "غرائب", "بعد الزمن", merchant=False, footer="x")[:4] == b"\x89PNG"


def test_shop_oddity_tab_stock():
    per = I.period()
    d = I.dim_shop("dream")
    assert I.stock(d, per, "oddity") == I.dim_oddities("dream")
    assert I.in_stock(d, per, I.dim_oddities("dream")[3].code)
    p = I.planet_shop(2, 1250)
    odd = I.stock(p, per, "oddity")
    assert odd[:2] == I.planet_oddities(2, 1250) and len(odd) == 6
    assert all(o in I.galaxy_oddities(2) for o in odd[2:])
    assert all(I.in_stock(p, per, o.code) for o in odd)


async def test_buy_oddity_in_dim_and_collect(env, shots):
    svc = env[0]
    await _setup(env)
    await _rich(env, ALI)
    await _say(env, ALI, "متجر الابعاد")
    assert "it:v:d.earth:oddity" in _data(shots[-1].kb)
    await _press(env, ALI, "it:v:d.earth:oddity")
    assert "غرائب" in shots[-1].caption
    item = I.dim_oddities("earth")[0]
    assert item.name in shots[-1].caption
    alerts = await _press(env, ALI, f"it:b:d.earth:{item.code}")
    assert "اشتريت" in alerts[-1] and await Z.have(svc, ALI, item.code) == 1
    await _books_ok(svc, ALI)
    await _give_item(svc, ALI, I.make("sword", ("c", "common"), 0, 0, "rare", 10), 1)
    await _say(env, ALI, "حقيبتي")
    assert f"it:B:{ALI}:1.oddity" in _data(shots[-1].kb)
    await _press(env, ALI, f"it:B:{ALI}:1.oddity")
    assert item.name in shots[-1].caption and "سيف" not in shots[-1].caption


async def test_galaxy_catalogue_progress_and_buttons(env, shots):
    svc = env[0]
    await _setup(env)
    items = I.galaxy_oddities(3)
    await _give_item(svc, ALI, items[0], 1)
    await _say(env, ALI, "غرائب مجرة 3")
    s = shots[-1]
    g = U.galaxy(3)
    assert g.name in s.caption and "جمعت <b>1</b> من <b>8</b>" in s.caption
    assert s.key.endswith(":10000000") and s.render()[:4] == b"\x89PNG"
    data = _data(s.kb)
    assert f"it:i:{items[0].code}:{ALI}" in data and f"it:G:4:{ALI}" in data and "sp:h:3:0" in data
    await _press(env, ALI, f"it:i:{items[5].code}:{ALI}")
    assert items[5].name in shots[-1].caption and f"it:G:3:{ALI}" in _data(shots[-1].kb)
    for it in items[1:]:
        await _give_item(svc, ALI, it, 1)
    await _press(env, ALI, f"it:G:3:{ALI}")
    assert "كملت كل غرائب" in shots[-1].caption
    assert await Z.full_galaxies(svc, ALI) == 1
    await _say(env, ALI, f"غرائب مجرة {g.name}")
    assert "كملت" in shots[-1].caption
    assert "ما لگيت" in await _say(env, ALI, "غرائب مجرة 999")
    assert await _press(env, SARA, "it:G:abc:1") == [None]


async def test_oddities_guide_and_galaxy_button(env, shots):
    await _setup(env)
    out = await _say(env, ALI, "غرائب")
    assert "الغرائب" in out or "غرائب" in out
    assert "بعد الزمن" in out and "ساعة جيب تمشي للوراء" in out
    kb = space.galaxy_keyboard(U.galaxy(5))
    assert "it:G:5:0" in _data(kb)


async def test_oddity_sell_tiers_safe(env, shots):
    svc = env[0]
    await _setup(env)
    it = I.galaxy_oddities(1)[7]
    await _give_item(svc, ALI, it, 1)
    assert (await Z.sell(svc, ALI, it, 1))[0] == "ok"
    assert (await svc.economy.wallet(GLOBAL, ALI))["balance"] == it.sell_price
    await _books_ok(svc, ALI)


@pytest.mark.parametrize("dim", list(O.DIM_ODDITIES))
def test_dim_oddity_types_valid(dim):
    for t, name, lore, rarity in O.DIM_ODDITIES[dim]:
        assert t in O.ODD_TYPES and rarity in ("rare", "epic", "legendary", "mythic") and lore.endswith(".")


async def test_my_collection(env, shots):
    svc = env[0]
    await _setup(env)
    assert "ما جمعت" in await _say(env, ALI, "غرائبي")
    for it in I.galaxy_oddities(2):
        await _give_item(svc, ALI, it, 1)
    await _give_item(svc, ALI, I.dim_oddities("time")[0], 1)
    await _give_item(svc, ALI, I.planet_oddities(2, 5)[0], 1)
    out = await _say(env, ALI, "غرائبي")
    assert "<b>8</b> من 408" in out and "<b>1</b> من 56" in out and "🏆" in out
    assert U.galaxy(2).name in out and "غرائب الكواكب: <b>1</b>" in out

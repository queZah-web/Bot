"""دليل المجرات، تصفح كواكب كل مجرة، أنواع الكواكب، وأشكال المجرات ولوحات الصور."""
import re
from types import SimpleNamespace

from telegram import User

from zhoo.core import space_art, universe as U
from zhoo.data import space_bank as SB
from zhoo.systems import space
from tests.test_flow import ALI, GROUP, SARA, env  # noqa: F401
from tests.test_space_art import _decode
from tests.test_space_market import _say, _setup


def _visible(text: str) -> int:
    return len(re.sub(r"<[^>]+>", "", text))


def _buttons(kb) -> list[str]:
    return [b.callback_data for row in kb.inline_keyboard for b in row]


# ── الكون الموسّع ──
def test_universe_expanded_and_old_planets_untouched():
    assert len(U.GALAXIES) == 51 and U.total_planets() == 119_801
    assert len({g.key for g in U.GALAXIES}) == len(U.GALAXIES)
    assert len({g.name for g in U.GALAXIES}) == len(U.GALAXIES)
    # الكواكب القديمة ما تتغير (أكواد الناس المملوكة تبقى نفسها)
    assert U.planet(1, 1).name == "سنااك" and U.planet(1, 1).kind == "gas" and U.planet(1, 1).base == 1330
    assert U.planet(14, 1000).code == "14-1000"
    for g in U.GALAXIES[:14]:
        assert not g.is_new
        assert all(U.planet(g.num, i).kind in SB.TYPE_WEIGHTS[U.planet(g.num, i).rarity] for i in range(1, 200))


def test_new_galaxies_have_new_types_and_shapes():
    kinds = {U.planet(g.num, i).kind for g in U.GALAXIES[14:] for i in range(1, g.count + 1, 5)}
    assert {"metal", "toxic", "storm", "aurora", "dark"} <= kinds
    assert {g.shape for g in U.GALAXIES} == set(space_art.SHAPES)
    for g in U.GALAXIES:
        assert g.shape in SB.SHAPE_NAMES and g.about and g.count > 0 and g.mult > 0


def test_find_galaxy_exact_before_partial():
    assert U.find_galaxy("دولاب الهواء").key == "pinwheel"
    assert U.find_galaxy("دولاب الهواء الجنوبي").key == "southpin"
    assert U.find_galaxy("ic1101").key == "ic1101"
    assert U.find_galaxy("51").key == "gilgamesh"
    assert U.find_galaxy("52") is None and U.find_galaxy("") is None


# ── الصور ──
def test_every_shape_renders_valid_png():
    for shape in space_art.SHAPES:
        w, h, raw = _decode(space_art.galaxy_png(5, (200, 200, 255), shape))
        assert (w, h) == (space_art.SIZE, space_art.SIZE)
        assert max(raw) > 200                                   # بيها نور، مو سودة
    assert space_art.galaxy_png(5, (1, 2, 3), "ring") == space_art.galaxy_png(5, (1, 2, 3), "ring")


def test_sheet_has_grid_size_and_numbers():
    text, kb, key, render = space.catalog_view(1)
    w, h, raw = _decode(render())
    assert (w, h) == (5 * space.THUMB + 6 * 6, 2 * space.THUMB + 3 * 6)
    # مربع الرقم (إطاره بلون المجرة) بزاوية أول صورة
    assert raw[(6 + 4) * (1 + w * 3) + 1 + (6 + 4) * 3] > 0


# ── دليل المجرات ──
def test_catalog_pages_cover_every_galaxy_and_fit_caption():
    seen = []
    for page in range(1, space.catalog_pages() + 1):
        text, kb, key, _ = space.catalog_view(page)
        assert _visible(text) < 1024                              # حد تيليجرام لكلام الصورة
        seen += [int(d.split(":")[2]) for d in _buttons(kb) if d.startswith("sp:g:")]
    assert seen == list(range(1, len(U.GALAXIES) + 1))
    assert space.catalog_view(0)[2] == space.catalog_view(space.catalog_pages())[2]     # يدور
    assert space.catalog_view(1)[2] != space.catalog_view(2)[2]


async def test_catalog_command_sends_photo(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "المجرات")
    assert "📚" in out and "درب التبانة" in out and "119,801" in out
    data = _buttons(space.catalog_view(1)[1])
    assert "sp:g:1:0" in data and "sp:y:2:0" in data and "sp:z:0:0" in data
    out = await _say(env, ALI, "المجرات 6")
    assert "گلگامش" in out


# ── تصفح الكواكب ──
async def test_browse_planets_pages_and_status(env):
    svc, bot, _ = env
    await _setup(env, cash=100_000)
    g = U.galaxy(1)
    p = U.planet(1, 3)
    await svc.economy.change(GROUP, ALI, 0, "admin_give")
    await space.buy(svc, GROUP, ALI, p)
    text, kb, key, render = await space.planets_page_view(svc, GROUP, g, 1)
    assert _visible(text) < 1024 and p.name in text and "مملوك" in text and "🟢" in text
    data = _buttons(kb)
    assert [d for d in data if d.startswith("sp:v:")] == [f"sp:v:1:{i}" for i in range(1, 11)]
    assert "sp:p:1:2" in data and f"sp:p:1:{space.planet_pages(g)}" in data and "sp:p:1:0" in data
    last = space.planet_pages(g)
    text, kb, _, _ = await space.planets_page_view(svc, GROUP, g, last)
    assert f"{g.count:,}" in text
    # كل المجرات: كل صفحة كلامها يدخل بحد تيليجرام
    for gg in U.GALAXIES:
        for page in (1, space.planet_pages(gg)):
            assert _visible((await space.planets_page_view(svc, GROUP, gg, page))[0]) < 1024


async def test_browse_command_and_errors(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "كواكب مجرة بابل 3")
    assert "بابل" in out and "الصفحة <b>3</b>" in out
    out = await _say(env, ALI, "كواكب مجرة ٢")
    assert "أندروميدا" in out
    assert "مثال" in await _say(env, ALI, "كواكب مجرة")
    assert "مثال" in await _say(env, ALI, "كواكب مجرة ماكو هيج مجرة")


async def test_types_guide(env):
    svc, bot, _ = env
    await _setup(env)
    out = await _say(env, ALI, "الكواكب")
    assert "شفقي" in out and "أسطوري" in out and _visible(out) < 1024
    text, kb, key, render = space.types_view()
    w, h, _ = _decode(render())
    assert (w, h) == (5 * space.THUMB + 6 * 6, 3 * space.THUMB + 4 * 6)


# ── الأزرار ──
def _q(uid=ALI):
    alerts = []

    async def answer(text=None, show_alert=False):
        alerts.append(text)
    return SimpleNamespace(from_user=User(uid, "A", False), answer=answer), alerts


async def test_buttons_new_messages_and_in_place_edits(env):
    svc, bot, _ = env
    await _setup(env)
    q, _ = _q()
    edits = []

    async def edit_text(text, reply_markup=None):
        edits.append(("text", text, reply_markup))

    async def edit_media(media, reply_markup=None):
        edits.append(("media", media.caption, reply_markup))
        return SimpleNamespace(photo=[SimpleNamespace(file_id="F-EDIT")])
    text_msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), photo=None, edit_text=edit_text)
    photo_msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), photo=[1], edit_media=edit_media)

    n = len(bot.sent)
    await space.on_button(q, text_msg, svc, bot, "G", "1", "0")              # دليل جديد
    await space.on_button(q, text_msg, svc, bot, "P", "2", "1")              # كواكب مجرة جديدة
    await space.on_button(q, text_msg, svc, bot, "T", "0", "0")              # أنواع الكواكب
    await space.on_button(q, text_msg, svc, bot, "z", "0", "0")              # مجرة عشوائية
    assert len(bot.sent) == n + 4 and "أندروميدا" in bot.sent[n + 1]

    await space.on_button(q, photo_msg, svc, bot, "y", "2", "0")             # صفحة بالدليل: تعديل
    await space.on_button(q, photo_msg, svc, bot, "p", "2", "5")             # صفحة كواكب: تعديل
    await space.on_button(q, photo_msg, svc, bot, "h", "3", "0")             # مجرة ثانية بنفس البطاقة
    await space.on_button(q, text_msg, svc, bot, "p", "2", "0")              # صفحة عشوائية (بطاقة نصية)
    assert len(bot.sent) == n + 4                                           # ولا رسالة جديدة
    assert [e[0] for e in edits] == ["media", "media", "media", "text"]
    assert "المثلث" in edits[2][1] and "الصفحة <b>5</b>" in edits[1][1]
    # رقم الصورة بعد التعديل ينحفظ حتى المرة الجاية تنرسل فوراً
    assert await svc.db.fetchval("SELECT file_id FROM media_cache WHERE key = 'v2:pp2:5'") == "F-EDIT"

    await space.on_button(q, photo_msg, svc, bot, "P", "99", "1")            # مجرة ما موجودة: ولا شي
    await space.on_button(q, photo_msg, svc, bot, "n", "0", "0")
    assert len(edits) == 4


async def test_planet_card_links_to_its_neighbours(env):
    svc, bot, _ = env
    p = U.planet(3, 25)
    kb = space.planet_keyboard(p, None, 100)
    assert "sp:P:3:3" in _buttons(kb)
    g = U.galaxy(1)
    data = _buttons(space.galaxy_keyboard(g))
    assert "sp:P:1:1" in data and f"sp:h:{len(U.GALAXIES)}:0" in data and "sp:h:2:0" in data

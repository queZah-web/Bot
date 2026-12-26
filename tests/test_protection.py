"""مستويات الحماية الموحدة ولوحة «الحماية»."""
from types import SimpleNamespace

import pytest

from zhoo.core import eye
from zhoo.systems import locks, protect, protection, quicksetup, scan, swear
from tests.test_flow import ALI, CREATOR, GROUP, env, say  # noqa: F401


@pytest.fixture
async def g(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)

    async def mode(key):
        return await locks.get_mode(svc, GROUP, key)

    async def put(level, **kw):
        return await protection.apply(svc, bot, GROUP, level, CREATOR, **kw)
    return SimpleNamespace(svc=svc, bot=bot, mode=mode, put=put, level=lambda: protection.level_of(svc, GROUP),
                           snap=lambda: protection.snapshot(svc, GROUP),
                           undo=lambda: protection.undo(svc, bot, GROUP, CREATOR))


async def test_new_group_is_light(g):
    assert await g.level() == "light"


@pytest.mark.parametrize("first", ["light", "medium", "strict"])
@pytest.mark.parametrize("second", ["light", "medium", "strict"])
async def test_every_switch_lands_on_the_level(g, first, second):
    await g.put(first)
    await g.put(second)
    assert await g.level() == second
    lv = protection.LEVELS[second]
    for key in protection.MANAGED:             # ولا عقوبة تبقى من المستوى الأول
        want = lv.locks.get(key)
        assert await g.mode(key) == want or (second == "light" and key == "porn"), key


async def test_unmanaged_locks_untouched(g):
    await locks.set_mode(g.svc, g.bot, GROUP, "photos", "delete", CREATOR)
    for level in protection.LEVELS:
        await g.put(level)
        assert await g.mode("photos") == "delete"


async def test_stronger_choice_stays(g):
    await locks.set_mode(g.svc, g.bot, GROUP, "ads", "kick", CREATOR)
    await swear.set_mode(g.svc, GROUP, "ban", CREATOR)
    await g.put("medium")
    assert await g.mode("ads") == "kick" and await swear.get_mode(g.svc, GROUP) == "ban"


@pytest.mark.parametrize("level", ["light", "medium", "strict"])
async def test_undo_restores_everything(g, level):
    await swear.set_mode(g.svc, GROUP, "ban", CREATOR)
    await locks.set_mode(g.svc, g.bot, GROUP, "links", "warn", CREATOR)
    before = await g.snap()
    assert await g.put(level)
    await g.put(level)                                # مرتين ما يضيّع الأصل بالقصوى، وبغيرها ماكو تغيير
    assert await g.undo()
    assert await g.snap() == before and await g.undo() is None


async def test_leaving_strict_drops_strict_only(g):
    await g.put("medium")
    await g.put("strict")
    await g.put("light")
    assert await g.mode("bots") == "delete" and await g.mode("numbers") is None


async def test_quick_setup_does_not_leave_strict(g):
    await g.put("strict")
    await quicksetup.apply_recommended(g.svc, g.bot, GROUP, CREATOR)
    assert await g.level() == "strict" and await protection.strict_active(g.svc, GROUP)


async def test_shield_off_when_not_strict(env, g):
    await g.put("medium")
    assert "مو شغّالة" in await say(env, CREATOR, "الغاء حماية مجموعتي")
    assert await g.level() == "medium"


async def test_medium_turns_on_free_scan_only(g, monkeypatch):
    await g.put("medium")
    assert await scan.enabled(g.svc, GROUP) and not await scan.cloud(g.svc, GROUP)


async def test_level_works_when_scan_cannot(g, monkeypatch):
    def broken(folder, images):
        raise eye.EyeError("lib")
    monkeypatch.setattr(eye, "is_porn", broken)
    await g.put("medium")
    assert await g.level() == "medium" and not await scan.enabled(g.svc, GROUP)


@pytest.mark.parametrize("word,level", [("خفيف", "light"), ("متوسط", "medium"), ("متوازنة", "medium"),
                                        ("صارم", "strict"), ("قصوى", "strict")])
async def test_level_words(env, g, word, level):
    await say(env, CREATOR, f"مستوى الحماية {word}")
    assert await g.level() == level


async def test_panel_every_button(g):
    answers, views = [], []

    async def answer(text=None, show_alert=False):
        answers.append(text)

    async def edit_text(text, reply_markup=None):
        views.append((text, reply_markup))
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text)
    q = SimpleNamespace(from_user=SimpleNamespace(id=CREATOR), answer=answer)
    for key in protect.TOGGLES + ("nolinks",):
        was = (await protect.panel_state(g.svc, GROUP))[key]
        for want in (not was, was):
            await protect.on_panel_button(q, msg, g.svc, g.bot, str(CREATOR), "t", key)
            assert (await protect.panel_state(g.svc, GROUP))[key] is want, key
    await protect.on_panel_button(q, msg, g.svc, g.bot, str(CREATOR), "p", "medium")
    text, kb = views[-1]
    data = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert "⭐ متوازن" in text and f"g:{CREATOR}:u:-" in data and all(len(d.encode()) <= 64 for d in data)
    await protect.on_panel_button(q, msg, g.svc, g.bot, str(CREATOR), "u", "-")
    assert f"g:{CREATOR}:u:-" not in [b.callback_data for row in views[-1][1].inline_keyboard for b in row]


async def test_admin_sees_but_cannot_change(env, g):
    assert "رتبة" in await say(env, ALI, "الحماية")

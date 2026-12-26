"""قائمة الأوامر بالشكل الجديد (『 』 و |)، صفحات الأقسام، وأمر «شرح»."""
import pytest

from zhoo.core.commands import registry
from zhoo.core.ranks import Rank
from zhoo.data.help_layout import HIGHLIGHTS, HUB_HIGHLIGHTS, LAYOUT
from zhoo.keyboards.menus import (HUB_OF, HUBS, SECTION_MAP, SECTIONS, help_main_keyboard, help_overview,
                                  hub_keyboard, hub_text, section_keyboard, section_text)
from tests.test_flow import ALI, CREATOR, DEV, GROUP, env, say  # noqa: F401


def test_layout_keys_exist_and_unique():
    keys = [k for v in LAYOUT.values() for _, ks in v for k in ks]
    assert not [k for k in keys + [k for d in (HIGHLIGHTS, HUB_HIGHLIGHTS) for v in d.values() for k in v] if registry.get(k) is None]
    assert len(keys) == len(set(keys))
    for section, groups in LAYOUT.items():
        for _, ks in groups:
            assert all(registry.get(k).section == section or k.startswith("list_") for k in ks), section


def test_every_visible_command_is_placed():
    placed = {k for v in LAYOUT.values() for _, ks in v for k in ks}
    missing = [c.key for s in SECTIONS for c in registry.by_section(s.key) if c.key not in placed]
    assert missing == []                       # كل أمر إله مجموعة (ما يطلع بـ «أخرى»)


def test_overview_style_and_rank_filter():
    member = help_overview(registry, Rank.MEMBER)
    owner = help_overview(registry, Rank.CREATOR)
    assert member.startswith("✦ <b>ZHOO</b>") and "『" in member and " | " in member and "ZHOO BOT" in member
    assert "حظر |" not in member and "حظر |" in owner
    assert "『 💎 المطور 』" not in owner and len(owner) < 4000


@pytest.mark.parametrize("section", [s.key for s in SECTIONS])
def test_sections_fit_and_styled(section):
    text = section_text(SECTION_MAP[section], registry, Rank.DEVELOPER, private=True)
    assert text.startswith("✦ <b>أوامر") and "『" in text and len(text) < 4000


def test_member_sees_lock_hint():
    text = section_text(SECTION_MAP["punish"], registry, Rank.MEMBER, private=False)
    assert "تحتاج رتبة أعلى" in text and "حظر |" not in text


def test_pretty_names():
    assert registry.get("group_info").display_name == "المجموعة"
    assert registry.get("swear_add").display_name == "إضافة سب"


async def test_help_command_and_explain(env):
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    assert "✦ <b>ZHOO</b>" in await say(env, ALI, "الاوامر")
    svc.command_limiter._hits.clear()
    out = await say(env, ALI, "شرح حظر")
    assert "<b>حظر</b>" in out and "مدير" in out and "بان" in out
    svc.command_limiter._hits.clear()
    assert "ما لگيت" in await say(env, ALI, "شرح شي_غريب")
    svc.command_limiter._hits.clear()
    assert "ما لگيت" in await say(env, ALI, "شرح اذاعه")                 # أوامر المطور مخفية


def test_hubs_reach_every_section():
    assert sorted(HUB_OF) == sorted(s.key for s in SECTIONS) == sorted(x for h in HUBS for x in h.sections)
    assert set(HUB_HIGHLIGHTS) == {h.key for h in HUBS}
    data = [b.callback_data for row in help_main_keyboard(ALI, Rank.CREATOR).inline_keyboard for b in row]
    assert len(data) == 9 and f"h:{ALI}:download" in data and f"h:{ALI}:@staff" in data     # 8 أبواب + إغلاق
    assert not any("dev" in d for d in data)
    for h in HUBS:
        text = hub_text(h, registry, Rank.DEVELOPER, private=True)
        assert "『" in text and len(text) < 4000
        keys = [b.callback_data.split(":")[2] for row in hub_keyboard(ALI, h, Rank.DEVELOPER).inline_keyboard for b in row]
        assert set(h.sections) <= set(keys)
    assert section_keyboard(ALI, "ranks").inline_keyboard[0][0].callback_data == f"h:{ALI}:@staff"
    assert section_keyboard(ALI, "download").inline_keyboard[0][0].callback_data == f"h:{ALI}:main"

"""البطاقة البنكية المخصصة: الكتابة على الصورة (عربي/إنگليزي) + الإخفاء والإظهار بالأوامر والأزرار."""
from types import SimpleNamespace

import pytest
from telegram import User

from zhoo.core import card_text as CT
from zhoo.core import space_art
from zhoo.systems import bank as B
from zhoo.systems import bankcard as C
from zhoo.systems import space
from tests.test_bank_games import _open
from tests.test_flow import ALI, GROUP, SARA, env  # noqa: F401
from tests.test_playroom import _say, _setup


# ── تشكيل الحروف العربية واتجاهها ──
def test_shaping_joins_letters():
    assert CT.shape("سلام") == "\ufeb3\ufefc\ufee1"              # س أولى ⋅ لا موصولة ⋅ م منفردة
    assert CT.shape("سمك") == "\ufeb3\ufee4\ufeda"               # أولى ⋅ وسطى ⋅ نهائية
    assert CT.shape("لا") == "\ufefb"                              # لام ألف
    assert CT.shape("علا") == "\ufecb\ufefc"                      # لام ألف موصولة باللي قبلها
    assert CT.shape("دار") == "\ufea9\ufe8d\ufead"               # د و ا ما يوصلون باللي بعدهم


def test_visual_order_mixed_text():
    v = CT.visual("Ahmed علي")
    assert v.startswith(CT.shape("علي")[::-1]) and v.endswith("Ahmed")
    assert CT.visual("ID 123") == "ID 123"


def test_fit_shrinks_then_cuts():
    t, size = CT.fit("فاطمة الزهراء محمد الحسيني", 380, 34)
    assert size < 34 and t == "فاطمة الزهراء محمد الحسيني"
    t, size = CT.fit("ا" * 300, 200, 34)
    assert t.endswith("..") and CT.measure(t, size) <= 200
    assert CT.supported("زهو 🌸") == "زهو"                       # الإيموجي ما ينرسم ويتشال بهدوء


def test_card_png_with_and_without_fields():
    full = space_art.card_png("night", "1234 5678 9012 3456", name="زهراء", username="zahraa", uid=55,
                              title="ملكة زهو")
    bare = space_art.card_png("night", "1234 5678 9012 3456", show_number=False)
    assert full[:8] == b"\x89PNG\r\n\x1a\n" and bare[:8] == b"\x89PNG\r\n\x1a\n" and full != bare
    for style in B.CARDS:                                        # كل الأشكال ترتسم
        assert space_art.card_png(style, "1111 2222 3333 4444", name="Ali")[:4] == b"\x89PNG"


# ── الأوامر ──
@pytest.fixture
def shots(monkeypatch):
    """يلتقط شنو انرسم على البطاقة بدل ما يرسم الصورة فعلاً."""
    got = []

    async def fake_send(bot, svc, chat_id, key, render, caption, kb, reply_to):
        got.append(SimpleNamespace(key=key, caption=caption, kb=kb))
        bot.sent.append(caption)
    monkeypatch.setattr(space, "_send_card", fake_send)
    seen = []
    real = C._render
    monkeypatch.setattr(C, "_render", lambda args: (seen.append(dict(args)), real(args))[1])
    return SimpleNamespace(sent=got, args=seen)


async def _ready(env):
    svc = env[0]
    await _setup(env)
    await svc.users.upsert(ALI, "Ali", None, None, False)
    await _open(env, ALI)
    return svc


async def test_card_shows_everything_by_default(env, shots):
    await _ready(env)
    await _say(env, ALI, "حسابي")
    a = shots.args[-1]
    assert a["uid"] == ALI and a["name"] and a["show_number"] is True and a["title"] is None
    assert "تخصيص البطاقة" in shots.sent[-1].caption


async def test_hide_and_show_by_words(env, shots):
    svc = await _ready(env)
    out = await _say(env, ALI, "ازل اسمي من الصورة")
    assert "شلت" in out and "الاسم" in out
    assert shots.args[-1]["name"] is None
    assert "أصلاً مو مكتوب" in await _say(env, ALI, "ازل اسمي من البطاقة")
    await _say(env, ALI, "ازل اليوزر خاصتي من البطاقة")
    await _say(env, ALI, "اخفاء الايدي من البطاقة")
    await _say(env, ALI, "ازل رقم البطاقة")
    p = await C.prefs(svc, ALI)
    assert p == {"name": False, "user": False, "id": False, "number": False, "title": None}
    await _say(env, ALI, "حسابي")
    a = shots.args[-1]
    assert a["name"] is None and a["username"] is None and a["uid"] is None and a["show_number"] is False
    acc = await B.account(svc, GROUP, ALI)
    assert acc["account_no"] not in shots.sent[-1].caption            # الرقم انخفى من الكلام هم
    assert "رجّعت" in await _say(env, ALI, "اظهر اسمي على البطاقة")
    assert (await C.prefs(svc, ALI))["name"] is True


async def test_plain_chat_words_stay_silent(env, shots):
    await _ready(env)
    for text in ("شيل", "رجع", "ازل الرتب", "رجع يمي", "اخفاء الصورة"):
        assert not await _say(env, ALI, text)


async def test_title_set_validate_delete(env, shots):
    svc = await _ready(env)
    assert "انكتب النص" in await _say(env, ALI, "نص البطاقة ملكة زهو")
    assert shots.args[-1]["title"] == "ملكة زهو"
    assert "طويل" in await _say(env, ALI, "نص البطاقة " + "ا" * 40)
    assert "ما أگدر" in await _say(env, ALI, "نص البطاقة t.me/spam")
    assert "ما أگدر" in await _say(env, ALI, "نص البطاقة يا قواد")
    assert "بالعربي" in await _say(env, ALI, "نص البطاقة 🌸🌸")
    assert (await C.prefs(svc, ALI))["title"] == "ملكة زهو"
    assert "انمسح" in await _say(env, ALI, "حذف نص البطاقة")
    assert (await C.prefs(svc, ALI))["title"] is None
    assert "ماكو نص" in await _say(env, ALI, "حذف نص البطاقة")


async def test_no_account(env, shots):
    await _setup(env)
    assert "انشاء حساب بنكي" in await _say(env, SARA, "ازل اسمي من البطاقة")


async def test_panel_buttons_owner_only(env, shots, monkeypatch):
    svc = await _ready(env)
    await _say(env, ALI, "تخصيص البطاقة")
    kb = shots.sent[-1].kb
    data = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert f"cd:t:n:{ALI}" in data and f"cd:m:0:{ALI}" in data
    edits = []

    async def fake_edit(svc_, msg, key, render, caption, kb):
        edits.append((key, caption, kb))
    monkeypatch.setattr(space, "_edit_card", fake_edit)
    alerts = []

    def q(user):
        async def answer(text=None, show_alert=False):
            alerts.append(text)
        return SimpleNamespace(from_user=User(user, f"U{user}", False, username="u"), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP))
    await C.on_button(q(SARA), msg, svc, "t", "n", str(ALI))            # شخص ثاني
    assert alerts[-1] == B.T.BANK_NOT_YOURS and not edits
    await C.on_button(q(ALI), msg, svc, "t", "n", str(ALI))
    assert (await C.prefs(svc, ALI))["name"] is False and "مخفي" in edits[-1][1]
    await C.on_button(q(ALI), msg, svc, "t", "n", str(ALI))
    assert (await C.prefs(svc, ALI))["name"] is True
    await C.on_button(q(ALI), msg, svc, "m", "0", str(ALI))               # قائمة الأشكال
    styles = [b.callback_data for row in edits[-1][2].inline_keyboard for b in row]
    assert f"cd:s:night:{ALI}" in styles and len(styles) == len(B.CARDS) + 1
    key_before = edits[-1][0]
    await C.on_button(q(ALI), msg, svc, "s", "night", str(ALI))
    assert (await B.account(svc, GROUP, ALI))["card"] == "night"
    assert edits[-1][0] != key_before                                    # صورة جديدة، مو المحفوظة القديمة
    await C.on_button(q(ALI), msg, svc, "s", "hacker", str(ALI))         # شكل مو موجود: ما يصير شي
    assert (await B.account(svc, GROUP, ALI))["card"] == "night"


def test_render_key_changes_with_every_choice():
    acc = {"card": "zhoo", "account_no": "1111 2222 3333 4444"}
    base = {"name": True, "user": True, "id": True, "number": True, "title": None}
    keys = {C.render_args(acc, base, 1, "Ali", "ali")[0]}
    for field in ("name", "user", "id", "number"):
        keys.add(C.render_args(acc, {**base, field: False}, 1, "Ali", "ali")[0])
    keys.add(C.render_args(acc, {**base, "title": "x"}, 1, "Ali", "ali")[0])
    keys.add(C.render_args(acc, base, 1, "Ali2", "ali")[0])                # غيّر اسمه بتيليجرام
    assert len(keys) == 7


def test_swear_name_not_drawn():
    acc = {"card": "zhoo", "account_no": "1"}
    p = {"name": True, "user": True, "id": True, "number": True, "title": None}
    assert C.render_args(acc, p, 1, "يا قواد", None)[1]["name"] is None

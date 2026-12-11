"""صور التفاعل: المنصة، المستوى، الترحيب + الرجوع للكلام إذا الرسم فشل."""
from types import SimpleNamespace

import pytest

from zhoo.core import social_art as S
from zhoo.systems import pictures as P
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401
from tests.test_playroom import _setup

PNG = b"\x89PNG\r\n\x1a\n"


def test_images_render():
    assert S.podium_png([("زهراء", "10 رسالة"), ("Ali", "5 رسالة"), ("سارة", "2 رسالة")], "الأكثر تفاعلا", "x")[:8] == PNG
    assert S.podium_png([("زهراء", "1")], "الأكثر تفاعلا")[:8] == PNG              # شخص واحد بس
    assert S.level_png("زهراء", 3, "نجمة", 0.5, "1,000", "باقي 20 للمستوى 4", 2)[:8] == PNG
    assert S.level_png("x" * 200, 0, "", 0.0, "0", "", 1)[:8] == PNG                 # اسم طويل جداً
    assert S.welcome_png("زهراء علي", "مجموعة", 12)[:8] == PNG
    assert S.welcome_png("", "", None)[:8] == PNG


def test_safe_name_blocks_swear():
    assert P.safe_name("  زهراء   علي ") == "زهراء علي"
    assert P.safe_name("يا قواد", "عضو جديد") == "عضو جديد"
    assert P.safe_name(None, "—") == "—"


class _Bot:
    def __init__(self, photo_fails=False):
        self.photos, self.texts, self.photo_fails = [], [], photo_fails

    async def send_photo(self, chat_id, photo, caption=None, **kw):
        from telegram.error import BadRequest
        if self.photo_fails:
            raise BadRequest("nope")
        self.photos.append(caption)
        return SimpleNamespace(message_id=7)

    async def send_message(self, chat_id, text, **kw):
        self.texts.append(text)
        return SimpleNamespace(message_id=8)


async def test_send_image_fallbacks():
    bot = _Bot()
    assert (await P.send_image(bot, 1, lambda: S.welcome_png("a", "b"), "hi")).message_id == 7
    assert bot.photos == ["hi"] and not bot.texts

    def boom():
        raise RuntimeError("x")
    bot = _Bot()
    assert (await P.send_image(bot, 1, boom, "hi")).message_id == 8                # الرسم فشل: الكلام يوصل
    bot = _Bot(photo_fails=True)
    await P.send_image(bot, 1, lambda: S.welcome_png("a", "b"), "hi")
    assert bot.texts == ["hi"]
    bot = _Bot()
    long = "<b>x</b>" * 1200
    await P.send_image(bot, 1, lambda: S.welcome_png("a", "b"), long)                # كلام طويل: صورة وبعدها الكلام
    assert bot.photos == [None] and bot.texts == [long]


def test_welcome_throttle():
    P._last_welcome_img.pop(-55, None)
    assert P.welcome_allowed(-55) and not P.welcome_allowed(-55)


async def test_welcome_image_toggle(env):
    svc = env[0]
    await _setup(env)
    assert await P.welcome_image_on(svc, GROUP)
    assert "كلام بس" in await say(env, CREATOR, "تعطيل صورة الترحيب")
    assert not await P.welcome_image_on(svc, GROUP)
    assert "صورة" in await say(env, CREATOR, "تفعيل صورة الترحيب")
    assert "يحتاج رتبة" in await say(env, ALI, "تعطيل صورة الترحيب")


async def test_welcome_sends_photo(env):
    from telegram import Chat, User
    from zhoo.systems import group
    svc, bot, _ = env
    await _setup(env)
    P._last_welcome_img.pop(GROUP, None)
    calls = []
    real = bot.send_photo

    async def spy(chat_id, photo, caption=None, **kw):
        calls.append(photo.getvalue()[:8])
        await real(chat_id, photo, caption=caption, **kw)
        return SimpleNamespace(message_id=9)
    bot.send_photo = spy
    chat = Chat(GROUP, Chat.SUPERGROUP, title="مجموعة")
    await group.send_welcome(bot, svc, chat, User(4242, "زهراء", False))
    assert calls == [PNG]


def test_more_images_render():
    for theme in ("zhoo", "gold", "green", "fire", "night"):
        assert S.podium_png([("a", "1")], "x", "", theme)[:8] == PNG
    assert S.group_png("مجموعة", [("الأعضاء", "10"), ("الأقفال", "2")])[:8] == PNG
    assert S.group_png("x" * 300, [(str(i), str(i)) for i in range(9)])[:8] == PNG    # أكثر من 6: تنقص
    assert S.levelup_png("زهراء", 7, "نجمة")[:8] == PNG


@pytest.fixture
def photos(env, monkeypatch):
    bot = env[1]
    got = []
    real = bot.send_photo

    async def spy(chat_id, photo, caption=None, **kw):
        got.append(photo.getvalue()[:8])
        return await real(chat_id, photo, caption=caption, **kw)
    bot.send_photo = spy
    return got


async def test_leaderboards_send_images(env, photos):
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    await svc.users.upsert(ALI, "Ali", None, None, False)
    await svc.economy.change(GROUP, ALI, 500, "test")
    await svc.levels.add_xp(GROUP, ALI, 50)
    for cmd in ("الاغنى", "ترتيب المستويات", "معلومات المجموعة"):
        env[0].command_limiter._hits.clear()
        before = len(photos)
        out = await say(env, CREATOR, cmd)
        assert out and len(photos) == before + 1 and photos[-1] == PNG, cmd


async def test_levelup_image_then_text(env, photos, monkeypatch):
    from telegram import User
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "levelup_notice", "1", CREATOR)
    P._last_levelup.pop(GROUP, None)
    ctx = SimpleNamespace(bot=env[1], job_queue=None, application=env[2].application)
    await P.levelup(ctx, svc, GROUP, User(ALI, "Ali", False), 3, "نجمة", "مبروك")
    assert photos == [PNG]
    await P.levelup(ctx, svc, GROUP, User(SARA, "Sara", False), 4, "نجمة", "مبروك")   # بنفس الوقت: كلام بس
    assert photos == [PNG]

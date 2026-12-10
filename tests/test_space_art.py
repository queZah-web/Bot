"""صور الكون: ترتسم بدون أي مكتبة خارجية، صحيحة وثابتة، وتنرسل دائماً (حتى لو الصورة فشلت تنرسل البطاقة كنص)."""
import struct
import subprocess
import sys
import zlib
from types import SimpleNamespace

from zhoo.core import space_art, universe as U
from zhoo.core.topics import TopicBot, bot_for
from zhoo.systems import space
from tests.test_flow import GROUP, env  # noqa: F401


def _decode(png: bytes) -> tuple[int, int, bytes]:
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    pos, w, h = 8, None, None
    idat = b""
    while pos < len(png):
        n = struct.unpack(">I", png[pos:pos + 4])[0]
        tag, data = png[pos + 4:pos + 8], png[pos + 8:pos + 8 + n]
        crc = struct.unpack(">I", png[pos + 8 + n:pos + 12 + n])[0]
        assert crc == zlib.crc32(tag + data) & 0xFFFFFFFF
        if tag == b"IHDR":
            w, h = struct.unpack(">II", data[:8])
        elif tag == b"IDAT":
            idat += data
        pos += 12 + n
    raw = zlib.decompress(idat)
    assert len(raw) == h * (1 + w * 3)
    return w, h, raw


def test_png_is_valid_and_deterministic():
    for code in ((1, 10), (7, 1234), (12, 40)):
        p = U.planet(*code)
        a = space_art.planet_png(p.seed, **U.art_args(p))
        assert a == space_art.planet_png(p.seed, **U.art_args(p))          # نفس الكوكب = نفس الصورة دائماً
        w, h, raw = _decode(a)
        assert (w, h) == (space_art.SIZE, space_art.SIZE)
        mid = h // 2 * (1 + w * 3) + 1 + (w // 2) * 3
        assert sum(raw[mid:mid + 3]) > 60                                   # بنص الصورة كوكب مضيء، مو سواد
    g = U.galaxy(2)
    _decode(space_art.galaxy_png(g.num * 7 + 3, g.color))
    p1, p2 = U.planet(1, 1), U.planet(1, 2)
    assert space_art.planet_png(p1.seed, **U.art_args(p1)) != space_art.planet_png(p2.seed, **U.art_args(p2))


def test_works_without_pillow():
    code = ("import sys; sys.modules['PIL'] = None\n"
            "from zhoo.core import space_art, universe as U\n"
            "p = U.planet(3, 3); b = space_art.planet_png(p.seed, **U.art_args(p))\n"
            "assert b[:4] == b'\\x89PNG' and space_art.available()\nprint('ok')")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "ok", out.stderr


class _Bot:
    def __init__(self, fail_photo=False):
        self.photos, self.texts, self.fail_photo = [], [], fail_photo

    async def send_photo(self, chat_id, photo, caption=None, **kw):
        from telegram.error import BadRequest
        if self.fail_photo:
            raise BadRequest("wrong file identifier")
        self.photos.append((photo, kw))
        return SimpleNamespace(photo=[SimpleNamespace(file_id=f"FID{len(self.photos)}")])

    async def send_message(self, chat_id, text, **kw):
        self.texts.append((text, kw))


async def test_render_once_then_reuse_file_id_from_db(env):
    svc, *_ = env
    space._photo_cache.clear()
    p = U.planet(2, 22)
    bot = _Bot()
    await space.send_planet(bot, svc, GROUP, p)
    assert hasattr(bot.photos[0][0], "read")                                # أول مرة: صورة مرسومة
    space._photo_cache.clear()                                              # مثل إعادة التشغيل
    await space.send_planet(bot, svc, GROUP, p)
    assert bot.photos[1][0] == "FID1"                                       # بعدها: الرقم المحفوظ بالقاعدة


async def test_falls_back_to_text_and_forgets_bad_id(env):
    svc, *_ = env
    space._photo_cache.clear()
    p = U.planet(2, 23)
    await svc.db.execute("INSERT INTO media_cache (key, file_id, created_at) VALUES (?, 'OLD', 1)", (f"v2:p{p.code}",))
    bot = _Bot(fail_photo=True)
    await space.send_planet(bot, svc, GROUP, p)
    assert len(bot.texts) == 1 and p.code in bot.texts[0][0]                # البطاقة وصلت كنص
    assert await svc.db.fetchval("SELECT COUNT(*) FROM media_cache WHERE key = ?", (f"v2:p{p.code}",)) == 0


async def test_render_crash_still_sends_card(env, monkeypatch):
    svc, *_ = env
    space._photo_cache.clear()
    monkeypatch.setattr(space.space_art, "galaxy_png", lambda *a: 1 / 0)
    bot = _Bot()
    await space.send_galaxy(bot, svc, GROUP, U.galaxy(3))
    assert len(bot.texts) == 1 and not bot.photos


async def test_topic_bot_keeps_thread():
    bot = _Bot()
    msg = SimpleNamespace(is_topic_message=True, message_thread_id=77, chat=SimpleNamespace(id=GROUP))
    tb = bot_for(bot, msg)
    assert isinstance(tb, TopicBot)
    await tb.send_message(GROUP, "هلا")
    await tb.send_message(-5, "مجموعة ثانية")
    await tb.send_message(GROUP, "رد", reply_to_message_id=3)
    assert bot.texts[0][1] == {"message_thread_id": 77}
    assert bot.texts[1][1] == {} and bot.texts[2][1] == {"reply_to_message_id": 3}
    plain = SimpleNamespace(is_topic_message=False, message_thread_id=None, chat=SimpleNamespace(id=GROUP))
    assert bot_for(bot, plain) is bot


# ── القمر: مقارنة ويا أوقات حقيقية معروفة ──
def test_moon_phase_times_match_reality():
    from datetime import datetime, timedelta, timezone
    from zhoo.core import moon
    known = {180: ["2024-01-25 17:54", "2025-03-14 06:55", "2024-09-18 02:34"],
             0: ["2024-01-11 11:57", "2025-03-29 10:58", "2024-04-08 18:21"]}
    for target, times in known.items():
        for s in times:
            real = datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            got = moon.next_phase(target, real - timedelta(days=3))
            assert abs((got - real).total_seconds()) < 45 * 60, (target, s, got)
    full = datetime(2025, 3, 14, 6, 55, tzinfo=timezone.utc)
    assert moon.illumination(moon.elongation(full)) > 0.999
    assert moon.phase(moon.elongation(full)) == ("🌕", "بدر")
    assert moon.phase(moon.elongation(datetime(2025, 3, 29, 11, tzinfo=timezone.utc)))[1] == "محاق"
    assert moon.phase(90) == ("🌓", "تربيع أول") and moon.phase(270) == ("🌗", "تربيع ثاني")


def test_moon_image_and_text():
    from datetime import datetime, timezone
    from zhoo.systems import sky
    _decode(space_art.moon_png(180))
    text, e = sky.moon_text(datetime(2025, 3, 14, 3, 0, tzinfo=timezone.utc))
    # البدر الحقيقي 06:55 UTC = 09:55 بغداد، والحساب ضمن دقايق منه
    assert "بدر" in text and "(اليوم)" in text and ("حوالي <code>09:" in text or "حوالي <code>10:" in text)

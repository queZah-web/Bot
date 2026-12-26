"""عين زهو: فحص الصور والفيديو والملصقات (بعميل وهمي — بدون إنترنت ولا تكلفة)."""
import asyncio
import json
import subprocess
from dataclasses import replace
from types import SimpleNamespace

import anthropic
import httpx2
import pytest
from telegram import (Animation, Chat, Document, Message, MessageEntity, PhotoSize, Sticker, Update, User, Video,
                      VideoNote)

from zhoo.core import eye as free_eye
from zhoo.core import ffmpeg
from zhoo.handlers import router
from zhoo.systems import locks, quicksetup, scan, shield, swear
from tests.test_flow import ALI, CREATOR, DEV, GROUP, SARA, _mid, env, say  # noqa: F401

JPG = b"\xff\xd8\xff" + b"0" * 20
CHAT = Chat(GROUP, Chat.SUPERGROUP, title="g")


def photo(uid="p1"):
    return {"photo": [PhotoSize("small", "s", 90, 90), PhotoSize("mid", "m", 800, 600), PhotoSize("big", uid, 2000, 1500)]}


def sticker(uid="s1", animated=False, video=False, **kw):
    return Sticker(f"file-{uid}", uid, 512, 512, animated, video, "regular", set_name="pack",
                   thumbnail=PhotoSize(f"thumb-{uid}", f"t{uid}", 128, 128), **kw)


class Eye:
    """Claude وهمي: يرجع الحكم حسب محتوى الملف المنزّل."""
    def __init__(self, verdict="porn", stop="end_turn", exc=None):
        self.verdict, self.stop, self.exc, self.calls = verdict, stop, exc, []
        self.messages = self

    async def create(self, **kw):
        self.calls.append(kw)
        if self.exc:
            raise self.exc
        return SimpleNamespace(stop_reason=self.stop, usage=SimpleNamespace(input_tokens=700, output_tokens=30),
                               content=[SimpleNamespace(type="text", text=json.dumps({"verdict": self.verdict}))])


@pytest.fixture
async def eye(env, monkeypatch):
    svc, bot, ctx = env
    await svc.groups.upsert(GROUP, "g", None)
    svc.settings = replace(svc.settings, anthropic_key="sk-ant-test")
    svc.ai_client = client = Eye("safe")
    client.deleted, client.files = [], []
    scan._alerted.clear()

    async def get_file(fid, **kw):
        client.files.append(fid)

        async def data():
            return bytearray(JPG)
        return SimpleNamespace(download_as_bytearray=data)

    async def delete_message(chat_id, message_id, **kw):
        client.deleted.append(message_id)
        return True
    monkeypatch.setattr(bot, "get_file", get_file, raising=False)
    monkeypatch.setattr(bot, "delete_message", delete_message, raising=False)
    out = await say(env, CREATOR, "تفعيل فحص الصور")
    assert "للشفافية" in out and await scan.enabled(svc, GROUP)
    client.calls.clear()
    client.verdict = "porn"
    return client


async def send(env, user_id=ALI, **media):
    svc, bot, ctx = env
    msg = Message(next(_mid), None, CHAT, from_user=User(user_id, f"U{user_id}", False), **media)
    msg.set_bot(bot)
    await router.on_message(Update(next(_mid), message=msg), ctx)
    while scan._tasks:
        await asyncio.gather(*list(scan._tasks))
    return msg.message_id


@pytest.mark.parametrize("media", [
    photo(), {"sticker": sticker()}, {"sticker": sticker(animated=True)}, {"sticker": sticker(video=True)},
    {"animation": Animation("a", "a", 10, 10, 2, thumbnail=PhotoSize("t", "t", 9, 9)),
     "document": Document("a", "a", mime_type="video/mp4")},
    {"video": Video("v", "v", 10, 10, 30, thumbnail=PhotoSize("t", "t", 9, 9))},
    {"video_note": VideoNote("n", "n", 10, 5, thumbnail=PhotoSize("t", "t", 9, 9))},
    {"document": Document("d", "d", mime_type="image/png", file_size=5000)},
    {"document": Document("d2", "d2", mime_type="video/mp4", thumbnail=PhotoSize("t", "t", 9, 9))},
])
@pytest.mark.parametrize("verdict", ["porn", "gore", "safe"])
async def test_every_media_kind(env, eye, media, verdict):
    eye.verdict = verdict
    mid = await send(env, **media)
    assert len(eye.calls) == 1 and (eye.deleted == [mid]) == (verdict != "safe")
    fmt = eye.calls[0]["output_config"]["format"]
    assert eye.calls[0]["model"] == "claude-haiku-5-5" and fmt["schema"]["additionalProperties"] is False


async def test_photo_uses_reasonable_size(env, eye):
    await send(env, **photo())
    assert eye.files == ["mid"]


async def test_big_video_uses_thumbnail(env, eye):
    await send(env, video=Video("v", "v", 10, 10, 900, file_size=50 * 1024 * 1024, thumbnail=PhotoSize("t", "t", 9, 9)))
    assert eye.files == ["t"] and len(eye.deleted) == 1


async def test_premium_emoji_in_text(env, eye, monkeypatch):
    bot = env[1]

    async def stickers(ids, **kw):
        return [sticker(f"e{i}", custom_emoji_id=i) for i in ids]
    monkeypatch.setattr(bot, "get_custom_emoji_stickers", stickers, raising=False)
    ent = [MessageEntity(MessageEntity.CUSTOM_EMOJI, 0, 2, custom_emoji_id="77")]
    a = await send(env, text="😀 هلا", entities=ent)
    b = await send(env, SARA, text="😀 هلو", entities=ent)
    assert eye.deleted == [a, b] and len(eye.calls) == 1


async def test_same_file_is_judged_once(env, eye):
    a = await send(env, **photo("same"))
    b = await send(env, SARA, **photo("same"))
    assert eye.deleted == [a, b] and len(eye.calls) == 1


async def test_concurrent_same_file(env, eye):
    svc, bot, _ = env
    item = scan.Item("k", "x")
    assert await asyncio.gather(*[scan.verdict_of(svc, bot, GROUP, item) for _ in range(5)]) == ["porn"] * 5
    assert len(eye.calls) == 1 and not scan._inflight


async def test_admins_and_off_and_text_not_scanned(env, eye):
    await send(env, CREATOR, **photo())
    await send(env, text="هلا")
    await say(env, CREATOR, "تعطيل فحص الصور")
    await send(env, **photo())
    assert eye.calls == [] and eye.deleted == []


async def test_lock_mode_decides(env, eye):
    svc, bot, _ = env
    assert "فحص الصور" not in await say(env, CREATOR, "قفل العنف بالكتم")
    svc.command_limiter._hits.clear()
    await say(env, CREATOR, "فتح الاباحي")
    await send(env, **photo("x1"))
    assert eye.deleted == []                                   # المفتوح ما ينمسح
    eye.verdict = "gore"
    await send(env, **photo("x2"))
    assert len(eye.deleted) == 1 and any(c[0] == "restrict" and c[1] == ALI for c in bot.calls)


async def test_edited_photo_is_scanned(env, eye):
    svc, bot, ctx = env
    msg = Message(next(_mid), None, CHAT, from_user=User(ALI, "A", False), **photo("ed"))
    msg.set_bot(bot)
    await locks.on_edited(Update(next(_mid), edited_message=msg), ctx)
    await asyncio.gather(*list(scan._tasks))
    assert eye.deleted == [msg.message_id]


@pytest.mark.parametrize("stop,text", [("refusal", "porn"), ("max_tokens", "porn"), ("schema_enforcement_failed", "porn"),
                                       ("end_turn", "??")])
async def test_unclear_answer_never_deletes(env, eye, stop, text):
    eye.stop, eye.verdict = stop, text
    await send(env, **photo())
    assert eye.deleted == [] and await scan.known(env[0], "p1") is None      # وما تنحفظ كنتيجة


async def test_bad_key_alerts_owner_once(env, eye):
    svc, bot, _ = env
    req = httpx2.Request("POST", "https://x")
    eye.exc = anthropic.AuthenticationError("bad", response=httpx2.Response(401, request=req), body=None)
    bot.sent.clear()
    before = len([c for c in bot.calls if c[0] == "send_message"])
    await send(env, **photo("a1"))
    await send(env, **photo("a2"))
    alerts = [t for t in bot.sent if "فحص Claude وگف" in t] or \
        [c for c in bot.calls if c[0] == "send_message"][before:]
    assert len(alerts) == 1 and eye.deleted == []
    out = await say(env, CREATOR, "تفعيل فحص الصور")
    assert "ما اشتغل" in out and "مجاناً" in out and not await scan.cloud(svc, GROUP)


async def test_daily_limit(env, eye):
    svc = env[0]
    svc.settings = replace(svc.settings, scan_daily_limit=6)         # المجموعة = نصه (3)، وراحت 1 بتجربة التشغيل
    for i in range(5):
        await send(env, **photo(f"q{i}"))
    assert len(eye.calls) == 2


async def test_hints_and_owner_only(env):
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    assert "رتبة" in await say(env, ALI, "تفعيل فحص الصور")
    assert "تفعيل فحص الصور" in await say(env, CREATOR, "قفل الاباحي")
    assert "Claude" in await say(env, CREATOR, "قفل العنف")


def test_frame_times():
    assert scan.frame_times(2) == [0.0, 1.0, 2.0]
    long = scan.frame_times(600)
    assert len(long) == scan.MAX_FRAMES and long[0] > 0 and long[-1] < 600


@pytest.mark.skipif(not ffmpeg.path(), reason="ffmpeg")
@pytest.mark.parametrize("name,codec,secs", [("a.mp4", ["-c:v", "libx264"], 20),
                                             ("s.webm", ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p"], 2),
                                             ("g.gif", [], 2)])
def test_real_frames(tmp_path, name, codec, secs):
    src = tmp_path / name
    subprocess.run([ffmpeg.path(), "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc=d={secs}:s=640x360:r=5", *codec,
                    str(src)], check=True)
    for duration in (secs, 0):
        frames = scan.extract_frames(src, duration)
        assert len(frames) >= 2 and all(scan.media_type(f) == "image/jpeg" for f in frames)


# ── الدرع والإعداد السريع ──
async def test_shield_off_restores_previous(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await locks.set_mode(svc, bot, GROUP, "links", "warn", CREATOR)
    await swear.set_mode(svc, GROUP, "ban", CREATOR)
    await shield.apply_shield(svc, bot, GROUP, CREATOR, True)
    await shield.apply_shield(svc, bot, GROUP, CREATOR, True)
    assert await locks.get_mode(svc, GROUP, "ads") == "delete"
    await shield.apply_shield(svc, bot, GROUP, CREATOR, False)
    assert await locks.get_mode(svc, GROUP, "links") == "warn" and await locks.get_mode(svc, GROUP, "ads") is None
    assert await locks.get_mode(svc, GROUP, "bots") == "delete" and await swear.get_mode(svc, GROUP) == "ban"
    assert await svc.group_settings.get(GROUP, "guard_captcha") == "0"


async def test_shield_off_without_backup_keeps_bots_blocked(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await locks.set_mode(svc, bot, GROUP, "bots", "kick", CREATOR)
    assert await shield.apply_shield(svc, bot, GROUP, CREATOR, False) is None      # مو درع: قفل حطه المالك
    assert await locks.get_mode(svc, GROUP, "bots") == "kick"
    await locks.set_mode(svc, bot, GROUP, "names", "kick", CREATOR)                # درع من نسخة قديمة
    await shield.apply_shield(svc, bot, GROUP, CREATOR, False)
    assert await locks.get_mode(svc, GROUP, "bots") == "delete" and await locks.get_mode(svc, GROUP, "names") is None


async def test_quick_setup_does_not_kick_adder(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await quicksetup.apply_recommended(svc, bot, GROUP, CREATOR)
    assert await locks.get_mode(svc, GROUP, "bots") == "delete"


# ── الفحص المجاني ──
@pytest.fixture
async def free(env, monkeypatch):
    """بدون مفتاح: النموذج المحلي يگول إباحي لكل شي."""
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    f = SimpleNamespace(deleted=[], calls=0, porn=False, exc=None)

    async def get_file(fid, **kw):
        async def data():
            return bytearray(JPG)
        return SimpleNamespace(download_as_bytearray=data)

    async def delete_message(chat_id, message_id, **kw):
        f.deleted.append(message_id)
        return True

    def is_porn(folder, images):
        f.calls += 1
        if f.exc:
            raise free_eye.EyeError(f.exc)
        return f.porn
    monkeypatch.setattr(bot, "get_file", get_file, raising=False)
    monkeypatch.setattr(bot, "delete_message", delete_message, raising=False)
    monkeypatch.setattr(free_eye, "is_porn", is_porn)
    out = await say(env, CREATOR, "تفعيل فحص الصور")
    assert "مجاناً" in out and "القتل والتعذيب ما يكشفها" in out
    assert await locks.get_mode(svc, GROUP, "porn") == "delete" and await locks.get_mode(svc, GROUP, "gore") is None
    f.calls, f.porn = 0, True
    return f


async def test_free_scan_deletes_without_key(env, free):
    a = await send(env, **photo())
    b = await send(env, sticker=sticker(animated=True))
    c = await send(env, SARA, **photo())
    assert free.deleted == [a, b, c] and free.calls == 2


async def test_adding_key_later_never_uploads_silently(env, free):
    svc = env[0]
    svc.settings = replace(svc.settings, anthropic_key="sk-ant-test")
    svc.ai_client = client = Eye("gore")
    await send(env, **photo())
    assert client.calls == [] and free.calls == 1
    assert "للشفافية" in await say(env, CREATOR, "تفعيل فحص الصور")
    client.calls.clear()
    await send(env, **photo("new"))
    assert len(client.calls) == 1


async def test_cloud_failure_falls_back_to_free(env, eye, monkeypatch):
    monkeypatch.setattr(free_eye, "is_porn", lambda folder, images: True)
    eye.exc = anthropic.APIConnectionError(request=httpx2.Request("POST", "https://x"))
    mid = await send(env, **photo())
    assert eye.deleted == [mid] and await scan.known(env[0], "p1") is None


@pytest.mark.parametrize("kind", ["lib", "ffmpeg", "download", "image"])
async def test_free_scan_failure_is_reported(env, free, kind):
    await say(env, CREATOR, "تعطيل فحص الصور")
    free.exc = kind
    out = await say(env, CREATOR, "تفعيل فحص الصور")
    assert "ما اشتغل" in out and not await scan.enabled(env[0], GROUP)


def test_thresholds():
    assert free_eye.decide(0.6, 0, 0, 0.1) and free_eye.decide(0, 0.6, 0, 0.1) and free_eye.decide(0, 0, 0, 0.95)
    assert free_eye.decide(0, 0, 0.4, 0.7)
    assert not free_eye.decide(0.1, 0.2, 0.9, 0.3)          # المؤخرة وحدها أو ملابس السباحة ما تكفي


def test_bad_download_is_rejected(tmp_path, monkeypatch):
    import io
    monkeypatch.setattr(free_eye.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"evil"))
    with pytest.raises(free_eye.EyeError):
        free_eye._fetch(tmp_path, "nudenet.onnx")
    assert not list(tmp_path.iterdir())

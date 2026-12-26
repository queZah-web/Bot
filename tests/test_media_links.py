"""التحميل بالرابط: فيديو + صوت (بمحاكاة المواقع — بدون إنترنت)."""
import shutil
import subprocess
from types import SimpleNamespace

import pytest

from zhoo.systems import media, quicksetup, swear, locks, protect, protection, shield
from zhoo.systems import youtube as yt
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401

YT = "https://youtu.be/dQw4w9WgXcQ"


@pytest.mark.parametrize("url,site", [
    (YT, "youtube"), ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL1&t=3", "youtube"),
    ("https://youtube.com/shorts/dQw4w9WgXcQ?si=x", "youtube"), ("https://music.youtube.com/watch?v=dQw4w9WgXcQ", "youtube"),
    ("https://vm.tiktok.com/ZMabc/", "tiktok"), ("https://www.tiktok.com/@a/video/123", "tiktok"),
    ("https://www.instagram.com/reel/Cabc/?igsh=1", "instagram"), ("https://www.instagram.com/name/reel/Cabc/", "instagram"),
    ("https://x.com/a/status/12345", "x"), ("https://twitter.com/a/status/12345?s=20", "x"),
    ("https://www.facebook.com/watch/?v=123", "facebook"), ("https://www.facebook.com/share/v/abc/", "facebook"),
    ("https://fb.watch/abc/", "facebook"), ("https://soundcloud.com/artist/song", "soundcloud"),
    ("https://on.soundcloud.com/abc", "soundcloud"),
    # حسابات وصفحات، مو مقاطع
    ("https://www.youtube.com/@channel", None), ("https://www.instagram.com/name/", None), ("https://x.com/name", None),
    ("https://www.tiktok.com/@name", None), ("https://www.tiktok.com/name", None), ("https://soundcloud.com/artist", None),
    ("https://www.facebook.com/name", None), ("https://x.com/", None),
    # مواقع ثانية وخدع
    ("https://example.com/video", None), ("https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ", None),
    ("https://evilyoutube.com/watch?v=dQw4w9WgXcQ", None), ("http://127.0.0.1/x", None),
    ("https://youtube.com@127.0.0.1/watch?v=dQw4w9WgXcQ", None), ("https://youtube.com:8080/watch?v=dQw4w9WgXcQ", None),
    ("https://[bad/x", None), ("file:///etc/passwd", None), ("youtube", None),
])
def test_site_of(url, site):
    assert media.site_of(url) == site


@pytest.fixture
async def dl(env, monkeypatch):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    yt._user_limiter._hits.clear()
    log = SimpleNamespace(downloads=[], edits=[], videos=[])

    def download(url, folder, proxy, site):
        log.downloads.append(url)
        path = folder / "media.mp4"
        path.write_bytes(b"v" * 10)
        return path, {"title": "مقطع", "uploader": "فنان", "duration": 60}

    def audio(video, url, folder, proxy, site):
        path = folder / "sound.mp3"
        path.write_bytes(b"a" * 5)
        return path

    async def send_video(chat_id, video, caption=None, **kw):
        log.videos.append(video if isinstance(video, str) else video.read())
        return SimpleNamespace(video=SimpleNamespace(file_id="VIDEO-ID"))

    async def edit(msg, text, kb=None):
        log.edits.append(text)
    monkeypatch.setattr(media, "download_impl", download)
    monkeypatch.setattr(media, "audio_impl", audio)
    monkeypatch.setattr(yt, "_edit", edit)
    monkeypatch.setattr(bot, "send_video", send_video, raising=False)
    log.audios = lambda: [c for c in bot.calls if c[0] == "audio"]
    return log


@pytest.mark.parametrize("text", [YT, f"يوت {YT}", f"بحث {YT}", "https://www.instagram.com/reel/Cabc/"])
async def test_link_sends_video_and_audio(env, dl, text):
    await say(env, ALI, text)
    assert dl.videos == [b"v" * 10] and dl.audios()[-1][2:] == ("مقطع.mp3", 5)
    assert GROUP not in env[0].yt_busy


async def test_same_link_comes_from_cache(env, dl):
    await say(env, ALI, YT)
    yt._user_limiter._hits.clear()
    await say(env, SARA, "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=9")       # نفس المقطع بشكل ثاني
    assert len(dl.downloads) == 1 and dl.videos[-1] == "VIDEO-ID" and dl.audios()[-1][3] == "AUDIO-FILE-ID"


async def test_link_inside_sentence_ignored(env, dl):
    await say(env, ALI, f"شوفوا هذا {YT}")
    await say(env, ALI, "https://www.instagram.com/someone/")
    assert dl.downloads == []


async def test_video_too_big_still_sends_audio(env, dl, monkeypatch):
    def big(*a):
        raise yt.TooBig("x")

    def only_audio(vid, folder, proxy):
        path = folder / f"{vid}.mp3"
        path.write_bytes(b"a" * 7)
        return path, {"title": "طويل", "duration": 3000}
    monkeypatch.setattr(media, "download_impl", big)
    monkeypatch.setattr(yt, "download_impl", only_audio)
    await say(env, ALI, YT)
    assert dl.videos == [] and dl.audios()[-1][3] == 7 and "الصوت بس" in dl.edits[-1]


async def test_audio_failure_keeps_video(env, dl, monkeypatch):
    monkeypatch.setattr(media, "audio_impl", lambda *a: None)
    await say(env, ALI, YT)
    assert len(dl.videos) == 1 and not dl.audios() and "ما گدرت أطلع صوته" in dl.edits[-1]


async def test_toggles(env, dl):
    svc = env[0]
    await say(env, CREATOR, "تعطيل تحميل الروابط")
    await say(env, ALI, YT)
    assert dl.downloads == []
    await say(env, ALI, f"يوت {YT}")                   # الأمر يبقى يشتغل
    assert len(dl.downloads) == 1
    svc.command_limiter._hits.clear()
    await say(env, CREATOR, "تفعيل تحميل الروابط")
    await say(env, CREATOR, "تعطيل التحميل")
    yt._user_limiter._hits.clear()
    await say(env, ALI, "https://vm.tiktok.com/ZM1/")
    assert len(dl.downloads) == 1


async def test_link_lock_wins(env, dl):
    svc = env[0]
    await svc.group_settings.set(GROUP, "guard_links", "1", CREATOR)
    await svc.group_settings.set(GROUP, "link_block_all", "1", CREATOR)      # بدونها يوتيوب مسموح
    await say(env, ALI, YT)
    assert dl.downloads == []


async def test_video_button(env, dl):
    svc, bot, _ = env
    answers = []

    async def answer(text=None, show_alert=False):
        answers.append(text)

    async def clear(kb):
        answers.append(kb)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_reply_markup=clear)
    q = SimpleNamespace(from_user=SimpleNamespace(id=SARA, full_name="S"), answer=answer)
    await media.on_video_button(q, msg, svc, bot, str(ALI), "dQw4w9WgXcQ")
    assert "لصاحب الطلب" in answers[-1] and not dl.videos
    q.from_user = SimpleNamespace(id=ALI, full_name="A")
    await media.on_video_button(q, msg, svc, bot, str(ALI), "dQw4w9WgXcQ")
    assert len(dl.videos) == 1 and not dl.audios() and GROUP not in svc.yt_busy


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg")
def test_real_audio_extraction(tmp_path):
    def make(name, *extra):
        out = tmp_path / name
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=d=1:s=64x64", *extra,
                        "-shortest", str(out)], check=True)
        return out
    with_sound = make("a.mp4", "-f", "lavfi", "-i", "sine=d=1")
    got = media._audio_sync(with_sound, "", tmp_path, None, "tiktok")
    assert got.suffix == ".mp3" and got.stat().st_size > 1000
    assert media._audio_sync(make("b.mp4"), "", tmp_path, None, "tiktok") is None      # بلا صوت


# ── الإعداد السريع والدرع يقوّون بس ──
async def test_quick_setup_never_weakens(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await protection.apply(svc, bot, GROUP, "strict", CREATOR)
    await swear.set_mode(svc, GROUP, "ban", CREATOR)
    await locks.set_mode(svc, bot, GROUP, "ads", "kick", CREATOR)
    await quicksetup.apply_recommended(svc, bot, GROUP, CREATOR)
    state = await protect.guards_state(svc, GROUP)
    assert state["captcha"] and state["forward"] and await swear.get_mode(svc, GROUP) == "ban"
    assert await locks.get_mode(svc, GROUP, "ads") == "kick"
    assert all([await locks.get_mode(svc, GROUP, k) for k in protection.LEVELS["medium"].locks])
    text, _ = await quicksetup.checklist(svc, bot, GROUP, CREATOR)
    assert "7 من 7" in text


async def test_shield_keeps_stronger_lock(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await locks.set_mode(svc, bot, GROUP, "links", "kick", CREATOR)
    await shield.apply_shield(svc, bot, GROUP, CREATOR, True)
    assert await locks.get_mode(svc, GROUP, "links") == "kick"
    assert await locks.get_mode(svc, GROUP, "bots") == "kick"

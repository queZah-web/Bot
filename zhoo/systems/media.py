"""التحميل بالرابط: ترسل رابط (يوتيوب، تيك توك، انستغرام...) ← يوصلك الفيديو وصوته.

- يشتغل بإرسال الرابط لحاله، أو بعد الأمر: «يوت <رابط>» ، «تيك <رابط>». ساوند كلاود صوت بس.
- المواقع بقائمة ثابتة (ما نحمّل أي رابط ثاني)، والحدود مثل يوتيوب: تحميل واحد بكل مجموعة،
  تحميلين على البوت كله، مهلة لكل شخص، و50 ميگا (حد تيليجرام للبوتات).
- الصوت يطلع من الفيديو نفسه بـ ffmpeg. إذا ماكو ffmpeg نحاول نحمّل الصوت لحاله.
- الرابط المكرر ينرسل فوراً من تيليجرام (link_cache).
"""
from __future__ import annotations

import asyncio
import logging
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from telegram.error import TelegramError

from zhoo.core import ffmpeg
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.database.db import now
from zhoo.systems import youtube as yt

log = logging.getLogger(__name__)
S = "download"

SITE_HOSTS: dict[str, tuple[str, ...]] = {
    "youtube": ("youtube.com", "youtu.be"),
    "tiktok": ("tiktok.com",),
    "instagram": ("instagram.com",),
    "facebook": ("facebook.com", "fb.watch"),
    "x": ("x.com", "twitter.com"),
    "soundcloud": ("soundcloud.com", "snd.sc"),
}
# شكل رابط المقطع نفسه (حتى رابط حساب أو صفحة ما ينحسب تحميل)
POST_PATH = {
    "tiktok": re.compile(r"/(video|t|v)/|^/[A-Za-z0-9]+/?$"),
    "instagram": re.compile(r"/(p|reel|reels|tv|share)/[^/]+"),
    "facebook": re.compile(r"/(videos|reel|share)/[^/]+|^/watch/?$|^/[A-Za-z0-9_-]+/?$"),
    "x": re.compile(r"/status/\d+"),
    "soundcloud": re.compile(r"^/[^/]+/[^/]+|^/[A-Za-z0-9]+/?$"),
}
_SHORT_HOSTS = ("vm.tiktok.com", "vt.tiktok.com", "fb.watch", "on.soundcloud.com", "snd.sc")
LIMITS = {"youtube": 60 * 60, "soundcloud": 60 * 60}          # الباقي 15 دقيقة
DEFAULT_LIMIT = 15 * 60
AUDIO_ONLY = {"soundcloud"}
MAX_URL = 300
BOTH = ("video", "audio")
_YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


class TooLong(Exception):
    pass


# ── الروابط ─────────────────────────────────────────
def site_of(url: str) -> str | None:
    """اسم الموقع إذا الرابط من المواقع المدعومة، وإلا None."""
    if len(url) > MAX_URL or not url.lower().startswith(("http://", "https://")):
        return None
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        if parts.port is not None or parts.username is not None:
            return None
    except ValueError:
        return None
    site = next((s for s, hosts in SITE_HOSTS.items()
                 if any(host == h or host.endswith("." + h) for h in hosts)), None)
    if site == "youtube":
        return site if youtube_id(url) else None
    if site is None or not POST_PATH[site].search(parts.path):
        return None
    # اسم لحاله (example.com/name) مقطع بس بالروابط المختصرة، وبغيرها حساب
    alone = "/" not in parts.path.strip("/") and parts.path.strip("/") != "watch"
    return None if alone and host not in _SHORT_HOSTS else site


def youtube_id(url: str) -> str | None:
    parts = urlsplit(url)
    path = [p for p in parts.path.split("/") if p]
    if (parts.hostname or "").lower().endswith("youtu.be"):
        vid = path[0] if path else ""
    elif path and path[0] in ("shorts", "live", "embed"):
        vid = path[1] if len(path) > 1 else ""
    else:
        vid = parse_qs(parts.query).get("v", [""])[0]
    return vid if _YT_ID.match(vid) else None


def canonical(url: str, site: str) -> str:
    """نفس المقطع = نفس الرابط (بدون قوائم التشغيل وعلامات المشاركة)."""
    if site == "youtube":
        return f"https://www.youtube.com/watch?v={youtube_id(url)}"
    parts = urlsplit(url)
    query = f"?{parts.query}" if site == "facebook" and parts.query else ""
    return f"https://{(parts.hostname or '').lower()}{parts.path}{query}"


# ── العمليات الثقيلة (تشتغل بخيط منفصل) ─────────────
def _format(site: str) -> str:
    if site in AUDIO_ONLY:
        return "bestaudio/best"
    ready = "b[ext=mp4][vcodec^=h264][filesize<?48M]/b[ext=mp4][vcodec^=avc1][filesize<?48M]/b[ext=mp4][filesize<?48M]"
    if ffmpeg.path():
        return (f"bv[vcodec^=avc1][height<=720][filesize<38M]+ba[ext=m4a][filesize<10M]/{ready}/"
                "bv[ext=mp4][height<=720][filesize<?38M]+ba[ext=m4a][filesize<?10M]/b")
    return f"{ready}/b"


def _download_sync(url: str, folder: Path, proxy: str | None, site: str) -> tuple[Path, dict]:
    import yt_dlp
    opts = yt._base_opts(proxy) | {
        "format": _format(site),
        "outtmpl": str(folder / "media.%(ext)s"),
        "max_filesize": yt.MAX_BYTES,
        "merge_output_format": "mp4",
    }
    if ffmpeg.path():
        opts["ffmpeg_location"] = ffmpeg.path()
    limit = LIMITS.get(site, DEFAULT_LIMIT)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
        if info.get("entries") is not None:      # منشور بيه أكثر من مقطع: أول واحد
            info = next((e for e in info["entries"] if e and e.get("formats")), None)
            if info is None:
                raise ValueError("no video in post")
        if info.get("live_status") == "is_live":
            raise TooLong("live")
        if (info.get("duration") or 0) > limit:
            raise TooLong(info.get("duration"))
        ydl.process_info(info)
    files = sorted(folder.glob("media.*"), key=lambda p: p.stat().st_size, reverse=True)
    if not files or files[0].stat().st_size > yt.MAX_BYTES:
        raise yt.TooBig("no file")
    return files[0], info


def _audio_sync(video: Path | None, url: str, folder: Path, proxy: str | None, site: str) -> Path | None:
    """صوت المقطع كملف، أو None إذا المقطع بلا صوت أو ما نگدر نفصله."""
    if video is not None and ffmpeg.path():
        out = folder / "sound.mp3"
        done = subprocess.run([ffmpeg.path(), "-nostdin", "-loglevel", "error", "-y", "-i", str(video), "-vn",
                               "-c:a", "libmp3lame", "-b:a", "128k", str(out)],
                              capture_output=True, timeout=300, check=False)
        ok = done.returncode == 0 and out.exists() and 0 < out.stat().st_size <= yt.MAX_BYTES
        return out if ok else None
    if site == "youtube":
        return yt.download_impl(youtube_id(url), folder, proxy)[0]
    import yt_dlp
    opts = yt._base_opts(proxy) | {"format": "ba[ext=m4a]/ba[ext=mp3]", "outtmpl": str(folder / "sound.%(ext)s"),
                                   "max_filesize": yt.MAX_BYTES}
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.extract_info(url, download=True)
    return next(iter(folder.glob("sound.*")), None)


download_impl = _download_sync   # الاختبارات تبدّلهن
audio_impl = _audio_sync


# ── الذاكرة ─────────────────────────────────────────
async def _cached(svc: Services, key: str, want: tuple[str, ...]) -> dict | None:
    """المقاطع المحفوظة إذا كلها موجودة."""
    rows = await svc.db.fetchall("SELECT * FROM link_cache WHERE media_key = ?", (key,))
    found = {r["kind"]: r for r in rows}
    return {k: found[k] for k in want} if all(k in found for k in want) else None


async def _remember(svc: Services, key: str, kind: str, sent, info: dict) -> None:
    file_id = getattr(getattr(sent, kind, None), "file_id", None)
    if file_id:
        await svc.db.execute(
            "INSERT OR REPLACE INTO link_cache (media_key, kind, file_id, title, artist, duration, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (key, kind, file_id, info["title"], info["artist"], info["duration"], now()))


# ── الإرسال ─────────────────────────────────────────
def _caption(kind: str, info: dict, who: str) -> str:
    if kind == "video":
        return T.DL_CAPTION_VIDEO.format(title=esc(info["title"]), mention=who)
    return T.DL_CAPTION_AUDIO.format(title=esc(info["title"]), artist=esc(info["artist"]),
                                     dur=yt.clock(info["duration"]), mention=who)


async def _send_file(bot, chat_id: int, kind: str, path: Path, info: dict, who: str):
    caption = _caption(kind, info, who)
    with open(path, "rb") as f:
        if kind == "video":
            return await bot.send_video(chat_id, f, caption=caption, supports_streaming=True,
                                        duration=info["duration"] or None, width=info["width"], height=info["height"])
        return await bot.send_audio(chat_id, f, caption=caption, title=info["title"][:64],
                                    performer=info["artist"][:64], duration=info["duration"],
                                    filename=f"{info['title'][:60]}{path.suffix}")


async def _send_cached(svc: Services, bot, chat_id: int, key: str, cached: dict, who: str) -> bool:
    sent_any = False
    for kind, row in cached.items():
        send = bot.send_video if kind == "video" else bot.send_audio
        info = {"title": row["title"] or "", "artist": row["artist"] or "", "duration": row["duration"] or 0}
        try:
            await send(chat_id, row["file_id"], caption=_caption(kind, info, who))
            sent_any = True
        except TelegramError:      # المعرف ما عاد يشتغل: ننساه، وننزله من جديد إذا بعدنا ما أرسلنا شي
            await svc.db.execute("DELETE FROM link_cache WHERE media_key = ?", (key,))
            return sent_any
    return True


async def fetch(svc: Services, bot, chat_id: int, user, site: str, url: str, status,
                want: tuple[str, ...] = BOTH) -> None:
    """ينزّل المقطع ويرسل المطلوب منه. الحدود (الانشغال والمهلة) يفحصها اللي ينادي."""
    url = canonical(url, site)
    if site in AUDIO_ONLY:
        want = ("audio",)
    who = mention(user.id, user.full_name)
    svc.yt_busy.add(chat_id)
    folder = Path(tempfile.mkdtemp(prefix=f"zhoo-{site}-"))
    try:
        cached = await _cached(svc, url, want)
        if cached and await _send_cached(svc, bot, chat_id, url, cached, who):
            await yt._delete(status)
            return
        proxy, note = svc.settings.proxy_url, None
        async with yt._global:
            video: Path | None = None
            try:
                path, raw = await asyncio.wait_for(asyncio.to_thread(download_impl, url, folder, proxy, site), 600)
                video = path if site not in AUDIO_ONLY else None
            except yt.TooBig:
                if site != "youtube" or "audio" not in want:
                    raise
                # الفيديو أكبر من حد تيليجرام: على الأقل الصوت يوصل
                path, raw = await asyncio.wait_for(
                    asyncio.to_thread(yt.download_impl, youtube_id(url), folder, proxy), 600)
                want, note = ("audio",), T.DL_VIDEO_TOO_BIG
            info = {"title": (raw.get("title") or T.DL_SITES[site])[:200],
                    "artist": raw.get("uploader") or raw.get("channel") or T.DL_SITES[site],
                    "duration": int(raw.get("duration") or 0), "width": raw.get("width"), "height": raw.get("height")}
            if "video" in want:
                sent = await _send_file(bot, chat_id, "video", path, info, who)
                await _remember(svc, url, "video", sent, info)
            if "audio" in want:
                sound: Path | None = path
                if video is not None:
                    try:
                        sound = await asyncio.wait_for(
                            asyncio.to_thread(audio_impl, video, url, folder, proxy, site), 600)
                    except Exception as e:  # noqa: BLE001 — الفيديو وصل، فما نعتبرها فشل كامل
                        log.info("ما طلع صوت %s: %s", site, e)
                        sound = None
                if sound is None:
                    note = T.DL_NO_AUDIO
                else:
                    sent = await _send_file(bot, chat_id, "audio", sound, info, who)
                    await _remember(svc, url, "audio", sent, info)
        await svc.audit.log(site, chat_id=chat_id, actor_id=user.id)
        if note:
            await yt._edit(status, note)
        else:
            await yt._delete(status)
    except (TooLong, yt.TooLong) as e:
        first = e.args[0] if e.args else 0
        limit = T.DL_LIMIT_LABELS.get(site, T.DL_LIMIT_DEFAULT)
        await yt._edit(status, T.YT_LIVE if first == "live" else
                       T.DL_TOO_LONG.format(dur=yt.clock(first), limit=limit))
    except yt.TooBig:
        await yt._edit(status, T.YT_TOO_BIG)
    except Exception as e:  # noqa: BLE001 — شبكة، رابط خاص، حجب...
        log.info("فشل تحميل %s: %s", site, e)
        await yt._edit(status, T.DL_FAILED)
    finally:
        svc.yt_busy.discard(chat_id)
        shutil.rmtree(folder, ignore_errors=True)


async def run_link(cx: CommandContext, url: str) -> None:
    """رابط مدعوم (مفحوص بـ site_of): الفحوصات، ثم التحميل والإرسال."""
    site, svc = site_of(url), cx.services
    if not yt.available():
        await cx.reply(T.YT_NO_LIB)
        return
    if cx.chat.id in svc.yt_busy:
        await cx.reply(T.YT_BUSY)
        return
    if not yt._user_limiter.hit(cx.user.id):
        await cx.reply(T.YT_WAIT.format(left=f"{yt.USER_COOLDOWN} ثانية"))
        return
    status = await cx.reply(T.DL_DOWNLOADING.format(site=T.DL_SITES[site]))
    await fetch(svc, cx.bot, cx.chat.id, cx.user, site, url, status)


async def maybe_link(update, context, svc: Services, msg, chat, user) -> bool:
    """رسالة هي رابط مدعوم وبس ← ننزّله. يرجع True إذا تعاملنا وياها."""
    from zhoo.core.ranks import Rank
    from zhoo.systems import features
    url = (msg.text or "").strip()
    if site_of(url) is None or len(url.split()) != 1:
        return False
    if not await features.enabled(svc, chat.id, "youtube") or not await features.enabled(svc, chat.id, "autolink"):
        return False
    await run_link(CommandContext(update=update, context=context, services=svc, message=msg, chat=chat, user=user,
                                  rank=Rank.MEMBER, args=[url], raw_args=url), url)
    return True


# ── زر «فيديو» جوه الصوت ────────────────────────────
async def on_video_button(q, msg, svc: Services, bot, uid_raw: str, video_id: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.YT_NOT_YOURS, show_alert=True)
        return
    if msg.chat.id in svc.yt_busy:
        await q.answer(T.YT_BUSY.replace(f"{T.BULLET} ", ""), show_alert=True)
        return
    svc.yt_busy.add(msg.chat.id)      # قبل أي انتظار: ضغطتين ورا بعض = تحميل واحد
    try:
        await q.answer("🎬")
        try:
            await msg.edit_reply_markup(None)
        except TelegramError:
            pass
        status = await bot.send_message(msg.chat.id, T.DL_DOWNLOADING.format(site=T.DL_SITES["youtube"]))
        await fetch(svc, bot, msg.chat.id, q.from_user, "youtube", f"https://youtu.be/{video_id}", status, ("video",))
    finally:
        svc.yt_busy.discard(msg.chat.id)


# ── الأوامر ─────────────────────────────────────────
def _accept(rest: str) -> bool:
    return bool(rest.split()) and rest.split()[0].lower().startswith(("http://", "https://"))


async def _run(cx: CommandContext, site: str) -> None:
    url = cx.args[0] if cx.args else ""
    if not url:
        await cx.reply(T.DL_NEED_URL.format(example=T.DL_EXAMPLES[site]))
        return
    if site_of(url) != site:
        await cx.reply(T.DL_BAD_URL.format(site=T.DL_SITES[site]))
        return
    await run_link(cx, url)


@registry.command("tiktok", ("تيك", "تيك توك", "تيكتوك"), section=S, args="text", usage="رابط المقطع", where="any",
                  accept=_accept, description="ينزّل فيديو تيك توك وصوته من الرابط", order=72)
async def cmd_tiktok(cx: CommandContext) -> None:
    await _run(cx, "tiktok")


@registry.command("soundcloud", ("ساوند", "ساوند كلاود", "ساوندكلاود"), section=S, args="text", usage="رابط المقطع",
                  where="any", accept=_accept, description="ينزّل صوت ساوند كلاود من الرابط", order=73)
async def cmd_soundcloud(cx: CommandContext) -> None:
    await _run(cx, "soundcloud")

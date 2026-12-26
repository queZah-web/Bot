"""أدوات الكشف للحماية — دوال صافية وسريعة وقابلة للاختبار.

لا تنفذ أي عقوبة هنا؛ فقط تكتشف وتعدّ.
"""
from __future__ import annotations

import hashlib
import re
import time
from collections import deque

from telegram import Message, MessageEntity

from zhoo.core.normalize import normalize

# روابط بدون كيان (مثل t.me/xxx المكتوبة بشكل ملتوي)
_URL_RE = re.compile(r"(?i)(?:https?://|www\.|\b(?:t|telegram)\.(?:me|dog)/)[^\s]+")
_TG_HOSTS = {"t.me", "telegram.me", "telegram.dog"}


# ── الروابط ────────────────────────────────────────
def extract_links(msg: Message) -> list[str]:
    links: list[str] = []
    for entities in (msg.parse_entities(), msg.parse_caption_entities()):
        for ent, text in entities.items():
            if ent.type == MessageEntity.URL:
                links.append(text)
            elif ent.type == MessageEntity.TEXT_LINK and ent.url:
                links.append(ent.url)
    for text in (msg.text, msg.caption):
        if text:
            links.extend(_URL_RE.findall(text))
    return links


def split_link(link: str) -> tuple[str, str]:
    """يرجع (المضيف، المسار) بحروف صغيرة."""
    link = link.strip().lower()
    link = re.sub(r"^[a-z]+://", "", link)
    m = re.match(r"([^/?#\\]*)[/\\]?(.*)", link, re.S)      # evil.com?x=.youtube.com مو يوتيوب
    host, path = m.group(1), m.group(2)
    host = host.split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    return host, path


def clean_domain(text: str) -> str | None:
    host, _ = split_link(text)
    if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", host or ""):
        return None
    return host


def link_allowed(link: str, whitelist: set[str], chat_username: str | None) -> bool:
    host, path = split_link(link)
    if host in _TG_HOSTS and chat_username and path.split("/")[0].split("?")[0] == chat_username.lower():
        return True  # رابط المجموعة نفسها
    if path.startswith(("redirect", "link/")) and (host == "youtube.com" or host.endswith((".youtube.com", ".tiktok.com"))
                                                   or host == "tiktok.com"):
        return False  # صفحة تحويل توديك لموقع ثاني
    return any(host == d or host.endswith("." + d) for d in whitelist)


def forbidden_links(msg: Message, whitelist: set[str], chat_username: str | None) -> list[str]:
    return [l for l in extract_links(msg) if not link_allowed(l, whitelist, chat_username)]


# ── المنشن ─────────────────────────────────────────
def count_mentions(msg: Message) -> int:
    n = 0
    for ent in list(msg.entities or ()) + list(msg.caption_entities or ()):
        if ent.type in (MessageEntity.MENTION, MessageEntity.TEXT_MENTION):
            n += 1
    return n


def is_persian(text: str | None) -> bool:
    """فارسي؟ (الكردي والعراقي ما يتأثرون: نستثني حروف الكردي، وما نحسب گ و چ)."""
    from zhoo.data.extras_bank import PERSIAN_CHARS, PERSIAN_WORDS
    if not text:
        return False
    if any(ch in text for ch in "ۆێڵڕەڤ"):  # حروف كردية
        return False
    chars = sum(1 for ch in text if ch in PERSIAN_CHARS)
    words = sum(1 for w in text.split() if w in PERSIAN_WORDS)
    return chars >= 2 or words >= 2


_PORN_WORDS: set[str] | None = None


def has_porn(msg: Message) -> bool:
    """كشف بالنص والروابط بس — الصور نفسها ما تنفحص."""
    from zhoo.data.extras_bank import PORN_DOMAINS, PORN_WORDS_RAW
    global _PORN_WORDS
    if _PORN_WORDS is None:
        _PORN_WORDS = {normalize(w.replace("_", " ")) for w in PORN_WORDS_RAW.split()}
    text = " ".join(t for t in (msg.text, msg.caption) if t)
    if not text:
        return False
    norm = f" {normalize(text)} "
    if any(f" {w} " in norm for w in _PORN_WORDS):
        return True
    return any(any(d in split_link(l)[0] for d in PORN_DOMAINS) for l in extract_links(msg))


def has_usernames(msg: Message) -> bool:
    return any(e.type == MessageEntity.MENTION for e in list(msg.entities or ()) + list(msg.caption_entities or ()))


def has_tag(msg: Message) -> bool:
    return any(e.type == MessageEntity.TEXT_MENTION
               for e in list(msg.entities or ()) + list(msg.caption_entities or ()))


def is_long(text: str | None, max_chars: int = 800, max_lines: int = 25) -> bool:
    return bool(text) and (len(text) > max_chars or text.count("\n") >= max_lines)


_USERBOT = re.compile(r"^\.[\u0621-\u064Aa-zA-Z]")


def is_userbot_command(text: str | None) -> bool:
    """أوامر السورسات واليوزربوت (جمثون وأمثاله) تبدي بنقطة: .ايدي ، .فحص"""
    return bool(text) and len(text) <= 60 and bool(_USERBOT.match(text.strip()))


def is_forward(msg: Message) -> bool:
    return msg.forward_origin is not None and not msg.is_automatic_forward


# ── عدّادات بالذاكرة ───────────────────────────────
class _Bounded:
    MAX_KEYS = 50_000

    def _trim(self, store: dict) -> None:
        if len(store) > self.MAX_KEYS:
            store.clear()


class FloodTracker(_Bounded):
    """كم رسالة أرسل العضو خلال آخر X ثانية."""

    def __init__(self, window: float = 5.0):
        self.window = window
        self._hits: dict[tuple[int, int], deque[float]] = {}

    def hit(self, key: tuple[int, int], now: float | None = None) -> int:
        now = time.monotonic() if now is None else now
        self._trim(self._hits)
        q = self._hits.setdefault(key, deque())
        q.append(now)
        while q and now - q[0] > self.window:
            q.popleft()
        return len(q)

    def reset(self, key: tuple[int, int]) -> None:
        self._hits.pop(key, None)


class RepeatTracker(_Bounded):
    """كم مرة كرر العضو نفس الرسالة ورا بعض خلال نافذة زمنية."""

    def __init__(self, window: float = 60.0):
        self.window = window
        self._last: dict[tuple[int, int], tuple[str, int, float]] = {}

    @staticmethod
    def fingerprint(text: str) -> str:
        return hashlib.blake2b(normalize(text).encode(), digest_size=8).hexdigest()

    def hit(self, key: tuple[int, int], text: str, now: float | None = None) -> int:
        now = time.monotonic() if now is None else now
        self._trim(self._last)
        fp = self.fingerprint(text)
        prev = self._last.get(key)
        if prev and prev[0] == fp and now - prev[2] <= self.window:
            count = prev[1] + 1
        else:
            count = 1
        self._last[key] = (fp, count, now)
        return count


class StrikeTracker(_Bounded):
    """مخالفات العضو خلال نافذة (للعقوبة المتدرجة)."""

    def __init__(self, window: float = 1800.0):
        self.window = window
        self._hits: dict[tuple[int, int], deque[float]] = {}

    def add(self, key: tuple[int, int], now: float | None = None) -> int:
        now = time.monotonic() if now is None else now
        self._trim(self._hits)
        q = self._hits.setdefault(key, deque())
        q.append(now)
        while q and now - q[0] > self.window:
            q.popleft()
        return len(q)

    def reset(self, key: tuple[int, int]) -> None:
        self._hits.pop(key, None)


# ── الإعلانات والسبام ───────────────────────────────
# عبارات إعلانية واضحة (لوحدها تكفي)، وعبارات ضعيفة تحتاج رقم تلفون أو رابط وياها
_ADS_STRONG = (
    "ربح يومي", "ارباح يوميه", "أرباح يومية", "استثمار مضمون", "ربح مضمون", "ارباح مضمونه", "تداول مضمون",
    "زيادة متابعين", "زياده متابعين", "متابعين حقيقيين", "رشق متابعين", "بيع حسابات", "شحن شدات", "شدات ببجي",
    "اربح من البيت", "اربح من الانترنت", "دخل يومي", "سحب فوري", "ضاعف فلوسك", "ضاعف رأس مالك",
)
_ADS_WEAK = ("للتواصل خاص", "تواصل خاص", "راسلني خاص", "للحجز", "للطلب", "متوفر لدينا", "اسعار مناسبه",
             "خصم خاص", "عرض خاص", "للاستفسار")
_PHONE = re.compile(r"(?:\+?964|00964|\b07)[\d\s-]{8,}")
_ADS_NORM: tuple[tuple[str, ...], tuple[str, ...]] | None = None


def is_ad(msg: Message) -> bool:
    global _ADS_NORM
    from zhoo.core.normalize import normalize
    text = msg.text or msg.caption or ""
    if len(text) < 12:
        return False
    if _ADS_NORM is None:
        _ADS_NORM = (tuple(normalize(x) for x in _ADS_STRONG), tuple(normalize(x) for x in _ADS_WEAK))
    norm = normalize(text)
    if any(p in norm for p in _ADS_NORM[0]):
        return True
    if any(p in norm for p in _ADS_NORM[1]):
        return bool(_PHONE.search(text) or extract_links(msg) or "wa.me" in text.lower())
    return False


# ── أقفال الحماية الإضافية ──────────────────────────
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")
_FOREIGN = re.compile("[\u0400-\u04FF\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF\u0900-\u097F\u0E00-\u0E7F]")
_ANY_PHONE = re.compile(r"(?:(?<![\w+])(?:\+|00)\d[\d\s-]{8,15}\d|(?<!\d)07\d{2}[\s-]?\d{3}[\s-]?\d{4}(?!\d))")


def is_emoji_spam(text: str | None, limit: int = 15) -> bool:
    """رسالة بيها إيموجيات هواية (لحالها أو تغطي على الكلام)."""
    if not text:
        return False
    n = len(_EMOJI.findall(text))
    letters = sum(1 for ch in text if ch.isalpha())
    return n >= limit or (n >= 8 and letters < 3)


def has_foreign(text: str | None, min_chars: int = 3) -> bool:
    """حروف روسية أو صينية أو يابانية أو كورية أو هندية أو تايلندية (سبام البوتات الأجنبية)."""
    return bool(text) and len(_FOREIGN.findall(text)) >= min_chars


def has_phone(text: str | None) -> bool:
    if not text:
        return False
    for m in _ANY_PHONE.finditer(text):
        if sum(ch.isdigit() for ch in m.group()) >= 10:
            return True
    return False


def has_spoiler(msg: Message) -> bool:
    if getattr(msg, "has_media_spoiler", False):
        return True
    return any(e.type == "spoiler" for e in tuple(msg.entities or ()) + tuple(msg.caption_entities or ()))


def bad_name(full_name: str | None) -> bool:
    """اسم بيه سب، أو رابط، أو إعلان، أو يوزر قناة (حسابات السبام)."""
    from zhoo.core.swear import detector
    name = full_name or ""
    if not name.strip():
        return False
    low = name.lower()
    if "t.me/" in low or "http" in low or "www." in low or re.search(r"@\w{4,}", name):
        return True
    if detector.find(name):
        return True
    from zhoo.core.normalize import normalize
    norm = normalize(name)
    global _ADS_NORM
    if _ADS_NORM is None:
        _ADS_NORM = (tuple(normalize(x) for x in _ADS_STRONG), tuple(normalize(x) for x in _ADS_WEAK))
    return any(p in norm for p in _ADS_NORM[0])

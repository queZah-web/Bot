"""القفل والفتح (الإصدار الثاني): كل قفل إله وضع عقوبة.

الأوضاع: 🗑 مسح (متدرج: بعد 3 مخالفات بنص ساعة كتم ساعة) ⋅ ⚠️ تحذير ⋅ 🔇 كتم ساعة ⋅ ⛓ تقييد ⋅ 👢 طرد
الأوامر: «قفل الصور» ، «قفل الصور بالتقييد» ، «فتح الصور».
الاستثناء حسب نوع القفل: المميز يكدر يرسل الصور والفيديو والملصقات وأشباهها حتى لو مقفولة،
بس الملفات والصوتيات والروابط والتوجيه وغيرها تحتاج أدمن فما فوق (VIP_EXEMPT).

يسد ثغرات مشهورة:
  • التعديل: رسالة عادية تتعدل بعدين وينحط بيها رابط/سب ← تنفحص من جديد.
  • تعديل الميديا: تبديل صورة بعد ما انرسلت.
  • جمثون/اليوزربوت، الفارسي (بدون ما يتأثر الكردي والعراقي)، الإباحي (نص وروابط)، الكلايش، الانلاين.

التخزين: lock_<key> = "0" (مفتوح) أو اسم الوضع. القيمة القديمة "1" تعني «مسح».
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass, replace

from telegram import ChatPermissions, InlineKeyboardButton, InlineKeyboardMarkup, Message, MessageEntity, Update
from telegram.error import BadRequest, Forbidden, TelegramError
from telegram.ext import ContextTypes

from zhoo.core import guards
from zhoo.core import moderation as mod
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.fmt import mention
from zhoo.core.moderation import WARN_ACTIONS
from zhoo.core.normalize import normalize
from zhoo.core.ranks import Rank

log = logging.getLogger(__name__)
S = "locks"

EDIT_RANK = Rank.ADMIN
EXEMPT_RANK = Rank.ADMIN   # الافتراضي: المشرفين بس يتجاوزون القفل
# أقفال «شكلية» يتجاوزها المميز فما فوق (الملفات والصوتيات والروابط... لا)
VIP_EXEMPT = frozenset({"photos", "videos", "gifs", "stickers", "animated_stickers", "premium_stickers",
                        "premium_emoji", "text", "long", "edit", "edit_media", "reactions", "emoji", "dice",
                        "stories", "spoiler"})
MODES_ALL = ("delete", "warn", "mute", "restrict", "kick")
# «منع تيليجرام»: زر الإرفاق نفسه ينطفي عند الأعضاء ويطلعلهم «لا يُسمح بإرسال …»
NATIVE_PERMS: dict[str, tuple[str, ...]] = {
    "photos": ("can_send_photos",),
    "videos": ("can_send_videos", "can_send_video_notes"),
    "voice": ("can_send_voice_notes",),
    "audio": ("can_send_audios",),
    "files": ("can_send_documents",),
    "polls": ("can_send_polls",),
    "gifs": ("can_send_other_messages",),        # تيليجرام يجمع المتحركات والملصقات والانلاين بصلاحية وحدة
    "stickers": ("can_send_other_messages",),
    "reactions": ("can_react_to_messages",),      # زر الرياكت نفسه يختفي عند الأعضاء
}
# «قفل الصور» و«قفل الرياكت» = منع مباشر من تيليجرام (مو إرسال وبعدين مسح)
NATIVE_DEFAULT = frozenset({"photos", "videos", "voice", "audio", "files", "polls", "reactions"})
MEDIA_KEYS = ("photos", "videos", "gifs", "stickers", "voice", "audio", "files", "polls")
MAX_STRIKES = 3
LOCK_MUTE = 3600


@dataclass(frozen=True)
class Lock:
    key: str
    name: str
    emoji: str
    aliases: tuple[str, ...]
    setting: str
    page: str
    modes: tuple[str, ...] = MODES_ALL
    in_all: bool = True   # يدخل بـ «قفل الكل»


LOCKS: tuple[Lock, ...] = (
    # ── الوسائط
    Lock("photos", "الصور", "🖼", ("صور",), "lock_photos", "media"),
    Lock("videos", "الفيديو", "🎬", ("الفيديوهات", "فيديو"), "lock_videos", "media"),
    Lock("gifs", "المتحركات", "🎞", ("المتحركه", "الجيفات", "الصور المتحركه"), "lock_gifs", "media"),
    Lock("stickers", "الملصقات", "🧸", ("الستيكرات", "ملصقات"), "lock_stickers", "media"),
    Lock("animated_stickers", "الملصقات المتحركة", "🌀", ("الملصقات المتحركه", "الستيكرات المتحركه",
                                                          "الملصقات المتحركة"), "lock_animated_stickers", "media"),
    Lock("premium_stickers", "الملصقات المميزة", "💎", ("الملصقات المميزه", "الستيكرات المميزه",
                                                        "ملصقات البريميوم", "الملصقات البريميوم"),
         "lock_premium_stickers", "media"),
    Lock("voice", "البصمات", "🎙", ("الفويسات", "الصوت", "البصمه"), "lock_voice", "media"),
    Lock("audio", "الصوتيات", "🎵", ("الاغاني", "الموسيقى"), "lock_audio", "media"),
    Lock("files", "الملفات", "📁", ("ملفات",), "lock_files", "media"),
    Lock("contacts", "الجهات", "📇", ("جهات الاتصال",), "lock_contacts", "media"),
    Lock("locations", "المواقع", "📍", ("الموقع",), "lock_locations", "media"),
    Lock("polls", "الاستفتاءات", "📊", ("الاستفتاء", "التصويت"), "lock_polls", "media"),
    # ── المحتوى
    Lock("text", "الكتابة", "✍️", ("الكتابه", "النص"), "lock_text", "content", in_all=False),
    Lock("links", "الروابط", "🔗", ("روابط",), "guard_links", "content"),
    Lock("usernames", "المعرفات", "🆔", ("اليوزرات", "المعرف", "اليوزر"), "lock_usernames", "content"),
    Lock("tag", "التاك", "🏷", ("التاگ", "التاق"), "lock_tag", "content"),
    Lock("forward", "التوجيه", "↪️", ("الفوروارد", "التحويلات"), "guard_forward", "content"),
    Lock("inline", "الانلاين", "🧷", ("الإنلاين", "الانلاين بوت"), "lock_inline", "content"),
    Lock("premium_emoji", "الإيموجي المميز", "✨", ("الايموجي المميز", "الايموجيات المميزه", "الايموجي البريميوم",
                                                   "الإيموجي المميزة"), "lock_premium_emoji", "content"),
    Lock("long", "الكلايش", "📜", ("الكليشه", "الكلايش الطويله", "الرسائل الطويله"), "lock_long", "content"),
    Lock("persian", "الإيرانية", "🇮🇷", ("الايرانيه", "الفارسيه", "الفارسي"), "lock_persian", "content"),
    Lock("porn", "الإباحي", "🔞", ("الاباحي", "الاباحيه"), "lock_porn", "content"),
    Lock("gore", "العنف", "🩸", ("القتل", "التعذيب", "الدموي", "العنف والقتل", "مشاهد العنف"), "lock_gore", "content",
         in_all=False),      # يشتغل ويه «تفعيل فحص الصور» بس (systems/scan.py)
    Lock("userbot", "جمثون", "🤖", ("اليوزربوت", "السورسات", "الجمثون"), "lock_userbot", "content"),
    Lock("ads", "الإعلانات", "📢", ("الاعلانات", "الاعلان", "السبام", "الدعايات"), "lock_ads", "content",
         in_all=False),
    Lock("numbers", "الأرقام", "📞", ("الارقام", "ارقام الهواتف", "أرقام الهواتف", "الرقم"), "lock_numbers",
         "content", in_all=False),
    Lock("foreign", "اللغات الغريبة", "🈲", ("اللغات الغريبه", "الحروف الغريبة", "الروسي", "الصيني"),
         "lock_foreign", "content"),
    Lock("emoji", "الإيموجي الكثير", "😵", ("الايموجي الكثير", "سبام الايموجي", "الايموجيات", "الايموجي"),
         "lock_emoji", "content", in_all=False),
    Lock("spoiler", "المخفي", "🫥", ("المحتوى المخفي", "الحرق", "السبويلر"), "lock_spoiler", "content",
         in_all=False),
    # ── السلوك
    Lock("edit", "التعديل", "✏️", ("تعديل الرسائل",), "lock_edit", "behavior", in_all=False),
    Lock("edit_media", "تعديل الميديا", "🖌", ("تعديل الوسائط",), "lock_edit_media", "behavior"),
    Lock("flood", "التكرار", "🌊", ("الاغراق", "الإغراق"), "guard_flood", "behavior", ("delete",), False),
    Lock("channels", "القنوات", "📣", ("الكتابة بالقنوات", "حسابات القنوات", "القناة"), "lock_channels",
         "behavior", ("delete",)),
    Lock("dice", "النرد", "🎲", ("الزار", "الالعاب التفاعلية", "النرد والسهم"), "lock_dice", "media"),
    Lock("stories", "القصص", "📖", ("الستوري", "الستوريات"), "lock_stories", "media"),
    Lock("names", "الأسماء المسيئة", "🪪", ("الاسماء المسيئه", "الاسماء", "الأسماء", "الاسماء المسيئة"),
         "lock_names", "behavior", ("kick",), False),
    Lock("reactions", "الرياكت", "❤️", ("الرياكشن", "التفاعلات", "الريأكت", "الرياكتات"), "lock_reactions",
         "behavior", ("delete",)),
    Lock("service", "الإشعارات", "🔔", ("اشعارات الدخول",), "lock_service", "behavior", ("delete",)),
    Lock("join", "الدخول", "🚪", ("دخول الاعضاء",), "lock_join", "behavior", ("kick",), False),
    Lock("bots", "البوتات", "🤖", ("البوت",), "guard_bots", "behavior", ("delete", "kick"), False),
    Lock("chat", "الدردشة", "💬", ("الشات", "المجموعه"), "lock_chat", "behavior", ("delete",), False),
)
LOCKS = tuple(
    replace(l, modes=(("native",) + l.modes) if l.key in NATIVE_DEFAULT else l.modes + ("native",))
    if l.key in NATIVE_PERMS else l for l in LOCKS)
LOCK_MAP = {l.key: l for l in LOCKS}
ALL_KEYS = tuple(l.key for l in LOCKS if l.in_all)
MEDIA_ORDER = ("photos", "gifs", "videos", "stickers", "animated_stickers", "premium_stickers", "voice", "audio", "files", "contacts", "locations", "polls")

_MODE_WORDS = {normalize(w): m for w, m in (
    ("بالمسح", "delete"), ("بالحذف", "delete"), ("بالتحذير", "warn"), ("بالانذار", "warn"),
    ("بالكتم", "mute"), ("بالتقييد", "restrict"), ("بالطرد", "kick"), ("بالمنع", "native"),
    ("بالقفل", "native"))}
_NAME_INDEX: dict[str, Lock] = {}
for _l in LOCKS:
    for _n in (_l.name,) + _l.aliases:
        _NAME_INDEX[normalize(_n)] = _l


_TOPIC_WORDS = (("بهذا", "الموضوع"), ("بالموضوع",), ("هنا",), ("بهاي", "الموضوع"))


def split_topic(rest: str) -> tuple[str, bool]:
    """«الصور هنا» ← («الصور»، True): القفل يخص الموضوع الحالي بس."""
    words = normalize(rest).split()
    for suffix in _TOPIC_WORDS:
        n = len(suffix)
        if len(words) > n and tuple(words[-n:]) == tuple(normalize(w) for w in suffix):
            return " ".join(words[:-n]), True
    return rest, False


def parse_lock(rest: str) -> tuple[Lock, str | None] | None:
    """«الصور بالتقييد» ← (قفل الصور، restrict) ⋅ «هنا» بالآخر تنشال (تخص الموضوع)."""
    words = normalize(split_topic(rest)[0]).split()
    mode = None
    if words and words[-1] in _MODE_WORDS:
        mode = _MODE_WORDS[words.pop()]
    lock = _NAME_INDEX.get(" ".join(words))
    return (lock, mode) if lock else None


def media_lock(msg: Message) -> str | None:
    if msg.photo:
        return "photos"
    if msg.animation:
        return "gifs"
    if msg.video or msg.video_note:
        return "videos"
    if msg.sticker:
        return "stickers"
    if msg.voice:
        return "voice"
    if msg.audio:
        return "audio"
    if msg.document:
        return "files"
    if msg.contact:
        return "contacts"
    if msg.location or msg.venue:
        return "locations"
    if msg.poll:
        return "polls"
    return None


def _has_media(msg: Message) -> bool:
    return media_lock(msg) is not None


# ── الحالة ──────────────────────────────────────────
def _value_to_mode(lock: Lock, value: str) -> str | None:
    if value in ("", "0"):
        return None
    if value == "1" or value not in lock.modes:
        return lock.modes[0]
    return value


async def get_mode(svc: Services, chat_id: int, key: str) -> str | None:
    lock = LOCK_MAP[key]
    return _value_to_mode(lock, await svc.group_settings.get(chat_id, lock.setting))


def _topic_key(thread: int, key: str) -> str:
    return f"tlock_{thread}_{key}"


async def mode_in(svc: Services, chat_id: int, key: str, thread: int | None) -> str | None:
    """وضع القفل بموضوع معيّن: إعداد الموضوع يغلب إعداد المجموعة («0» = مفتوح بهذا الموضوع)."""
    if thread:
        value = await svc.group_settings.get(chat_id, _topic_key(thread, key))
        if value == "0":
            return None
        if value:
            return _value_to_mode(LOCK_MAP[key], value)
    return await get_mode(svc, chat_id, key)


async def is_locked(svc: Services, chat_id: int, key: str) -> bool:
    return await get_mode(svc, chat_id, key) is not None


async def lock_state(svc: Services, chat_id: int) -> dict[str, str | None]:
    return {l.key: await get_mode(svc, chat_id, l.key) for l in LOCKS}


async def active_count(svc: Services, chat_id: int) -> int:
    from zhoo.systems import swear
    state = await lock_state(svc, chat_id)
    return sum(1 for v in state.values() if v) + (await swear.get_mode(svc, chat_id) != "off")


# ── الكشف والتنفيذ ──────────────────────────────────
async def _violations(svc: Services, msg: Message, chat) -> list[str]:
    """الأقفال اللي تخالفها الرسالة، مرتبة من الأخطر."""
    text = msg.text or msg.caption
    found: list[str] = []
    if guards.has_porn(msg):
        found.append("porn")
    if guards.is_persian(text):
        found.append("persian")
    if guards.is_userbot_command(msg.text):
        found.append("userbot")
    if guards.is_ad(msg):
        found.append("ads")
    if guards.has_foreign(text):
        found.append("foreign")
    if guards.has_phone(text):
        found.append("numbers")
    if guards.is_emoji_spam(text):
        found.append("emoji")
    if guards.has_spoiler(msg):
        found.append("spoiler")
    if msg.sender_chat is not None and msg.sender_chat.id != chat.id and not msg.is_automatic_forward:
        found.append("channels")     # عضو يكتب باسم قناة (يتهرب من الرتب والعقوبات)
    if msg.dice is not None or msg.game is not None:
        found.append("dice")
    if getattr(msg, "story", None) is not None:
        found.append("stories")
    if await is_locked(svc, chat.id, "links"):
        from zhoo.systems.protect import whitelist
        if guards.forbidden_links(msg, await whitelist(svc, chat.id), chat.username):
            found.append("links")
    if guards.has_usernames(msg):
        found.append("usernames")
    if guards.has_tag(msg):
        found.append("tag")
    if guards.is_forward(msg):
        found.append("forward")
    if msg.via_bot is not None:
        found.append("inline")
    if guards.is_long(text):
        found.append("long")
    if msg.text:
        found.append("text")
    entities = tuple(msg.entities or ()) + tuple(msg.caption_entities or ())
    if any(e.type == MessageEntity.CUSTOM_EMOJI for e in entities):
        found.append("premium_emoji")
    if msg.sticker:   # الأنواع الخاصة قبل العامة
        if msg.sticker.premium_animation is not None:
            found.append("premium_stickers")
        if msg.sticker.is_animated or msg.sticker.is_video:
            found.append("animated_stickers")
    media = media_lock(msg)
    if media:
        found.append(media)
    return found


async def check(context, svc: Services, msg: Message, chat, user, *, edited: bool = False) -> bool:
    """يرجع True إذا انمسحت الرسالة بسبب قفل."""
    from zhoo.systems import botstate
    if not await botstate.is_active(svc, chat.id):
        return False
    candidates = await _violations(svc, msg, chat)
    if edited:
        candidates = ["edit"] + (["edit_media"] if _has_media(msg) else []) + candidates
    rank = None
    thread = msg.message_thread_id if getattr(msg, "is_topic_message", False) else None
    for key in candidates:
        mode = await mode_in(svc, chat.id, key, thread)
        if mode is None:
            continue
        if rank is None:
            rank = await svc.perms.rank_of(context.bot, chat.id, user.id)
        if await _exempt(svc, chat.id, user.id, key, rank):
            continue   # مستثنى من هذا القفل، نشوف باقي المخالفات
        return await enforce(context, svc, msg, chat, user, LOCK_MAP[key], mode)
    return False


def exempt_rank(key: str) -> Rank:
    """أقل رتبة تتجاوز القفل (افتراضياً)."""
    return Rank.VIP if key in VIP_EXEMPT else EXEMPT_RANK


async def _exempt(svc: Services, chat_id: int, user_id: int, key: str, rank: Rank) -> bool:
    """الرتبة + الصلاحيات المخصصة (مثلاً مميز انطوه صلاحية الملفات)."""
    from zhoo.core import capabilities as caps
    cap = caps.LOCK_CAP.get(key)
    default = rank >= exempt_rank(key)
    if cap is None:
        return default
    return await caps.has_cap(svc, chat_id, user_id, cap, default)


async def enforce(context, svc: Services, msg: Message, chat, user, lock: Lock, mode: str) -> bool:
    from zhoo.systems import botstate
    from zhoo.systems.protect import _auto_mute, send_notice
    rights = await svc.perms.bot_rights(context.bot, chat.id)
    if rights is None or not rights.can_delete_messages:
        return False
    try:
        await msg.delete()
    except TelegramError:
        return False
    if await botstate.is_quiet(svc, chat.id):
        return True  # موقوفة: مسح بصمت بس
    await svc.audit.log(f"guard_lock_{lock.key}", chat_id=chat.id, actor_id=context.bot.id, target_id=user.id,
                        details={"mode": mode})
    who = mention(user.id, user.full_name)
    if mode == "native" or (mode != "delete" and not rights.can_restrict_members):
        mode = "delete"

    if mode == "delete":
        strike = svc.strikes.add((chat.id, user.id))
        if strike >= MAX_STRIKES:
            svc.strikes.reset((chat.id, user.id))
            await _auto_mute(context, svc, chat.id, user, "lock", LOCK_MUTE, rights)
        elif svc.notice_limiter.hit((chat.id, user.id)):
            await send_notice(context, chat.id, T.LOCK_STRIKE_NOTICE.format(
                mention=who, what=lock.name, strike=strike, max=MAX_STRIKES), ttl=15)
        return True

    extra, undo = "", None
    try:
        if mode == "warn":
            limit = await svc.group_settings.get_int(chat.id, "warn_limit")
            count = await svc.punishments.add_warning(chat.id, user.id, context.bot.id, f"قفل {lock.name}")
            extra = T.LOCK_WARNED.format(count=count, limit=limit)
            undo = "w"
            if count >= limit:
                action = await svc.group_settings.get(chat.id, "warn_action")
                action = action if action in WARN_ACTIONS else "mute"
                await mod.apply(context.bot, chat.id, user.id, action, None)
                await svc.punishments.add(chat.id, user.id, action, context.bot.id, T.WARN_AUTO_REASON, None)
                await svc.punishments.clear_warnings(chat.id, user.id)
                extra += T.WARN_LIMIT_REACHED.format(action=WARN_ACTIONS[action])
                undo = {"mute": "m", "ban": "b"}.get(action)
        elif mode in ("mute", "restrict"):
            until = int(time.time()) + LOCK_MUTE if mode == "mute" else None
            await mod.apply(context.bot, chat.id, user.id, mode, until)
            await svc.punishments.add(chat.id, user.id, mode, context.bot.id, f"قفل {lock.name}", until)
            extra = T.PUNISH_DURATION.format(duration="ساعة") if until else T.PUNISH_FOREVER
            undo = "m" if mode == "mute" else "r"
        elif mode == "kick":
            await mod.apply(context.bot, chat.id, user.id, "kick", None)
            await svc.punishments.add(chat.id, user.id, "kick", context.bot.id, f"قفل {lock.name}", None)
    except (BadRequest, Forbidden) as e:
        log.info("فشلت عقوبة القفل: %s", e)
        return True
    head, emoji = T.PUNISH_TITLES[mode]
    kb = None
    if undo:
        label = {"w": T.BTN_UNDO_WARN, "m": T.BTN_UNDO_MUTE, "r": T.BTN_UNDO_RESTRICT, "b": T.BTN_UNDO_BAN}[undo]
        kb = InlineKeyboardMarkup([[InlineKeyboardButton(label, callback_data=f"p:{undo}:{user.id}")]])
    await send_notice(context, chat.id, T.LOCK_PUNISHED.format(head=head, emoji=emoji, mention=who,
                                                               what=lock.name, extra=extra),
                      ttl=0 if kb else 30, reply_markup=kb)
    return True


async def on_edited(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """الرسائل المعدّلة: السب + قفل التعديل + كل أقفال المحتوى (حتى ما ينحط رابط بالتعديل)."""
    from zhoo.systems import swear
    msg, chat, user = update.edited_message, update.effective_chat, update.effective_user
    if msg is None or chat is None or user is None or user.is_bot or msg.sender_chat is not None:
        return
    svc = get_services(context)
    if await swear.check(context, svc, msg, chat, user):
        return
    if not await check(context, svc, msg, chat, user, edited=True):
        from zhoo.systems import scan
        await scan.check(context, svc, msg, chat, user)      # صورة تبدلت بعد الإرسال


# ── تغيير الأقفال ───────────────────────────────────
_OPEN_CHAT = ChatPermissions(
    can_send_messages=True, can_send_audios=True, can_send_documents=True, can_send_photos=True,
    can_send_videos=True, can_send_video_notes=True, can_send_voice_notes=True, can_send_polls=True,
    can_send_other_messages=True, can_add_web_page_previews=True, can_invite_users=True,
    can_change_info=False, can_pin_messages=False, can_manage_topics=False,
    can_react_to_messages=True, can_edit_tag=True,
)


async def set_mode(svc: Services, bot, chat_id: int, key: str, mode: str | None, by: int) -> str:
    """يغير القفل. يرجع: ok | same | no_rights | bad_mode"""
    lock = LOCK_MAP[key]
    if mode is not None and mode not in lock.modes:
        return "bad_mode"
    old_mode = await get_mode(svc, chat_id, key)
    if old_mode == mode:
        return "same"
    if key == "chat" or (key in NATIVE_PERMS and "native" in (mode, old_mode)):
        rights = await svc.perms.bot_rights(bot, chat_id)
        if rights is None or not rights.can_restrict_members:
            return "no_rights"
        try:
            await bot.set_chat_permissions(chat_id, await _permissions_after(svc, bot, chat_id, key, mode),
                                           use_independent_chat_permissions=True)
        except TelegramError as e:
            log.info("فشل تغيير صلاحيات الدردشة: %s", e)
            return "no_rights"
    value = mode or "0"
    if lock.setting.startswith("guard_") and mode == lock.modes[0]:
        value = "1"  # خيارات الحماية تبقى متوافقة ويا لوحة الحماية
    old = await svc.group_settings.set(chat_id, lock.setting, value, by)
    await svc.audit.log("lock" if mode else "unlock", chat_id=chat_id, actor_id=by,
                        details={"key": key, "mode": mode, "from": old})
    return "ok"


_STRENGTH = {"delete": 1, "warn": 2, "mute": 3, "restrict": 3, "kick": 4, "native": 5}


async def strengthen(svc: Services, bot, chat_id: int, key: str, mode: str, by: int) -> str:
    """مثل set_mode، بس ما يضعّف قفل موجود أقوى من المطلوب أو مثله."""
    current = await get_mode(svc, chat_id, key)
    if current and _STRENGTH[current] >= _STRENGTH[mode]:
        return "same"
    return await set_mode(svc, bot, chat_id, key, mode, by)


async def _permissions_after(svc: Services, bot, chat_id: int, key: str, mode: str | None) -> ChatPermissions:
    """صلاحيات المجموعة بعد التغيير: نغيّر بس الصلاحية الخاصة بهذا القفل، والباقي يبقى مثل ما هو."""
    if key == "chat":
        if mode:
            return ChatPermissions.no_permissions()
        perms = _OPEN_CHAT.to_dict()
        for other, fields in NATIVE_PERMS.items():           # الوسائط المقفولة بالمنع تبقى مقفولة
            if await get_mode(svc, chat_id, other) == "native":
                perms.update({f: False for f in fields})
        perms["can_edit_tag"] = not await tags_locked(svc, chat_id)
        return ChatPermissions(**perms)
    try:
        current = (await bot.get_chat(chat_id)).permissions or _OPEN_CHAT
    except TelegramError:
        current = _OPEN_CHAT
    perms = {f: getattr(current, f, None) for f in _OPEN_CHAT.to_dict()}
    if await get_mode(svc, chat_id, "chat"):
        return ChatPermissions(**perms)                      # الدردشة مقفولة كلها: نخليها
    for field in NATIVE_PERMS[key]:
        if mode == "native":
            perms[field] = False
        else:   # نفتحها، إلا إذا قفل ثاني يشاركها (المتحركات والملصقات) بعده بالمنع
            shared = [o for o, f in NATIVE_PERMS.items() if o != key and field in f]
            perms[field] = not any([await get_mode(svc, chat_id, o) == "native" for o in shared])
    return ChatPermissions(**perms)


async def tags_locked(svc: Services, chat_id: int) -> bool:
    return await svc.group_settings.get(chat_id, "tags_locked") == "1"


async def set_tags_lock(svc: Services, bot, chat_id: int, locked: bool, by: int) -> str:
    """قفل/فتح الوسوم من تيليجرام نفسه (صلاحية «تعديل الوسم» للأعضاء). يرجع: ok | same | no_rights"""
    if await tags_locked(svc, chat_id) == locked:
        return "same"
    rights = await svc.perms.bot_rights(bot, chat_id)
    if rights is None or not rights.can_restrict_members:
        return "no_rights"
    if not await get_mode(svc, chat_id, "chat"):            # الدردشة مقفولة كلها: نحفظ بس، والفتح يطبّقه
        try:
            current = (await bot.get_chat(chat_id)).permissions or _OPEN_CHAT
        except TelegramError:
            current = _OPEN_CHAT
        perms = {f: getattr(current, f, None) for f in _OPEN_CHAT.to_dict()}
        perms["can_edit_tag"] = not locked
        try:
            await bot.set_chat_permissions(chat_id, ChatPermissions(**perms), use_independent_chat_permissions=True)
        except TelegramError as e:
            log.info("فشل قفل الوسوم: %s", e)
            return "no_rights"
    await svc.group_settings.set(chat_id, "tags_locked", "1" if locked else "0", by)
    await svc.audit.log("tags_lock" if locked else "tags_unlock", chat_id=chat_id, actor_id=by)
    return "ok"


async def set_lock(svc: Services, bot, chat_id: int, key: str, on: bool, by: int) -> str:
    """توافق مع الكود القديم: تشغيل = أول وضع (وإذا المنع يحتاج صلاحية ماكو، نقفل بالمسح)."""
    result = await set_mode(svc, bot, chat_id, key, LOCK_MAP[key].modes[0] if on else None, by)
    if on and result == "no_rights" and LOCK_MAP[key].modes[0] == "native":
        result = await set_mode(svc, bot, chat_id, key, "delete", by)
    return result


def _mode_name(mode: str) -> str:
    icon, name = T.LOCK_MODES[mode]
    return f"{icon} {name}"


def _accept_lock(rest: str) -> bool:
    return parse_lock(rest) is not None


@registry.command("lock_one", ("قفل",), section=S, min_rank=EDIT_RANK, usage="النوع + الوضع (اختياري)",
                  accept=_accept_lock, description="يقفل نوع: «قفل الصور» أو «قفل الصور بالتقييد»", order=4)
async def cmd_lock(cx: CommandContext) -> None:
    parsed = parse_lock(cx.raw_args) if cx.raw_args.strip() else None
    if parsed is None:
        await cx.reply(T.HELP_LOCK_TYPES.strip())
        return
    if split_topic(cx.raw_args)[1]:
        await _topic_lock(cx, parsed[0], parsed[1], True)
        return
    lock, mode = parsed
    explicit = mode is not None
    mode = mode or lock.modes[0]
    what = f"{lock.emoji} {lock.name}"
    result = await set_mode(cx.services, cx.bot, cx.chat.id, lock.key, mode, cx.user.id)
    fallback = False
    if result == "no_rights" and mode == "native" and not explicit:   # ماكو صلاحية تقييد: نقفل بالمسح
        mode, fallback = "delete", True
        result = await set_mode(cx.services, cx.bot, cx.chat.id, lock.key, mode, cx.user.id)
    if result == "bad_mode":
        await cx.reply(T.LOCK_MODE_NOT_ALLOWED.format(modes=" ، ".join(_mode_name(m) for m in lock.modes)))
    elif result == "same":
        await cx.reply(T.ALREADY_LOCKED_MODE.format(what=lock.name, mode=_mode_name(mode)))
    elif result == "no_rights":
        await cx.reply(T.LOCK_CHAT_NEED_RIGHTS)
    else:
        text = T.LOCKED_MODE.format(what=what, mode=_mode_name(mode), actor=mention(cx.user.id, cx.user.full_name))
        rights = await cx.services.perms.bot_rights(cx.bot, cx.chat.id)
        if fallback:
            text += "\n" + T.LOCK_NATIVE_FALLBACK
        if mode == "native":
            text += "\n" + (T.LOCK_NATIVE_NOTE_REACT if lock.key == "reactions" else T.LOCK_NATIVE_NOTE)
            if lock.key in ("gifs", "stickers"):
                text += "\n" + T.LOCK_NATIVE_SHARED
        elif lock.key != "chat" and (rights is None or not rights.can_delete_messages):
            text += "\n" + T.LOCK_NEED_RIGHTS
        if lock.key == "links":
            from zhoo.systems.protect import links_note
            text += "\n" + await links_note(cx.services, cx.chat.id)
        if lock.key in ("porn", "gore"):
            from zhoo.systems import scan
            if not await (scan.cloud if lock.key == "gore" else scan.enabled)(cx.services, cx.chat.id):
                text += "\n" + T.SCAN_HINT[lock.key]
        await cx.reply(text)


async def _media_all(cx: CommandContext, on: bool) -> None:
    done, failed = 0, False
    for key in MEDIA_KEYS:
        result = await set_mode(cx.services, cx.bot, cx.chat.id, key, "native" if on else None, cx.user.id)
        done += result == "ok"
        failed |= result == "no_rights"
    if failed and not done:
        await cx.reply(T.LOCK_CHAT_NEED_RIGHTS)
        return
    actor = mention(cx.user.id, cx.user.full_name)
    await cx.reply((T.MEDIA_LOCKED if on else T.MEDIA_UNLOCKED).format(actor=actor))


async def upgrade_to_native(svc: Services, bot, chat_id: int, by: int) -> tuple[list[str], bool]:
    """كل قفل مقفول بالمسح (أو أي عقوبة) ويقبل المنع: يصير منع مباشر من تيليجرام.
    المتحركات والملصقات ما تتحول لأن تيليجرام يمنعهن سوا. يرجع (أسماء اللي تحولت، ناقصه صلاحية؟)."""
    done, no_rights = [], False
    for key in NATIVE_PERMS:
        if key in ("gifs", "stickers"):
            continue
        mode = await get_mode(svc, chat_id, key)
        if not mode or mode == "native":
            continue
        result = await set_mode(svc, bot, chat_id, key, "native", by)
        if result == "ok":
            lock = LOCK_MAP[key]
            done.append(f"{lock.emoji} {lock.name}")
        elif result == "no_rights":
            no_rights = True
            break
    return done, no_rights


@registry.command("locks_native", ("منع نهائي", "تحويل الاقفال للمنع", "قفل نهائي", "تحويل الأقفال للمنع"), section=S,
                  min_rank=EDIT_RANK, description="يحوّل الأقفال اللي تمسح بعد الإرسال لمنع مباشر من تيليجرام 🚫",
                  order=8)
async def cmd_locks_native(cx: CommandContext) -> None:
    done, no_rights = await upgrade_to_native(cx.services, cx.bot, cx.chat.id, cx.user.id)
    if no_rights:
        await cx.reply(T.LOCK_UPGRADE_NO_RIGHTS)
    elif not done:
        await cx.reply(T.LOCK_UPGRADE_NONE)
    else:
        await cx.reply(T.LOCK_UPGRADE_DONE.format(items="\n".join(f"{T.BULLET} {x}" for x in done),
                                                  actor=mention(cx.user.id, cx.user.full_name)))


async def expected_permissions(svc: Services, chat_id: int) -> ChatPermissions:
    """صلاحيات المجموعة الصحيحة حسب أقفال زهو المحفوظة."""
    if await get_mode(svc, chat_id, "chat"):
        return ChatPermissions.no_permissions()
    perms = _OPEN_CHAT.to_dict()
    for key, fields in NATIVE_PERMS.items():
        if await get_mode(svc, chat_id, key) == "native":
            perms.update({f: False for f in fields})
    perms["can_edit_tag"] = not await tags_locked(svc, chat_id)
    return ChatPermissions(**perms)


SYNC_FIELDS = ("can_send_messages", "can_send_photos", "can_send_videos", "can_send_video_notes",
               "can_send_voice_notes", "can_send_audios", "can_send_documents", "can_send_polls",
               "can_send_other_messages", "can_add_web_page_previews", "can_react_to_messages", "can_edit_tag")


@registry.command("locks_sync", ("مزامنة الاقفال", "مزامنة الأقفال", "تصحيح الاقفال", "تصحيح الأقفال"), section=S,
                  min_rank=EDIT_RANK, description="يرجّع صلاحيات تيليجرام مطابقة لأقفال زهو بالضبط 🔄", order=9)
async def cmd_locks_sync(cx: CommandContext) -> None:
    svc, chat_id = cx.services, cx.chat.id
    rights = await svc.perms.bot_rights(cx.bot, chat_id)
    if rights is None or not rights.can_restrict_members:
        await cx.reply(T.LOCK_UPGRADE_NO_RIGHTS)
        return
    want = await expected_permissions(svc, chat_id)
    try:
        current = (await cx.bot.get_chat(chat_id)).permissions
    except TelegramError:
        current = None
    wrong = [f for f in SYNC_FIELDS
             if current is None or bool(getattr(current, f, False)) != bool(getattr(want, f, False))]
    if not wrong:
        await cx.reply(T.LOCK_SYNC_OK)
        return
    try:
        await cx.bot.set_chat_permissions(chat_id, want, use_independent_chat_permissions=True)
    except TelegramError as e:
        log.info("فشلت مزامنة الأقفال: %s", e)
        await cx.reply(T.LOCK_UPGRADE_NO_RIGHTS)
        return
    await svc.audit.log("locks_sync", chat_id=chat_id, actor_id=cx.user.id, details={"fields": wrong})
    names = sorted({T.PERM_FIELD_NAMES.get(f, f) for f in wrong})
    await cx.reply(T.LOCK_SYNC_DONE.format(items="\n".join(f"{T.BULLET} {n}" for n in names)))


@registry.command("lock_media", ("قفل الوسائط", "قفل الميديا", "منع الوسائط"), section=S, min_rank=EDIT_RANK,
                  description="يمنع كل الوسائط من تيليجرام نفسه: «لا يُسمح بإرسال الوسائط» 🚫", order=6)
async def cmd_lock_media(cx: CommandContext) -> None:
    await _media_all(cx, True)


@registry.command("unlock_media", ("فتح الوسائط", "فتح الميديا"), section=S, min_rank=EDIT_RANK,
                  description="يرجّع كل الوسائط", order=7)
async def cmd_unlock_media(cx: CommandContext) -> None:
    await _media_all(cx, False)


# ── أقفال المواضيع (المجموعات بالمواضيع) ─────────────
TOPIC_LOCKS = frozenset({"join", "names", "bots", "chat", "reactions", "service", "flood", "edit"})


def _thread_of(cx: CommandContext) -> int | None:
    msg = cx.message
    return msg.message_thread_id if getattr(msg, "is_topic_message", False) and msg.message_thread_id else None


async def _topic_lock(cx: CommandContext, lock: Lock, mode: str | None, on: bool) -> None:
    thread = _thread_of(cx)
    if thread is None:
        await cx.reply(T.TOPIC_NEED)
        return
    if lock.key in TOPIC_LOCKS:
        await cx.reply(T.TOPIC_NOT_SUPPORTED.format(what=lock.name))
        return
    svc = cx.services
    if on:
        mode = mode if mode and mode != "native" else next(m for m in lock.modes if m != "native")
        value = mode
    else:
        value = "0"
    await svc.group_settings.set(cx.chat.id, _topic_key(thread, lock.key), value, cx.user.id)
    await svc.audit.log("topic_lock" if on else "topic_unlock", chat_id=cx.chat.id, actor_id=cx.user.id,
                        details={"key": lock.key, "thread": thread, "mode": mode})
    what = f"{lock.emoji} {lock.name}"
    if on:
        await cx.reply(T.TOPIC_LOCKED.format(what=what, mode=_mode_name(mode)))
        return
    text = T.TOPIC_UNLOCKED.format(what=what)
    if await get_mode(svc, cx.chat.id, lock.key) == "native":
        text += "\n" + T.TOPIC_NATIVE_WARN.format(what=lock.name)
    await cx.reply(text)


async def topic_overrides(svc: Services, chat_id: int, thread: int) -> list[tuple[str, str]]:
    rows = await svc.db.fetchall("SELECT key, value FROM group_settings WHERE chat_id = ? AND key LIKE ? AND value != ''",
                                 (chat_id, f"tlock_{thread}_%"))
    return [(r["key"][len(f"tlock_{thread}_"):], r["value"]) for r in rows
            if r["key"][len(f"tlock_{thread}_"):] in LOCK_MAP]


@registry.command("topic_locks", ("اقفال الموضوع", "أقفال الموضوع", "اقفال هنا"), section=S, min_rank=EDIT_RANK,
                  description="الأقفال الخاصة بهذا الموضوع", order=8)
async def cmd_topic_locks(cx: CommandContext) -> None:
    thread = _thread_of(cx)
    if thread is None:
        await cx.reply(T.TOPIC_NEED)
        return
    items = await topic_overrides(cx.services, cx.chat.id, thread)
    if not items:
        await cx.reply(T.TOPIC_NONE)
        return
    lines = []
    for key, value in items:
        lock = LOCK_MAP[key]
        state = T.TOPIC_OPEN if value == "0" else _mode_name(_value_to_mode(lock, value))
        lines.append(f"{lock.emoji} {lock.name} ⋅ {state}")
    await cx.reply(f"{T.TOPIC_TITLE}\n{T.LINE}\n" + "\n".join(lines) + f"\n{T.LINE}\n{T.TOPIC_HINT}")


@registry.command("topic_reset", ("مسح اقفال الموضوع", "مسح أقفال الموضوع", "الغاء اقفال الموضوع"), section=S,
                  min_rank=EDIT_RANK, description="الموضوع يرجع يتبع أقفال المجموعة", order=9)
async def cmd_topic_reset(cx: CommandContext) -> None:
    thread = _thread_of(cx)
    if thread is None:
        await cx.reply(T.TOPIC_NEED)
        return
    items = await topic_overrides(cx.services, cx.chat.id, thread)
    for key, _ in items:
        await cx.services.group_settings.set(cx.chat.id, _topic_key(thread, key), "", cx.user.id)
    await cx.reply(T.TOPIC_RESET.format(n=len(items)))


@registry.command("unlock_one", ("فتح",), section=S, min_rank=EDIT_RANK, usage="النوع",
                  accept=_accept_lock, description="يفتح نوع، مثل: فتح الصور", order=5)
async def cmd_unlock(cx: CommandContext) -> None:
    parsed = parse_lock(cx.raw_args) if cx.raw_args.strip() else None
    if parsed is None:
        await cx.reply(T.HELP_LOCK_TYPES.strip())
        return
    if split_topic(cx.raw_args)[1]:
        await _topic_lock(cx, parsed[0], None, False)
        return
    lock = parsed[0]
    result = await set_mode(cx.services, cx.bot, cx.chat.id, lock.key, None, cx.user.id)
    if result == "same":
        await cx.reply(T.ALREADY_UNLOCKED.format(what=lock.name))
    elif result == "no_rights":
        await cx.reply(T.LOCK_CHAT_NEED_RIGHTS)
    else:
        await cx.reply(T.UNLOCKED.format(what=f"{lock.emoji} {lock.name}",
                                         actor=mention(cx.user.id, cx.user.full_name)))


async def _set_all(svc: Services, bot, chat_id: int, on: bool, by: int) -> int:
    from zhoo.systems import swear
    changed = 0
    for key in ALL_KEYS:
        if await set_lock(svc, bot, chat_id, key, on, by) == "ok":
            changed += 1
    mode = await swear.get_mode(svc, chat_id)
    if on and mode == "off":
        await swear.set_mode(svc, chat_id, "delete", by)
    elif not on and mode != "off":
        await swear.set_mode(svc, chat_id, "off", by)
    return changed


@registry.command("lock_all", ("قفل الكل",), section=S, min_rank=EDIT_RANK,
                  description="يقفل الوسائط والمحتوى المزعج (عدا الكتابة والدردشة والدخول)", order=2)
async def cmd_lock_all(cx: CommandContext) -> None:
    await _set_all(cx.services, cx.bot, cx.chat.id, True, cx.user.id)
    await cx.reply(T.LOCKED.format(what=T.ALL_TYPES, actor=mention(cx.user.id, cx.user.full_name)))


@registry.command("unlock_all", ("فتح الكل",), section=S, min_rank=EDIT_RANK,
                  description="يفتح كل اللي انقفل بـ «قفل الكل»", order=3)
async def cmd_unlock_all(cx: CommandContext) -> None:
    await _set_all(cx.services, cx.bot, cx.chat.id, False, cx.user.id)
    await cx.reply(T.UNLOCKED.format(what=T.ALL_TYPES, actor=mention(cx.user.id, cx.user.full_name)))


# ── لوحة الأقفال (3 صفحات) ──────────────────────────
def _next_mode(lock: Lock, current: str | None) -> str | None:
    cycle = (None,) + lock.modes
    return cycle[(cycle.index(current) + 1) % len(cycle)] if current in cycle else lock.modes[0]


async def panel_view(svc: Services, chat_id: int, uid: int, page: str = "media",
                     back: bool = False) -> tuple[str, InlineKeyboardMarkup]:
    from zhoo.systems import swear
    state = await lock_state(svc, chat_id)
    B = InlineKeyboardButton
    tabs = [B(("• " if p == page else "") + label, callback_data=f"l:{uid}:p:{p}") for p, label in T.LOCK_PAGES.items()]
    buttons = []
    for l in LOCKS:
        if l.page != page:
            continue
        mode = state[l.key]
        icon = T.LOCK_MODES[mode][0] if mode else "🔓"
        buttons.append(B(f"{icon} {l.name}", callback_data=f"l:{uid}:t:{l.key}"))
    rows = [tabs] + [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    if page == "content":
        rows.append([B(f"{T.SWEAR_LABEL}: {T.SWEAR_MODES[await swear.get_mode(svc, chat_id)]}",
                       callback_data=f"l:{uid}:s:-")])
    rows.append([B(T.BTN_LOCK_ALL, callback_data=f"l:{uid}:a:1"), B(T.BTN_UNLOCK_ALL, callback_data=f"l:{uid}:a:0")])
    last = [B(T.BTN_CLOSE, callback_data=f"l:{uid}:x:-")]
    if back:
        last.insert(0, B(T.BTN_BACK, callback_data=f"st:{uid}:home:-"))
    rows.append(last)
    text = T.LOCK_PANEL_V2.format(page=T.LOCK_PAGES[page], count=await active_count(svc, chat_id))
    return text, InlineKeyboardMarkup(rows)


@registry.command("locks_status", ("حالة الاقفال", "حالة الأقفال", "الممنوعات", "المقفول", "شنو المقفول",
                                  "حالة المجموعه"), section=S, min_rank=Rank.MEMBER, order=0,
                  description="يعرض شنو موقوف وشنو مسموح بالمجموعة")
async def cmd_status(cx: CommandContext) -> None:
    from zhoo.systems import features, swear
    svc, chat_id = cx.services, cx.chat.id
    state = await lock_state(svc, chat_id)
    locked, opened = [], []
    for page in T.LOCK_PAGES:
        for l in LOCKS:
            if l.page != page:
                continue
            mode = state[l.key]
            if mode:
                icon, name = T.LOCK_MODES[mode]
                locked.append(T.LOCK_STATUS_LOCKED_ITEM.format(
                    emoji=l.emoji, name=l.name, mode=f"{icon} {name}",
                    vip=T.LOCK_STATUS_VIP_MARK if l.key in VIP_EXEMPT else ""))
            else:
                opened.append(f"{l.emoji} {l.name}")
    swear_mode = await swear.get_mode(svc, chat_id)
    off = [f.name for f in features.FEATURES if not await features.enabled(svc, chat_id, f.key)]
    out = [T.LOCK_STATUS_HEADER, T.LOCK_STATUS_LOCKED_HEAD, *(locked or [T.LOCK_STATUS_NONE_LOCKED])]
    if opened:
        out += ["", T.LOCK_STATUS_OPEN_HEAD, "  " + " ⋅ ".join(opened)]
    out += ["", T.LOCK_STATUS_SWEAR.format(summary=T.SWEAR_MODES[swear_mode])]
    if off:
        out.append(T.LOCK_STATUS_FEATURES_OFF.format(names=" ⋅ ".join(off)))
    out += [T.LINE, T.LOCK_STATUS_FOOTER]
    await cx.reply("\n".join(out))


@registry.command("locks_panel", ("الاقفال", "الأقفال"), section=S, min_rank=EDIT_RANK,
                  description="لوحة الأقفال بالأزرار (3 صفحات)", order=1)
async def cmd_panel(cx: CommandContext) -> None:
    text, kb = await panel_view(cx.services, cx.chat.id, cx.user.id)
    await cx.reply(text, reply_markup=kb)


def _current_page(msg) -> str:
    markup = getattr(msg, "reply_markup", None)
    if markup:
        for b in markup.inline_keyboard[0]:
            if b.text.startswith("• ") and b.callback_data:
                return b.callback_data.split(":")[-1]
    return "media"


def _has_back(msg) -> bool:
    markup = getattr(msg, "reply_markup", None)
    return bool(markup) and any(b.callback_data and b.callback_data.startswith("st:")
                                for row in markup.inline_keyboard for b in row)


async def on_panel_button(q, msg: Message, svc: Services, bot, uid_raw: str, action: str, arg: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.HELP_NOT_YOURS, show_alert=True)
        return
    if action == "x":
        try:
            await msg.delete()
        except TelegramError:
            pass
        return
    chat_id, uid = msg.chat.id, q.from_user.id
    page = _current_page(msg)
    if action == "p" and arg in T.LOCK_PAGES:
        page = arg
        await q.answer(T.LOCK_PAGES[arg])
    elif await svc.perms.rank_of(bot, chat_id, uid) < EDIT_RANK:
        await q.answer(T.LOCK_NEED_RANK, show_alert=True)
        return
    elif action == "t" and arg in LOCK_MAP:
        lock = LOCK_MAP[arg]
        new = _next_mode(lock, await get_mode(svc, chat_id, arg))
        if await set_mode(svc, bot, chat_id, arg, new, uid) == "no_rights":
            await q.answer(T.LOCK_CHAT_NEED_RIGHTS.replace(f"{T.BULLET} ", "").replace("<b>", "")
                           .replace("</b>", ""), show_alert=True)
            return
        await q.answer(f"{lock.name}: {_mode_name(new) if new else '🔓'}")
    elif action == "s":
        from zhoo.systems import swear
        new = swear.next_mode(await swear.get_mode(svc, chat_id))
        if await svc.perms.rank_of(bot, chat_id, uid) < swear.SET_RANK[new]:
            new = "off"
        await swear.set_mode(svc, chat_id, new, uid)
        await q.answer(f"{T.SWEAR_LABEL}: {T.SWEAR_MODES[new]}")
    elif action == "a" and arg in ("0", "1"):
        await _set_all(svc, bot, chat_id, arg == "1", uid)
        await q.answer(T.BTN_LOCK_ALL if arg == "1" else T.BTN_UNLOCK_ALL)
    else:
        await q.answer()
        return
    text, kb = await panel_view(svc, chat_id, uid, page, back=_has_back(msg))
    try:
        await msg.edit_text(text, reply_markup=kb)
    except BadRequest:
        pass


# ── قفل الرياكت ─────────────────────────────────────
async def on_reaction(update, context) -> None:
    from zhoo.systems import botstate
    from zhoo.systems.protect import send_notice
    r = update.message_reaction
    if r is None or not r.new_reaction:
        return
    svc = get_services(context)
    chat = r.chat
    if not await botstate.is_active(svc, chat.id) or not await is_locked(svc, chat.id, "reactions"):
        return
    rights = await svc.perms.bot_rights(context.bot, chat.id)
    if rights is None or not rights.can_delete_messages:
        return
    try:
        if r.user is not None:
            if r.user.is_bot or await _exempt(svc, chat.id, r.user.id, "reactions",
                                              await svc.perms.rank_of(context.bot, chat.id, r.user.id)):
                return
            await context.bot.delete_message_reaction(chat.id, r.message_id, user_id=r.user.id)
        elif r.actor_chat is not None and r.actor_chat.id != chat.id:
            await context.bot.delete_message_reaction(chat.id, r.message_id, actor_chat_id=r.actor_chat.id)
            return
        else:
            return
    except TelegramError as e:
        log.info("فشل حذف الرياكت: %s", e)
        return
    if svc.notice_limiter.hit((chat.id, r.user.id)):
        await send_notice(context, chat.id, T.REACTION_NOTICE.format(
            mention=mention(r.user.id, r.user.full_name)), ttl=10)


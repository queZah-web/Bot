"""نظام الحماية: فحص الرسائل، العقوبة المتدرجة، التحقق من الأعضاء الجدد، والبوتات الدخيلة.

القواعد:
- المميز فما فوق مستثنى دائماً.
- ما نعاقب عقوبة قاسية على إشارة وحدة: حذف + تنبيه، وبعد تكرار المخالفة كتم مؤقت.
- الإغراق إشارة قوية → كتم قصير مباشرة.
- كل إجراء ينسجل بسجل التدقيق بإسم guard_*.
"""
from __future__ import annotations

import json
import logging
import time

from telegram import (Chat, InlineKeyboardButton, InlineKeyboardMarkup, Message, Update, User)
from telegram.error import BadRequest, Forbidden, TelegramError
from telegram.ext import ContextTypes

from zhoo.core import guards
from zhoo.core import moderation as mod
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.durations import format_duration
from zhoo.core.fmt import esc, mention
from zhoo.core.normalize import normalize
from zhoo.core.ranks import Rank

log = logging.getLogger(__name__)
S = "protect"

GUARD_KEYS = ("flood", "repeat", "links", "forward", "mentions", "bots", "captcha")
LEVEL_WORDS = {normalize(w): lv for w, lv in (
    ("خفيف", "light"), ("خفيفة", "light"), ("متوسط", "medium"), ("متوسطة", "medium"), ("متوازن", "medium"),
    ("متوازنة", "medium"), ("صارم", "strict"), ("صارمة", "strict"), ("قصوى", "strict"), ("القصوى", "strict"))}

EXEMPT_RANK = Rank.VIP          # المميز فما فوق مستثنى
EDIT_RANK = Rank.MANAGER        # تعديل الإعدادات
VIEW_RANK = Rank.ADMIN          # عرض الإعدادات والسجل

FLOOD_LIMIT = 7                 # رسائل خلال نافذة FloodTracker (5 ثواني)
FLOOD_MUTE = 10 * 60
REPEAT_LIMIT = 3                # نفس الرسالة 3 مرات ورا بعض
MENTION_LIMIT = 5
MAX_STRIKES = 3                 # بعدها كتم
STRIKE_MUTE = 60 * 60
NOTICE_TTL = 20                 # التنبيه ينحذف بعد 20 ثانية
CAPTCHA_TTL = 3 * 60


# ── أدوات ───────────────────────────────────────────
async def guards_state(svc: Services, chat_id: int) -> dict[str, bool]:
    return {k: (await svc.group_settings.get(chat_id, f"guard_{k}")) not in ("0", "") for k in GUARD_KEYS}


# مواقع مسموحة للأعضاء من البداية (زهو تحمّل منها). كل موقع وعناوينه
DEFAULT_SITES = (frozenset({"youtube.com", "youtu.be"}), frozenset({"tiktok.com"}))


async def _domains(svc: Services, chat_id: int, key: str) -> set[str]:
    return {d for d in (await svc.group_settings.get(chat_id, key)).split(",") if d}


async def allowed_domains(svc: Services, chat_id: int) -> set[str]:
    """القائمة: يوتيوب وتيك توك (إذا ما انمنعوا) + اللي ضافه المالك."""
    denied = await _domains(svc, chat_id, "link_denied")
    return await _domains(svc, chat_id, "link_whitelist") | {d for site in DEFAULT_SITES for d in site if d not in denied}


async def blocks_all_links(svc: Services, chat_id: int) -> bool:
    return await svc.group_settings.get(chat_id, "link_block_all") == "1"


async def whitelist(svc: Services, chat_id: int) -> set[str]:
    """المسموح فعلاً هسه («منع كل الروابط» يوقف القائمة بدون ما يمسحها)."""
    return set() if await blocks_all_links(svc, chat_id) else await allowed_domains(svc, chat_id)


async def set_block_all(svc: Services, bot, chat_id: int, on: bool, by: int) -> None:
    from zhoo.systems import locks
    old = await svc.group_settings.set(chat_id, "link_block_all", "1" if on else "0", by)
    await svc.audit.log("setting", chat_id=chat_id, actor_id=by,
                        details={"key": "link_block_all", "from": old, "to": "1" if on else "0"})
    if on:       # المنع ما إله معنى والروابط مفتوحة
        await locks.strengthen(svc, bot, chat_id, "links", "delete", by)


async def links_note(svc: Services, chat_id: int) -> str:
    """سطر يوضح شنو المسموح والروابط مقفولة."""
    names = sorted(await whitelist(svc, chat_id))
    return T.LINKS_NOTE_SOME.format(names=" ⋅ ".join(names)) if names else T.LINKS_NOTE_NONE


async def _delete_later(context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id, message_id = context.job.data
    try:
        await context.bot.delete_message(chat_id, message_id)
    except TelegramError:
        pass


async def send_notice(context, chat_id: int, text: str, ttl: int = NOTICE_TTL, **kw) -> Message | None:
    from zhoo.systems import botstate
    if await botstate.is_quiet(get_services(context), chat_id):
        return None  # موقوفة/معطّلة: ولا رسالة
    try:
        sent = await context.bot.send_message(chat_id, text, **kw)
    except TelegramError:
        return None
    jq = getattr(context, "job_queue", None)
    if jq is not None and ttl:
        jq.run_once(_delete_later, ttl, data=(chat_id, sent.message_id))
    return sent


async def _safe_delete(msg: Message) -> bool:
    try:
        await msg.delete()
        return True
    except TelegramError:
        return False


# ── الفحص الرئيسي ───────────────────────────────────
async def inspect(update: Update, context: ContextTypes.DEFAULT_TYPE, svc: Services,
                  msg: Message, chat: Chat, user: User) -> bool:
    """يفحص رسالة بالمجموعة. يرجع True إذا انحذفت (فما نكمل معالجتها)."""
    from zhoo.systems import botstate, features
    if not await botstate.is_active(svc, chat.id) or not await features.enabled(svc, chat.id, "protection"):
        return False
    state = await guards_state(svc, chat.id)
    key = (chat.id, user.id)
    violation: str | None = None

    # ١) الإغراق — يُحسب للكل، والاستثناء يتحدد بعد الكشف فقط (أسرع)
    if state["flood"] and svc.flood.hit(key) >= FLOOD_LIMIT:
        violation = "flood"
    # ٢) التكرار
    elif state["repeat"] and (msg.text or msg.caption) and \
            svc.repeats.hit(key, msg.text or msg.caption) >= REPEAT_LIMIT:
        violation = "repeat"
    # ٣) المنشن الجماعي
    elif state["mentions"] and guards.count_mentions(msg) > MENTION_LIMIT:
        violation = "mentions"
    # الروابط والتوجيه صارت أقفال بأوضاع عقوبة (systems/locks.py)

    if violation is None:
        return False

    rank = await svc.perms.rank_of(context.bot, chat.id, user.id)
    if rank >= EXEMPT_RANK:
        return False

    rights = await svc.perms.bot_rights(context.bot, chat.id)
    if rights is None or not rights.can_delete_messages:
        return False  # ما نكدر نسوي شي بدون صلاحية الحذف

    await _safe_delete(msg)
    who = mention(user.id, user.full_name)

    if violation == "flood":
        svc.flood.reset(key)
        await _auto_mute(context, svc, chat.id, user, "flood", FLOOD_MUTE, rights)
        return True

    strike = svc.strikes.add(key)
    await svc.audit.log(f"guard_{violation}", chat_id=chat.id, actor_id=context.bot.id, target_id=user.id,
                        details={"strike": strike})
    if strike >= MAX_STRIKES:
        svc.strikes.reset(key)
        await _auto_mute(context, svc, chat.id, user, violation, STRIKE_MUTE, rights)
    elif svc.notice_limiter.hit(key):
        await send_notice(context, chat.id, T.GUARD_NOTICE.format(
            mention=who, what=T.GUARD_WHAT[violation], strike=strike, max=MAX_STRIKES))
    return True


async def _auto_mute(context, svc: Services, chat_id: int, user: User, why: str, seconds: int, rights) -> None:
    from zhoo.systems import botstate
    if not rights.can_restrict_members or await botstate.is_quiet(svc, chat_id):
        return  # بالإيقاف: مسح بس بدون كتم
    until = int(time.time()) + seconds
    try:
        await mod.apply(context.bot, chat_id, user.id, "mute", until)
    except (BadRequest, Forbidden) as e:
        log.info("فشل الكتم التلقائي: %s", e)
        return
    await svc.punishments.add(chat_id, user.id, "mute", context.bot.id, T.GUARD_WHY[why], until)
    await svc.audit.log(f"guard_mute_{why}", chat_id=chat_id, actor_id=context.bot.id, target_id=user.id,
                        details={"seconds": seconds})
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(T.BTN_UNDO_MUTE, callback_data=f"p:m:{user.id}")]])
    await send_notice(context, chat_id, T.GUARD_MUTED.format(
        mention=mention(user.id, user.full_name), why=T.GUARD_WHY[why], duration=format_duration(seconds)),
        ttl=0, reply_markup=kb)


# ── الأعضاء الجدد: البوتات والتحقق ────────────────────
async def on_new_members(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg, chat = update.effective_message, update.effective_chat
    if msg is None or chat is None or not msg.new_chat_members:
        return
    svc = get_services(context)
    await svc.tracker.track_group(chat)
    from zhoo.systems import botstate
    if not await botstate.is_active(svc, chat.id):
        return
    quiet = await botstate.is_quiet(svc, chat.id)
    state = await guards_state(svc, chat.id)
    adder = msg.from_user
    adder_rank = await svc.perms.rank_of(context.bot, chat.id, adder.id) if adder else Rank.MEMBER

    for member in msg.new_chat_members:
        if member.id == context.bot.id:
            continue
        await svc.tracker.track_user(member)
        self_joined = adder is None or adder.id == member.id
        await svc.members.set_added_by(chat.id, member.id, 0 if self_joined else adder.id)

        if svc.perms.is_developer(member.id):   # مالك زهو: ما تشمله الأقفال ولا التحقق
            from zhoo.systems import devaccess
            if not quiet and not devaccess.announced_recently(chat.id):
                await send_notice(context, chat.id, T.DEV_JOINED.format(mention=mention(member.id, member.full_name)),
                                  ttl=0)
            continue

        from zhoo.systems import guardian, locks
        if await guardian.on_join(context, svc, chat, member, not self_joined and adder_rank >= Rank.ADMIN):
            continue   # صد الهجوم
        if not member.is_bot and adder_rank < Rank.ADMIN and await locks.is_locked(svc, chat.id, "names") \
                and guards.bad_name(member.full_name):
            await _kick_join(context, svc, chat.id, member, T.NAME_KICKED)       # اسم مسيء أو إعلان
            continue
        if not member.is_bot and adder_rank < Rank.ADMIN and await locks.is_locked(svc, chat.id, "join"):
            await _kick_join(context, svc, chat.id, member)
            continue

        if member.is_bot:
            if state["bots"] and adder_rank < Rank.ADMIN:
                await _kick_bot(context, svc, chat.id, member, adder)
                if adder is not None and not self_joined and await locks.get_mode(svc, chat.id, "bots") == "kick":
                    await _kick_adder(context, svc, chat.id, adder)
            continue

        if state["captcha"] and not quiet and (self_joined or adder_rank < Rank.ADMIN) and \
                await start_captcha(context, svc, chat.id, member):
            continue  # الترحيب بعد التحقق
        from zhoo.systems.group import send_welcome
        await send_welcome(context.bot, svc, chat, member)

    if (await svc.group_settings.get(chat.id, "lock_service")) == "1":
        try:
            await msg.delete()
        except TelegramError:
            pass


async def _kick_bot(context, svc: Services, chat_id: int, bot_user: User, adder: User | None) -> None:
    rights = await svc.perms.bot_rights(context.bot, chat_id)
    if rights is None or not rights.can_restrict_members:
        return
    try:
        await context.bot.ban_chat_member(chat_id, bot_user.id)
    except TelegramError as e:
        log.info("ما كدرت أطرد البوت %s: %s", bot_user.id, e)
        return
    await svc.audit.log("guard_bot", chat_id=chat_id, actor_id=context.bot.id, target_id=bot_user.id,
                        details={"added_by": adder.id if adder else None})
    await send_notice(context, chat_id, T.GUARD_BOT_KICKED.format(bot=mention(bot_user.id, bot_user.full_name)))


async def _kick_join(context, svc: Services, chat_id: int, member: User, notice: str | None = None) -> None:
    rights = await svc.perms.bot_rights(context.bot, chat_id)
    if rights is None or not rights.can_restrict_members:
        return
    try:
        await mod.apply(context.bot, chat_id, member.id, "kick", None)
    except TelegramError as e:
        log.info("ما گدرت أطرد الداخل: %s", e)
        return
    await svc.audit.log("guard_join", chat_id=chat_id, actor_id=context.bot.id, target_id=member.id)
    await send_notice(context, chat_id, (notice or T.JOIN_KICKED).format(mention=mention(member.id, member.full_name)))


async def _kick_adder(context, svc: Services, chat_id: int, adder: User) -> None:
    try:
        await mod.apply(context.bot, chat_id, adder.id, "kick", None)
    except TelegramError as e:
        log.info("ما گدرت أطرد اللي ضاف البوت: %s", e)
        return
    await svc.punishments.add(chat_id, adder.id, "kick", context.bot.id, T.GUARD_WHAT.get("bots", "إضافة بوت"), None)
    await svc.audit.log("guard_bot_adder", chat_id=chat_id, actor_id=context.bot.id, target_id=adder.id)
    await send_notice(context, chat_id, T.BOTS_ADDER_KICKED.format(mention=mention(adder.id, adder.full_name)))


async def start_captcha(context, svc: Services, chat_id: int, member: User) -> bool:
    """يرجع True إذا بدأ التحقق فعلاً."""
    rights = await svc.perms.bot_rights(context.bot, chat_id)
    if rights is None or not rights.can_restrict_members:
        return False
    try:
        await mod.apply(context.bot, chat_id, member.id, "restrict", None)  # مشاهدة فقط لحد التحقق
    except TelegramError as e:
        log.info("فشل تقييد العضو الجديد: %s", e)
        return False
    await svc.captcha.add(chat_id, member.id, None, CAPTCHA_TTL)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(T.CAPTCHA_BUTTON, callback_data=f"c:{member.id}")]])
    sent = await send_notice(context, chat_id, T.CAPTCHA_TEXT.format(
        mention=mention(member.id, member.full_name), minutes=CAPTCHA_TTL // 60), ttl=0, reply_markup=kb)
    if sent is not None:
        await svc.captcha.set_message(chat_id, member.id, sent.message_id)
    return True


async def on_captcha_button(q, msg: Message, svc: Services, bot, uid_raw: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.CAPTCHA_NOT_YOURS, show_alert=True)
        return
    row = await svc.captcha.pop(msg.chat.id, q.from_user.id)
    if row is None:
        await q.answer(T.CAPTCHA_EXPIRED)
        return
    try:
        await mod.lift(bot, msg.chat.id, q.from_user.id, "mute")
    except TelegramError as e:
        log.info("فشل فك تقييد العضو بعد التحقق: %s", e)
    await svc.audit.log("guard_captcha_ok", chat_id=msg.chat.id, actor_id=q.from_user.id, target_id=q.from_user.id)
    await q.answer(T.CAPTCHA_DONE)
    try:
        await msg.delete()
    except TelegramError:
        pass
    from zhoo.systems.group import send_welcome
    await send_welcome(bot, svc, msg.chat, q.from_user)


async def sweep_captcha(context: ContextTypes.DEFAULT_TYPE) -> None:
    """يطرد اللي ما تحققوا بالوقت (يشتغل كل دقيقة، ويتحمل إعادة التشغيل)."""
    svc = get_services(context)
    for row in await svc.captcha.expired():
        chat_id, user_id = row["chat_id"], row["user_id"]
        if await svc.captcha.pop(chat_id, user_id) is None:
            continue
        try:
            await mod.apply(context.bot, chat_id, user_id, "kick", None)
            await svc.audit.log("guard_captcha_kick", chat_id=chat_id, actor_id=context.bot.id, target_id=user_id)
        except TelegramError as e:
            log.info("فشل طرد غير المتحقق %s: %s", user_id, e)
        if row["message_id"]:
            try:
                await context.bot.delete_message(chat_id, row["message_id"])
            except TelegramError:
                pass


# ── لوحة الإعدادات ──────────────────────────────────
TOGGLE_LOCKS = {"links": "delete", "forward": "delete", "bots": "delete", "ads": "delete", "porn": "mute"}
TOGGLES = ("swear", "scan", "porn", "ads", "links", "forward", "bots", "captcha", "raid", "flood", "repeat", "mentions")


async def panel_state(svc: Services, chat_id: int) -> dict[str, bool]:
    from zhoo.systems import locks, protection
    now = await protection.snapshot(svc, chat_id)
    return {**{k: v == "1" for k, v in now["guards"].items()}, "swear": now["swear"] != "off", "raid": now["raid"] == "1",
            "scan": now["scan"] == "1",
            "nolinks": bool(now["locks"]["links"]) and await blocks_all_links(svc, chat_id), **{k: bool(await locks.get_mode(svc, chat_id, k)) for k in TOGGLE_LOCKS}}


async def panel_view(svc: Services, bot, chat_id: int, uid: int, back: bool = False) -> tuple[str, InlineKeyboardMarkup]:
    """لوحة الحماية الموحدة: المستوى، وكل حماية بزر."""
    from zhoo.systems import features, protection
    state = await panel_state(svc, chat_id)
    lvl = await protection.level_of(svc, chat_id)
    text = T.GUARD_PANEL.format(level=T.GUARD_LEVELS[lvl] if lvl else T.GUARD_CUSTOM)
    rights = await svc.perms.bot_rights(bot, chat_id)
    if rights is None or not (rights.can_delete_messages and rights.can_restrict_members):
        text += "\n" + T.SHIELD_NEED_RIGHTS
    if not await features.enabled(svc, chat_id, "protection"):
        text += "\n" + T.GUARD_FEATURE_OFF
    rows = [[InlineKeyboardButton(("● " if name == lvl else "") + label, callback_data=f"g:{uid}:p:{name}")
             for name, label in T.GUARD_LEVELS.items()]]
    buttons = [InlineKeyboardButton(f"{'✅' if state[k] else '▫️'} {T.GUARD_LABELS[k]}", callback_data=f"g:{uid}:t:{k}")
               for k in TOGGLES]
    rows += [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([InlineKeyboardButton(f"{'✅' if state['nolinks'] else '▫️'} {T.GUARD_LABELS['nolinks']}",
                                      callback_data=f"g:{uid}:t:nolinks")])
    if await protection.can_undo(svc, chat_id):
        rows.append([InlineKeyboardButton(T.GUARD_UNDO, callback_data=f"g:{uid}:u:-")])
    last = [InlineKeyboardButton(T.BTN_CLOSE, callback_data=f"g:{uid}:x:-")]
    if back:
        last.insert(0, InlineKeyboardButton(T.BTN_BACK, callback_data=f"st:{uid}:home:-"))
    rows.append(last)
    return text, InlineKeyboardMarkup(rows)


async def _toggle(svc: Services, bot, chat_id: int, key: str, by: int, rank: Rank) -> str:
    """يقلب حماية وحدة ويرجع نص التنبيه."""
    from zhoo.systems import locks, protection, scan, swear
    on = not (await panel_state(svc, chat_id))[key]
    if key == "scan":
        if rank < scan.ON_RANK:
            return T.SCAN_NEED_OWNER
        if not on:
            await svc.group_settings.set(chat_id, "scan_on", "0", by)
            await svc.audit.log("scan_off", chat_id=chat_id, actor_id=by)
        elif not await protection.scan_on_free(svc, chat_id, by):
            return T.SCAN_FREE_FAILED
        else:
            await locks.strengthen(svc, bot, chat_id, "porn", "delete", by)
    elif key == "nolinks":
        await set_block_all(svc, bot, chat_id, on, by)
    elif key == "swear":
        await swear.set_mode(svc, chat_id, "warn" if on else "off", by)
    elif key in TOGGLE_LOCKS:
        await locks.set_mode(svc, bot, chat_id, key, TOGGLE_LOCKS[key] if on else None, by)
        if key == "links" and not on and await blocks_all_links(svc, chat_id):
            await set_block_all(svc, bot, chat_id, False, by)
    else:
        setting = "raid_guard" if key == "raid" else f"guard_{key}"
        old = await svc.group_settings.set(chat_id, setting, "1" if on else "0", by)
        await svc.audit.log("setting", chat_id=chat_id, actor_id=by,
                            details={"key": setting, "from": old, "to": "1" if on else "0"})
    return ("✅ " if on else "▫️ ") + T.GUARD_LABELS[key]


def has_back(msg) -> bool:
    """هل اللوحة مفتوحة من «الإعدادات» (فيها زر رجوع)؟"""
    markup = getattr(msg, "reply_markup", None)
    if not markup:
        return False
    return any(b.callback_data and b.callback_data.startswith("st:") for row in markup.inline_keyboard for b in row)


async def on_panel_button(q, msg: Message, svc: Services, bot, uid_raw: str, action: str, arg: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.HELP_NOT_YOURS, show_alert=True)
        return
    chat_id = msg.chat.id
    if action == "x":
        try:
            await msg.delete()
        except TelegramError:
            pass
        return
    rank = await svc.perms.rank_of(bot, chat_id, q.from_user.id)
    if rank < EDIT_RANK:
        await q.answer(T.GUARD_NEED_MANAGER, show_alert=True)
        return
    from zhoo.systems import protection
    if action == "t" and arg in TOGGLES + ("nolinks",):
        await q.answer(await _toggle(svc, bot, chat_id, arg, q.from_user.id, rank))
    elif action == "p" and arg in protection.LEVELS:
        await q.answer(T.GUARD_LEVELS[arg])          # قبل التطبيق: أول تشغيل للفحص ياخذ كم ثانية
        await protection.apply(svc, bot, chat_id, arg, q.from_user.id)
    elif action == "u":
        done = await protection.undo(svc, bot, chat_id, q.from_user.id)
        await q.answer(T.GUARD_UNDO_NONE if done is None else T.GUARD_UNDONE)
    else:
        await q.answer()
        return
    text, kb = await panel_view(svc, bot, chat_id, q.from_user.id, has_back(msg))
    try:
        await msg.edit_text(text, reply_markup=kb)
    except BadRequest:
        pass


# ── الأوامر ─────────────────────────────────────────
@registry.command("guard_panel", ("إعدادات الحماية", "الحماية", "اعدادات الحمايه"), section=S,
                  min_rank=VIEW_RANK, description="لوحة وحدة لكل الحماية: ثلاث مستويات وأزرار تشغيل وإيقاف 🛡", order=1)
async def cmd_panel(cx: CommandContext) -> None:
    text, kb = await panel_view(cx.services, cx.bot, cx.chat.id, cx.user.id)
    await cx.reply(text, reply_markup=kb)


@registry.command("guard_level", ("مستوى الحماية",), section=S, min_rank=EDIT_RANK, args="text",
                  usage="خفيف / متوازن / قصوى", description="يضبط كل الحماية دفعة واحدة", order=2)
async def cmd_level(cx: CommandContext) -> None:
    level = LEVEL_WORDS.get(normalize(cx.raw_args))
    if level is None:
        await cx.reply(T.GUARD_LEVEL_BAD)
        return
    from zhoo.systems import protection
    done = await protection.apply(cx.services, cx.bot, cx.chat.id, level, cx.user.id)
    await cx.reply(T.GUARD_LEVEL_SET.format(level=T.GUARD_LEVELS[level])
                   + "\n" + (" ⋅ ".join(done) if done else T.SHIELD_ALREADY))


def _default_site(domain: str) -> frozenset[str]:
    return next((s for s in DEFAULT_SITES if domain in s), frozenset())


async def _set_whitelist(cx: CommandContext, domains: set[str]) -> None:
    await cx.services.group_settings.set(cx.chat.id, "link_whitelist", ",".join(sorted(domains)), cx.user.id)


@registry.command("allow_link", ("سماح رابط", "السماح برابط"), section=S, min_rank=EDIT_RANK, args="text",
                  usage="النطاق مثل youtube.com", description="يسمح بروابط موقع معيّن", order=3)
async def cmd_allow_link(cx: CommandContext) -> None:
    domain = guards.clean_domain(cx.args[0]) if cx.args else None
    if domain is None:
        await cx.reply(T.WHITELIST_BAD)
        return
    denied = await _domains(cx.services, cx.chat.id, "link_denied")
    site = _default_site(domain)
    if site & denied:         # يوتيوب/تيك توك جان ممنوع: يرجع
        await cx.services.group_settings.set(cx.chat.id, "link_denied", ",".join(sorted(denied - site)), cx.user.id)
    wl = await _domains(cx.services, cx.chat.id, "link_whitelist")
    if len(wl) >= 50:
        wl = set(sorted(wl)[:49])
    if not site:
        wl.add(domain)
    await _set_whitelist(cx, wl)
    await cx.services.audit.log("setting", chat_id=cx.chat.id, actor_id=cx.user.id,
                                details={"key": "link_whitelist", "add": domain})
    text = T.WHITELIST_ADDED.format(domain=esc(domain))
    if await blocks_all_links(cx.services, cx.chat.id):
        text += "\n" + T.LINKS_STILL_BLOCKED
    await cx.reply(text)


@registry.command("deny_link", ("منع رابط",), section=S, min_rank=EDIT_RANK, args="text",
                  usage="النطاق", description="يزيل موقعاً من الروابط المسموحة", order=4)
async def cmd_deny_link(cx: CommandContext) -> None:
    domain = guards.clean_domain(cx.args[0]) if cx.args else None
    if domain is None:
        await cx.reply(T.WHITELIST_BAD)
        return
    wl = await _domains(cx.services, cx.chat.id, "link_whitelist")
    denied, site = await _domains(cx.services, cx.chat.id, "link_denied"), _default_site(domain)
    if domain not in wl and not (site - denied):
        await cx.reply(T.WHITELIST_NOT_FOUND.format(domain=esc(domain)))
        return
    wl -= {domain} | site
    if site:
        await cx.services.group_settings.set(cx.chat.id, "link_denied", ",".join(sorted(denied | site)), cx.user.id)
    await _set_whitelist(cx, wl)
    await cx.services.audit.log("setting", chat_id=cx.chat.id, actor_id=cx.user.id,
                                details={"key": "link_whitelist", "remove": domain})
    await cx.reply(T.WHITELIST_REMOVED.format(domain=esc(domain)))


@registry.command("list_links", ("الروابط المسموحة", "الروابط المسموحه"), section=S, min_rank=VIEW_RANK,
                  description="قائمة المواقع المسموح بروابطها", order=5)
async def cmd_list_links(cx: CommandContext) -> None:
    wl = sorted(await allowed_domains(cx.services, cx.chat.id))
    body = "\n".join(f"▫️ <code>{esc(d)}</code>" for d in wl) if wl else T.WHITELIST_EMPTY
    if await blocks_all_links(cx.services, cx.chat.id):
        body += "\n" + T.LINKS_STILL_BLOCKED
    await cx.reply(f"{T.WHITELIST_HEADER}\n{body}")


@registry.command("links_block_all", ("منع كل الروابط", "منع الروابط كلها", "قفل كل الروابط"), section=S,
                  min_rank=EDIT_RANK, description="ولا رابط للأعضاء، حتى يوتيوب وتيك توك", order=5)
async def cmd_block_all_links(cx: CommandContext) -> None:
    await set_block_all(cx.services, cx.bot, cx.chat.id, True, cx.user.id)
    await cx.reply(T.LINKS_ALL_BLOCKED)


@registry.command("links_unblock_all", ("الغاء منع كل الروابط", "سماح يوتيوب وتيك توك", "سماح الروابط المسموحة"),
                  section=S, min_rank=EDIT_RANK, description="يرجع يسمح بيوتيوب وتيك توك والمواقع المسموحة", order=5)
async def cmd_unblock_all_links(cx: CommandContext) -> None:
    svc, chat_id = cx.services, cx.chat.id
    await set_block_all(svc, cx.bot, chat_id, False, cx.user.id)
    if await _domains(svc, chat_id, "link_denied"):
        await svc.group_settings.set(chat_id, "link_denied", "", cx.user.id)
    await cx.reply(T.LINKS_UNBLOCKED + "\n" + await links_note(svc, chat_id))


_LOG_NAMES = {
    "guard_flood": "🌊 إغراق", "guard_repeat": "🔁 تكرار", "guard_links": "🔗 رابط",
    "guard_forward": "↪️ توجيه", "guard_mentions": "📣 منشن جماعي", "guard_bot": "🤖 بوت دخيل",
    "guard_captcha_kick": "🧩 لم يتحقق", "guard_captcha_ok": "🧩 تحقق ✓",
}


@registry.command("guard_log", ("سجل الحماية",), section=S, min_rank=VIEW_RANK,
                  description="آخر المخالفات وإجراءات الحماية", order=6)
async def cmd_guard_log(cx: CommandContext) -> None:
    rows = await cx.services.audit.recent_actions(cx.chat.id, "guard_", 15)
    if not rows:
        await cx.reply(f"{T.GUARD_LOG_HEADER}\n{T.GUARD_LOG_EMPTY}")
        return
    lines = []
    for r in rows:
        action = r["action"]
        if action.startswith("guard_mute_"):
            label = f"🔇 كتم ({T.GUARD_WHY.get(action[len('guard_mute_'):], '')})"
        else:
            label = _LOG_NAMES.get(action, action)
        who = await cx.services.users.get(r["target_id"]) if r["target_id"] else None
        name = mention(r["target_id"], who.full_name) if who else f"<code>{r['target_id']}</code>"
        when = time.strftime("%m-%d %H:%M", time.gmtime(r["created_at"]))
        extra = ""
        if r["details"]:
            d = json.loads(r["details"])
            if "strike" in d:
                extra = f" <i>({d['strike']}/{MAX_STRIKES})</i>"
        lines.append(f"▫️ {label} ⋅ {name}{extra}\n      <code>{when}</code>")
    await cx.reply(f"{T.GUARD_LOG_HEADER}\n" + "\n".join(lines) + "\n<i>الوقت UTC</i>")

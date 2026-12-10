"""التذكيرات وأعياد الميلاد.

التذكير: «ذكرني بعد 10د اشرب ماي» ⋅ «ذكرني 2س الاجتماع» ⋅ «تذكيراتي» ⋅ «الغاء تذكيراتي»
  ينحفظ بقاعدة البيانات، فحتى لو زهو انعاد تشغيلها التذكير يوصل (المتأخر يوصل أول ما ترجع).
عيد الميلاد: «عيد ميلادي 12-5» ⋅ «عيد ميلاده» بالرد ⋅ «اعياد الميلاد» (الجاية خلال 30 يوم)
  كل يوم الصبح: زهو تهنئ صاحب عيد الميلاد بكل مجموعة متفاعل بيها، ويه هدية زهرات.
"""
from __future__ import annotations

import asyncio
import logging
import time
from datetime import date, datetime, timedelta, timezone

from telegram.error import TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.durations import DurationError, format_duration, parse_duration
from zhoo.core.fmt import esc, mention
from zhoo.core.ranks import Rank
from zhoo.core.swear import detector
from zhoo.database.db import now

log = logging.getLogger(__name__)
S = "social"
BAGHDAD = timezone(timedelta(hours=3))
MAX_REMINDERS = 5
MAX_DELAY = 30 * 86400
MAX_TEXT = 300
BIRTHDAY_GIFT = 100
MONTHS = ("كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول",
          "تشرين الأول", "تشرين الثاني", "كانون الأول")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


# ── التذكيرات ───────────────────────────────────────
async def _fire(bot, svc: Services, rid: int) -> None:
    row = await svc.db.fetchone("SELECT * FROM reminders WHERE id = ?", (rid,))
    if row is None:
        return
    await svc.db.execute("DELETE FROM reminders WHERE id = ?", (rid,))
    u = await svc.users.get(row["user_id"])
    who = mention(row["user_id"], u.full_name if u else str(row["user_id"]))
    try:
        await bot.send_message(row["chat_id"], T.REMIND_FIRE.format(who=who, text=esc(row["text"])))
    except TelegramError as e:
        log.info("ما گدرت أوصل التذكير %s: %s", rid, e)


async def _job(context) -> None:
    await _fire(context.bot, get_services(context), context.job.data)


def _schedule(context_or_app, rid: int, delay: float) -> None:
    jq = getattr(context_or_app, "job_queue", None)
    if jq is not None:
        jq.run_once(_job, max(1.0, delay), data=rid, name=f"reminder_{rid}")


async def restore_reminders(app) -> int:
    """عند التشغيل: نرجّع جدولة كل التذكيرات اللي ما وصلت."""
    svc = app.bot_data["services"]
    rows = await svc.db.fetchall("SELECT id, due FROM reminders")
    t = now()
    for r in rows:
        _schedule(app, r["id"], r["due"] - t)
    return len(rows)


@registry.command("remind", ("ذكرني", "ذكريني", "تذكير"), section=S, args="text", usage="بعد + المدة + الكلام",
                  description="تذكير بعد مدة: «ذكرني بعد 10د اشرب ماي» ⏰", where="any", order=72)
async def cmd_remind(cx: CommandContext) -> None:
    raw = cx.raw_args.strip()
    if raw.startswith("بعد "):
        raw = raw[4:].strip()
    try:
        seconds, text = parse_duration(raw)
    except DurationError:
        await cx.reply(T.REMIND_RANGE)
        return
    if seconds is None or not text:
        await cx.reply(T.REMIND_HOW)
        return
    if seconds > MAX_DELAY:
        await cx.reply(T.REMIND_RANGE)
        return
    if len(text) > MAX_TEXT or detector.find(text):
        await cx.reply(T.REMIND_BAD_TEXT.format(n=MAX_TEXT))
        return
    svc = cx.services
    count = await svc.db.fetchval("SELECT COUNT(*) FROM reminders WHERE user_id = ?", (cx.user.id,), default=0)
    if count >= MAX_REMINDERS:
        await cx.reply(T.REMIND_LIMIT.format(n=MAX_REMINDERS))
        return
    async with svc.db.transaction() as conn:
        cur = await conn.execute("INSERT INTO reminders (chat_id, user_id, text, due, created_at) VALUES (?, ?, ?, ?, ?)",
                                 (cx.chat.id, cx.user.id, text, now() + seconds, now()))
        rid = cur.lastrowid
    _schedule(cx.context, rid, seconds)
    await cx.reply(T.REMIND_SET.format(after=format_duration(seconds), text=esc(text)))


@registry.command("my_reminders", ("تذكيراتي",), section=S, description="تذكيراتك الجاية", where="any", order=73)
async def cmd_my_reminders(cx: CommandContext) -> None:
    rows = await cx.services.db.fetchall("SELECT text, due FROM reminders WHERE user_id = ? ORDER BY due",
                                         (cx.user.id,))
    if not rows:
        await cx.reply(T.REMIND_NONE)
        return
    t = now()
    lines = [f"⏰ {esc(r['text'][:60])} ⋅ بعد <b>{format_duration(max(60, (r['due'] - t) // 60 * 60))}</b>" for r in rows]
    await cx.reply(f"{T.REMIND_LIST}\n{T.LINE}\n" + "\n".join(lines))


@registry.command("clear_reminders", ("الغاء تذكيراتي", "مسح تذكيراتي", "الغاء التذكير"), section=S,
                  description="يلغي كل تذكيراتك", where="any", order=74)
async def cmd_clear_reminders(cx: CommandContext) -> None:
    n = await cx.services.db.execute("DELETE FROM reminders WHERE user_id = ?", (cx.user.id,))
    await cx.reply(T.REMIND_CLEARED.format(n=n) if n else T.REMIND_NONE)


# ── أعياد الميلاد ───────────────────────────────────
def parse_birthday(raw: str) -> tuple[int, int, int | None] | None:
    import re
    nums = [int(n) for n in re.split(r"[-/.\s]+", raw.strip().translate(_DIGITS)) if n.isdigit()]
    if len(nums) == 2:
        d, m, y = nums[0], nums[1], None
    elif len(nums) == 3:
        a, b, c = nums
        y, m, d = (a, b, c) if a > 31 else (c, b, a)
    else:
        return None
    try:
        date(2000 if y is None else y, m, d)       # 2000 سنة كبيسة: 29 شباط مقبول
    except ValueError:
        return None
    if y is not None and not 1900 <= y <= datetime.now(BAGHDAD).year:
        return None
    return d, m, y


def _days_until(m: int, d: int, today: date) -> int:
    for year in (today.year, today.year + 1):
        try:
            nxt = date(year, m, d)
        except ValueError:
            nxt = date(year, 3, 1)
        if nxt >= today:
            return (nxt - today).days
    return 365


@registry.command("bday_set", ("عيد ميلادي", "تاريخ ميلادي", "مواليدي"), section=S, args="text",
                  usage="اليوم-الشهر (والسنة اختيارية)", description="تحفظ عيد ميلادك وزهو تهنيك بيومه 🎂",
                  where="any", order=75)
async def cmd_bday_set(cx: CommandContext) -> None:
    svc = cx.services
    if not cx.raw_args.strip():
        row = await svc.db.fetchone("SELECT * FROM birthdays WHERE user_id = ?", (cx.user.id,))
        await cx.reply(T.BDAY_SHOW.format(d=row["day"], m=MONTHS[row["month"] - 1],
                                          left=_days_until(row["month"], row["day"], datetime.now(BAGHDAD).date()))
                       if row else T.BDAY_HOW)
        return
    parsed = parse_birthday(cx.raw_args)
    if parsed is None:
        await cx.reply(T.BDAY_HOW)
        return
    d, m, y = parsed
    await svc.db.execute("INSERT INTO birthdays (user_id, month, day, year) VALUES (?, ?, ?, ?) "
                         "ON CONFLICT (user_id) DO UPDATE SET month = excluded.month, day = excluded.day, "
                         "year = excluded.year", (cx.user.id, m, d, y))
    left = _days_until(m, d, datetime.now(BAGHDAD).date())
    await cx.reply(T.BDAY_SAVED.format(d=d, m=MONTHS[m - 1], left=T.BDAY_TODAY if left == 0 else T.BDAY_LEFT.format(n=left)))


@registry.command("bday_their", ("عيد ميلاده", "عيد ميلادها"), section=S, description="عيد ميلاد عضو (بالرد)", order=76)
async def cmd_bday_their(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    if reply is None or reply.from_user is None:
        await cx.reply(T.BDAY_NEED_REPLY)
        return
    u = reply.from_user
    row = await cx.services.db.fetchone("SELECT * FROM birthdays WHERE user_id = ?", (u.id,))
    who = mention(u.id, u.full_name)
    if row is None:
        await cx.reply(T.BDAY_THEIR_NONE.format(who=who))
        return
    left = _days_until(row["month"], row["day"], datetime.now(BAGHDAD).date())
    await cx.reply(T.BDAY_THEIR.format(who=who, d=row["day"], m=MONTHS[row["month"] - 1],
                                       left=T.BDAY_TODAY if left == 0 else T.BDAY_LEFT.format(n=left)))


@registry.command("bday_list", ("اعياد الميلاد", "أعياد الميلاد", "المواليد"), section=S,
                  description="أعياد الميلاد الجاية بالمجموعة (30 يوم) 🎉", order=77)
async def cmd_bday_list(cx: CommandContext) -> None:
    await cx.services.tracker.flush()
    rows = await cx.services.db.fetchall(
        "SELECT b.user_id, b.month, b.day, u.first_name, u.last_name FROM birthdays b "
        "JOIN group_members m ON m.user_id = b.user_id AND m.chat_id = ? LEFT JOIN users u ON u.user_id = b.user_id",
        (cx.chat.id,))
    today = datetime.now(BAGHDAD).date()
    soon = sorted(((_days_until(r["month"], r["day"], today), r) for r in rows), key=lambda x: x[0])
    soon = [(n, r) for n, r in soon if n <= 30][:20]
    if not soon:
        await cx.reply(T.BDAY_LIST_EMPTY)
        return
    lines = []
    for n, r in soon:
        name = " ".join(p for p in (r["first_name"], r["last_name"]) if p) or str(r["user_id"])
        when = T.BDAY_TODAY_SHORT if n == 0 else T.BDAY_IN.format(n=n)
        lines.append(f"🎂 {mention(r['user_id'], name)} ⋅ {r['day']} {MONTHS[r['month'] - 1]} ⋅ {when}")
    await cx.reply(f"{T.BDAY_LIST_TITLE}\n{T.LINE}\n" + "\n".join(lines))


def _bday_toggle(on: bool):
    async def handler(cx: CommandContext) -> None:
        await cx.services.group_settings.set(cx.chat.id, "birthdays_on", "1" if on else "0", cx.user.id)
        await cx.reply((T.TOGGLE_ON if on else T.TOGGLE_OFF).format(what="تهاني أعياد الميلاد"))
    return handler


registry.command("bday_on", ("تفعيل اعياد الميلاد", "تفعيل التهاني"), section=S, min_rank=Rank.MANAGER, order=78,
                 description="زهو تهنئ الأعضاء بأعياد ميلادهم")(_bday_toggle(True))
registry.command("bday_off", ("تعطيل اعياد الميلاد", "تعطيل التهاني"), section=S, min_rank=Rank.MANAGER, order=79,
                 description="يوقف تهاني أعياد الميلاد")(_bday_toggle(False))


def _feb29_moved(today: date) -> bool:
    """مواليد 29 شباط ينعيدلهم يوم 1 آذار بالسنين اللي ما بيها 29 شباط."""
    import calendar
    return today.month == 3 and today.day == 1 and not calendar.isleap(today.year)


async def birthday_job(context) -> None:
    """كل يوم الصبح: تهنئة أصحاب أعياد الميلاد بالمجموعات اللي متفاعلين بيها آخر 30 يوم."""
    from zhoo.systems import botstate, economy
    svc = get_services(context)
    await svc.tracker.flush()
    today = datetime.now(BAGHDAD).date()
    rows = await svc.db.fetchall(
        "SELECT b.user_id, m.chat_id, u.first_name, u.last_name FROM birthdays b "
        "JOIN group_members m ON m.user_id = b.user_id JOIN groups g ON g.chat_id = m.chat_id AND g.is_active = 1 "
        "LEFT JOIN users u ON u.user_id = b.user_id "
        "WHERE ((b.month = ? AND b.day = ?) OR (? AND b.month = 2 AND b.day = 29)) AND m.last_seen > ?",
        (today.month, today.day, int(_feb29_moved(today)), int(time.time()) - 30 * 86400))
    for r in rows:
        chat_id, uid = r["chat_id"], r["user_id"]
        if await svc.group_settings.get(chat_id, "birthdays_on") == "0" or await botstate.is_quiet(svc, chat_id):
            continue
        name = " ".join(p for p in (r["first_name"], r["last_name"]) if p) or str(uid)
        gift = ""
        if await economy.enabled(svc, chat_id):
            await svc.economy.change(chat_id, uid, BIRTHDAY_GIFT, "birthday")
            gift = T.BDAY_GIFT.format(n=BIRTHDAY_GIFT)
        try:
            await context.bot.send_message(chat_id, T.BDAY_GREETING.format(who=mention(uid, name), gift=gift))
        except TelegramError:
            pass
        await asyncio.sleep(0.1)

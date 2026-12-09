"""أدوات وتسلية: زخرفة، همسة، ألعاب تيليجرام (نرد ودارت وسلة...)، قرعة، عمري، اقلب، عد الحروف.

callback: ws:<رقم الهمسة>
"""
from __future__ import annotations

import asyncio
import random
import re
import secrets
from datetime import date, datetime, timedelta, timezone

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest, TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import esc, mention
from zhoo.core.ratelimit import RateLimiter
from zhoo.core.swear import detector
from zhoo.database.db import now

S_GAMES, S_SOCIAL, S_GROUP = "games", "social", "group"
BAGHDAD = timezone(timedelta(hours=3))
WHISPER_MAX = 190            # حد نافذة التنبيه بتيليجرام
_dice_limiter = RateLimiter(1, 8)
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


# ── الزخرفة ─────────────────────────────────────────
_NO_JOIN = set("اأإآدذرزوؤءة ى")
_ARABIC = re.compile(r"[ء-ي]")
_HARAKAT = "َُِ"


def _tatweel(text: str, every: int = 1, harakat: bool = False) -> str:
    out = []
    letters = list(text)
    for i, ch in enumerate(letters):
        out.append(ch)
        if harakat and _ARABIC.match(ch) and ch not in "اوي":
            out.append(_HARAKAT[i % 3])
        nxt = letters[i + 1] if i + 1 < len(letters) else ""
        if _ARABIC.match(ch) and ch not in _NO_JOIN and nxt and _ARABIC.match(nxt) and i % every == 0:
            out.append("ـ")
    return "".join(out)


def _latin(text: str, upper: int, lower: int, digit: int | None = None, fixes: dict | None = None) -> str:
    out = []
    for ch in text:
        if fixes and ch in fixes:
            out.append(fixes[ch])
        elif "A" <= ch <= "Z":
            out.append(chr(upper + ord(ch) - 65))
        elif "a" <= ch <= "z":
            out.append(chr(lower + ord(ch) - 97))
        elif digit is not None and "0" <= ch <= "9":
            out.append(chr(digit + ord(ch) - 48))
        else:
            out.append(ch)
    return "".join(out)


def decorate(text: str) -> list[str]:
    t = " ".join(text.split())[:40]
    if _ARABIC.search(t):
        styles = [
            _tatweel(t), _tatweel(t, harakat=True), _tatweel(t, every=2),
            f"『 {_tatweel(t)} 』", f"꧁ {t} ꧂", f"★彡 {_tatweel(t)} 彡★", f"⟬ {t} ⟭",
            f"✿ {_tatweel(t, harakat=True)} ✿", f"𓆩 {t} 𓆪", f"• {_tatweel(t)} •", f"ꕥ {t} ꕥ", f"⋆｡˚ {t} ˚｡⋆",
        ]
    else:
        styles = [
            _latin(t, 0x1D400, 0x1D41A, 0x1D7CE),                                 # عريض
            _latin(t, 0x1D468, 0x1D482),                                          # عريض مايل
            _latin(t, 0x1D4D0, 0x1D4EA),                                          # خط يد عريض
            _latin(t, 0x1D538, 0x1D552, 0x1D7D8, {"C": "ℂ", "H": "ℍ", "N": "ℕ", "P": "ℙ", "Q": "ℚ", "R": "ℝ", "Z": "ℤ"}),
            _latin(t, 0x1D670, 0x1D68A, 0x1D7F6),                                 # آلة كاتبة
            _latin(t, 0x24B6, 0x24D0),                                            # دوائر
            _latin(t, 0xFF21, 0xFF41, 0xFF10),                                    # عريض واسع
            _latin(t, 0x1D56C, 0x1D586),                                          # قوطي
            f"꧁ {_latin(t, 0x1D400, 0x1D41A)} ꧂", f"★彡 {_latin(t, 0x1D4D0, 0x1D4EA)} 彡★",
        ]
    seen, out = set(), []
    for s in styles:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


@registry.command("decorate", ("زخرفة", "زخرفه", "زخرف"), section=S_SOCIAL, args="text", usage="الاسم أو النص",
                  description="يزخرف اسمك بـ 10 أشكال (اضغط على الشكل حتى ينسخ) ✨", where="any", order=70)
async def cmd_decorate(cx: CommandContext) -> None:
    text = cx.raw_args.strip()
    if not text:
        await cx.reply(T.DECO_NEED)
        return
    if detector.find(text):
        await cx.reply(T.DECO_BAD)
        return
    lines = [f"{i}. <code>{esc(s)}</code>" for i, s in enumerate(decorate(text), 1)]
    await cx.reply(f"{T.DECO_TITLE}\n{T.LINE}\n" + "\n".join(lines) + f"\n{T.LINE}\n{T.DECO_HINT}")


# ── الهمسة ──────────────────────────────────────────
@registry.command("whisper", ("همسة", "همسه", "اهمس"), section=S_SOCIAL, args="text", usage="بالرد + الكلام",
                  description="رسالة سرية لشخص بالمجموعة، محد يقراها غيره 🤫", order=71)
async def cmd_whisper(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    text = cx.raw_args.strip()
    if reply is None or reply.from_user is None or reply.sender_chat is not None or not text:
        await cx.reply(T.WHISPER_HOW.format(n=WHISPER_MAX))
        return
    to = reply.from_user
    if to.is_bot or to.id == cx.user.id:
        await cx.reply(T.WHISPER_SELF)
        return
    if len(text) > WHISPER_MAX:
        await cx.reply(T.WHISPER_LONG.format(n=WHISPER_MAX))
        return
    svc = cx.services
    wid = secrets.token_hex(5)
    await svc.db.execute("INSERT INTO whispers (id, chat_id, from_id, to_id, text, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                         (wid, cx.chat.id, cx.user.id, to.id, text, now()))
    await svc.users.upsert(to.id, to.first_name, to.last_name, to.username, False)
    try:                       # نمسح الأمر حتى الكلام ما يبين
        await cx.message.delete()
    except TelegramError:
        pass
    kb = InlineKeyboardMarkup([[Btn(T.WHISPER_BTN, callback_data=f"ws:{wid}")]])
    await cx.bot.send_message(cx.chat.id, T.WHISPER_SENT.format(a=mention(cx.user.id, cx.user.full_name),
                                                                 b=mention(to.id, to.full_name)), reply_markup=kb)


async def on_whisper_button(q, msg: Message, svc: Services, wid: str) -> None:
    row = await svc.db.fetchone("SELECT * FROM whispers WHERE id = ?", (wid,))
    if row is None:
        await q.answer(T.WHISPER_GONE, show_alert=True)
        return
    uid = q.from_user.id
    if uid not in (row["from_id"], row["to_id"]):
        await q.answer(T.WHISPER_NOT_YOURS, show_alert=True)
        return
    await q.answer(row["text"][:WHISPER_MAX], show_alert=True)
    if uid == row["to_id"] and row["read_at"] is None:
        await svc.db.execute("UPDATE whispers SET read_at = ? WHERE id = ?", (now(), wid))
        try:
            await msg.edit_text((msg.text_html or "") + "\n" + T.WHISPER_READ, reply_markup=msg.reply_markup)
        except (BadRequest, AttributeError):
            pass


# ── ألعاب تيليجرام (النرد وأخواته) ──────────────────
# الإيموجي ← (الاسم، {القيمة: (النص، المكافأة)})
DICE: dict[str, tuple[str, dict[int, tuple[str, int]]]] = {
    "🎲": ("نرد", {6: ("ستة! أعلى رقم 🔥", 30)}),
    "🎯": ("دارت", {6: ("بنص الهدف بالضبط! 🎯🔥", 40), 1: ("طلع برا اللوحة 😅", 0)}),
    "🏀": ("سلة", {4: ("سلة! 🏀✅", 25), 5: ("سلة نظيفة بدون ما تلمس الحلقة! 🔥", 40)}),
    "⚽": ("كرة", {3: ("گووول! ⚽✅", 20), 4: ("گووول! ⚽✅", 25), 5: ("گول من بعيد! 🔥", 40)}),
    "🎳": ("بولينغ", {6: ("سترايك! كل القناني وگعت 🎳🔥", 40), 1: ("ولا قنينة 😅", 0)}),
    "🎰": ("سلوت", {64: ("جاكبوت 777! 🎰💰💰", 500), 1: ("ثلاث بارات! 🎰", 100), 22: ("ثلاث عنبات! 🍇", 100),
                    43: ("ثلاث ليمونات! 🍋", 100)}),
}
_MISS = {"🎲": "طلع {v}", "🎯": "قريب، بس مو بالنص", "🏀": "ما دخلت 😅", "⚽": "طلعت برا 😅",
         "🎳": "وگعت {v} قناني", "🎰": "حظ أوفر المرة الجاية 🍀"}


def dice_result(emoji: str, value: int) -> tuple[str, int]:
    name, wins = DICE[emoji]
    if value in wins:
        return wins[value]
    return _MISS[emoji].format(v=value), 0


async def _dice(cx: CommandContext, emoji: str) -> None:
    from zhoo.systems import economy
    if not _dice_limiter.hit((cx.chat.id, cx.user.id)):
        await cx.reply(T.DICE_SLOW)
        return
    try:
        sent = await cx.message.reply_dice(emoji=emoji)
    except TelegramError:
        return
    value = getattr(getattr(sent, "dice", None), "value", None)
    if value is None:
        return
    await asyncio.sleep(3.5)          # نخلي الأنيميشن يخلص قبل النتيجة
    text, reward = dice_result(emoji, value)
    extra = ""
    if reward and not cx.is_private and await economy.enabled(cx.services, cx.chat.id):
        await cx.services.economy.change(cx.chat.id, cx.user.id, reward, "dice", emoji)
        extra = T.DICE_REWARD.format(n=reward)
    try:
        await sent.reply_text(T.DICE_RESULT.format(who=mention(cx.user.id, cx.user.full_name), text=text, extra=extra))
    except TelegramError:
        pass


for _emoji, _names, _order in (
    ("🎲", ("نرد", "زار", "🎲"), 50), ("🎯", ("دارت", "رمي سهم", "🎯"), 51),
    ("🏀", ("سلة", "كرة سلة", "🏀"), 52), ("⚽", ("كرة قدم", "ركلة", "شوت", "⚽"), 53),
    ("🎳", ("بولينغ", "بولنغ", "بولينگ", "🎳"), 54), ("🎰", ("سلوت", "جاكبوت", "🎰"), 55),
):
    async def _handler(cx: CommandContext, _e: str = _emoji) -> None:
        await _dice(cx, _e)
    registry.command(f"dice_{DICE[_emoji][0]}", _names, section=S_GAMES, where="any", order=_order,
                     description=f"{_emoji} {DICE[_emoji][0]} بأنيميشن تيليجرام، والضربة الحلوة إلها زهرات")(_handler)


# ── القرعة والعضو العشوائي ──────────────────────────
_SEP = re.compile(r"\s*[،,|/]\s*|\s+او\s+|\s+أو\s+")


@registry.command("draw", ("قرعة", "قرعه", "سحب قرعة"), section=S_GAMES, args="text",
                  usage="أسماء مفصولة بـ ، أو رقمين أو بدون شي", description="قرعة: بين أسماء، أو رقم، أو عضو عشوائي 🎟",
                  order=56)
async def cmd_draw(cx: CommandContext) -> None:
    raw = cx.raw_args.strip().translate(_DIGITS)
    nums = raw.replace("-", " ").split()
    if len(nums) == 2 and all(n.isdigit() for n in nums):
        lo, hi = sorted(int(n) for n in nums)
        if hi - lo > 10_000_000:
            await cx.reply(T.DRAW_HOW)
            return
        await cx.reply(T.DRAW_NUMBER.format(lo=f"{lo:,}", hi=f"{hi:,}", n=f"{random.randint(lo, hi):,}"))
        return
    options = [o for o in _SEP.split(raw) if o.strip()] if raw else []
    if len(options) >= 2:
        await cx.reply(T.DRAW_PICK.format(n=len(options), pick=esc(random.choice(options)[:80])))
        return
    if raw:
        await cx.reply(T.DRAW_HOW)
        return
    await _random_member(cx)


async def _random_member(cx: CommandContext) -> None:
    await cx.services.tracker.flush()          # آخر الرسائل تنحسب
    ids = [i for i in await cx.services.members.recent_active(cx.chat.id, days=7) if i != cx.bot.id]
    if not ids:
        await cx.reply(T.DRAW_EMPTY)
        return
    uid = random.choice(ids)
    u = await cx.services.users.get(uid)
    await cx.reply(T.DRAW_MEMBER.format(who=mention(uid, u.full_name if u else str(uid)), n=len(ids)))


@registry.command("random_member", ("عضو عشوائي", "اختار عضو", "اختاري عضو"), section=S_GAMES,
                  description="يختار عضو عشوائي من المتفاعلين هالأسبوع 🎯", order=57)
async def cmd_random_member(cx: CommandContext) -> None:
    await _random_member(cx)


# ── عمري ────────────────────────────────────────────
WEEKDAYS = ("الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")


def parse_date(raw: str) -> date | None:
    nums = [int(n) for n in re.split(r"[-/.\s]+", raw.strip().translate(_DIGITS)) if n.isdigit()]
    if len(nums) != 3:
        return None
    a, b, c = nums
    y, m, d = (a, b, c) if a > 31 else (c, b, a)
    try:
        return date(y, m, d)
    except ValueError:
        return None


def age_parts(born: date, today: date) -> tuple[int, int, int]:
    y = today.year - born.year
    m = today.month - born.month
    d = today.day - born.day
    if d < 0:
        m -= 1
        prev_month_end = today.replace(day=1) - timedelta(days=1)
        d += prev_month_end.day
    if m < 0:
        y -= 1
        m += 12
    return y, m, d


def next_birthday(born: date, today: date) -> int:
    for year in (today.year, today.year + 1, today.year + 2):
        try:
            nxt = born.replace(year=year)
        except ValueError:             # 29 شباط
            nxt = date(year, 3, 1)
        if nxt >= today:
            return (nxt - today).days
    return 0


@registry.command("age", ("عمري", "احسب عمري", "كم عمري"), section=S_GROUP, args="text", usage="تاريخ الميلاد",
                  description="يحسب عمرك بالسنين والشهور والأيام، وكم باقي على عيد ميلادك 🎂", where="any", order=63)
async def cmd_age(cx: CommandContext) -> None:
    born = parse_date(cx.raw_args)
    today = datetime.now(BAGHDAD).date()
    if born is None or not date(1900, 1, 1) <= born <= today:
        await cx.reply(T.AGE_HOW)
        return
    y, m, d = age_parts(born, today)
    left = next_birthday(born, today)
    await cx.reply(T.AGE.format(y=y, m=m, d=d, days=f"{(today - born).days:,}", weekday=WEEKDAYS[born.weekday()],
                                left=T.AGE_TODAY if left == 0 else T.AGE_LEFT.format(n=left)))


# ── أدوات النص ──────────────────────────────────────
@registry.command("reverse", ("اقلب", "اقلب الكلام", "عكس الكلام"), section=S_GROUP, args="text", usage="النص",
                  description="يقلب الكلام من الآخر للأول 🔄", where="any", order=64)
async def cmd_reverse(cx: CommandContext) -> None:
    text = cx.raw_args.strip()
    if not text or detector.find(text):
        await cx.reply(T.REVERSE_NEED)
        return
    await cx.reply(f"🔄 <code>{esc(text[::-1][:500])}</code>")


@registry.command("count_chars", ("عد الحروف", "كم حرف", "عدد الحروف"), section=S_GROUP, args="text", usage="النص",
                  description="يعد الحروف والكلمات بالنص 🔢", where="any", order=65)
async def cmd_count(cx: CommandContext) -> None:
    text = cx.raw_args.strip()
    if not text and cx.message.reply_to_message is not None:
        text = cx.message.reply_to_message.text or cx.message.reply_to_message.caption or ""
    if not text:
        await cx.reply(T.COUNT_NEED)
        return
    letters = sum(1 for ch in text if ch.isalpha())
    await cx.reply(T.COUNT.format(chars=len(text), letters=letters, words=len(text.split()),
                                  lines=text.count("\n") + 1))

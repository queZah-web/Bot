"""أوامر «عني»: يوزري، اسمي، البايو، برجي، عدد الأعضاء، رابط الحذف، والتسلية اللطيفة (حضن، وردة، نصيحة)."""
from __future__ import annotations

import random

from telegram.error import TelegramError

from zhoo.core import levels as L
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.fmt import esc, mention
from zhoo.core.targets import Target, TargetError, resolve_target
from zhoo.data import whoami_bank as bank
from zhoo.systems.extras import daily_pct
from zhoo.systems.general import reply_target_error
from zhoo.systems.moments import MONTHS, parse_birthday

S_SOCIAL, S_GAMES, S_GROUP = "social", "games", "group"


def _me(cx: CommandContext) -> Target:
    return Target(cx.user.id, cx.user.full_name, cx.user.username, False)


async def _target(cx: CommandContext, example: str) -> Target | None:
    try:
        return await resolve_target(cx)
    except TargetError as e:
        await reply_target_error(cx, e, example)
        return None


# ── يوزري واسمي ─────────────────────────────────────
async def _username(cx: CommandContext, t: Target) -> None:
    who = mention(t.user_id, t.name)
    await cx.reply(T.WHO_USERNAME.format(who=who, username=esc(t.username)) if t.username
                   else T.WHO_NO_USERNAME.format(who=who))


@registry.command("my_username", ("يوزري", "معرفي"), section=S_SOCIAL, description="يوزرك بتيليجرام", order=44)
async def cmd_my_username(cx: CommandContext) -> None:
    await _username(cx, _me(cx))


@registry.command("their_username", ("يوزره", "يوزرها", "معرفه"), section=S_SOCIAL, args="target",
                  usage="بالرد", description="يوزر عضو", order=45)
async def cmd_their_username(cx: CommandContext) -> None:
    if (t := await _target(cx, "يوزره (بالرد)")) is not None:
        await _username(cx, t)


async def _name(cx: CommandContext, t: Target) -> None:
    await cx.reply(T.WHO_NAME.format(who=mention(t.user_id, t.name), name=esc(t.name), n=len(t.name or "")))


@registry.command("my_name", ("اسمي",), section=S_SOCIAL, description="اسمك بتيليجرام (تگدر تنسخه)", order=46)
async def cmd_my_name(cx: CommandContext) -> None:
    await _name(cx, _me(cx))


@registry.command("their_name", ("اسمه", "اسمها"), section=S_SOCIAL, args="target", usage="بالرد",
                  description="اسم عضو", order=47)
async def cmd_their_name(cx: CommandContext) -> None:
    if (t := await _target(cx, "اسمه (بالرد)")) is not None:
        await _name(cx, t)


# ── البايو ──────────────────────────────────────────
async def _bio(cx: CommandContext, t: Target) -> None:
    who = mention(t.user_id, t.name)
    try:
        info = await cx.bot.get_chat(t.user_id)
    except TelegramError:
        await cx.reply(T.WHO_BIO_HIDDEN.format(who=who))
        return
    bio = (getattr(info, "bio", None) or "").strip()
    await cx.reply(T.WHO_BIO.format(who=who, bio=esc(bio)) if bio else T.WHO_NO_BIO.format(who=who))


@registry.command("my_bio", ("البايو", "بايو", "بايوي"), section=S_SOCIAL, description="البايو مال حسابك", order=48)
async def cmd_my_bio(cx: CommandContext) -> None:
    await _bio(cx, _me(cx))


@registry.command("their_bio", ("بايوه", "بايوها"), section=S_SOCIAL, args="target", usage="بالرد",
                  description="البايو مال عضو", order=49)
async def cmd_their_bio(cx: CommandContext) -> None:
    if (t := await _target(cx, "بايوه (بالرد)")) is not None:
        await _bio(cx, t)


# ── البرج ──────────────────────────────────────────
def zodiac(month: int, day: int) -> tuple:
    for sign in bank.ZODIAC:
        (m1, d1), (m2, d2) = sign[2], sign[3]
        if (month, day) >= (m1, d1) and (month, day) <= (m2, d2):
            return sign
    return bank.ZODIAC[0]                                   # الجدي يلف على آخر السنة


@registry.command("zodiac", ("برجي", "برج", "شنو برجي"), section=S_SOCIAL, args="text", usage="اليوم-الشهر",
                  description="برجك من تاريخ ميلادك ✨", where="any", order=78)
async def cmd_zodiac(cx: CommandContext) -> None:
    parsed = parse_birthday(cx.raw_args) if cx.raw_args.strip() else None
    if parsed is None and not cx.raw_args.strip():
        row = await cx.services.db.fetchone("SELECT day, month FROM birthdays WHERE user_id = ?", (cx.user.id,))
        parsed = (row["day"], row["month"], None) if row else None
    if parsed is None:
        await cx.reply(T.ZODIAC_HOW)
        return
    d, m, _ = parsed
    name, symbol, start, end, element = zodiac(m, d)
    await cx.reply(T.ZODIAC_TEXT.format(
        who=mention(cx.user.id, cx.user.full_name), sign=name, symbol=symbol,
        start=f"{start[1]} {MONTHS[start[0] - 1]}", end=f"{end[1]} {MONTHS[end[0] - 1]}",
        element=element, element_emoji=bank.ELEMENT_EMOJI[element]))


# ── المجموعة والخدمات ───────────────────────────────
@registry.command("members_count", ("عدد الاعضاء", "عدد الأعضاء", "كم عضو"), section=S_GROUP,
                  description="عدد أعضاء المجموعة", order=60)
async def cmd_members_count(cx: CommandContext) -> None:
    try:
        n = await cx.bot.get_chat_member_count(cx.chat.id)
    except TelegramError:
        await cx.reply(T.MEMBERS_COUNT_FAIL)
        return
    await cx.reply(T.MEMBERS_COUNT.format(n=f"{int(n):,}"))


@registry.command("delete_link", ("رابط الحذف", "رابط حذف الحساب"), section=S_SOCIAL,
                  description="رابط حذف حساب تيليجرام الرسمي", where="any", order=79)
async def cmd_delete_link(cx: CommandContext) -> None:
    await cx.reply(T.DELETE_LINK, disable_web_page_preview=True)


# ── التسلية اللطيفة ─────────────────────────────────
@registry.command("fun_friend", ("نسبة الصداقة", "نسبه الصداقه", "نسبة الصداقه"), section=S_GAMES,
                  args="target", usage="بالرد/اليوزر", description="نسبة الصداقة بينك وبين عضو 🫶", order=30)
async def cmd_friend(cx: CommandContext) -> None:
    try:
        t = await resolve_target(cx)
    except TargetError:
        await cx.reply(T.FUN_FRIEND_NEED)
        return
    a, b = sorted((cx.user.id, t.user_id))
    pct = daily_pct("friend", a, b)
    await cx.reply(T.FUN_FRIEND.format(a=mention(cx.user.id, cx.user.full_name), b=mention(t.user_id, t.name),
                                       pct=pct, bar=L.bar(pct / 100)))


@registry.command("advice", ("انصحني", "نصيحة", "نصيحه"), section=S_GAMES, description="نصيحة لطيفة من زهو 🌿",
                  where="any", order=37)
async def cmd_advice(cx: CommandContext) -> None:
    await cx.reply(T.ADVICE_TEXT.format(who=mention(cx.user.id, cx.user.full_name), advice=random.choice(bank.ADVICE)))


def _gesture(key: str, names: tuple, desc: str, tmpl: str, emojis: tuple, order: int):
    async def handler(cx: CommandContext) -> None:
        reply = cx.message.reply_to_message
        emoji = random.choice(emojis)
        if reply is None or reply.from_user is None:
            await cx.reply(T.HUG_NEED)
            return
        u = reply.from_user
        if u.id == cx.user.id or u.id == cx.bot.id:
            await cx.reply(T.HUG_SELF.format(emoji=emoji))
            return
        await cx.reply(tmpl.format(emoji=emoji, a=mention(cx.user.id, cx.user.full_name), b=mention(u.id, u.full_name)))
    registry.command(key, names, section=S_GAMES, usage="بالرد", description=desc, order=order)(handler)


_gesture("hug", ("حضن", "احضنه", "احضنها"), "حضن لعضو 🤗", T.HUG_TEXT, bank.HUGS, 38)
_gesture("rose", ("وردة", "ورده", "اهديه وردة"), "وردة لعضو 🌹", T.ROSE_TEXT, bank.ROSES, 39)

__all__ = ["zodiac"]

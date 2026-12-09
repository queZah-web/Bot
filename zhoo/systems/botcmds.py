"""التحكم بأوامر البوتات الثانية 🤖 (مثل /game@SomeBot والرسائل عن طريق البوتات).

تيليجرام ما يخلي البوت يشوف رسائل البوتات الثانية بالمجموعات، بس يشوف الأوامر اللي يرسلها الأعضاء إلهم
والرسائل اللي تنرسل «عن طريق» بوت (انلاين). فنمسحها قبل ما البوت الثاني يرد عليها بفائدة.

«مسح اوامر البوت @XBot» ← كل أوامر هذا البوت تنمسح ⋅ «الغاء منع بوت @XBot»
«قفل اوامر البوتات» ← كل أوامر البوتات تنمسح، عدا:
    «سماح بوت @GameBot» (بوت مسموح كله) ⋅ «سماح امر /dice» (أمر مسموح بأي بوت، مثلاً الألعاب بس)
«فتح اوامر البوتات» ⋅ «اوامر البوتات» (الحالة) ⋅ الإدارة (أدمن وفوگ) مستثناة.
"""
from __future__ import annotations

import logging

from telegram import Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.fmt import esc
from zhoo.core.ranks import Rank

S = "locks"
EDIT_RANK = Rank.ADMIN
EXEMPT_RANK = Rank.ADMIN
MAX_ITEMS = 50
log = logging.getLogger(__name__)


async def _list(svc: Services, chat_id: int, key: str) -> list[str]:
    raw = await svc.group_settings.get(chat_id, key)
    return [x for x in raw.split(",") if x]


async def _save(svc: Services, chat_id: int, key: str, items: list[str], by: int) -> None:
    await svc.group_settings.set(chat_id, key, ",".join(items[:MAX_ITEMS]), by)


def target_of(text: str | None, via_bot_username: str | None) -> tuple[str | None, str | None] | None:
    """(اسم البوت، الأمر) للرسالة، أو None إذا مو أمر بوت. الأسماء بحروف صغيرة وبدون @ و/."""
    if via_bot_username:
        return via_bot_username.lower(), None
    if not text or not text.startswith("/") or len(text) < 2 or not text[1].isascii():
        return None
    token = text.split()[0][1:]
    cmd, _, bot = token.partition("@")
    if not cmd:
        return None
    return (bot.lower() or None), cmd.lower()


async def should_delete(svc: Services, chat_id: int, bot_username: str, text: str | None,
                        via: str | None) -> bool:
    t = target_of(text, via)
    if t is None:
        return False
    bot, cmd = t
    if bot == (bot_username or "").lower():
        return False                                    # أوامر زهو نفسها
    if bot is None and cmd in ("start", "help"):
        return False
    if bot and bot in await _list(svc, chat_id, "botcmd_block"):
        return True
    if await svc.group_settings.get(chat_id, "botcmd_lock") != "1":
        return False
    if bot and bot in await _list(svc, chat_id, "botcmd_allow_bots"):
        return False
    if cmd and cmd in await _list(svc, chat_id, "botcmd_allow_cmds"):
        return False
    return True


async def check(context, svc: Services, msg, chat, user) -> bool:
    """يرجع True إذا الرسالة انمسحت."""
    from zhoo.systems import botstate
    if not await botstate.is_active(svc, chat.id):
        return False
    via = msg.via_bot.username if msg.via_bot else None
    if target_of(msg.text, via) is None:
        return False
    if not await should_delete(svc, chat.id, context.bot.username, msg.text, via):
        return False
    if await svc.perms.rank_of(context.bot, chat.id, user.id) >= EXEMPT_RANK:
        return False
    try:
        await msg.delete()
    except TelegramError:
        return False
    await svc.audit.log("guard_botcmd", chat_id=chat.id, actor_id=context.bot.id, target_id=user.id,
                        details={"text": (msg.text or "")[:40]})
    return True


async def on_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """أوامر السلاش (/game@Bot) ما توصل للموجّه العادي، فإلها معالج خاص."""
    msg, chat, user = update.effective_message, update.effective_chat, update.effective_user
    if msg is None or chat is None or user is None or user.is_bot:
        return
    await check(context, get_services(context), msg, chat, user)


def _valid(name: str) -> str | None:
    name = name.lower()
    return name if name and name.isascii() and name.replace("_", "").isalnum() else None


def _clean_name(raw: str) -> str | None:
    words = raw.strip().lstrip("@").split()
    return _valid(words[0]) if words else None


def _clean_cmd(raw: str) -> str | None:
    words = raw.strip().lstrip("/").split()
    return _valid(words[0].split("@")[0]) if words else None


async def _edit_list(cx: CommandContext, key: str, value: str | None, add: bool, done: str, bad: str) -> None:
    if value is None:
        await cx.reply(bad)
        return
    items = await _list(cx.services, cx.chat.id, key)
    if add and value not in items:
        items.append(value)
    elif not add and value in items:
        items.remove(value)
    else:
        await cx.reply(T.BOTCMD_SAME)
        return
    await _save(cx.services, cx.chat.id, key, items, cx.user.id)
    await cx.services.audit.log("setting", chat_id=cx.chat.id, actor_id=cx.user.id,
                                details={"key": key, "value": value, "add": add})
    await cx.reply(done.format(name=esc(value)))


def _cmd(key, names, desc, order, fn, args="text", usage=""):
    registry.command(key, names, section=S, min_rank=EDIT_RANK, args=args, usage=usage, description=desc,
                     order=order)(fn)


async def _block(cx): await _edit_list(cx, "botcmd_block", _clean_name(cx.raw_args), True, T.BOTCMD_BLOCKED, T.BOTCMD_NEED_BOT)       # noqa: E704,E501
async def _unblock(cx): await _edit_list(cx, "botcmd_block", _clean_name(cx.raw_args), False, T.BOTCMD_UNBLOCKED, T.BOTCMD_NEED_BOT)  # noqa: E704,E501
async def _allow_bot(cx): await _edit_list(cx, "botcmd_allow_bots", _clean_name(cx.raw_args), True, T.BOTCMD_ALLOW_BOT, T.BOTCMD_NEED_BOT)  # noqa: E704,E501
async def _unallow_bot(cx): await _edit_list(cx, "botcmd_allow_bots", _clean_name(cx.raw_args), False, T.BOTCMD_UNALLOW, T.BOTCMD_NEED_BOT)  # noqa: E704,E501
async def _allow_cmd(cx): await _edit_list(cx, "botcmd_allow_cmds", _clean_cmd(cx.raw_args), True, T.BOTCMD_ALLOW_CMD, T.BOTCMD_NEED_CMD)  # noqa: E704,E501
async def _unallow_cmd(cx): await _edit_list(cx, "botcmd_allow_cmds", _clean_cmd(cx.raw_args), False, T.BOTCMD_UNALLOW, T.BOTCMD_NEED_CMD)  # noqa: E704,E501


_cmd("botcmd_block", ("مسح اوامر البوت", "مسح أوامر البوت", "منع بوت", "منع اوامر بوت"),
     "كل أوامر هذا البوت تنمسح 🤖🚫", 60, _block, usage="@يوزر البوت")
_cmd("botcmd_unblock", ("الغاء منع بوت", "إلغاء منع بوت", "سماح اوامر البوت"),
     "يرجّع أوامر البوت", 61, _unblock, usage="@يوزر البوت")
_cmd("botcmd_allow_bot", ("سماح بوت", "استثناء بوت"),
     "بوت مسموح حتى لو أوامر البوتات مقفولة", 63, _allow_bot, usage="@يوزر البوت")
_cmd("botcmd_unallow_bot", ("الغاء سماح بوت", "إلغاء سماح بوت"),
     "يشيل البوت من المسموحين", 64, _unallow_bot, usage="@يوزر البوت")
_cmd("botcmd_allow_cmd", ("سماح امر", "سماح أمر"),
     "أمر مسموح بأي بوت (مثلاً ألعاب بس) 🎮", 65, _allow_cmd, usage="/الأمر")
_cmd("botcmd_unallow_cmd", ("الغاء سماح امر", "إلغاء سماح أمر"),
     "يشيل الأمر من المسموحين", 66, _unallow_cmd, usage="/الأمر")


def _toggle(on: bool):
    async def handler(cx: CommandContext) -> None:
        await cx.services.group_settings.set(cx.chat.id, "botcmd_lock", "1" if on else "0", cx.user.id)
        await cx.reply(T.BOTCMD_LOCKED if on else T.BOTCMD_UNLOCKED)
    return handler


_cmd("botcmd_lock", ("قفل اوامر البوتات", "قفل أوامر البوتات", "مسح اوامر البوتات", "مسح كلام البوتات"),
     "كل أوامر البوتات الثانية تنمسح (عدا المسموحة)", 62, _toggle(True), args="none")
_cmd("botcmd_unlock", ("فتح اوامر البوتات", "فتح أوامر البوتات"), "يرجّع أوامر البوتات", 67, _toggle(False), args="none")


@registry.command("botcmd_status", ("اوامر البوتات", "أوامر البوتات", "حالة البوتات"), section=S, min_rank=EDIT_RANK,
                  description="منو المسموح ومنو الممنوع من البوتات", order=68)
async def cmd_status(cx: CommandContext) -> None:
    svc = cx.services

    def fmt(items, prefix):
        return " | ".join(f"<code>{prefix}{esc(x)}</code>" for x in items) or T.NONE_VALUE
    await cx.reply(T.BOTCMD_STATUS.format(
        lock="✅" if await svc.group_settings.get(cx.chat.id, "botcmd_lock") == "1" else "▫️",
        blocked=fmt(await _list(svc, cx.chat.id, "botcmd_block"), "@"),
        bots=fmt(await _list(svc, cx.chat.id, "botcmd_allow_bots"), "@"),
        cmds=fmt(await _list(svc, cx.chat.id, "botcmd_allow_cmds"), "/")))

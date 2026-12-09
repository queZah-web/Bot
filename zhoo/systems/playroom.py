"""ألعاب الأزرار الجماعية: روليت 🔫 ⋅ حجرة ورقة مقص ✊ ⋅ اكس او ❌⭕ ⋅ نكتة 😂

callback:
  ru:<j|s>:<الغرفة>                      روليت: انضمام / بدء
  rp:z:<الايدي>:<r|p|s>                  حجرة ضد زهو
  rp:d:<التحدي>:<r|p|s>                  حجرة بين عضوين
  xo:<اللعبة>:<0-8>                      اكس او
"""
from __future__ import annotations

import asyncio
import logging
import random
import secrets
import time
from dataclasses import dataclass, field

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, Message
from telegram.error import BadRequest, TelegramError

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services, get_services
from zhoo.core.fmt import mention
from zhoo.core.ranks import Rank
from zhoo.data import fun_bank as F

log = logging.getLogger(__name__)
S = "games"
RU_MIN, RU_MAX = 2, 20
RU_LOBBY = 120               # ثواني قبل ما تبدأ لحالها (أو تنلغي)
RU_STEP = 2.5
RU_PRIZE_EACH = 40           # جائزة الفائز = 40 × عدد اللاعبين
RPS_PRIZE = 10
XO_PRIZE = 30
_MAX_STATE = 2000


async def _reward(svc: Services, chat_id: int, user_id: int, amount: int, ref: str) -> int:
    from zhoo.systems import economy
    if amount > 0 and chat_id < 0 and await economy.enabled(svc, chat_id):
        await svc.economy.change(chat_id, user_id, amount, "game", ref)
        return amount
    return 0


async def _edit(msg: Message, text: str, kb=None) -> None:
    try:
        await msg.edit_text(text, reply_markup=kb)
    except BadRequest:
        pass


# ── الروليت ─────────────────────────────────────────
@dataclass
class Room:
    id: str
    starter: int
    players: list[tuple[int, str]] = field(default_factory=list)
    started: bool = False
    created: float = field(default_factory=time.monotonic)


_rooms: dict[int, Room] = {}


def _room_view(r: Room) -> tuple[str, InlineKeyboardMarkup]:
    names = "\n".join(f"{i}. {mention(uid, name)}" for i, (uid, name) in enumerate(r.players, 1))
    text = T.RU_LOBBY.format(players=names, n=len(r.players), max=RU_MAX, min=RU_MIN)
    kb = InlineKeyboardMarkup([[Btn(T.RU_BTN_JOIN.format(n=len(r.players)), callback_data=f"ru:j:{r.id}"),
                                Btn(T.RU_BTN_START, callback_data=f"ru:s:{r.id}")]])
    return text, kb


@registry.command("roulette", ("روليت", "الروليت", "روليت روسي"), section=S,
                  description="روليت جماعي: انضموا بالزر، وآخر واحد يبقى يفوز 🔫", order=60)
async def cmd_roulette(cx: CommandContext) -> None:
    current = _rooms.get(cx.chat.id)
    if current is not None and (current.started or time.monotonic() - current.created < RU_LOBBY + 30):
        await cx.reply(T.RU_RUNNING)
        return
    room = Room(secrets.token_hex(3), cx.user.id, [(cx.user.id, cx.user.full_name)])
    _rooms[cx.chat.id] = room
    text, kb = _room_view(room)
    await cx.reply(text, reply_markup=kb)
    jq = getattr(cx.context, "job_queue", None)
    if jq is not None:
        jq.run_once(_lobby_timeout, RU_LOBBY, data=(cx.chat.id, room.id))


async def _lobby_timeout(context) -> None:
    chat_id, rid = context.job.data
    room = _rooms.get(chat_id)
    if room is None or room.id != rid or room.started:
        return
    if len(room.players) >= RU_MIN:
        await _start_room(context.bot, get_services(context), chat_id, room)
    else:
        _rooms.pop(chat_id, None)
        try:
            await context.bot.send_message(chat_id, T.RU_CANCELLED)
        except TelegramError:
            pass


async def _start_room(bot, svc: Services, chat_id: int, room: Room) -> asyncio.Task:
    room.started = True
    return asyncio.get_running_loop().create_task(_run_room(bot, svc, chat_id, room))


async def _run_room(bot, svc: Services, chat_id: int, room: Room) -> None:
    alive = room.players[:]
    random.shuffle(alive)
    try:
        await bot.send_message(chat_id, T.RU_STARTED.format(n=len(alive)))
        while len(alive) > 1:
            await asyncio.sleep(RU_STEP)
            out = alive.pop(random.randrange(len(alive)))
            await bot.send_message(chat_id, random.choice(T.RU_BANG).format(who=mention(*out), left=len(alive)))
        await asyncio.sleep(RU_STEP)
        uid, name = alive[0]
        prize = await _reward(svc, chat_id, uid, RU_PRIZE_EACH * len(room.players), "roulette")
        await bot.send_message(chat_id, T.RU_WIN.format(who=mention(uid, name), n=len(room.players),
                                                        prize=T.RU_PRIZE.format(n=prize) if prize else ""))
    except TelegramError as e:
        log.info("الروليت توقف: %s", e)
    finally:
        if _rooms.get(chat_id) is room:
            _rooms.pop(chat_id, None)


async def on_roulette_button(q, msg: Message, svc: Services, bot, action: str, rid: str) -> None:
    chat_id, user = msg.chat.id, q.from_user
    room = _rooms.get(chat_id)
    if room is None or room.id != rid or room.started:
        await q.answer(T.RU_OVER, show_alert=True)
        return
    if action == "j":
        if any(uid == user.id for uid, _ in room.players):
            await q.answer(T.RU_ALREADY)
            return
        if len(room.players) >= RU_MAX:
            await q.answer(T.RU_FULL, show_alert=True)
            return
        room.players.append((user.id, user.full_name))
        await q.answer(T.RU_JOINED)
        await _edit(msg, *_room_view(room))
    elif action == "s":
        rank = await svc.perms.rank_of(bot, chat_id, user.id)
        if user.id != room.starter and rank < Rank.ADMIN:
            await q.answer(T.RU_ONLY_STARTER, show_alert=True)
            return
        if len(room.players) < RU_MIN:
            await q.answer(T.RU_NEED_MORE.format(n=RU_MIN), show_alert=True)
            return
        await q.answer("🔫")
        await _edit(msg, _room_view(room)[0])
        await _start_room(bot, svc, chat_id, room)
    else:
        await q.answer()


# ── حجرة ورقة مقص ───────────────────────────────────
RPS = {"r": "✊ حجرة", "p": "✋ ورقة", "s": "✌️ مقص"}
BEATS = {"r": "s", "p": "r", "s": "p"}
_duels: dict[str, dict] = {}


def rps_winner(a: str, b: str) -> int:
    """1 = الأول فاز ⋅ 2 = الثاني فاز ⋅ 0 = تعادل"""
    if a == b:
        return 0
    return 1 if BEATS[a] == b else 2


def _rps_kb(prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[Btn(label, callback_data=f"{prefix}:{k}") for k, label in RPS.items()]])


@registry.command("rps", ("حجرة ورقة مقص", "حجره ورقه مقص", "حجرة", "حجره", "ح و م"), section=S,
                  description="حجرة ورقة مقص ضد زهو، أو تحدى عضو بالرد ✊✋✌️", order=61)
async def cmd_rps(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    other = reply.from_user if reply is not None and reply.sender_chat is None else None
    if other is None or other.is_bot or other.id == cx.user.id:
        await cx.reply(T.RPS_VS_ZHOO.format(who=mention(cx.user.id, cx.user.full_name)),
                       reply_markup=_rps_kb(f"rp:z:{cx.user.id}"))
        return
    did = secrets.token_hex(3)
    if len(_duels) > _MAX_STATE:
        _duels.clear()
    _duels[did] = {"a": (cx.user.id, cx.user.full_name), "b": (other.id, other.full_name), "c": {}}
    await cx.reply(T.RPS_DUEL.format(a=mention(cx.user.id, cx.user.full_name), b=mention(other.id, other.full_name)),
                   reply_markup=_rps_kb(f"rp:d:{did}"))


async def on_rps_button(q, msg: Message, svc: Services, mode: str, key: str, choice: str) -> None:
    if choice not in RPS:
        await q.answer()
        return
    user = q.from_user
    if mode == "z":
        if not key.isdigit() or int(key) != user.id:
            await q.answer(T.RPS_NOT_YOURS, show_alert=True)
            return
        zhoo = random.choice(list(RPS))
        result = rps_winner(choice, zhoo)
        prize = await _reward(svc, msg.chat.id, user.id, RPS_PRIZE, "rps") if result == 1 else 0
        verdict = {1: T.RPS_YOU_WIN, 2: T.RPS_ZHOO_WIN, 0: T.RPS_DRAW}[result]
        await q.answer()
        await _edit(msg, T.RPS_RESULT_ZHOO.format(who=mention(user.id, user.full_name), you=RPS[choice],
                                                  zhoo=RPS[zhoo], verdict=verdict,
                                                  prize=T.RPS_PRIZE.format(n=prize) if prize else ""))
        return
    duel = _duels.get(key)
    if duel is None:
        await q.answer(T.RPS_OVER, show_alert=True)
        return
    side = "a" if user.id == duel["a"][0] else "b" if user.id == duel["b"][0] else None
    if side is None:
        await q.answer(T.RPS_NOT_YOURS, show_alert=True)
        return
    if side in duel["c"]:
        await q.answer(T.RPS_ALREADY)
        return
    duel["c"][side] = choice
    await q.answer(T.RPS_PICKED.format(choice=RPS[choice]))
    if len(duel["c"]) < 2:
        return
    _duels.pop(key, None)
    a, b = duel["a"], duel["b"]
    result = rps_winner(duel["c"]["a"], duel["c"]["b"])
    if result:
        winner = a if result == 1 else b
        prize = await _reward(svc, msg.chat.id, winner[0], RPS_PRIZE, "rps")
        verdict = T.RPS_DUEL_WIN.format(who=mention(*winner), prize=T.RPS_PRIZE.format(n=prize) if prize else "")
    else:
        verdict = T.RPS_DRAW
    await _edit(msg, T.RPS_RESULT_DUEL.format(a=mention(*a), b=mention(*b), ca=RPS[duel["c"]["a"]],
                                              cb=RPS[duel["c"]["b"]], verdict=verdict))


# ── اكس او ──────────────────────────────────────────
LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
CELL = {"X": "❌", "O": "⭕", "": "▫️"}
_xo: dict[str, dict] = {}


def xo_winner(board: list[str]) -> str | None:
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return "draw" if all(board) else None


def zhoo_move(board: list[str]) -> int:
    """زهو تلعب O: تفوز إذا تگدر، تسد إذا لازم، وبعدين الوسط، الزوايا، الباقي."""
    empty = [i for i in range(9) if not board[i]]
    for mark in ("O", "X"):
        for i in empty:
            trial = board[:]
            trial[i] = mark
            if xo_winner(trial) == mark:
                return i
    if 4 in empty:
        return 4
    corners = [i for i in (0, 2, 6, 8) if i in empty]
    return random.choice(corners or empty)


def _xo_view(gid: str, g: dict, status: str, final: bool = False) -> tuple[str, InlineKeyboardMarkup]:
    rows = [[Btn(CELL[g["board"][r * 3 + c]], callback_data=f"xo:{gid}:{'-' if final else r * 3 + c}")
             for c in range(3)] for r in range(3)]
    x_name = mention(*g["x"])
    o_name = mention(*g["o"]) if g["o"][0] else T.XO_ZHOO
    return T.XO_TEXT.format(x=x_name, o=o_name, status=status), InlineKeyboardMarkup(rows)


def _turn_text(g: dict) -> str:
    who = g["x"] if g["turn"] == "X" else g["o"]
    return T.XO_TURN.format(mark=CELL[g["turn"]], who=mention(*who) if who[0] else T.XO_ZHOO)


@registry.command("xo", ("اكس او", "إكس أو", "xo", "اكس أو", "لعبة اكس او"), section=S,
                  description="اكس او بالأزرار: ضد زهو، أو تحدى عضو بالرد ❌⭕", order=62)
async def cmd_xo(cx: CommandContext) -> None:
    reply = cx.message.reply_to_message
    other = reply.from_user if reply is not None and reply.sender_chat is None else None
    vs_zhoo = other is None or other.is_bot or other.id == cx.user.id
    gid = secrets.token_hex(3)
    if len(_xo) > _MAX_STATE:
        _xo.clear()
    g = {"x": (cx.user.id, cx.user.full_name), "o": (0, "") if vs_zhoo else (other.id, other.full_name),
         "board": [""] * 9, "turn": "X"}
    _xo[gid] = g
    text, kb = _xo_view(gid, g, _turn_text(g))
    await cx.reply(text, reply_markup=kb)


async def on_xo_button(q, msg: Message, svc: Services, gid: str, cell: str) -> None:
    g = _xo.get(gid)
    if g is None or not cell.isdigit():
        await q.answer(T.XO_OVER if g is None else None)
        return
    uid = q.from_user.id
    player = g["x"] if g["turn"] == "X" else g["o"]
    if uid not in (g["x"][0], g["o"][0]):
        await q.answer(T.XO_NOT_YOURS, show_alert=True)
        return
    if uid != player[0]:
        await q.answer(T.XO_WAIT)
        return
    i = int(cell)
    if not 0 <= i <= 8 or g["board"][i]:
        await q.answer(T.XO_TAKEN)
        return
    g["board"][i] = g["turn"]
    g["turn"] = "O" if g["turn"] == "X" else "X"
    result = xo_winner(g["board"])
    if result is None and g["o"][0] == 0:            # دور زهو
        g["board"][zhoo_move(g["board"])] = "O"
        g["turn"] = "X"
        result = xo_winner(g["board"])
    await q.answer()
    if result is None:
        await _edit(msg, *_xo_view(gid, g, _turn_text(g)))
        return
    _xo.pop(gid, None)
    if result == "draw":
        status = T.XO_DRAW
    else:
        winner = g["x"] if result == "X" else g["o"]
        if winner[0] == 0:
            status = T.XO_ZHOO_WINS
        else:
            prize = await _reward(svc, msg.chat.id, winner[0], XO_PRIZE, "xo")
            status = T.XO_WIN.format(who=mention(*winner), prize=T.RPS_PRIZE.format(n=prize) if prize else "")
    await _edit(msg, *_xo_view(gid, g, status, final=True))


# ── نكتة ────────────────────────────────────────────
_last_joke: dict[int, int] = {}


@registry.command("joke", ("نكتة", "نكته", "نكت", "ضحكني", "ضحكيني"), section=S, where="any",
                  description="نكتة نظيفة تضحك 😂", order=63)
async def cmd_joke(cx: CommandContext) -> None:
    choices = [i for i in range(len(F.JOKES)) if i != _last_joke.get(cx.chat.id)]
    i = random.choice(choices)
    _last_joke[cx.chat.id] = i
    await cx.reply(f"{T.JOKE_TITLE}\n{T.LINE}\n{F.JOKES[i]}")

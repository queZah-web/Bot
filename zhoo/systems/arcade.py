"""المشنقة 🪢 ⋅ سباق الخيل 🏇 ⋅ الوظائف 💼

callback:
  hg:<اللعبة>:<رقم الحرف>            المشنقة
  hr:<السباق>:<رقم الحصان|s>         سباق الخيل: اختيار حصان / بدء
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
from zhoo.core.fmt import duration, mention
from zhoo.core.ranks import Rank
from zhoo.data import arcade_bank as A
from zhoo.database.db import now
from zhoo.repositories.economy import InsufficientFunds
from zhoo.systems import economy
from zhoo.systems.playroom import _edit, _reward

log = logging.getLogger(__name__)
S, S_ECO = "games", "economy"
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

# ── المشنقة ─────────────────────────────────────────
HG_LIVES = 6
HG_PRIZE = 40
HG_STALE = 15 * 60


@dataclass
class Hangman:
    id: str
    word: str
    category: str
    guessed: set[str] = field(default_factory=set)
    wrong: int = 0
    helpers: dict[int, tuple[str, int]] = field(default_factory=dict)   # الايدي ← (الاسم، الحروف الصح)
    created: float = field(default_factory=time.monotonic)
    done: bool = False


_hangmen: dict[int, Hangman] = {}


def word_letters(word: str) -> set[str]:
    return {c for c in word.translate(A.NORMAL) if c != " "}


def masked(g: Hangman) -> str:
    out = []
    for c in g.word:
        if c == " ":
            out.append("   ")
        else:
            out.append(c if c.translate(A.NORMAL) in g.guessed or g.done else "＿")
    return " ".join(out)


def _hg_view(g: Hangman, status: str = "") -> tuple[str, InlineKeyboardMarkup | None]:
    lives = "🌸" * (HG_LIVES - g.wrong) + "🥀" * g.wrong
    used = " ".join(sorted(g.guessed - word_letters(g.word))) or "—"
    text = T.HG_BOARD.format(category=g.category, word=masked(g), lives=lives, used=used, status=status)
    if g.done:
        return text, None
    left = [(i, c) for i, c in enumerate(A.LETTERS) if c not in g.guessed]
    rows = [[Btn(c, callback_data=f"hg:{g.id}:{i}") for i, c in left[k:k + 7]] for k in range(0, len(left), 7)]
    return text, InlineKeyboardMarkup(rows)


@registry.command("hangman", ("المشنقة", "مشنقة", "المشنقه", "مشنقه"), section=S,
                  description="خمّنوا الكلمة حرف حرف قبل ما تخلص القلوب 🪢", order=63)
async def cmd_hangman(cx: CommandContext) -> None:
    cur = _hangmen.get(cx.chat.id)
    if cur is not None and not cur.done and time.monotonic() - cur.created < HG_STALE:
        await cx.reply(T.HG_RUNNING)
        return
    category = random.choice(list(A.HANGMAN))
    g = Hangman(secrets.token_hex(3), random.choice(A.HANGMAN[category]), category)
    _hangmen[cx.chat.id] = g
    text, kb = _hg_view(g)
    from zhoo.systems import space
    key, render = _hg_art(g)
    await space._send_card(cx.bot, cx.services, cx.chat.id, key, render, text, kb, cx.message.message_id)


def _hg_art(g: Hangman):
    """صورة الوردة حسب الأوراق الباقية (ومحفوظة: كل مرحلة ترتسم مرة وحدة بس)."""
    from zhoo.core import space_art
    won = g.done and g.wrong < HG_LIVES
    left = HG_LIVES - g.wrong
    return ("hgw" if won else f"hg{left}"), (lambda: space_art.flower_png(left, HG_LIVES, won))


async def on_hangman_button(q, msg: Message, svc: Services, gid: str, idx: str) -> None:
    g = _hangmen.get(msg.chat.id)
    if g is None or g.id != gid or g.done or not idx.isdigit() or int(idx) >= len(A.LETTERS):
        await q.answer(T.HG_OVER, show_alert=True)
        return
    letter, user = A.LETTERS[int(idx)], q.from_user
    if letter in g.guessed:
        await q.answer(T.HG_USED)
        return
    g.guessed.add(letter)
    letters = word_letters(g.word)
    if letter in letters:
        name, n = g.helpers.get(user.id, (user.full_name, 0))
        g.helpers[user.id] = (name, n + 1)
        await q.answer(T.HG_YES)
    else:
        g.wrong += 1
        await q.answer(T.HG_NO)
    if letters <= g.guessed:
        g.done = True
        prize = await _reward(svc, msg.chat.id, user.id, HG_PRIZE, "hangman")
        best = sorted(g.helpers.items(), key=lambda kv: -kv[1][1])[:3]
        helpers = " ⋅ ".join(f"{mention(uid, nm)} ({n})" for uid, (nm, n) in best)
        status = T.HG_WIN.format(who=mention(user.id, user.full_name), helpers=helpers,
                                 prize=T.RU_PRIZE.format(n=prize) if prize else "")
    elif g.wrong >= HG_LIVES:
        g.done = True
        status = T.HG_LOSE
    else:
        status = ""
    if g.done and _hangmen.get(msg.chat.id) is g:
        _hangmen.pop(msg.chat.id, None)
    text, kb = _hg_view(g, status)
    if getattr(msg, "photo", None) and letter in letters and not g.done:
        try:                                                  # الصورة نفسها: نبدّل الكلام بس
            await msg.edit_caption(caption=text, reply_markup=kb)
        except BadRequest:
            pass
        return
    from zhoo.systems import space
    key, render = _hg_art(g)
    await space._edit_card(svc, msg, key, render, text, kb)


# ── سباق الخيل ──────────────────────────────────────
RACE_MIN, RACE_MAX = 2, 20
RACE_BET_MAX = 50_000
RACE_LOBBY = 90
RACE_TRACK = 14
RACE_STEP = 1.6
RACE_FREE_PRIZE = 25


@dataclass
class Race:
    id: str
    starter: int
    bet: int
    picks: dict[int, tuple[str, int]] = field(default_factory=dict)     # الايدي ← (الاسم، الحصان)
    started: bool = False
    created: float = field(default_factory=time.monotonic)


_races: dict[int, Race] = {}


def _race_lobby(r: Race) -> tuple[str, InlineKeyboardMarkup]:
    lines = []
    for h, (emoji, name) in enumerate(A.HORSES):
        riders = [mention(uid, nm) for uid, (nm, pick) in r.picks.items() if pick == h]
        lines.append(f"{emoji} <b>{name}</b>: " + ("، ".join(riders) if riders else "—"))
    bet = T.RACE_BET.format(bet=f"{r.bet:,}") if r.bet else T.RACE_FREE
    text = T.RACE_LOBBY.format(horses="\n".join(lines), bet=bet, n=len(r.picks), min=RACE_MIN)
    kb = [[Btn(f"{e} {n}", callback_data=f"hr:{r.id}:{h}")] for h, (e, n) in enumerate(A.HORSES)]
    kb.append([Btn(T.RACE_BTN_START, callback_data=f"hr:{r.id}:s")])
    return text, InlineKeyboardMarkup(kb)


def _track(pos: list[int]) -> str:
    rows = []
    for h, (emoji, name) in enumerate(A.HORSES):
        p = min(pos[h], RACE_TRACK)
        rows.append("🏁" + "·" * (RACE_TRACK - p) + "🏇" + "·" * p + f" {emoji} {name}")
    return "\n".join(rows)


def run_race(rng: random.Random) -> list[list[int]]:
    """كل مراحل السباق لحد ما يوصل حصان واحد أو أكثر."""
    pos, frames = [0] * len(A.HORSES), []
    while max(pos) < RACE_TRACK:
        pos = [p + rng.choice((1, 1, 2, 2, 3)) for p in pos]
        frames.append(pos[:])
    return frames


@registry.command("horse_race", ("سباق", "سباق الخيل", "سباق خيل"), section=S, args="text", usage="المبلغ (اختياري)",
                  description="سباق خيل جماعي: كل واحد يختار حصان، واللي حصانه يفوز ياخذ الفلوس 🏇", order=64)
async def cmd_race(cx: CommandContext) -> None:
    cur = _races.get(cx.chat.id)
    if cur is not None and (cur.started or time.monotonic() - cur.created < RACE_LOBBY + 30):
        await cx.reply(T.RACE_RUNNING)
        return
    raw = cx.raw_args.strip().translate(_DIGITS).replace(",", "")
    bet = int(raw) if raw.isdigit() else 0
    if raw and (not raw.isdigit() or not 0 <= bet <= RACE_BET_MAX):
        await cx.reply(T.RACE_BAD_BET.format(max=f"{RACE_BET_MAX:,}"))
        return
    if bet and not await economy.enabled(cx.services, cx.chat.id):
        await cx.reply(T.ECONOMY_OFF)
        return
    race = Race(secrets.token_hex(3), cx.user.id, bet)
    _races[cx.chat.id] = race
    text, kb = _race_lobby(race)
    await cx.reply(text, reply_markup=kb)
    jq = getattr(cx.context, "job_queue", None)
    if jq is not None:
        jq.run_once(_race_timeout, RACE_LOBBY, data=(cx.chat.id, race.id))


async def _race_timeout(context) -> None:
    chat_id, rid = context.job.data
    race = _races.get(chat_id)
    if race is None or race.id != rid or race.started:
        return
    if len(race.picks) >= RACE_MIN:
        race.started = True
        await _run_race(context.bot, get_services(context), chat_id, race, None)
    else:
        _races.pop(chat_id, None)
        try:
            await context.bot.send_message(chat_id, T.RACE_CANCELLED)
        except TelegramError:
            pass


async def collect_bets(svc: Services, chat_id: int, race: Race) -> tuple[dict, list[int]]:
    """يخصم الرهان من كل واحد بمعاملة وحدة. اللي ما عنده يطلع من السباق."""
    if not race.bet:
        return dict(race.picks), []
    paid, out = {}, []
    async with svc.db.transaction() as conn:
        for uid, pick in race.picks.items():
            try:
                await svc.economy.change_in(conn, chat_id, uid, -race.bet, "race_bet", race.id)
                paid[uid] = pick
            except InsufficientFunds:
                out.append(uid)
    return paid, out


async def _refund(svc: Services, chat_id: int, race: Race, uids) -> None:
    if race.bet:
        async with svc.db.transaction() as conn:
            for uid in uids:
                await svc.economy.change_in(conn, chat_id, uid, race.bet, "race_refund", race.id)


async def _run_race(bot, svc: Services, chat_id: int, race: Race, msg: Message | None) -> None:
    try:
        paid, out = await collect_bets(svc, chat_id, race)
        if out:
            await bot.send_message(chat_id, T.RACE_NO_CASH.format(
                who="، ".join(mention(u, race.picks[u][0]) for u in out), bet=f"{race.bet:,}"))
        if len(paid) < RACE_MIN:
            await _refund(svc, chat_id, race, paid)
            await bot.send_message(chat_id, T.RACE_CANCELLED)
            return
        frames = run_race(random.Random())
        board = await bot.send_message(chat_id, T.RACE_TRACK.format(track=_track([0] * len(A.HORSES))))
        for pos in frames:
            await asyncio.sleep(RACE_STEP)
            try:
                await bot.edit_message_text(T.RACE_TRACK.format(track=_track(pos)), chat_id=chat_id,
                                            message_id=board.message_id)
            except BadRequest:
                pass
        last = frames[-1]
        top = max(last)
        winner = random.choice([h for h, p in enumerate(last) if p == top])
        await _finish_race(bot, svc, chat_id, race, paid, winner)
    except TelegramError as e:
        log.info("السباق توقف: %s", e)
    finally:
        if _races.get(chat_id) is race:
            _races.pop(chat_id, None)


async def _finish_race(bot, svc: Services, chat_id: int, race: Race, paid: dict, winner: int) -> None:
    emoji, name = A.HORSES[winner]
    winners = [uid for uid, (_, pick) in paid.items() if pick == winner]
    if race.bet:
        pot = race.bet * len(paid)
        if not winners:
            await _refund(svc, chat_id, race, paid)
            await bot.send_message(chat_id, T.RACE_NOBODY.format(horse=f"{emoji} {name}"))
            return
        share, extra = divmod(pot, len(winners))
        async with svc.db.transaction() as conn:
            for i, uid in enumerate(winners):
                await svc.economy.change_in(conn, chat_id, uid, share + (extra if i == 0 else 0), "race_win", race.id)
        prize = T.RACE_SHARE.format(each=f"{share:,}", pot=f"{pot:,}")
    else:
        got = 0
        for uid in winners:
            got = await _reward(svc, chat_id, uid, RACE_FREE_PRIZE, "race")
        prize = T.RU_PRIZE.format(n=got) if got else ""
    who = "، ".join(mention(uid, paid[uid][0]) for uid in winners) or T.RACE_NONE
    await bot.send_message(chat_id, T.RACE_WIN.format(horse=f"{emoji} {name}", who=who, prize=prize))


async def on_race_button(q, msg: Message, svc: Services, bot, rid: str, action: str) -> None:
    chat_id, user = msg.chat.id, q.from_user
    race = _races.get(chat_id)
    if race is None or race.id != rid or race.started:
        await q.answer(T.RU_OVER, show_alert=True)
        return
    if action == "s":
        rank = await svc.perms.rank_of(bot, chat_id, user.id)
        if user.id != race.starter and rank < Rank.ADMIN:
            await q.answer(T.RU_ONLY_STARTER, show_alert=True)
            return
        if len(race.picks) < RACE_MIN:
            await q.answer(T.RU_NEED_MORE.format(n=RACE_MIN), show_alert=True)
            return
        race.started = True
        await q.answer("🏇")
        await _edit(msg, _race_lobby(race)[0])
        asyncio.get_running_loop().create_task(_run_race(bot, svc, chat_id, race, msg))
        return
    if not action.isdigit() or int(action) >= len(A.HORSES):
        await q.answer()
        return
    if user.id not in race.picks and len(race.picks) >= RACE_MAX:
        await q.answer(T.RU_FULL, show_alert=True)
        return
    if race.bet and (await svc.economy.wallet(chat_id, user.id))["balance"] < race.bet:
        await q.answer(T.RACE_NEED_CASH.format(bet=f"{race.bet:,}"), show_alert=True)
        return
    race.picks[user.id] = (user.full_name, int(action))
    await q.answer(T.RACE_PICKED.format(horse=" ".join(A.HORSES[int(action)])))
    await _edit(msg, *_race_lobby(race))


# ── الوظائف ─────────────────────────────────────────
WORK_COOLDOWN = 3600
JOB_MAP = {j[0]: j for j in A.JOBS}


def find_job(raw: str):
    raw = raw.strip()
    for j in A.JOBS:
        if raw == j[1] or raw.replace("ّ", "") == j[1].replace("ّ", ""):
            return j
    key = A.JOB_ALIASES.get(raw)
    return JOB_MAP.get(key) if key else None


def salary_bonus(works: int) -> int:
    """زيادة الخبرة: 1% لكل 10 مرات دوام، لحد 50%."""
    return min(50, works // 10)


async def _job_row(svc: Services, user_id: int):
    return await svc.db.fetchone("SELECT * FROM jobs WHERE user_id = ?", (user_id,))


def _jobs_list(works: int, current: str | None) -> str:
    lines = []
    for key, name, emoji, lo, hi, need in A.JOBS:
        mark = "✅" if key == current else ("🔓" if works >= need else "🔒")
        req = "" if works >= need else T.JOB_NEED.format(n=need)
        lines.append(f"{mark} {emoji} <b>{name}</b> ⋅ {lo:,}–{hi:,} 🌸{req}")
    return "\n".join(lines)


@registry.command("jobs", ("الوظائف", "الوظايف", "الشغل"), section=S_ECO, description="قائمة الوظائف ورواتبها 💼",
                  where="any", order=60)
async def cmd_jobs(cx: CommandContext) -> None:
    row = await _job_row(cx.services, cx.user.id)
    await cx.reply(T.JOBS_LIST.format(jobs=_jobs_list(row["works"] if row else 0, row["job"] if row else None)))


@registry.command("job_take", ("وظيفة", "وظيفه", "توظف", "توظيف"), section=S_ECO, args="text", usage="اسم الوظيفة",
                  description="تختار وظيفتك", where="any", order=61)
async def cmd_job_take(cx: CommandContext) -> None:
    if cx.chat.id < 0 and not await economy._guard(cx):
        return
    job = find_job(cx.raw_args)
    if job is None:
        await cx.reply(T.JOB_UNKNOWN)
        return
    row = await _job_row(cx.services, cx.user.id)
    works = row["works"] if row else 0
    key, name, emoji, lo, hi, need = job
    if works < need:
        await cx.reply(T.JOB_LOCKED.format(job=f"{emoji} {name}", need=need, works=works))
        return
    await cx.services.db.execute(
        "INSERT INTO jobs (user_id, job, works, earned, updated_at) VALUES (?, ?, 0, 0, ?) "
        "ON CONFLICT (user_id) DO UPDATE SET job = excluded.job, updated_at = excluded.updated_at",
        (cx.user.id, key, now()))
    await cx.reply(T.JOB_TAKEN.format(who=mention(cx.user.id, cx.user.full_name), job=f"{emoji} {name}",
                                      lo=f"{lo:,}", hi=f"{hi:,}"))


@registry.command("work", ("اشتغل", "دوام", "اعمل", "داوم"), section=S_ECO,
                  description="تداوم بوظيفتك وتاخذ راتب (كل ساعة) 💼", order=62)
async def cmd_work(cx: CommandContext) -> None:
    from zhoo.systems import bank
    if not await economy._guard(cx):
        return
    svc = cx.services
    row = await _job_row(svc, cx.user.id)
    if row is None or row["job"] not in JOB_MAP:
        await cx.reply(T.WORK_NO_JOB)
        return
    left = await bank.wait_left(svc, cx.chat.id, cx.user.id, "work")
    if left:
        from zhoo.systems import perks
        await cx.reply(T.WORK_WAIT.format(left=duration(left)),
                       reply_markup=await perks.skip_markup(svc, "work", cx.user.id, left))
        return
    key, name, emoji, lo, hi, _ = JOB_MAP[row["job"]]
    bonus = salary_bonus(row["works"])
    pay = random.randint(lo, hi) * (100 + bonus) // 100
    await bank.set_wait(svc, cx.chat.id, cx.user.id, "work", WORK_COOLDOWN)
    balance = await svc.economy.change(cx.chat.id, cx.user.id, pay, "work", key)
    works = row["works"] + 1
    await svc.db.execute("UPDATE jobs SET works = ?, earned = earned + ?, updated_at = ? WHERE user_id = ?",
                         (works, pay, now(), cx.user.id))
    unlocked = [f"{e} {n}" for _, n, e, _, _, need in A.JOBS if need == works]
    await cx.reply(T.WORK_DONE.format(
        who=mention(cx.user.id, cx.user.full_name), job=f"{emoji} {name}", pay=f"{pay:,}", bonus=bonus,
        cash=f"{balance:,}", works=works,
        unlocked=T.WORK_UNLOCKED.format(jobs="، ".join(unlocked)) if unlocked else ""))


@registry.command("my_job", ("وظيفتي", "شغلي"), section=S_ECO, description="وظيفتك وراتبك وخبرتك", where="any", order=63)
async def cmd_my_job(cx: CommandContext) -> None:
    row = await _job_row(cx.services, cx.user.id)
    if row is None or row["job"] not in JOB_MAP:
        await cx.reply(T.WORK_NO_JOB)
        return
    key, name, emoji, lo, hi, _ = JOB_MAP[row["job"]]
    nxt = next((j for j in A.JOBS if j[5] > row["works"]), None)
    await cx.reply(T.MY_JOB.format(
        who=mention(cx.user.id, cx.user.full_name), job=f"{emoji} {name}", lo=f"{lo:,}", hi=f"{hi:,}",
        works=row["works"], bonus=salary_bonus(row["works"]), earned=f"{row['earned']:,}",
        next=T.MY_JOB_NEXT.format(job=f"{nxt[2]} {nxt[1]}", n=nxt[5] - row["works"]) if nxt else T.MY_JOB_TOP))

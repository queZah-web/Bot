"""الروليت، حجرة ورقة مقص (ضد زهو وتحدي)، اكس او (ضد عضو وضد زهو)، والنكت."""
from types import SimpleNamespace

import pytest
from telegram import User

from zhoo.systems import playroom as P
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401


async def _setup(env):
    await env[0].groups.upsert(GROUP, "g", None)
    P._rooms.clear()
    P._duels.clear()
    P._xo.clear()


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


def _q(user, alerts):
    async def answer(text=None, show_alert=False):
        alerts.append(text)
    return SimpleNamespace(from_user=User(user, f"U{user}", False), answer=answer)


def _msg(edits):
    async def edit_text(text, reply_markup=None):
        edits.append((text, reply_markup))
    return SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text, message_id=5)


def _data(kb):
    return [b.callback_data for row in kb.inline_keyboard for b in row]


# ── الروليت ──
async def test_roulette_full_game(env, monkeypatch):
    svc, bot, _ = env
    await _setup(env)

    async def no_sleep(_):
        return None
    monkeypatch.setattr(P.asyncio, "sleep", no_sleep)
    out = await _say(env, ALI, "روليت")
    assert "الروليت" in out
    rid = P._rooms[GROUP].id
    alerts, edits = [], []
    msg = _msg(edits)
    await P.on_roulette_button(_q(ALI, alerts), msg, svc, bot, "s", rid)
    assert "2 لاعبين" in alerts[-1]                                    # لحاله ما يبدي
    await P.on_roulette_button(_q(SARA, alerts), msg, svc, bot, "j", rid)
    await P.on_roulette_button(_q(SARA, alerts), msg, svc, bot, "j", rid)
    assert "أصلاً" in alerts[-1]
    await P.on_roulette_button(_q(SARA, alerts), msg, svc, bot, "s", rid)
    assert "بس اللي فتح" in alerts[-1]
    await P.on_roulette_button(_q(CREATOR, alerts), msg, svc, bot, "j", rid)
    bot.sent.clear()
    task = await P._start_room(bot, svc, GROUP, P._rooms[GROUP])
    await task
    assert any("الـفَـائِـز" in (t or "") for t in bot.sent)
    assert sum("💥" in (t or "") or "🔫 الطلقة" in (t or "") or "💨" in (t or "") for t in bot.sent) == 2
    assert GROUP not in P._rooms
    winner_cash = [(await svc.economy.wallet(GROUP, u))["balance"] for u in (ALI, SARA, CREATOR)]
    assert sorted(winner_cash) == [0, 0, 120]                          # 40 × 3


# ── حجرة ورقة مقص ──
@pytest.mark.parametrize("a,b,w", [("r", "s", 1), ("s", "r", 2), ("p", "p", 0), ("p", "r", 1)])
def test_rps_rules(a, b, w):
    assert P.rps_winner(a, b) == w


async def test_rps_vs_zhoo_and_duel(env):
    svc, bot, _ = env
    await _setup(env)
    await _say(env, ALI, "حجرة ورقة مقص")
    data = _data(bot.last_kw["reply_markup"])
    assert data[0] == f"rp:z:{ALI}:r"
    alerts, edits = [], []
    await P.on_rps_button(_q(SARA, alerts), _msg(edits), svc, "z", str(ALI), "r")
    assert "مو إلك" in alerts[-1]
    await P.on_rps_button(_q(ALI, alerts), _msg(edits), svc, "z", str(ALI), "p")
    assert "زهو:" in edits[-1][0]
    # تحدي
    await _say(env, ALI, "حجرة", reply_to=SARA)
    did = _data(bot.last_kw["reply_markup"])[0].split(":")[2]
    msg = _msg(edits)
    await P.on_rps_button(_q(ALI, alerts), msg, svc, "d", did, "r")
    assert "ننتظر" in alerts[-1]
    await P.on_rps_button(_q(ALI, alerts), msg, svc, "d", did, "p")
    assert "من قبل" in alerts[-1]
    await P.on_rps_button(_q(SARA, alerts), msg, svc, "d", did, "s")
    assert "الفائز" in edits[-1][0] and f"tg://user?id={ALI}" in edits[-1][0].split("الفائز")[1]


# ── اكس او ──
def test_xo_logic():
    b = ["X", "X", "", "O", "O", "", "", "", ""]
    assert P.zhoo_move(b) == 5                                         # تفوز
    b = ["X", "X", "", "", "O", "", "", "", ""]
    assert P.zhoo_move(b) == 2                                         # تسد
    assert P.xo_winner(["X", "X", "X", "", "", "", "", "", ""]) == "X"
    assert P.xo_winner(["X", "O", "X", "X", "O", "O", "O", "X", "X"]) == "draw"


async def test_xo_two_players(env):
    svc, bot, _ = env
    await _setup(env)
    await _say(env, ALI, "اكس او", reply_to=SARA)
    gid = _data(bot.last_kw["reply_markup"])[0].split(":")[1]
    alerts, edits = [], []
    msg = _msg(edits)
    await P.on_xo_button(_q(SARA, alerts), msg, svc, gid, "0")
    assert "مو دورك" in alerts[-1]
    for user, cell in ((ALI, "0"), (SARA, "3"), (ALI, "1"), (SARA, "4")):
        await P.on_xo_button(_q(user, alerts), msg, svc, gid, cell)
    await P.on_xo_button(_q(SARA, alerts), msg, svc, gid, "2")
    assert "مو دورك" in alerts[-1]
    await P.on_xo_button(_q(ALI, alerts), msg, svc, gid, "2")
    assert "الفائز" in edits[-1][0] and gid not in P._xo
    await P.on_xo_button(_q(ALI, alerts), msg, svc, gid, "5")
    assert "خلصت" in alerts[-1]


async def test_xo_vs_zhoo_never_loses_center_start(env):
    svc, bot, _ = env
    await _setup(env)
    await _say(env, ALI, "اكس او")
    gid = _data(bot.last_kw["reply_markup"])[0].split(":")[1]
    alerts, edits = [], []
    await P.on_xo_button(_q(ALI, alerts), _msg(edits), svc, gid, "4")
    g = P._xo[gid]
    assert g["board"].count("O") == 1 and g["turn"] == "X"             # زهو لعبت فوراً


async def test_jokes(env):
    await _setup(env)
    a = await _say(env, ALI, "نكتة")
    b = await _say(env, ALI, "نكتة")
    assert "نُـكْـتَـة" in a and a != b

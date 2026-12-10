"""المشنقة، سباق الخيل (الرهانات مضبوطة بالضبط)، والوظائف."""
import random

import pytest

from zhoo.data import arcade_bank as A
from zhoo.systems import arcade as G
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401
from tests.test_playroom import _data, _msg, _q, _say, _setup


def test_hangman_words_use_only_button_letters():
    allowed = set(A.LETTERS) | {" "}
    for cat, words in A.HANGMAN.items():
        assert len(words) == len(set(words)), cat
        for w in words:
            assert set(w.translate(A.NORMAL)) <= allowed, w


def test_masked_and_hamza():
    g = G.Hangman("x", "أسد", "حيوان")
    assert G.word_letters(g.word) == {"ا", "س", "د"}
    assert "＿" in G.masked(g) and "أ" not in G.masked(g)
    g.guessed.add("ا")
    assert "أ" in G.masked(g)                                  # «ا» تكشف «أ»


async def test_hangman_win(env):
    svc, bot, _ = env
    await _setup(env)
    G._hangmen.clear()
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    assert "الـمِـشْـنَـقَـة" in await _say(env, ALI, "المشنقة")
    assert "شغالة" in await _say(env, SARA, "المشنقة")
    g = G._hangmen[GROUP]
    g.word = "موز"
    alerts, edits = [], []
    msg = _msg(edits)
    for i, c in enumerate(A.LETTERS):
        if c in "مو":
            await G.on_hangman_button(_q(SARA, alerts), msg, svc, g.id, str(i))
    await G.on_hangman_button(_q(SARA, alerts), msg, svc, g.id, str(A.LETTERS.index("م")))
    assert alerts[-1] == "هذا الحرف انجرب 🌸"
    await G.on_hangman_button(_q(ALI, alerts), msg, svc, g.id, str(A.LETTERS.index("ز")))
    assert "انكشفت" in edits[-1][0] and edits[-1][1] is None
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == G.HG_PRIZE
    assert GROUP not in G._hangmen


async def test_hangman_lose(env):
    svc, bot, _ = env
    await _setup(env)
    G._hangmen.clear()
    await _say(env, ALI, "المشنقة")
    g = G._hangmen[GROUP]
    g.word = "تين"
    alerts, edits = [], []
    wrong = [i for i, c in enumerate(A.LETTERS) if c not in "تين"][:G.HG_LIVES]
    for i in wrong:
        await G.on_hangman_button(_q(ALI, alerts), _msg(edits), svc, g.id, str(i))
    assert "وگعت كل أوراق" in edits[-1][0] and "ت ي ن" in edits[-1][0]
    await G.on_hangman_button(_q(ALI, alerts), _msg(edits), svc, g.id, "0")
    assert alerts[-1] == G.T.HG_OVER


def test_race_always_finishes():
    for seed in range(200):
        frames = G.run_race(random.Random(seed))
        assert max(frames[-1]) >= G.RACE_TRACK and all(max(f) < G.RACE_TRACK for f in frames[:-1])


async def _race(env, monkeypatch, bet_text, picks, winner):
    svc, bot, _ = env
    await _setup(env)
    G._races.clear()

    async def no_sleep(_):
        return None
    monkeypatch.setattr(G.asyncio, "sleep", no_sleep)
    await _say(env, ALI, bet_text)
    race = G._races[GROUP]
    alerts, edits = [], []
    for uid, horse in picks:
        await G.on_race_button(_q(uid, alerts), _msg(edits), svc, bot, race.id, str(horse))
    race.started = True
    monkeypatch.setattr(G, "run_race", lambda rng: [[G.RACE_TRACK if h == winner else 3 for h in range(5)]])
    bot.sent.clear()
    await G._run_race(bot, svc, GROUP, race, None)
    return svc, bot, alerts


async def test_race_bets_pay_exactly(env, monkeypatch):
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    for u in (ALI, SARA, CREATOR):
        await svc.users.upsert(u, f"U{u}", None, None, False)
        await svc.economy.change(GROUP, u, 1000, "test")
    svc, bot, _ = await _race(env, monkeypatch, "سباق 300", [(ALI, 0), (SARA, 0), (CREATOR, 2)], winner=0)
    cash = {u: (await svc.economy.wallet(GROUP, u))["balance"] for u in (ALI, SARA, CREATOR)}
    assert cash == {ALI: 1150, SARA: 1150, CREATOR: 700}           # الصندوق 900 بين اثنين
    assert sum(cash.values()) == 3000                               # ولا زهرة ضاعت
    assert any("الـفَـائِـز" in (t or "") for t in bot.sent)


async def test_race_nobody_on_winner_refunds(env, monkeypatch):
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    for u in (ALI, SARA):
        await svc.users.upsert(u, f"U{u}", None, None, False)
        await svc.economy.change(GROUP, u, 500, "test")
    svc, bot, _ = await _race(env, monkeypatch, "سباق 500", [(ALI, 1), (SARA, 2)], winner=4)
    assert [(await svc.economy.wallet(GROUP, u))["balance"] for u in (ALI, SARA)] == [500, 500]
    assert any("محد راهن" in (t or "") for t in bot.sent)


async def test_race_poor_player_is_dropped(env, monkeypatch):
    svc = env[0]
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    await svc.users.upsert(ALI, "Ali", None, None, False)
    await svc.economy.change(GROUP, ALI, 200, "test")
    svc, bot, alerts = await _race(env, monkeypatch, "سباق 200", [(ALI, 0), (SARA, 1)], winner=0)
    assert any("تحتاج" in (a or "") for a in alerts)                # سارة ما عندها
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == 200   # انلغى ورجعت
    assert any("انلغى" in (t or "") for t in bot.sent)


async def test_race_bad_bet(env):
    await _setup(env)
    G._races.clear()
    assert "من 0" in await _say(env, ALI, "سباق مية")


async def test_jobs_flow(env):
    svc, bot, _ = env
    await _setup(env)
    await svc.group_settings.set(GROUP, "economy_on", "1", CREATOR)
    out = await _say(env, ALI, "الوظائف")
    assert "طبيب" in out and "🔒" in out
    assert "ما عندك وظيفة" in await _say(env, ALI, "اشتغل")
    assert "تحتاج 120" in await _say(env, ALI, "وظيفة طبيب")
    assert "صرت" in await _say(env, ALI, "وظيفة خباز")
    out = await _say(env, ALI, "اشتغل")
    assert "الراتب" in out
    cash = (await svc.economy.wallet(GROUP, ALI))["balance"]
    assert 110 <= cash <= 170
    assert "بعد" in await _say(env, ALI, "اشتغل")                   # كل ساعة
    assert (await svc.economy.wallet(GROUP, ALI))["balance"] == cash
    out = await _say(env, ALI, "وظيفتي")
    assert "خبّاز" in out and "سائق تكسي" in out


def test_salary_bonus_and_lookup():
    assert [G.salary_bonus(n) for n in (0, 9, 10, 250, 900)] == [0, 0, 1, 25, 50]
    assert G.find_job("طبيب")[0] == "doctor" and G.find_job("خباز")[0] == "baker"
    assert G.find_job("دكتور")[0] == "doctor" and G.find_job("رائد فضاء")[0] == "astronaut"
    assert G.find_job("ملك") is None
    needs = [j[5] for j in A.JOBS]
    assert needs == sorted(needs)


def test_game_images_decode():
    from zhoo.core import space_art
    from tests.test_space_art import _decode
    for left in range(G.HG_LIVES + 1):
        w, h, _ = _decode(space_art.flower_png(left, G.HG_LIVES))
        assert (w, h) == (480, 360)
    assert space_art.flower_png(6, won=True) != space_art.flower_png(6)
    for style in space_art.CARD_STYLES:
        w, h, _ = _decode(space_art.card_png(style, "1234 5678 9012 3456"))
        assert (w, h) == (640, 404)

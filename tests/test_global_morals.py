"""كل شي عام بكل المجموعات (الفلوس، الأملاك، الكواكب، الخبرة، الفوز)، ترحيل الدمج، وتقييم الأخلاق."""
import sqlite3
from pathlib import Path
from types import SimpleNamespace

from telegram import User

from zhoo.systems import market, morals, space
from zhoo.core import universe as U
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401

GROUP2 = -1009999999999
MIG = Path("zhoo/database/migrations")


async def _say(env, user, text, **kw):
    env[0].command_limiter._hits.clear()
    env[0].flood.reset((GROUP, user))
    return await say(env, user, text, **kw)


async def test_wallet_and_assets_are_shared_between_groups(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "a", None)
    await svc.groups.upsert(GROUP2, "b", None)
    await svc.economy.change(GROUP, ALI, 50_000, "test")
    assert (await svc.economy.wallet(GROUP2, ALI))["balance"] == 50_000       # نفس الرصيد بالمجموعة الثانية
    item = market.ITEM_MAP["ring"]
    await market.buy(svc, GROUP, ALI, item, 2)
    assert (await market.holdings(svc, GROUP2, ALI))[item.key][0] == 2
    p = U.planet(3, 77)
    status, _ = await space.buy(svc, GROUP2, ALI, p)
    assert (await space.owner_row(svc, GROUP, p))["owner_id"] == ALI          # الكوكب نفسه بكل مكان
    await svc.economy.change(GROUP2, SARA, 999_999, "test")
    status, _ = await space.buy(svc, GROUP, SARA, p)                         # محد يگدر يشتريه مرة ثانية
    assert (await space.owner_row(svc, GROUP2, p))["owner_id"] == ALI
    w1 = await market.net_worth(svc, GROUP, ALI)
    w2 = await market.net_worth(svc, GROUP2, ALI)
    assert w1 == w2


async def test_xp_and_wins_are_global_but_group_activity_stays_local(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "a", None)
    await svc.groups.upsert(GROUP2, "b", None)
    await svc.levels.add_xp(GROUP, ALI, 30)
    await svc.levels.add_xp(GROUP2, ALI, 20)
    await svc.levels.add_win(GROUP, ALI)
    await svc.levels.add_win(GROUP2, ALI)
    assert await svc.levels.get(GROUP, ALI) == (50, 2)
    assert await svc.levels.get(GROUP2, ALI) == (50, 2)
    assert [r["value"] for r in await svc.levels.top_since(GROUP, 7)] == [30]   # ترتيب الأسبوع لكل مجموعة


def _old_db() -> sqlite3.Connection:
    """قاعدة بيانات بحالتها قبل الترحيل 026 (كل شي لكل مجموعة)."""
    con = sqlite3.connect(":memory:")
    for f in sorted(MIG.glob("*.sql"), key=lambda f: int(f.name.split("_")[0])):
        if int(f.name.split("_")[0]) >= 26:
            break
        con.executescript(f.read_text(encoding="utf-8"))
    return con


def test_migration_merges_everything_without_losing_a_flower():
    con = _old_db()
    A, B = -100, -200
    con.executescript(f"""
        INSERT INTO groups (chat_id, title, joined_at, updated_at) VALUES ({A}, 'a', 1, 1), ({B}, 'b', 1, 1);
        INSERT INTO wallets (chat_id, user_id, balance, total_earned, streak, last_daily) VALUES
            ({A}, 1, 1000, 5000, 3, 100), ({B}, 1, 250, 700, 9, 50), ({A}, 2, 40, 40, 0, NULL);
        INSERT INTO bank_accounts VALUES ({A}, 1, '111', 'gold', 300, 10), ({B}, 1, '222', 'pink', 200, 5);
        INSERT INTO assets VALUES ({A}, 1, 'ring', 2, 3000), ({B}, 1, 'ring', 1, 1600), ({B}, 1, 'yacht', 1, 9);
        INSERT INTO stocks VALUES ({A}, 1, 'ZHT', 5, 500), ({B}, 1, 'ZHT', 5, 600);
        INSERT INTO dim_cargo VALUES ({A}, 1, 'sand', 3, 30), ({B}, 1, 'sand', 4, 40);
        INSERT INTO space_planets VALUES ({A}, 1, 5, 1, 7000, 100, NULL), ({B}, 1, 5, 2, 6500, 200, NULL),
                                         ({B}, 2, 9, 2, 100, 300, 999);
        INSERT INTO group_members (chat_id, user_id, msg_count, first_seen, last_seen, xp, wins) VALUES
            ({A}, 1, 5, 1, 1, 100, 3), ({B}, 1, 5, 1, 1, 50, 2);
        INSERT INTO gifts (chat_id, from_id, to_id, gift, price, created_at) VALUES ({A}, 2, 1, 'rose', 50, 1);
    """)
    con.executescript((MIG / "026_global_economy.sql").read_text(encoding="utf-8"))
    q = lambda sql: con.execute(sql).fetchall()  # noqa: E731
    assert q("SELECT DISTINCT chat_id FROM wallets UNION SELECT DISTINCT chat_id FROM assets "
             "UNION SELECT DISTINCT chat_id FROM space_planets UNION SELECT DISTINCT chat_id FROM gifts") == [(0,)]
    # المستخدم 1: 1000 + 250 ⋅ المستخدم 2: 40 + 6500 (رجعله سعر الكوكب اللي سبقه عليه المستخدم 1)
    assert dict(q("SELECT user_id, balance FROM wallets")) == {1: 1250, 2: 6540}
    assert q("SELECT total_earned, streak, last_daily FROM wallets WHERE user_id = 1") == [(5700, 9, 100)]
    assert q("SELECT balance, created_at FROM bank_accounts") == [(500, 5)]
    assert sorted(q("SELECT item, qty, paid FROM assets")) == [("ring", 3, 4600), ("yacht", 1, 9)]
    assert q("SELECT qty, paid FROM stocks") == [(10, 1100)] and q("SELECT qty FROM dim_cargo") == [(7,)]
    assert sorted(q("SELECT galaxy, idx, owner_id, listed FROM space_planets")) == [(1, 5, 1, None), (2, 9, 2, 999)]
    assert q("SELECT xp, wins FROM player_stats WHERE user_id = 1") == [(150, 5)]
    # السجل يبقى متطابق: آخر «الرصيد بعد» = الرصيد
    for uid, bal in q("SELECT user_id, balance FROM wallets"):
        assert q(f"SELECT balance_after FROM transactions WHERE user_id = {uid} ORDER BY id DESC LIMIT 1") == [(bal,)]


async def _press(svc, target, rater, action, n):
    alerts, edits = [], []

    async def answer(text=None, show_alert=False):
        alerts.append(text)

    async def edit_text(text, reply_markup=None):
        edits.append(text)
    q = SimpleNamespace(from_user=User(rater, "R", False), answer=answer)
    msg = SimpleNamespace(chat=SimpleNamespace(id=GROUP), edit_text=edit_text)
    await morals.on_button(q, msg, svc, str(target), action, str(n))
    return alerts, edits


async def test_morals_flow(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await _say(env, SARA, "هلا")
    out = await _say(env, ALI, "قيم اخلاقه", reply_to=SARA)
    assert "الأَخْـلَاق" in out and "محد قيّم" in out
    assert "بنفسك" in await _say(env, ALI, "قيم اخلاقه", reply_to=ALI)
    alerts, _ = await _press(svc, SARA, ALI, "t", 0)
    assert "النجوم أول" in alerts[-1]                                     # الصفة تحتاج نجوم قبلها
    await _press(svc, SARA, ALI, "s", 5)
    await _press(svc, SARA, CREATOR, "s", 4)
    alerts, edits = await _press(svc, SARA, ALI, "s", 4)                   # غيّر رأيه = تقييم واحد بس
    _, edits = await _press(svc, SARA, ALI, "t", 2)
    s = await morals.summary(svc, SARA)
    assert s["count"] == 2 and s["avg"] == 4.0 and s["traits"][2] == 1
    assert "<b>4.0</b>/5" in edits[-1] and "😇 طيب ×1" in edits[-1]
    alerts, _ = await _press(svc, SARA, SARA, "s", 5)
    assert "بنفسك" in alerts[-1] and (await morals.summary(svc, SARA))["count"] == 2
    assert (await _press(svc, SARA, ALI, "s", 9))[0] == [None]            # رقم غلط ما ينحفظ
    assert "الأخلاق 🌿" in await _say(env, ALI, "ملفه", reply_to=SARA)
    assert "<b>4.0</b>" in await _say(env, ALI, "اخلاقه", reply_to=SARA)
    assert "3 تقييمات" in await _say(env, ALI, "توب الاخلاق")             # تحتاج 3 مقيّمين
    await _press(svc, SARA, 777, "s", 3)
    assert "🥇" in await _say(env, ALI, "توب الاخلاق")


def test_labels():
    assert morals.label(4.5, 3) == "👑 أخلاق عالية" and morals.label(4.49, 3) == "🌿 خلوق ومحترم"
    assert morals.label(None, 0) == "🌱 ماكو تقييم بعد"
    assert morals.stars_line(4.5) == "⭐⭐⭐⭐⭐" and morals.stars_line(1.2) == "⭐☆☆☆☆"


async def test_global_rank(env):
    svc, *_ = env
    await svc.groups.upsert(GROUP, "g", None)
    await svc.economy.change(GROUP, ALI, 900, "test")
    await svc.economy.change(GROUP2, SARA, 100, "test")
    out = await _say(env, SARA, "ترتيبي")
    assert "#2 من 2" in out
    assert "#1 من 2" in await _say(env, SARA, "ترتيبه", reply_to=ALI)

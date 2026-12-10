"""دقة الاقتصاد: مئات العمليات العشوائية، وبالأخير رصيد كل واحد = مجموع حركاته بالسجل، وماكو رصيد سالب."""
import random

from zhoo.core import universe as U
from zhoo.systems import market, space, stocks
from tests.test_flow import ALI, CREATOR, GROUP, SARA, env, say  # noqa: F401

USERS = (ALI, SARA, CREATOR)


async def _say(env, user, text, **kw):
    svc = env[0]
    svc.command_limiter._hits.clear()
    svc.flood.reset((GROUP, user))
    from zhoo.systems import bank
    await svc.db.execute("DELETE FROM bank_cooldowns")              # بدون انتظار حتى نجرب أكثر
    return await say(env, user, text, **kw)


async def test_random_operations_keep_books_balanced(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    for u in USERS:
        await svc.users.upsert(u, f"U{u}", None, None, False)
        await svc.economy.change(GROUP, u, 50_000, "admin_give")
        await svc.db.execute("INSERT INTO bank_accounts (chat_id, user_id, account_no, card, balance, created_at) "
                             "VALUES (?, ?, '0000', 'zhoo', 0, 1)", (GROUP, u))
    rnd = random.Random(2026)
    cheap = [p for p in (U.planet(1, i) for i in range(1, 400)) if p.rarity == "common"][:15]
    ops = [
        lambda u: "انشاء حساب بنكي", lambda u: f"ايداع {rnd.randint(1, 3000)}", lambda u: f"سحب {rnd.randint(1, 3000)}",
        lambda u: f"شراء خاتم {rnd.randint(1, 3)}", lambda u: f"بيع خاتم {rnd.randint(1, 3)}",
        lambda u: f"شراء سهم التمور {rnd.randint(1, 20)}", lambda u: f"بيع سهم التمور {rnd.randint(1, 20)}",
        lambda u: f"شراء كوكب {rnd.choice(cheap).code}", lambda u: f"بيع كوكب {rnd.choice(cheap).code}",
        lambda u: f"حظ {rnd.randint(50, 500)}", lambda u: f"استثمار {rnd.randint(50, 500)}",
        lambda u: "بخشيش", lambda u: "ارباحي",
    ]
    reply_ops = [lambda: f"تحويل {rnd.randint(1, 500)}", lambda: "هدية وردة", lambda: "زرف"]
    for _ in range(300):
        u = rnd.choice(USERS)
        if rnd.random() < 0.2:
            other = rnd.choice([x for x in USERS if x != u])
            await _say(env, u, rnd.choice(reply_ops)(), reply_to=other)
        else:
            await _say(env, u, rnd.choice(ops)(u))
    # 1) ماكو رصيد سالب بأي مكان
    for table in ("wallets", "bank_accounts", "assets", "stocks"):
        col = "qty" if table in ("assets", "stocks") else "balance"
        assert await svc.db.fetchval(f"SELECT COUNT(*) FROM {table} WHERE {col} < 0", default=0) == 0, table
    # 2) رصيد المحفظة = مجموع الحركات، وآخر «الرصيد بعد» = الرصيد
    for u in USERS:
        w = (await svc.economy.wallet(GROUP, u))["balance"]
        total = await svc.db.fetchval("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE chat_id = ? AND user_id = ?",
                                      (GROUP, u), default=0)
        last = await svc.db.fetchval("SELECT balance_after FROM transactions WHERE chat_id = ? AND user_id = ? "
                                     "ORDER BY id DESC LIMIT 1", (GROUP, u))
        assert w == total == last, (u, w, total, last)
    # 3) البنك: رصيد الحساب = الإيداعات - السحوبات
    for u in USERS:
        acc = await svc.db.fetchval("SELECT balance FROM bank_accounts WHERE chat_id = ? AND user_id = ?", (GROUP, u))
        if acc is None:
            continue
        moved = await svc.db.fetchval(
            "SELECT COALESCE(SUM(CASE WHEN kind = 'deposit' THEN -amount WHEN kind = 'withdraw' THEN -amount END), 0) "
            "FROM transactions WHERE chat_id = ? AND user_id = ? AND kind IN ('deposit', 'withdraw')", (GROUP, u), default=0)
        assert acc == moved, (u, acc, moved)
    # 4) كل كوكب إله مالك واحد بس
    assert await svc.db.fetchval("SELECT COUNT(*) FROM (SELECT galaxy, idx, COUNT(*) c FROM space_planets "
                                 "WHERE chat_id = ? GROUP BY galaxy, idx HAVING c > 1)", (GROUP,), default=0) == 0
    # 5) فعلاً صارت عمليات من كل نوع
    kinds = {r["kind"] for r in await svc.db.fetchall("SELECT DISTINCT kind FROM transactions")}
    assert {"deposit", "asset_buy", "stock_buy", "planet_buy", "gift"} <= kinds, kinds

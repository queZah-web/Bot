-- كل شي صار عام بكل المجموعات: الفلوس، البنك، الأملاك، الكواكب، الأسهم، الأبعاد، الهدايا، الخبرة والفوز.
-- الحساب العام = chat_id 0. نجمع اللي عند كل شخص بكل مجموعاته بحساب واحد بدون ما يضيع شي.

-- ١) الكواكب: إذا نفس الكوكب مملوك بأكثر من مجموعة، يبقى لأول واحد اشتراه، والباقين يرجعلهم سعره كامل.
CREATE TEMP TABLE _lost AS
    SELECT p.chat_id, p.owner_id, p.paid FROM space_planets p
    WHERE EXISTS (SELECT 1 FROM space_planets q WHERE q.galaxy = p.galaxy AND q.idx = p.idx
                  AND (q.bought_at < p.bought_at OR (q.bought_at = p.bought_at AND q.chat_id < p.chat_id)));

INSERT INTO wallets (chat_id, user_id, balance, total_earned)
    SELECT chat_id, owner_id, SUM(paid), 0 FROM _lost WHERE true GROUP BY chat_id, owner_id
    ON CONFLICT (chat_id, user_id) DO UPDATE SET balance = wallets.balance + excluded.balance;

INSERT INTO transactions (chat_id, user_id, amount, kind, ref, balance_after, created_at)
    SELECT l.chat_id, l.owner_id, SUM(l.paid), 'planet_refund', NULL,
           (SELECT w.balance FROM wallets w WHERE w.chat_id = l.chat_id AND w.user_id = l.owner_id),
           CAST(strftime('%s', 'now') AS INTEGER)
    FROM _lost l GROUP BY l.chat_id, l.owner_id;

DELETE FROM space_planets WHERE EXISTS (
    SELECT 1 FROM space_planets q WHERE q.galaxy = space_planets.galaxy AND q.idx = space_planets.idx
    AND (q.bought_at < space_planets.bought_at
         OR (q.bought_at = space_planets.bought_at AND q.chat_id < space_planets.chat_id)));
UPDATE space_planets SET chat_id = 0;
DROP TABLE _lost;

-- ٢) المحفظة: نجمع الأرصدة
CREATE TEMP TABLE _w AS
    SELECT user_id, SUM(balance) AS balance, SUM(total_earned) AS total_earned, MAX(streak) AS streak,
           MAX(last_daily) AS last_daily, MAX(title_item) AS title_item, MAX(frame_item) AS frame_item,
           MAX(custom_title) AS custom_title
    FROM wallets GROUP BY user_id;
DELETE FROM wallets;
INSERT INTO wallets (chat_id, user_id, balance, total_earned, streak, last_daily, title_item, frame_item, custom_title)
    SELECT 0, user_id, balance, total_earned, streak, last_daily, title_item, frame_item, custom_title FROM _w;
DROP TABLE _w;

UPDATE transactions SET chat_id = 0;
INSERT INTO transactions (chat_id, user_id, amount, kind, ref, balance_after, created_at)
    SELECT 0, user_id, 0, 'merge', NULL, balance, CAST(strftime('%s', 'now') AS INTEGER) FROM wallets;

-- ٣) الألقاب والإطارات والمهام
INSERT OR IGNORE INTO inventory (chat_id, user_id, item, created_at)
    SELECT 0, user_id, item, MIN(created_at) FROM inventory GROUP BY user_id, item;
DELETE FROM inventory WHERE chat_id != 0;

INSERT OR IGNORE INTO missions (chat_id, user_id, day, key, progress, done)
    SELECT 0, user_id, day, key, MAX(progress), MAX(done) FROM missions GROUP BY user_id, day, key;
DELETE FROM missions WHERE chat_id != 0;

-- ٤) البنك
CREATE TEMP TABLE _b AS
    SELECT user_id, MIN(account_no) AS account_no, MIN(card) AS card, SUM(balance) AS balance,
           MIN(created_at) AS created_at FROM bank_accounts GROUP BY user_id;
DELETE FROM bank_accounts;
INSERT INTO bank_accounts (chat_id, user_id, account_no, card, balance, created_at)
    SELECT 0, user_id, account_no, card, balance, created_at FROM _b;
DROP TABLE _b;

INSERT OR REPLACE INTO bank_cooldowns (chat_id, user_id, key, until)
    SELECT 0, user_id, key, MAX(until) FROM bank_cooldowns GROUP BY user_id, key;
DELETE FROM bank_cooldowns WHERE chat_id != 0;

-- ٥) الأملاك والأسهم وحمولة الأبعاد: نجمع الكميات
CREATE TEMP TABLE _a AS SELECT user_id, item, SUM(qty) AS qty, SUM(paid) AS paid FROM assets GROUP BY user_id, item;
DELETE FROM assets;
INSERT INTO assets (chat_id, user_id, item, qty, paid) SELECT 0, user_id, item, qty, paid FROM _a;
DROP TABLE _a;

CREATE TEMP TABLE _s AS SELECT user_id, ticker, SUM(qty) AS qty, SUM(paid) AS paid FROM stocks GROUP BY user_id, ticker;
DELETE FROM stocks;
INSERT INTO stocks (chat_id, user_id, ticker, qty, paid) SELECT 0, user_id, ticker, qty, paid FROM _s;
DROP TABLE _s;

CREATE TEMP TABLE _c AS SELECT user_id, res, SUM(qty) AS qty, SUM(paid) AS paid FROM dim_cargo GROUP BY user_id, res;
DELETE FROM dim_cargo;
INSERT INTO dim_cargo (chat_id, user_id, res, qty, paid) SELECT 0, user_id, res, qty, paid FROM _c;
DROP TABLE _c;

-- مكان التاجر: ناخذ صف المخزن الأكبر
CREATE TEMP TABLE _d AS SELECT user_id, dim, arrive_at, MAX(cap) AS cap, event, dest FROM dim_state GROUP BY user_id;
DELETE FROM dim_state;
INSERT INTO dim_state (chat_id, user_id, dim, arrive_at, cap, event, dest)
    SELECT 0, user_id, dim, arrive_at, cap, event, dest FROM _d;
DROP TABLE _d;

-- ٦) الهدايا
UPDATE gifts SET chat_id = 0;

-- ٧) الخبرة والفوز: عامة لكل شخص
CREATE TABLE player_stats (
    user_id  INTEGER PRIMARY KEY,
    xp       INTEGER NOT NULL DEFAULT 0 CHECK (xp >= 0),
    wins     INTEGER NOT NULL DEFAULT 0 CHECK (wins >= 0)
);
CREATE INDEX idx_player_xp ON player_stats (xp) WHERE xp > 0;
CREATE INDEX idx_player_wins ON player_stats (wins) WHERE wins > 0;
INSERT INTO player_stats (user_id, xp, wins)
    SELECT user_id, SUM(xp), SUM(wins) FROM group_members GROUP BY user_id HAVING SUM(xp) > 0 OR SUM(wins) > 0;

-- ٨) تقييم الأخلاق (عام): كل شخص يقيّم أخلاق غيره من 1 لـ 5، وتقييمه يتحدث إذا رجع قيّم
CREATE TABLE morals (
    target_id   INTEGER NOT NULL,
    rater_id    INTEGER NOT NULL,
    score       INTEGER NOT NULL CHECK (score BETWEEN 1 AND 5),
    trait       TEXT,
    updated_at  INTEGER NOT NULL,
    PRIMARY KEY (target_id, rater_id)
);
CREATE INDEX idx_morals_target ON morals (target_id);

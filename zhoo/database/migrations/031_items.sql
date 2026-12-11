-- حقيبة الأغراض 🎒 (عامة بكل المجموعات): الرمز يحمل كل تفاصيل الغرض
CREATE TABLE item_bag (
    user_id  INTEGER NOT NULL,
    code     TEXT    NOT NULL,
    qty      INTEGER NOT NULL DEFAULT 0,
    paid     INTEGER NOT NULL DEFAULT 0,
    got_at   INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, code)
);

-- كل غرض ينشرى مرة وحدة لكل شخص بكل دفعة متجر (6 ساعات)
CREATE TABLE item_buys (
    user_id  INTEGER NOT NULL,
    shop     TEXT    NOT NULL,
    period   INTEGER NOT NULL,
    code     TEXT    NOT NULL,
    PRIMARY KEY (user_id, shop, period, code)
);

-- هدية التاجر اليومية
CREATE TABLE item_gift (
    user_id  INTEGER PRIMARY KEY,
    last_at  INTEGER NOT NULL DEFAULT 0
);

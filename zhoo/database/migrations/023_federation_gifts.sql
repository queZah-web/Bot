-- اتحاد المجموعات: اللي ينحظر بوحدة ينحظر بكلهن
CREATE TABLE federations (
    id          TEXT    PRIMARY KEY,
    name        TEXT    NOT NULL,
    owner_id    INTEGER NOT NULL,
    created_at  INTEGER NOT NULL
);
CREATE TABLE federation_chats (
    chat_id    INTEGER PRIMARY KEY,
    fed_id     TEXT    NOT NULL REFERENCES federations (id) ON DELETE CASCADE,
    joined_at  INTEGER NOT NULL
);
CREATE INDEX idx_fed_chats ON federation_chats (fed_id);

-- الهدايا بين الأعضاء
CREATE TABLE gifts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id     INTEGER NOT NULL,
    from_id     INTEGER NOT NULL,
    to_id       INTEGER NOT NULL,
    gift        TEXT    NOT NULL,
    price       INTEGER NOT NULL,
    note        TEXT,
    created_at  INTEGER NOT NULL
);
CREATE INDEX idx_gifts_to ON gifts (chat_id, to_id);

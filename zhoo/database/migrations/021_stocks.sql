-- البورصة: أسهم كل عضو بكل مجموعة
CREATE TABLE stocks (
    chat_id  INTEGER NOT NULL,
    user_id  INTEGER NOT NULL,
    ticker   TEXT    NOT NULL,
    qty      INTEGER NOT NULL CHECK (qty >= 0),
    paid     INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (chat_id, user_id, ticker)
);

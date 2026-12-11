-- البيع بسعر أعلى ⏳: الغرض يطلع من الحقيبة، والفلوس توصل بعد دقايق
CREATE TABLE item_sales (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL,
    code      TEXT    NOT NULL,
    qty       INTEGER NOT NULL,
    total     INTEGER NOT NULL,
    tier      TEXT    NOT NULL,
    chat_id   INTEGER,
    thread_id INTEGER,
    created_at INTEGER NOT NULL,
    ready_at  INTEGER NOT NULL
);
CREATE INDEX idx_item_sales_ready ON item_sales(ready_at);
CREATE INDEX idx_item_sales_user ON item_sales(user_id);

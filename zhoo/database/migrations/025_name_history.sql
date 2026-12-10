-- سجل الأسماء: كل اسم أو يوزر جديد للشخص ينحفظ ويا وقته (حتى ينكشف اللي يبدّل اسمه حتى يتهرب)
CREATE TABLE name_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    name        TEXT    NOT NULL,
    username    TEXT,
    seen_at     INTEGER NOT NULL
);
CREATE INDEX idx_name_history_user ON name_history (user_id, id);

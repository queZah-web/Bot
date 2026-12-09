-- الهمسات: رسالة سرية بين شخصين بالمجموعة (تنقرى بزر)
CREATE TABLE whispers (
    id          TEXT    PRIMARY KEY,
    chat_id     INTEGER NOT NULL,
    from_id     INTEGER NOT NULL,
    to_id       INTEGER NOT NULL,
    text        TEXT    NOT NULL,
    created_at  INTEGER NOT NULL,
    read_at     INTEGER
);

-- التذكيرات: تنحفظ حتى لو البوت انعاد تشغيله
CREATE TABLE reminders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id     INTEGER NOT NULL,
    user_id     INTEGER NOT NULL,
    text        TEXT    NOT NULL,
    due         INTEGER NOT NULL,
    created_at  INTEGER NOT NULL
);
CREATE INDEX idx_reminders_due ON reminders (due);
CREATE INDEX idx_reminders_user ON reminders (user_id);

-- أعياد الميلاد (عامة لكل المجموعات)
CREATE TABLE birthdays (
    user_id  INTEGER PRIMARY KEY,
    month    INTEGER NOT NULL,
    day      INTEGER NOT NULL,
    year     INTEGER
);
CREATE INDEX idx_birthdays_md ON birthdays (month, day);

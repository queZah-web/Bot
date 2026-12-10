-- تخصيص البطاقة البنكية: شنو ينكتب على صورة بطاقة كل شخص (عام بكل المجموعات)
CREATE TABLE card_prefs (
    user_id      INTEGER PRIMARY KEY,
    show_name    INTEGER NOT NULL DEFAULT 1,
    show_user    INTEGER NOT NULL DEFAULT 1,
    show_id      INTEGER NOT NULL DEFAULT 1,
    show_number  INTEGER NOT NULL DEFAULT 1,
    title        TEXT,
    updated_at   INTEGER NOT NULL
);

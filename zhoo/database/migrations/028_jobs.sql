-- الوظائف: وظيفة كل شخص وعدد مرات دوامه (عام بكل المجموعات)
CREATE TABLE jobs (
    user_id     INTEGER PRIMARY KEY,
    job         TEXT NOT NULL,
    works       INTEGER NOT NULL DEFAULT 0,
    earned      INTEGER NOT NULL DEFAULT 0,
    updated_at  INTEGER NOT NULL
);

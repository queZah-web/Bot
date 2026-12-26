-- فحص الصور والفيديو والملصقات: النتيجة لكل ملف (حتى المكرر ما ينفحص مرتين)، والاستهلاك اليومي
CREATE TABLE scan_verdicts (
    file_key    TEXT PRIMARY KEY,
    verdict     TEXT NOT NULL,      -- safe | porn | gore
    created_at  INTEGER NOT NULL
);
CREATE TABLE scan_usage (
    day           TEXT NOT NULL,
    chat_id       INTEGER NOT NULL,
    requests      INTEGER NOT NULL DEFAULT 0,
    input_tokens  INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, chat_id)
);

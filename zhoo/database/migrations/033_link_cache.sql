-- التحميل بالروابط: معرفات الفيديو والصوت بتيليجرام، حتى الرابط المكرر ينرسل فوراً بدون تحميل
CREATE TABLE link_cache (
    media_key   TEXT NOT NULL,
    kind        TEXT NOT NULL,      -- video | audio
    file_id     TEXT NOT NULL,
    title       TEXT,
    artist      TEXT,
    duration    INTEGER,
    created_at  INTEGER NOT NULL,
    PRIMARY KEY (media_key, kind)
);

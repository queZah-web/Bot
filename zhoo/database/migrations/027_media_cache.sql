-- ذاكرة صور الكون: كل صورة ترتسم مرة وحدة، وبعدها نرسل رقمها المحفوظ بتيليجرام (حتى بعد إعادة التشغيل)
CREATE TABLE media_cache (
    key         TEXT PRIMARY KEY,
    file_id     TEXT NOT NULL,
    created_at  INTEGER NOT NULL
);

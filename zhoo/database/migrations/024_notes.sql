-- ملاحظات المجموعة: الأدمن يحفظ أي رسالة (نص، صورة، ملف...) والكل يطلبها بـ #الاسم
CREATE TABLE notes (
    chat_id     INTEGER NOT NULL,
    name        TEXT    NOT NULL,      -- موحّد
    display     TEXT    NOT NULL,
    kind        TEXT    NOT NULL,
    file_id     TEXT,
    text        TEXT,
    created_by  INTEGER,
    created_at  INTEGER NOT NULL,
    PRIMARY KEY (chat_id, name)
);

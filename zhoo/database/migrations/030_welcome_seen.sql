-- ترحيب «ينحذف بعد ما يشوفه صاحبه»: الرسائل اللي تنتظر صاحبها يتفاعل
CREATE TABLE welcome_seen (
    chat_id     INTEGER NOT NULL,
    user_id     INTEGER NOT NULL,
    message_id  INTEGER NOT NULL,
    created_at  INTEGER NOT NULL,
    PRIMARY KEY (chat_id, user_id)
);

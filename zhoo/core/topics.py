"""المواضيع (Topics): أي رسالة يرسلها زر لنفس المجموعة تروح لنفس الموضوع اللي انضغط بيه الزر، مو للعام."""
from __future__ import annotations

_SEND = frozenset({"send_message", "send_photo", "send_dice", "send_document", "send_animation", "send_video",
                   "send_sticker", "send_poll", "send_audio", "send_voice", "copy_message", "forward_message"})


def thread_of(msg) -> int | None:
    if msg is not None and getattr(msg, "is_topic_message", False) and getattr(msg, "message_thread_id", None):
        return msg.message_thread_id
    return None


class TopicBot:
    """غلاف للبوت: يضيف رقم الموضوع تلقائياً لكل إرسال لنفس المجموعة. باقي الدوال تمر مثل ما هي."""

    def __init__(self, bot, chat_id: int, thread: int):
        self._bot, self._chat_id, self._thread = bot, chat_id, thread

    def __getattr__(self, name):
        attr = getattr(self._bot, name)
        if name not in _SEND:
            return attr

        async def call(*args, **kw):
            target = kw.get("chat_id", args[0] if args else None)
            if target == self._chat_id and "message_thread_id" not in kw and "reply_to_message_id" not in kw:
                kw["message_thread_id"] = self._thread
            return await attr(*args, **kw)
        return call


def bot_for(bot, msg):
    thread = thread_of(msg)
    return TopicBot(bot, msg.chat.id, thread) if thread else bot


class TopicContext:
    """نفس سياق تيليجرام، بس البوت بيه يحترم الموضوع."""

    def __init__(self, context, bot):
        self._context, self.bot = context, bot

    def __getattr__(self, name):
        return getattr(self._context, name)

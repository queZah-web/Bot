"""النطاق العام: الفلوس والأملاك والخبرة وكل شي يخص اللاعب ينحفظ بحساب واحد (chat_id = 0) لكل المجموعات.

`@global_scope` يبدّل وسيط `chat_id` بالحساب العام، فالدالة نفسها ما تتغير. نستخدمه بس على دوال البيانات،
مو على الدوال اللي ترسل رسائل أو تقرا إعدادات المجموعة (هذني لازم المجموعة الحقيقية).
"""
from __future__ import annotations

import functools
import inspect

GLOBAL = 0


def global_scope(fn):
    sig = inspect.signature(fn)
    if "chat_id" not in sig.parameters:
        raise TypeError(f"{fn.__qualname__} ما بيها chat_id")

    @functools.wraps(fn)
    async def wrapper(*args, **kwargs):
        bound = sig.bind(*args, **kwargs)
        bound.arguments["chat_id"] = GLOBAL
        return await fn(*bound.args, **bound.kwargs)

    wrapper.__global_scope__ = True
    return wrapper

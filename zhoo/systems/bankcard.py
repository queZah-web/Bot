"""تخصيص البطاقة البنكية 💳 — كل شخص يختار شنو ينكتب على صورة بطاقته.

على الصورة: الاسم ⋅ اليوزر ⋅ الايدي ⋅ رقم البطاقة ⋅ نص يختاره (لقب قصير).
كل وحدة تنشال وترجع بأمر («ازل اسمي من البطاقة» ⋅ «اظهر اليوزر») أو بأزرار «تخصيص البطاقة».
الاختيارات عامة بكل المجموعات مثل الحساب نفسه.
"""
from __future__ import annotations

import hashlib

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.normalize import normalize
from zhoo.core.swear import detector
from zhoo.database.db import now

S = "economy"
TITLE_MAX = 24
FIELDS = ("name", "user", "id", "number")
COLUMN = {"name": "show_name", "user": "show_user", "id": "show_id", "number": "show_number"}
SHORT = {"n": "name", "u": "user", "i": "id", "c": "number"}
LONG = {v: k for k, v in SHORT.items()}

# الكلمات اللي تدل على كل خانة (بعد التطبيع)
_WORDS = (
    ("title", ("نص", "عنوان", "لقب", "عباره")),
    ("user", ("يوزر", "معرف", "username", "user")),
    ("id", ("ايدي", "id", "اي دي", "الايدي")),
    ("number", ("رقم",)),
    ("name", ("اسم",)),
)


async def prefs(svc: Services, uid: int) -> dict:
    row = await svc.db.fetchone("SELECT * FROM card_prefs WHERE user_id = ?", (uid,))
    if row is None:
        return {"name": True, "user": True, "id": True, "number": True, "title": None}
    return {"name": bool(row["show_name"]), "user": bool(row["show_user"]), "id": bool(row["show_id"]),
            "number": bool(row["show_number"]), "title": row["title"]}


async def _save(svc: Services, uid: int, p: dict) -> None:
    await svc.db.execute(
        "INSERT INTO card_prefs (user_id, show_name, show_user, show_id, show_number, title, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(user_id) DO UPDATE SET show_name = excluded.show_name, "
        "show_user = excluded.show_user, show_id = excluded.show_id, show_number = excluded.show_number, "
        "title = excluded.title, updated_at = excluded.updated_at",
        (uid, int(p["name"]), int(p["user"]), int(p["id"]), int(p["number"]), p["title"], now()))


def _clean(text: str | None) -> str | None:
    """الاسم أو اليوزر ما ينكتب على الصورة إذا بيه سب (الصورة ما تمر على فلتر الرسائل)."""
    if not text:
        return None
    return text if detector.scan(text) is None else None


def render_args(acc, p: dict, uid: int, full_name: str | None, username: str | None) -> tuple[str, dict]:
    """مفتاح الصورة المحفوظة + اللي ينكتب عليها. المفتاح يتغير وي أي تغيير حتى ما تطلع صورة قديمة."""
    style, number = acc["card"] or "zhoo", acc["account_no"] or ""
    kw = {"name": _clean(full_name) if p["name"] else None,
          "username": _clean(username) if p["user"] else None,
          "uid": uid if p["id"] else None,
          "title": p["title"] or None,
          "show_number": p["number"]}
    raw = "|".join(str(x) for x in (style, number, kw["name"], kw["username"], kw["uid"], kw["title"],
                                    kw["show_number"]))
    return f"card2:{hashlib.sha1(raw.encode()).hexdigest()[:20]}", {"style": style, "number": number, **kw}


def _render(args: dict):
    from zhoo.core import space_art
    a = dict(args)
    return lambda: space_art.card_png(a.pop("style"), a.pop("number"), **a)


async def send_card(cx: CommandContext, acc, uid: int, full_name: str | None, username: str | None,
                    caption: str, kb=None) -> None:
    from zhoo.systems import space
    key, args = render_args(acc, await prefs(cx.services, uid), uid, full_name, username)
    await space._send_card(cx.bot, cx.services, cx.chat.id, key, _render(args), caption, kb, cx.message.message_id)


# ── لوحة التخصيص ─────────────────────────────────────
def _caption(p: dict) -> str:
    on, off = T.CARD_ON, T.CARD_OFF
    return T.CARD_PANEL.format(
        name=on if p["name"] else off, user=on if p["user"] else off, id=on if p["id"] else off,
        number=on if p["number"] else off,
        title=T.CARD_TITLE_IS.format(t=p["title"]) if p["title"] else T.CARD_TITLE_NONE)


def panel_keyboard(p: dict, uid: int) -> InlineKeyboardMarkup:
    def tog(field: str, label: str) -> InlineKeyboardButton:
        mark = "✅" if p[field] else "▫️"
        return InlineKeyboardButton(f"{mark} {label}", callback_data=f"cd:t:{LONG[field]}:{uid}")
    rows = [[tog("name", T.CARD_F_NAME), tog("user", T.CARD_F_USER)],
            [tog("id", T.CARD_F_ID), tog("number", T.CARD_F_NUMBER)],
            [InlineKeyboardButton(T.CARD_BTN_STYLE, callback_data=f"cd:m:0:{uid}")]]
    if p["title"]:
        rows.append([InlineKeyboardButton(T.CARD_BTN_DEL_TITLE, callback_data=f"cd:x:0:{uid}")])
    return InlineKeyboardMarkup(rows)


def styles_keyboard(uid: int) -> InlineKeyboardMarkup:
    from zhoo.systems.bank import CARDS
    b = [InlineKeyboardButton(name, callback_data=f"cd:s:{key}:{uid}") for key, name in CARDS.items()]
    rows = [b[i:i + 3] for i in range(0, len(b), 3)]
    rows.append([InlineKeyboardButton(T.CARD_BTN_BACK, callback_data=f"cd:b:0:{uid}")])
    return InlineKeyboardMarkup(rows)


@registry.command("card_custom", ("تخصيص البطاقة", "تخصيص البطاقه", "تخصيص بطاقتي", "تعديل البطاقة",
                                  "تعديل بطاقتي"),
                  section=S, description="تختار شنو ينكتب على صورة بطاقتك: الاسم واليوزر والايدي والرقم والشكل",
                  order=34)
async def cmd_custom(cx: CommandContext) -> None:
    from zhoo.systems.bank import _need_account
    acc = await _need_account(cx)
    if acc is None:
        return
    p = await prefs(cx.services, cx.user.id)
    await send_card(cx, acc, cx.user.id, cx.user.full_name, cx.user.username, _caption(p),
                    panel_keyboard(p, cx.user.id))


async def _redraw(q, msg: Message, svc: Services, acc, p: dict, kb) -> None:
    from zhoo.systems import space
    u = q.from_user
    key, args = render_args(acc, p, u.id, u.full_name, u.username)
    await space._edit_card(svc, msg, key, _render(args), _caption(p), kb)


async def on_button(q, msg: Message, svc: Services, action: str, arg: str, uid_raw: str) -> None:
    from zhoo.systems.bank import CARDS, account
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.BANK_NOT_YOURS, show_alert=True)
        return
    uid = q.from_user.id
    acc = await account(svc, msg.chat.id, uid)
    if acc is None:
        await q.answer(T.CARD_NO_ACCOUNT, show_alert=True)
        return
    p = await prefs(svc, uid)
    if action == "m":
        await q.answer()
        await _redraw(q, msg, svc, acc, p, styles_keyboard(uid))
        return
    if action == "b":
        await q.answer()
    elif action == "t" and arg in SHORT:
        field = SHORT[arg]
        p[field] = not p[field]
        await _save(svc, uid, p)
        await q.answer(T.CARD_SHOWN if p[field] else T.CARD_HIDDEN)
    elif action == "x":
        p["title"] = None
        await _save(svc, uid, p)
        await q.answer(T.CARD_TITLE_DELETED_SHORT)
    elif action == "s" and arg in CARDS:
        await svc.db.execute("UPDATE bank_accounts SET card = ? WHERE user_id = ?", (arg, uid))
        acc = await account(svc, msg.chat.id, uid)
        await q.answer(CARDS[arg])
    else:
        await q.answer()
        return
    await _redraw(q, msg, svc, acc, p, panel_keyboard(p, uid))


# ── الأوامر النصية: ازل / اظهر ───────────────────────
# لازم الكلام يكون عن البطاقة نفسها، حتى «شيل» و«رجع» بالسوالف العادية ما تشغّل الأمر
_CONTEXT = ("بطاق", "صوره", "صورتي", "خاصتي", "مالتي", "اسمي", "يوزري", "معرفي", "ايديي", "رقمي", "نص البطاق")


def which_field(text: str) -> str | None:
    t = normalize(text or "").lower()
    if not any(normalize(w).lower() in t for w in _CONTEXT):
        return None
    for field, words in _WORDS:
        if any(normalize(w).lower() in t for w in words):
            return field
    return None


async def _toggle_cmd(cx: CommandContext, show: bool) -> None:
    field = which_field(cx.raw_args)
    if field is None or (show and field == "title"):
        return                                           # مو كلام عن البطاقة: زهو تسكت
    from zhoo.systems.bank import _need_account
    acc = await _need_account(cx)
    if acc is None:
        return
    p = await prefs(cx.services, cx.user.id)
    if field == "title":
        if not p["title"]:
            await cx.reply(T.CARD_NO_TITLE)
            return
        p["title"] = None
        msg = T.CARD_TITLE_DELETED
    else:
        if p[field] == show:
            await cx.reply((T.CARD_ALREADY_SHOWN if show else T.CARD_ALREADY_HIDDEN).format(
                what=T.CARD_FIELD_NAMES[field]))
            return
        p[field] = show
        msg = (T.CARD_DONE_SHOW if show else T.CARD_DONE_HIDE).format(what=T.CARD_FIELD_NAMES[field])
    await _save(cx.services, cx.user.id, p)
    await send_card(cx, acc, cx.user.id, cx.user.full_name, cx.user.username, msg + "\n" + T.CARD_HINT)


@registry.command("card_hide", ("ازل", "ازالة", "إزالة", "اخفاء", "إخفاء", "شيل", "اخفي"), section=S, args="text",
                  usage="ازل اسمي من البطاقة", description="تشيل شي من صورة بطاقتك: الاسم، اليوزر، الايدي، الرقم، النص",
                  order=35)
async def cmd_hide(cx: CommandContext) -> None:
    await _toggle_cmd(cx, False)


@registry.command("card_show", ("اظهر", "إظهار", "اظهار", "ارجع", "رجع"), section=S, args="text",
                  usage="اظهر اسمي على البطاقة", description="ترجّع شي شلته من صورة بطاقتك", order=36)
async def cmd_show(cx: CommandContext) -> None:
    await _toggle_cmd(cx, True)


@registry.command("card_title", ("نص البطاقة", "نص البطاقه", "نص بطاقتي", "لقب البطاقة"), section=S, args="text",
                  usage="نص البطاقة ملكة زهو", description=f"تكتب نص قصير على بطاقتك (لحد {TITLE_MAX} حرف)", order=37)
async def cmd_title(cx: CommandContext) -> None:
    from zhoo.core import card_text as CT
    from zhoo.systems.bank import _need_account
    text = " ".join((cx.raw_args or "").split())
    if not text:
        await cx.reply(T.CARD_TITLE_USAGE.format(max=TITLE_MAX))
        return
    acc = await _need_account(cx)
    if acc is None:
        return
    if len(text) > TITLE_MAX:
        await cx.reply(T.CARD_TITLE_LONG.format(max=TITLE_MAX))
        return
    low = text.lower()
    if detector.scan(text) is not None or "http" in low or "t.me" in low or "www." in low or "@" in text:
        await cx.reply(T.CARD_TITLE_BAD)
        return
    if not CT.supported(text).strip():
        await cx.reply(T.CARD_TITLE_CHARS)
        return
    p = await prefs(cx.services, cx.user.id)
    p["title"] = text
    await _save(cx.services, cx.user.id, p)
    await cx.services.audit.log("card_title", chat_id=cx.chat.id, actor_id=cx.user.id, details={"len": len(text)})
    await send_card(cx, acc, cx.user.id, cx.user.full_name, cx.user.username, T.CARD_TITLE_SET + "\n" + T.CARD_HINT)


@registry.command("card_title_del", ("حذف نص البطاقة", "حذف نص البطاقه", "مسح نص البطاقة", "حذف نص بطاقتي"),
                  section=S, description="تمسح النص اللي على بطاقتك", order=38)
async def cmd_title_del(cx: CommandContext) -> None:
    from zhoo.systems.bank import _need_account
    acc = await _need_account(cx)
    if acc is None:
        return
    p = await prefs(cx.services, cx.user.id)
    if not p["title"]:
        await cx.reply(T.CARD_NO_TITLE)
        return
    p["title"] = None
    await _save(cx.services, cx.user.id, p)
    await send_card(cx, acc, cx.user.id, cx.user.full_name, cx.user.username, T.CARD_TITLE_DELETED + "\n" + T.CARD_HINT)

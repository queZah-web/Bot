"""مستويات الحماية: مصدر واحد للكل («الحماية»، «مستوى الحماية»، «حماية مجموعتي»، «الاعداد السريع»).

- خفيفة 🌿: الإغراق والمنشن الجماعي والبوتات والهجوم.
- متوازنة ⭐ (الموصى بها): وياها السب والروابط والإعلانات والإباحي (بالصور هم) والتحقق... وما تضايق السوالف.
- قصوى 🔥: كلشي، لوقت التخريب. من تنطفي ترجع الإعدادات مثل ما جانت.

كل مستوى يضبط الأشياء الموجودة بـ LEVELS بس، وباقي الأقفال (الصور، الملصقات...) ما ينقربون.
قبل أي تغيير نحفظ الإعدادات، فزر «رجوع للسابق» يرجعها.
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from zhoo.core import texts as T
from zhoo.core.context import Services

BACKUP_KEY = "shield_backup"
GUARDS = ("flood", "repeat", "mentions", "captcha")


@dataclass(frozen=True)
class Level:
    guards: frozenset[str]
    locks: dict[str, str]
    swear: str = "off"
    scan: bool = False


_BASE = frozenset({"flood", "mentions"})
_BALANCED = {"bots": "delete", "links": "delete", "ads": "delete", "porn": "mute", "userbot": "delete",
             "channels": "delete", "edit_media": "delete"}
LEVELS: dict[str, Level] = {
    "light": Level(_BASE, {"bots": "delete", "porn": "delete"}),
    "medium": Level(_BASE | {"repeat", "captcha"}, _BALANCED, "warn", True),
    "strict": Level(_BASE | {"repeat", "captcha"},
                    {**_BALANCED, "bots": "kick", "forward": "delete", "foreign": "delete", "emoji": "delete",
                     "numbers": "delete", "inline": "delete", "usernames": "delete", "names": "kick"}, "mute", True),
}
MANAGED = tuple(LEVELS["strict"].locks)
STRICT_ONLY = tuple(k for k in MANAGED if k not in _BALANCED)


# ── القراءة ─────────────────────────────────────────
async def snapshot(svc: Services, chat_id: int) -> dict:
    from zhoo.systems import locks, swear
    get = svc.group_settings.get
    return {"locks": {k: await locks.get_mode(svc, chat_id, k) for k in MANAGED},
            "guards": {k: "1" if await get(chat_id, f"guard_{k}") not in ("0", "") else "0" for k in GUARDS},
            "swear": await swear.get_mode(svc, chat_id),
            "raid": "0" if await get(chat_id, "raid_guard") == "0" else "1",
            "scan": "1" if await get(chat_id, "scan_on") == "1" else "0"}


async def level_of(svc: Services, chat_id: int) -> str | None:
    """أعلى مستوى كل حماياته شغّالة (None = مخصص، أقل من الخفيف)."""
    now = await snapshot(svc, chat_id)
    if now["raid"] == "0":
        return None
    for name in ("strict", "medium", "light"):
        lv = LEVELS[name]
        need = [k for k in lv.locks if not (name == "light" and k == "porn")]    # المجموعة الجديدة = خفيف
        if all(now["guards"][g] == "1" for g in lv.guards) and all(now["locks"][k] for k in need) \
                and (lv.swear == "off" or now["swear"] != "off"):
            return name
    return None


async def _backup(svc: Services, chat_id: int) -> dict | None:
    return json.loads(await svc.group_settings.get(chat_id, BACKUP_KEY) or "null")


async def can_undo(svc: Services, chat_id: int) -> bool:
    return await _backup(svc, chat_id) is not None


async def strict_active(svc: Services, chat_id: int) -> bool:
    """القصوى شغّالة ومحفوظ وياها اللي قبلها (النسخ القديمة ما جانت تكتب to)."""
    saved = await _backup(svc, chat_id)
    return saved is not None and saved.get("to", "strict") == "strict"


# ── التغيير ─────────────────────────────────────────
async def _guard(svc: Services, chat_id: int, key: str, on: bool, by: int) -> None:
    value = "1" if on else "0"
    if await svc.group_settings.get(chat_id, key) != value:
        await svc.group_settings.set(chat_id, key, value, by)


async def scan_on_free(svc: Services, chat_id: int, by: int) -> bool:
    """يشغّل الفحص المجاني إذا يشتغل بهذا السيرفر. ما يلمس فحص مشتغل من قبل."""
    from zhoo.core import eye
    from zhoo.systems import scan
    if await scan.enabled(svc, chat_id):
        return True
    try:
        await scan.classify_local(svc, [scan._probe()])
    except eye.EyeError:
        return False
    await svc.group_settings.set(chat_id, "scan_cloud", "0", by)
    await svc.group_settings.set(chat_id, "scan_on", "1", by)
    return True


async def apply(svc: Services, bot, chat_id: int, level: str, by: int, *, only_up: bool = False) -> list[str]:
    """يطبّق مستوى ويرجع أسماء اللي تغيّر. اختيار المالك الأقوى من المستوى يبقى.
    only_up: يقوّي بس وما يطفي أي شي (الاعداد السريع)."""
    from zhoo.systems import locks, swear
    before = await snapshot(svc, chat_id)
    lv = LEVELS[level]
    in_strict = await strict_active(svc, chat_id)
    if in_strict and level != "strict" and not only_up:       # نطلع من القصوى أول، حتى ما تبقى عقوباتها
        await _write(svc, bot, chat_id, await _backup(svc, chat_id), by)
        in_strict = False
    if not in_strict:
        saved = {**await snapshot(svc, chat_id), "to": level}
    for key in MANAGED:
        if key in lv.locks:
            await locks.strengthen(svc, bot, chat_id, key, lv.locks[key], by)
        elif not only_up:
            await locks.set_mode(svc, bot, chat_id, key, None, by)
    for key in GUARDS:
        if key in lv.guards or not only_up:
            await _guard(svc, chat_id, f"guard_{key}", key in lv.guards, by)
    await _guard(svc, chat_id, "raid_guard", True, by)
    current = await swear.get_mode(svc, chat_id)
    if lv.swear == "off":
        if current != "off" and not only_up:
            await swear.set_mode(svc, chat_id, "off", by)
    elif swear.MODES.index(current) < swear.MODES.index(lv.swear):
        await swear.set_mode(svc, chat_id, lv.swear, by)
    if lv.scan:
        await scan_on_free(svc, chat_id, by)
    done = changes(before, await snapshot(svc, chat_id))
    if done and not in_strict:           # الضغط مرتين ما يضيّع الأصل
        await svc.group_settings.set(chat_id, BACKUP_KEY, json.dumps(saved), by)
    await svc.audit.log("setting", chat_id=chat_id, actor_id=by, details={"key": "guard_level", "to": level})
    return done


async def _write(svc: Services, bot, chat_id: int, saved: dict, by: int) -> None:
    from zhoo.systems import locks, swear
    for key, mode in saved["locks"].items():
        await locks.set_mode(svc, bot, chat_id, key, mode, by)
    for key, value in saved["guards"].items():
        await _guard(svc, chat_id, f"guard_{key}", value not in ("0", ""), by)
    if saved.get("swear") and await swear.get_mode(svc, chat_id) != saved["swear"]:
        await swear.set_mode(svc, chat_id, saved["swear"], by)
    if saved.get("raid"):
        await _guard(svc, chat_id, "raid_guard", saved["raid"] != "0", by)
    if saved.get("scan"):
        await _guard(svc, chat_id, "scan_on", saved["scan"] == "1", by)


async def undo(svc: Services, bot, chat_id: int, by: int) -> list[str] | None:
    """يرجع اللي قبل آخر مستوى. None = ماكو شي محفوظ."""
    saved = await _backup(svc, chat_id)
    if saved is None:
        return None
    before = await snapshot(svc, chat_id)
    await _write(svc, bot, chat_id, saved, by)
    await svc.group_settings.set(chat_id, BACKUP_KEY, "", by)
    await svc.audit.log("setting", chat_id=chat_id, actor_id=by, details={"key": "guard_level", "to": "undo"})
    return changes(before, await snapshot(svc, chat_id))


def changes(a: dict, b: dict) -> list[str]:
    from zhoo.systems import locks
    out = [f"{locks.LOCK_MAP[k].emoji} {locks.LOCK_MAP[k].name}" for k in b["locks"] if a["locks"][k] != b["locks"][k]]
    out += [T.SHIELD_GUARD_NAMES[k] for k in GUARDS if a["guards"][k] != b["guards"][k]]
    out += [name for k, name in (("swear", T.SHIELD_SWEAR), ("raid", T.SHIELD_RAID), ("scan", T.STATUS_SCAN))
            if a[k] != b[k]]
    return out

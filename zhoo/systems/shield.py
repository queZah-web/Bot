"""درع المجموعة 🛡 ولوحة الحالة.

«حماية مجموعتي» ← تشغّل كل اللي يحمي المجموعة بضغطة وحدة (وتطلع قائمة باللي اشتغل)
«الغاء حماية مجموعتي» ← ترجع الإعدادات مثل ما جانت قبل الدرع
«الحالة» ← كل شي بالمجموعة: شغّال ✅ لو مطفي ▫️ (الحماية، الأقفال، السب، الميزات...)
"""
from __future__ import annotations

import json

from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext, Services
from zhoo.core.fmt import mention
from zhoo.core.ranks import Rank

S = "protect"
SHIELD_RANK = Rank.OWNER

# الأقفال اللي يشغّلها الدرع (المفتاح، الوضع)
SHIELD_LOCKS: tuple[tuple[str, str], ...] = (
    ("links", "delete"), ("ads", "delete"), ("porn", "mute"), ("userbot", "delete"), ("channels", "delete"),
    ("foreign", "delete"), ("emoji", "delete"), ("numbers", "delete"), ("inline", "delete"),
    ("edit_media", "delete"), ("names", "kick"), ("bots", "kick"), ("usernames", "delete"),
)
BACKUP_KEY = "shield_backup"
SHIELD_GUARDS = ("flood", "repeat", "mentions", "captcha")


async def apply_shield(svc: Services, bot, chat_id: int, by: int, on: bool) -> list[str]:
    """يرجع أسماء اللي تغيّر (حتى تنعرض بالرد)."""
    from zhoo.systems import locks, swear
    if not on:
        return await _restore(svc, bot, chat_id, by)
    done: list[str] = []
    before = {"locks": {k: await locks.get_mode(svc, chat_id, k) for k, _ in SHIELD_LOCKS},
              "guards": {k: await svc.group_settings.get(chat_id, f"guard_{k}") for k in SHIELD_GUARDS},
              "swear": await swear.get_mode(svc, chat_id), "raid": await svc.group_settings.get(chat_id, "raid_guard")}
    for key, mode in SHIELD_LOCKS:
        lock = locks.LOCK_MAP[key]
        result = await locks.strengthen(svc, bot, chat_id, key, mode, by)
        if result == "ok":
            done.append(f"{lock.emoji} {lock.name}")
    for key in SHIELD_GUARDS:
        if await svc.group_settings.get(chat_id, f"guard_{key}") in ("0", ""):
            await svc.group_settings.set(chat_id, f"guard_{key}", "1", by)
            done.append(T.SHIELD_GUARD_NAMES[key])
    if before["swear"] == "off":
        await swear.set_mode(svc, chat_id, "mute", by)
        done.append(T.SHIELD_SWEAR)
    if before["raid"] == "0":
        await svc.group_settings.set(chat_id, "raid_guard", "1", by)
        done.append(T.SHIELD_RAID)
    if not await svc.group_settings.get(chat_id, BACKUP_KEY):     # تشغيله مرتين ما يضيّع الأصل
        await svc.group_settings.set(chat_id, BACKUP_KEY, json.dumps(before), by)
    await svc.audit.log("shield_on", chat_id=chat_id, actor_id=by, details={"n": len(done)})
    return done


# درع اشتغل قبل ما نحفظ الإعدادات السابقة: نرجع للخفيف (والبوتات تبقى ممنوعة)
_LIGHT = {"locks": {k: "delete" if k == "bots" else None for k, _ in SHIELD_LOCKS},
          "guards": {"flood": "1", "mentions": "1", "repeat": "0", "captcha": "0"}, "swear": None, "raid": None}


async def _restore(svc: Services, bot, chat_id: int, by: int) -> list[str]:
    from zhoo.systems import locks, swear
    gs, done = svc.group_settings, []
    before = json.loads(await gs.get(chat_id, BACKUP_KEY) or "null") or _LIGHT
    for key, mode in before["locks"].items():
        if await locks.set_mode(svc, bot, chat_id, key, mode, by) == "ok":
            done.append(locks.LOCK_MAP[key].name)
    for key, value in before["guards"].items():
        if await gs.get(chat_id, f"guard_{key}") != value:
            await gs.set(chat_id, f"guard_{key}", value, by)
            done.append(T.SHIELD_GUARD_NAMES[key])
    if before["swear"] and await swear.get_mode(svc, chat_id) != before["swear"]:
        await swear.set_mode(svc, chat_id, before["swear"], by)
        done.append(T.SHIELD_SWEAR)
    if before["raid"] and await gs.get(chat_id, "raid_guard") != before["raid"]:
        await gs.set(chat_id, "raid_guard", before["raid"], by)
        done.append(T.SHIELD_RAID)
    await gs.set(chat_id, BACKUP_KEY, "", by)
    await svc.audit.log("shield_off", chat_id=chat_id, actor_id=by, details={"n": len(done)})
    return done


@registry.command("shield_on", ("حماية مجموعتي", "حمايه مجموعتي", "الحماية القصوى", "حماية قصوى", "درع المجموعة"),
                  section=S, min_rank=SHIELD_RANK,
                  description="يشغّل كل شي يحمي المجموعة بضغطة وحدة 🛡", order=0)
async def cmd_shield_on(cx: CommandContext) -> None:
    rights = await cx.services.perms.bot_rights(cx.bot, cx.chat.id)
    done = await apply_shield(cx.services, cx.bot, cx.chat.id, cx.user.id, True)
    items = "\n".join(f"✅ {x}" for x in done) or T.SHIELD_ALREADY
    note = ""
    if rights is None or not (rights.can_delete_messages and rights.can_restrict_members):
        note = "\n" + T.SHIELD_NEED_RIGHTS
    await cx.reply(T.SHIELD_ON.format(items=items, actor=mention(cx.user.id, cx.user.full_name)) + note)


@registry.command("shield_off", ("الغاء حماية مجموعتي", "إلغاء حماية مجموعتي", "الغاء الحماية القصوى"),
                  section=S, min_rank=SHIELD_RANK, description="يرجع الإعدادات مثل ما جانت قبل الدرع", order=1)
async def cmd_shield_off(cx: CommandContext) -> None:
    done = await apply_shield(cx.services, cx.bot, cx.chat.id, cx.user.id, False)
    await cx.reply(T.SHIELD_OFF.format(n=len(done), actor=mention(cx.user.id, cx.user.full_name)))


# ── لوحة الحالة ─────────────────────────────────────
def _mark(on: bool) -> str:
    return "✅" if on else "▫️"


async def status_text(svc: Services, chat_id: int, title: str) -> str:
    from zhoo.systems import botstate, channels, features, federation, locks, scan, swear
    gs = svc.group_settings
    get = gs.get
    state = await botstate.get_state(svc, chat_id)
    blocks = [T.STATUS_HEAD.format(title=title, state=T.GROUP_STATES.get(state, state))]

    # الحماية
    swear_mode = await swear.get_mode(svc, chat_id)
    fsub = len(await channels.load(svc, chat_id))
    fed = await federation.fed_of(svc, chat_id)
    night = await get(chat_id, "night_on") == "1"
    prot = [
        f"{_mark(swear_mode != 'off')} {T.STATUS_SWEAR}" + (f" ⋅ {T.SWEAR_MODES.get(swear_mode, swear_mode)}"
                                                         if swear_mode != "off" else ""),
        f"{_mark(await scan.enabled(svc, chat_id))} {T.STATUS_SCAN}",
        f"{_mark(await get(chat_id, 'guard_captcha') == '1')} {T.SHIELD_GUARD_NAMES['captcha']}",
        f"{_mark(await get(chat_id, 'guard_flood') == '1')} {T.SHIELD_GUARD_NAMES['flood']}",
        f"{_mark(await get(chat_id, 'guard_repeat') == '1')} {T.SHIELD_GUARD_NAMES['repeat']}",
        f"{_mark(await get(chat_id, 'guard_mentions') == '1')} {T.SHIELD_GUARD_NAMES['mentions']}",
        f"{_mark(await get(chat_id, 'raid_guard') != '0')} {T.SHIELD_RAID}",
        f"{_mark(night)} {T.STATUS_NIGHT}" + (f" ⋅ {await gs.get_int(chat_id, 'night_from')}–"
                                             f"{await gs.get_int(chat_id, 'night_to')}" if night else ""),
        f"{_mark(fsub > 0)} {T.STATUS_FSUB}" + (f" ⋅ {fsub}" if fsub else ""),
        f"{_mark(fed is not None)} {T.STATUS_FED}",
        f"{_mark(bool(await get(chat_id, 'log_channel')))} {T.STATUS_LOG}",
    ]
    blocks.append(T.HELP_BLOCK.format(title=T.STATUS_PROTECT, cmds="\n".join(prot)))

    # الأقفال: المقفولة بوضعها، والمفتوحة بسطر
    on, off = [], []
    for lock in locks.LOCKS:
        mode = await locks.get_mode(svc, chat_id, lock.key)
        if mode:
            icon, name = T.LOCK_MODES[mode]
            on.append(f"🔒 {lock.name} ⋅ {icon} {name}")
        else:
            off.append(lock.name)
    lock_lines = on[:]
    if off:
        lock_lines.append(f"🔓 {T.STATUS_OPEN}: " + " | ".join(off))
    blocks.append(T.HELP_BLOCK.format(title=T.STATUS_LOCKS.format(n=len(on), total=len(locks.LOCKS)),
                                      cmds="\n".join(lock_lines)))

    # الميزات
    feats = []
    for key, label in (("games_on", "الألعاب"), ("economy_on", "الاقتصاد والبنك"), ("levels_on", "المستويات"),
                       ("welcome_on", "الترحيب"), ("goodbye_on", "التوديع"), ("birthdays_on", "تهاني أعياد الميلاد"),
                       ("pairs_on", "الارتباط"), ("ai_on", "الذكاء")):
        feats.append(f"{_mark(await get(chat_id, key) not in ('0', ''))} {label}")
    for f in features.FEATURES:
        if f.setting is None:
            feats.append(f"{_mark(await features.enabled(svc, chat_id, f.key))} {f.name}")
    blocks.append(T.HELP_BLOCK.format(title=T.STATUS_FEATURES, cmds="\n".join(feats)))
    return "\n\n".join(blocks) + T.STATUS_FOOTER


@registry.command("status_panel", ("الحالة", "الحاله", "المفعل", "شنو المفعل", "المفعل والمطفي", "لوحة الحالة"),
                  section="group", min_rank=Rank.ADMIN,
                  description="كل شي بالمجموعة: شغّال ✅ لو مطفي ▫️", order=0)
async def cmd_status(cx: CommandContext) -> None:
    from zhoo.core.fmt import esc
    await cx.reply(await status_text(cx.services, cx.chat.id, esc(cx.chat.title or "")))

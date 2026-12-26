"""إعدادات مستقلة لكل مجموعة مع ذاكرة مؤقتة وسجل تغييرات."""
from __future__ import annotations

from zhoo.database.db import Database, now

DEFAULTS: dict[str, str] = {
    "warn_limit": "3",
    "warn_action": "mute",   # mute | kick | ban
    # الحماية (المستوى الخفيف افتراضياً حتى ما تنزعج المجموعات الجديدة)
    "guard_flood": "1",
    "guard_repeat": "0",
    "guard_links": "0",
    "guard_forward": "0",
    "guard_mentions": "1",
    "guard_bots": "1",
    "guard_captcha": "0",
    "link_whitelist": "",
    "link_denied": "",         # من المواقع المسموحة أصلاً (يوتيوب وتيك توك) والمالك منعها
    "link_block_all": "0",     # 1 = ولا رابط، حتى المسموح
    # الأقفال
    "lock_photos": "0", "lock_videos": "0", "lock_gifs": "0", "lock_stickers": "0",
    "lock_voice": "0", "lock_audio": "0", "lock_files": "0", "lock_contacts": "0",
    "lock_locations": "0", "lock_polls": "0", "lock_service": "0", "lock_chat": "0", "lock_reactions": "0",
    # الترحيب والقوانين
    "welcome_on": "1",
    "welcome_text": "",
    "welcome_image": "1",
    "welcome_autodel": "0",  # الترحيب ينحذف بعد ما يشوفه صاحبه    # الترحيب ويه صورة باسم العضو
    "goodbye_on": "0",
    "goodbye_text": "",
    "rules": "",
    "invite_link": "",
    "id_template": "",       # كليشة الايدي الخاصة (فارغة = الأصلية)
    "force_channels": "",    # الاشتراك الإجباري (JSON)
    # السب: off | smart | delete | mute | ban
    "swear_mode": "off",
    "insult_mode": "",    # قفل الإهانات (فارغ = يتبع قفل السب، للمجموعات القديمة)
    "swear_custom": "",   # (قديم) ينتقل تلقائياً لجدول swear_words
    "swear_allow": "",    # كلمات مسموحة بهاي المجموعة
    # عقوبة كل فئة بالوضع الذكي: gradual | mute | ban | delete | off
    "swear_l1": "gradual", "swear_l2": "gradual", "swear_l3": "mute",
    # التفاعل الاجتماعي
    "pairs_on": "0",
    # حالة زهو: on | paused | disabled
    "bot_state": "on",
    # الألعاب والمستويات
    "games_on": "1",
    "levels_on": "1",
    "levelup_notice": "1",
    "daily_riddle": "",   # YYYY-MM-DD:user_id لأول واحد حل لغز اليوم
    # الاقتصاد
    "economy_on": "1",
    # الذكاء الاصطناعي (مطفي افتراضياً)
    "ai_on": "0",
    "ai_kb": "",
    "ai_daily": "50",
    # الحارس: صد الهجوم، الوضع الليلي، انتهاء التحذيرات، قناة السجل
    "scan_on": "0", "scan_cloud": "0", "lock_gore": "0",
    "raid_guard": "1", "raid_until": "0",
    "night_on": "0", "night_from": "2", "night_to": "8", "night_active": "0",
    "warn_expiry_days": "0",
    "log_channel": "",
    "birthdays_on": "1",
    "lock_ads": "0", "lock_numbers": "0", "lock_foreign": "0", "lock_emoji": "0", "lock_spoiler": "0",
    "lock_channels": "0", "lock_dice": "0", "lock_stories": "0", "lock_names": "0", "tags_locked": "0",
    "botcmd_lock": "0", "botcmd_block": "", "botcmd_allow_bots": "", "botcmd_allow_cmds": "",
}


class GroupSettingsRepo:
    def __init__(self, db: Database):
        self.db = db
        self._cache: dict[tuple[int, str], str] = {}

    async def get(self, chat_id: int, key: str) -> str:
        ck = (chat_id, key)
        if ck in self._cache:
            return self._cache[ck]
        value = await self.db.fetchval(
            "SELECT value FROM group_settings WHERE chat_id = ? AND key = ?", (chat_id, key)
        )
        if value is None:
            value = DEFAULTS.get(key, "")
        if len(self._cache) > 20_000:
            self._cache.clear()
        self._cache[ck] = value
        return value

    async def get_int(self, chat_id: int, key: str) -> int:
        try:
            return int(await self.get(chat_id, key))
        except ValueError:
            return int(DEFAULTS[key])

    async def set(self, chat_id: int, key: str, value: str, by: int) -> str:
        """يحفظ القيمة ويرجع القيمة السابقة."""
        previous = await self.get(chat_id, key)
        await self.db.execute(
            "INSERT INTO group_settings (chat_id, key, value, updated_by, updated_at) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT (chat_id, key) DO UPDATE SET value = excluded.value, "
            "updated_by = excluded.updated_by, updated_at = excluded.updated_at",
            (chat_id, key, value, by, now()),
        )
        self._cache[(chat_id, key)] = value
        return previous

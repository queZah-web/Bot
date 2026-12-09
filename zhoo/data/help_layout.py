"""ترتيب قائمة الأوامر: كل قسم ← مجموعات 『 』 ← مفاتيح الأوامر.

- الأمر اللي ما إله مكان هنا يطلع تلقائياً بـ 『 أخرى 』 (فما يضيع أي أمر جديد).
- HIGHLIGHTS: الأوامر اللي تطلع بالقائمة الرئيسية لكل قسم.
"""
from __future__ import annotations

LAYOUT: dict[str, list[tuple[str, list[str]]]] = {
    "general": [
        ("المعلومات", ["id", "my_rank", "their_rank", "activity", "top_active", "about"]),
        ("كليشة الايدي", ["id_tpl_show", "id_tpl_set", "id_tpl_reset"]),
        ("زهو", ["help", "explain", "zhoo"]),
    ],
    "ranks": [
        ("الرفع", ["promote_vip", "promote_admin", "promote_supervisor", "promote_manager",
                   "promote_general_manager", "promote_owner", "promote_primary_owner"]),
        ("التنزيل", ["demote"]),
        ("القوائم", ["staff", "list_vip", "list_admin", "list_supervisor", "list_manager",
                     "list_general_manager", "list_owner", "list_primary_owner"]),
        ("الصلاحيات", ["perms_panel", "my_perms"]),
        ("المشكوك فيهم", ["promote_suspect", "demote_suspect", "list_suspects"]),
        ("مسح الرتب", ["clear_vip", "clear_admin", "clear_supervisor", "clear_manager",
                       "clear_general_manager", "clear_owner", "clear_primary_owner", "clear_ranks"]),
    ],
    "punish": [
        ("الأعضاء", ["ban", "kick", "mute", "restrict"]),
        ("الفك", ["unban", "unmute", "unrestrict", "lift_all"]),
        ("التحذيرات", ["warn", "my_warns", "their_warns", "clear_warns", "warn_limit", "warn_action",
                       "warn_expiry"]),
        ("القوائم", ["punish_panel", "list_banned", "list_muted", "list_restricted", "list_warned",
                     "clear_banned", "clear_muted", "punish_log", "inspect"]),
        ("الرسائل والمنع", ["purge", "filter_add", "filter_del", "filter_list", "filter_clear"]),
        ("التنظيف", ["bots_list", "kick_bots", "kick_deleted"]),
    ],
    "protect": [
        ("الحماية", ["guard_panel", "guard_level", "guard_log"]),
        ("الروابط", ["allow_link", "deny_link", "list_links"]),
        ("الاشتراك الإجباري", ["fsub_add", "fsub_remove", "fsub_list", "fsub_clear"]),
        ("صد الهجوم", ["raid_on", "raid_off", "raid_end"]),
        ("الوضع الليلي", ["night_on", "night_off", "night_status"]),
    ],
    "locks": [
        ("الأقفال", ["locks_panel", "locks_status", "lock_one", "unlock_one", "lock_all", "unlock_all"]),
        ("الوسائط", ["lock_media", "unlock_media"]),
        ("السب", ["swear_lock", "swear_unlock", "swear_log", "swear_log_clear", "swear_test"]),
        ("قاموس السب", ["swear_add", "swear_remove", "swear_allow", "swear_unallow", "swear_words"]),
    ],
    "group": [
        ("الإعدادات", ["settings", "quick_setup", "features_panel", "feature_on", "feature_off"]),
        ("المجموعة", ["group_info", "stats", "creator", "group_report", "export_members"]),
        ("القوانين والرابط", ["rules", "rules_set", "rules_del", "link", "link_set", "link_del", "link_create"]),
        ("تعديل المجموعة", ["chat_title", "chat_photo", "chat_bio"]),
        ("التثبيت", ["pin", "unpin", "unpin_all"]),
        ("حالة زهو", ["bot_pause", "bot_resume", "bot_disable", "bot_enable", "greet_off", "greet_on"]),
        ("قناة السجل", ["log_set", "log_show", "log_clear"]),
        ("أدوات", ["mention_all", "mention_stop", "time", "date", "calc", "azkar_now", "kickme"]),
        ("التحميل", ["youtube", "tiktok", "soundcloud"]),
    ],
    "welcome": [
        ("الترحيب", ["welcome_status", "welcome_set", "welcome_on", "welcome_off", "welcome_reset"]),
        ("التوديع", ["goodbye_status", "goodbye_set", "goodbye_on", "goodbye_off", "goodbye_reset"]),
    ],
    "replies": [
        ("الردود", ["reply_add", "reply_del", "reply_list", "reply_clear"]),
        ("الردود المميزة", ["reply_add_special", "reply_del_special", "reply_list_special", "reply_clear_special"]),
        ("ردود زهو", ["zhoo_reply_add_group", "zhoo_reply_del_group", "zhoo_reply_list", "zhoo_reply_add",
                      "zhoo_reply_del", "noreply_on", "noreply_off"]),
        ("الاختصارات", ["alias_add", "alias_del", "alias_list", "alias_clear"]),
    ],
    "ai": [
        ("الذكاء", ["ai_ask", "ai_summary", "ai_reply", "ai_ideas", "ai_classify", "ai_settings"]),
        ("معلومات الذكاء", ["ai_kb_set", "ai_kb_show", "ai_kb_del"]),
        ("التشغيل", ["ai_on", "ai_off", "ai_limit"]),
    ],
    "social": [
        ("الملف", ["profile", "their_profile", "bio_set", "bio_del", "avatar", "their_avatar"]),
        ("الشكر والتقييم", ["thanks", "top_thanked", "rate", "top_rated"]),
        ("الارتباط", ["pair_request", "pair_unlink", "pair_show", "pair_hide", "pair_unhide", "pairs_list",
                      "pairs_on", "pairs_off"]),
        ("الاقتراحات والشكاوى", ["suggest", "suggestions", "complain", "complaints", "complaint_close"]),
        ("متفرقات", ["star_today", "wisdom", "random_fact", "whoadded", "their_adder", "poll", "poll_public"]),
    ],
    "games": [
        ("القائمة", ["games_menu", "game_stop", "board_wins", "games_on", "games_off"]),
        ("الثقافة", ["game_quiz", "game_quiz_easy", "game_quiz_medium", "game_quiz_hard", "game_space",
                     "game_capital", "game_flag", "game_truefalse", "game_proverb"]),
        ("الكلمات والسرعة", ["game_scramble", "game_split", "game_opposite", "game_typing", "game_picture"]),
        ("الذكاء والأرقام", ["game_math", "game_count", "game_guess", "game_riddle", "game_daily", "game_duel"]),
        ("التسلية", ["fun_love", "fun_beauty", "fun_smart", "fun_kind", "fun_luck_pct", "fun_luck",
                     "fun_choose", "kt", "honesty", "would_you"]),
        ("صور اللعبة", ["game_pic_add_group", "game_pic_del_group", "game_pic_list", "game_pic_add",
                        "game_pic_del"]),
    ],
    "levels": [
        ("المستوى", ["my_level", "their_level", "titles"]),
        ("الترتيب", ["board_all", "board_week", "board_month"]),
        ("الإعدادات", ["levels_on", "levels_off", "levelup_on", "levelup_off"]),
    ],
    "economy": [
        ("المحفظة", ["wallet", "their_wallet", "daily", "missions", "tx_history", "transfer", "richest"]),
        ("المتجر", ["shop", "inventory", "custom_title"]),
        ("البنك", ["bank_menu", "bank_open", "bank_me", "bank_their", "bank_card", "bank_deposit",
                   "bank_withdraw", "bank_interest"]),
        ("الكسب", ["bank_tip", "bank_treasure", "bank_wheel"]),
        ("المخاطرة", ["bank_luck", "bank_invest", "bank_speculate"]),
        ("الزرف", ["bank_rob", "bank_shield", "bank_thieves"]),
        ("السوق", ["market", "market_buy", "market_sell", "assets_mine", "passive_income", "net_worth", "describe"]),
        ("البورصة", ["stocks", "stock_card", "stock_buy", "stock_sell", "stock_mine"]),
        ("المزاد والمقايضة", ["auction_start", "auction_bid", "auction_show", "auction_cancel", "barter"]),
        ("الإدارة", ["eco_give", "eco_take", "economy_on", "economy_off"]),
    ],
    "space": [
        ("الكون", ["space_menu", "space_galaxy", "space_planet", "space_explore", "space_sales"]),
        ("البيع والشراء", ["space_buy", "space_sell", "space_list", "space_unlist", "space_market"]),
        ("الإمبراطورية", ["space_mine", "space_theirs", "space_emperors"]),
        ("الأبعاد", ["dims", "dims_market", "dims_travel", "dims_cargo", "dims_upgrade"]),
        ("معلومات", ["cosmic_fact"]),
    ],
    "dev": [
        ("المركز", ["owner_panel", "health", "audit", "my_groups", "global_report"]),
        ("الصيانة والنسخ", ["maint_on", "maint_off", "backup", "restore"]),
        ("الإذاعة والمساعدين", ["broadcast", "helper_add", "helper_remove", "helpers_list", "ai_usage"]),
        ("السب العام", ["dev_swear_add", "dev_swear_remove"]),
    ],
}

# القائمة الرئيسية: أهم أوامر كل قسم
HIGHLIGHTS: dict[str, list[str]] = {
    "general": ["id", "my_rank", "activity", "top_active", "about"],
    "ranks": ["promote_vip", "promote_admin", "promote_manager", "demote", "staff"],
    "punish": ["ban", "kick", "mute", "restrict", "warn", "purge"],
    "protect": ["guard_panel", "raid_on", "night_on", "fsub_add"],
    "locks": ["lock_one", "unlock_one", "lock_media", "swear_lock", "locks_panel"],
    "group": ["settings", "rules", "link", "pin", "group_info", "stats"],
    "welcome": ["welcome_set", "goodbye_set"],
    "replies": ["reply_add", "reply_add_special", "alias_add", "noreply_on"],
    "ai": ["ai_ask", "ai_summary"],
    "social": ["profile", "thanks", "rate", "pair_request", "star_today", "wisdom"],
    "games": ["games_menu", "game_quiz", "game_picture", "would_you", "honesty", "fun_love"],
    "levels": ["my_level", "board_all"],
    "economy": ["bank_menu", "wallet", "market", "stocks", "auction_start", "barter"],
    "space": ["space_menu", "space_explore", "space_mine", "dims"],
    "dev": ["owner_panel", "broadcast", "backup"],
}

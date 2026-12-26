"""كل نصوص زهو في مكان واحد حتى يسهل تعديلها.

شخصية زهو: بنت عراقية راقية، مهذبة، هادئة وواثقة 🤍
- الردود والكلام: لهجة عراقية خالصة + فصحى (بدون أي لهجة ثانية).
- الأوامر، أسماء الأقسام، الأزرار، والخيارات: فصحى.
- العناوين المهمة مزخرفة بالتشكيل والتطويل (مثل: تَـمَّ الـكَـتْـم).
"""
from __future__ import annotations

LINE = "─── ⋆⋅🤍⋅⋆ ───"
BULLET = "◈"
FLOWER = "✿"

BOT_NAME = "زَهـو"
BOT_NAME_EN = "ZHOO"


def title(text: str, emoji: str = "") -> str:
    """عنوان مزخرف موحد لكل الرسائل."""
    return f"{FLOWER} <b>{text}</b> {emoji}".rstrip()


# ── عام ───────────────────────────────────────────
START_PRIVATE = (
    "✦ <b>ZHOO</b> 🎀\n\n"
    "هلا بيك {name} 🤍\n"
    f"آني <b>{BOT_NAME}</b>، بوت حماية وإدارة وتسلية للمجموعات\n\n"
    "『 الحماية 』\n"
    "قفل السب | صد الهجوم | الأقفال | التحقق\n\n"
    "『 الإدارة 』\n"
    "الرتب | العقوبات | قناة السجل | الوضع الليلي\n\n"
    "『 التسلية 』\n"
    "17 لعبة | البنك | البورصة | الكون | الأبعاد\n\n"
    "━━━━━━━━━━━━━━\n"
    "1️⃣ ضيفني لمجموعتك من الزر الجوه\n"
    "2️⃣ ارفعني <b>مشرفة</b> بكل الصلاحيات\n"
    "3️⃣ اكتب <code>الاعداد السريع</code> ثم <code>الاوامر</code> 🌸\n"
    "<b>ZHOO BOT</b>"
)

START_GROUP = (
    "✦ <b>ZHOO</b> 🎀\n"
    "هلا بيك 🤍 آني زهو\n"
    "اكتب <code>الاوامر</code> وأطلعلك كلشي مرتب ✨"
)

ABOUT = (
    "✦ <b>ZHOO</b> 🎀\n\n"
    "『 عن زهو 』\n"
    "الإصدار: <code>{version}</code>\n"
    "المجموعات: <b>{groups}</b> | المستخدمين: <b>{users}</b>\n"
    "شغّالة من: <b>{uptime}</b>\n\n"
    "『 الأمان 』\n"
    "كل عملية إدارية تنحفظ بسجل، والصلاحيات مضبوطة ومرتبة 🔐\n\n"
    "━━━━━━━━━━━━━━\n"
    "<b>ZHOO BOT</b>"
)

ADDED_TO_GROUP = (
    title("هلا بيكم، آني زهو", "🤍") + "\n"
    f"{LINE}\n"
    f"{BULLET} فرحانة هوايه بوجودي ويا <b>{{title}}</b> 🌸\n"
    f"{BULLET} حتى أگدر أخدمكم صح، ارفعوني <b>مشرفة</b> وانطوني هاي الصلاحيات:\n"
    "    ▫️ حذف الرسائل\n"
    "    ▫️ حظر المستخدمين\n"
    "    ▫️ دعوة المستخدمين وتثبيت الرسائل\n"
    f"{LINE}\n"
    f"{BULLET} وبعدها اكتبوا <code>الاوامر</code> ✨\n"
    f"<i>للعلم: مالك زهو توصله معلومات المجموعة، ويگدر يدخلها للمتابعة والمساعدة، ودخوله ينعلن هنا</i>"
)

PROMOTED_BOT = f"{BULLET} تسلمون على الثقة 🤍 هسه صرت جاهزة أخدمكم بكل صلاحياتي ✨"

ZHOO_REPLIES = (
    "آني هنا 🤍",
    "زهو بالخدمة دايماً 🎀",
    "تفضّل {name}، شلون أگدر أساعدك؟ 🌸",
    "حاضرة ✨",
    "موجودة، لا تشيل هم 🛡",
    "هلا بيك، أسمعك 🤍",
    "نعم {name}؟ تفضّل 🌷",
    "نعم، شنو تحتاج؟ 🤍",
    "هنا، ما أطلع من المجموعة أبداً 🛡",
    "يا هلا {name}، آمرني 🎀",
    "حاضرة ومنتبهة، تفضّل ✨",
    "زهو وياك، اكتب «الاوامر» إذا تريد تشوف كلشي 🌸",
    "موجودة {name} 🌙 عيني على المجموعة",
    "هلا والله، تفضّل 🌷",
    "آني هنا وأسمعك 🎀",
    "تفضّل {name}، شنو أگدر أسويلك؟ ✨",
    "أمرك، بس گول 🤍",
)

STALE = "هاي القائمة قديمة، اطلب وحدة جديدة 🌸"
NO_COMMANDS_FOR_RANK = f"{BULLET} ماكو أوامر متاحة لرتبتك بهذا القسم 🌸"
NONE_VALUE = "ماكو"

# ── الأخطاء والرفض ──────────────────────────────────
NO_PERMISSION = f"{BULLET} اعذرني، هذا الأمر يحتاج رتبة <b>{{rank}}</b> أو أعلى 🔐"
GROUP_ONLY = f"{BULLET} هذا الأمر يشتغل بالمجموعات بس 🌸"
PRIVATE_ONLY = f"{BULLET} هذا الأمر يشتغل بالخاص بس 🔒"
MAINTENANCE = f"{BULLET} زهو هسه بالصيانة 🛠 راجعتلكم قريب إن شاء الله 🤍"
ANON_ADMIN = f"{BULLET} انت مشرف مخفي 🥷 طفّي خيار «البقاء مجهولاً» حتى أعرف رتبتك"
SLOW_DOWN = "على مهلك شوية 🌸"
GENERIC_ERROR = f"{BULLET} صار خلل بسيط، ممكن تعيدها مرة ثانية؟ 🤍"

NEED_TARGET = (
    f"{BULLET} حدّدلي الشخص رجاءً: رد على رسالته، أو اكتب يوزره أو الايدي مالته 🌸\n"
    f"{BULLET} مثال: <code>{{example}}</code>"
)
TARGET_NOT_FOUND = f"{BULLET} ما لگيت هذا الشخص 🤍 تأكد من اليوزر أو الايدي"
TARGET_IS_CHANNEL = f"{BULLET} هاي رسالة قناة، مو شخص 📢"

# ── الرتب ──────────────────────────────────────────
RANK_SELF = f"{BULLET} ما يصير تغيّر رتبتك بنفسك 🌸"
RANK_BOT = f"{BULLET} البوتات ما تنرفع ولا تنزل 🤖"
RANK_PROTECTED = f"{BULLET} {{mention}} رتبته محمية ({{rank}}) وما تتغير 🛡"
RANK_TARGET_HIGHER = f"{BULLET} اعذرني، رتبة {{mention}} ({{rank}}) أعلى منك أو بقدّك 🤍"
RANK_CANT_GRANT = f"{BULLET} ما تگدر ترفع لرتبة <b>{{rank}}</b>، لازم رتبتك تكون أعلى منها 🔐"
RANK_SAME = f"{BULLET} {{mention}} هو أصلاً <b>{{rank}}</b> ✨"
RANK_BELOW_FLOOR = (
    f"{BULLET} {{mention}} مشرف بتيليجرام، فرتبته ما تنزل عن <b>{{rank}}</b>\n"
    f"{BULLET} نزّله من إشراف تيليجرام أول"
)
RANK_NOT_THAT = f"{BULLET} {{mention}} مو <b>{{rank}}</b> أصلاً 🌸"

RANK_PROMOTED = (
    title("تَـمَّ الـرَّفْـع بِـنَـجَـاح", "🎀") + "\n"
    f"{LINE}\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} الرتبة: {{rank}}\n"
    f"{BULLET} بواسطة: {{actor}}"
)
RANK_DEMOTED = (
    title("تَـمَّ الـتَّـنْـزِيـل بِـنَـجَـاح", "🤍") + "\n"
    f"{LINE}\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} كان: {{old}} ← صار: {{rank}}\n"
    f"{BULLET} بواسطة: {{actor}}"
)

STAFF_HEADER = title("طاقم إدارة {title}", "👑") + f"\n{LINE}"
STAFF_EMPTY = f"{BULLET} ماكو أحد بهاي الرتبة هسه 🌸"
STAFF_MORE = "… و {n} غيرهم"
TG_ADMINS_LABEL = "🔰 مشرفين تيليجرام"
RANK_LIST_HEADER = title("{plural}", "✨") + f"\n{LINE}"

# ── معلومات ────────────────────────────────────────
ID_TEXT = (
    title("معلومات {name}", "🌸") + "\n"
    f"{LINE}\n"
    f"{BULLET} الايدي: <code>{{user_id}}</code>\n"
    f"{BULLET} اليوزر: {{username}}\n"
    f"{BULLET} الرتبة: {{rank}}\n"
    "{extra}"
)
MY_RANK = f"{BULLET} رتبتك هنا: {{rank}} 🤍"
THEIR_RANK = f"{BULLET} رتبة {{mention}}: {{rank}}"
ACTIVITY = f"{BULLET} رسائل {{mention}} بالمجموعة: <b>{{count}}</b> 💌\n{BULLET} التفاعل: {{level}}"
TOP_ACTIVE_HEADER = title("الأكثر تفاعلاً", "🔥") + f"\n{LINE}"
TOP_ACTIVE = (
    title("الـمُـتَـفَـاعِـلِـيـن", "🔥") + f"\n{LINE}\n"
    "🏡 <b>{title}</b>\n"
    "💬 مجموع الرسائل: <b>{total}</b> ⋅ 👥 المتفاعلين: <b>{members}</b>\n"
    f"{LINE}\n"
    "{items}\n"
    f"{LINE}\n"
    "{me}"
)
TOP_MEDALS = ("🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟")
TOP_ACTIVE_ITEM = "{medal} {mention}\n      {bar} <b>{count}</b> رسالة ⋅ {pct}%"
TOP_ACTIVE_ME = "📍 ترتيبك: <b>#{pos}</b> ⋅ رسائلك: <b>{count}</b> ⋅ {level}"
TOP_ACTIVE_ME_NONE = "📍 بعدك ما كتبت، سولف ويانا حتى تدخل الترتيب 🌸"
NO_ACTIVITY = f"{BULLET} ماكو تفاعل مسجل لحد هسه 🌸"

# ── القوائم ────────────────────────────────────────
HELP_MAIN = (
    title(f"قائمة أوامر {BOT_NAME}", "🎀") + "\n"
    f"{LINE}\n"
    f"{BULLET} رتبتك: {{rank}}\n"
    f"{BULLET} اختار القسم اللي تريده 🌸"
)
HELP_NOT_YOURS = "هاي القائمة مو إلك 🤍 اكتب «الاوامر» حتى تطلعلك قائمتك"
HELP_SOON = (
    f"{BULLET} هذا القسم جاي بالمرحلة <b>{{phase}}</b> 🔜\n"
    f"{BULLET} الأوامر المخطط إلها:\n{{planned}}"
)
HELP_LOCKED_HINT = f"\n{LINE}\n🔒 أوامر تحتاج رتبة أعلى: <b>{{count}}</b>"
HELP_USAGE_HINT = f"\n{LINE}\n{BULLET} الأوامر تنكتب بدون / ، والاستهداف بالرد أو اليوزر أو الايدي"
HELP_DURATION_HINT = (
    f"\n{BULLET} المدة اختيارية بعد الشخص: <code>10د</code> دقايق، <code>2س</code> ساعات، "
    f"<code>3ي</code> أيام، <code>1ا</code> أسابيع\n"
    f"{BULLET} مثال: <code>كتم @user 30د سبام</code>"
)

# ── العقوبات ───────────────────────────────────────
PUNISH_TITLES = {
    "ban": ("تَـمَّ الـحَـظْـر", "🚫"),
    "kick": ("تَـمَّ الـطَّـرْد", "👋"),
    "mute": ("تَـمَّ الـكَـتْـم", "🔇"),
    "restrict": ("تَـمَّ الـتَّـقْـيِـيـد", "⛓"),
    "warn": ("تَـمَّ الـتَّـحْـذِيـر", "⚠️"),
    "unban": ("تَـمَّ رَفْـعُ الـحَـظْـر", "🕊"),
    "unmute": ("تَـمَّ فَـكُّ الـكَـتْـم", "🔊"),
    "unrestrict": ("تَـمَّ فَـكُّ الـتَّـقْـيِـيـد", "✨"),
    "unwarn": ("تَـمَّ مَـسْـحُ الـتَّـحْـذِيـرَات", "🤍"),
}
PUNISH_BODY = (
    f"{LINE}\n"
    f"{BULLET} العضو: {{mention}}\n"
    "{extra}"
    f"{BULLET} بواسطة: {{actor}}"
)
PUNISH_DURATION = f"{BULLET} المدة: <b>{{duration}}</b>\n"
PUNISH_FOREVER = f"{BULLET} المدة: <b>دائمة</b>\n"
PUNISH_REASON = f"{BULLET} السبب: <i>{{reason}}</i>\n"
WARN_COUNT = f"{BULLET} التحذيرات: <b>{{count}}/{{limit}}</b>\n"
WARN_LIMIT_REACHED = (
    "\n" + title("وصل للحد الأقصى من التحذيرات", "⛔") + "\n"
    f"{BULLET} العقوبة التلقائية: <b>{{action}}</b>"
)
WARN_AUTO_REASON = "تجاوز حد التحذيرات"

PUNISH_SELF = f"{BULLET} ما يصير تعاقب نفسك 🌸"
PUNISH_BOT_SELF = f"{BULLET} ما أگدر أعاقب نفسي 🤍"
PUNISH_PROTECTED = f"{BULLET} {{mention}} محمي ({{rank}}) وما تنطبق عليه عقوبة 🛡"
PUNISH_HIGHER = f"{BULLET} اعذرني، رتبة {{mention}} ({{rank}}) أعلى منك أو بقدّك، فما تگدر تعاقبه 🤍"
PUNISH_TG_ADMIN = f"{BULLET} {{mention}} مشرف بتيليجرام، وتيليجرام ما يسمحلي أعاقب المشرفين 🌸"
PUNISH_OTHER_BOT = f"{BULLET} {{mention}} بوت، يا ينطرد يا ينحظر بس 🤖"
BOT_NOT_ADMIN = f"{BULLET} لازم ترفعوني <b>مشرفة</b> أول حتى أگدر أسويها 🤍"
BOT_MISSING_RIGHT = f"{BULLET} أحتاج صلاحية «<b>{{right}}</b>» حتى أگدر أسويها 🔐"
RIGHT_RESTRICT = "حظر المستخدمين"
PUNISH_FAILED = f"{BULLET} ما گدرت أنفذ العقوبة 🤍 تأكد من صلاحياتي وجرب مرة ثانية"
NOT_PUNISHED = f"{BULLET} {{mention}} مو {{state}} أصلاً 🌸"
NO_WARNINGS = f"{BULLET} {{mention}} ما عليه ولا تحذير ✨"
WARNINGS_OF = f"{BULLET} تحذيرات {{mention}}: <b>{{count}}/{{limit}}</b>"
BAD_DURATION = f"{BULLET} المدة مو صحيحة 🌸 أمثلة: <code>10د</code> ، <code>2س</code> ، <code>3ي</code>"

PUNISHED_LIST_HEADER = title("{name}", "📋") + f"\n{LINE}"
PUNISHED_LIST_EMPTY = f"{BULLET} القائمة فارغة، والكل بخير 🤍"
PUNISH_LOG_HEADER = title("سجل العقوبات", "📜") + f"\n{LINE}"
PUNISH_LOG_EMPTY = f"{BULLET} ماكو عقوبات مسجلة 🌸"
PUNISH_LOG_FOOTER = "<i>🟢 فعّالة ⋅ ⚪ منتهية ⋅ الوقت UTC</i>"

WARN_SETTINGS_SET = f"{BULLET} انحفظت ✨ الحد الأقصى: <b>{{limit}}</b> تحذيرات ، والعقوبة: <b>{{action}}</b>"
WARN_SETTINGS_BAD_LIMIT = f"{BULLET} اكتب رقم بين 2 و 10 رجاءً 🌸 مثال: <code>عدد التحذيرات 3</code>"
WARN_SETTINGS_BAD_ACTION = f"{BULLET} اختار عقوبة من: <code>كتم</code> ، <code>طرد</code> ، <code>حظر</code> 🌸"

BTN_UNDO_BAN = "🕊 رفع الحظر"
BTN_UNDO_MUTE = "🔊 فك الكتم"
BTN_UNDO_RESTRICT = "✨ فك التقييد"
BTN_UNDO_WARN = "🤍 مسح التحذيرات"
UNDO_DONE = "تم التراجع ✨"
UNDO_NOT_ALLOWED = "اعذرني، رتبتك ما تسمح تتراجع عن هاي العقوبة 🔐"
UNDO_FOOTER = f"\n{LINE}\n{BULLET} تراجع بواسطة: {{actor}} ✨"

# ── الحماية ────────────────────────────────────────
GUARD_LABELS = {
    "swear": "السب", "scan": "فحص الصور", "porn": "الإباحي", "ads": "الإعلانات", "links": "الروابط",
    "forward": "التوجيه", "bots": "البوتات", "captcha": "تحقق الجدد", "raid": "صد الهجوم", "flood": "الإغراق",
    "repeat": "المكرر", "mentions": "المنشن الجماعي", "nolinks": "منع كل الروابط (حتى يوتيوب وتيك توك)",
}
GUARD_LEVELS = {"light": "🌿 خفيف", "medium": "⭐ متوازن", "strict": "🔥 قصوى"}

GUARD_PANEL = (
    title("إعدادات الحماية", "🛡") + "\n"
    f"{LINE}\n"
    f"{BULLET} المستوى الحالي: <b>{{level}}</b>\n"
    f"{LINE}\n"
    "🌿 <b>خفيف</b>: الإغراق والبوتات والهجوم والإباحي\n"
    "⭐ <b>متوازن</b>: وياها السب والروابط <i>(عدا يوتيوب وتيك توك)</i> والإعلانات وفحص الصور وتحقق الجدد <i>(الأفضل لأغلب المجموعات)</i>\n"
    "🔥 <b>قصوى</b>: كلشي، لوقت التخريب بس\n"
    f"{LINE}\n"
    f"{BULLET} اختار مستوى، أو اضغط على أي حماية حتى تشغّلها أو تطفيها ✨\n"
    f"{BULLET} الأقفال بالتفصيل: <code>الاقفال</code> ⋅ والإدارة ما تشملهم 🤍"
)
LINKS_NOTE_SOME = f"{BULLET} المسموح للأعضاء: {{names}}\n{BULLET} حتى تمنع الكل: <code>منع كل الروابط</code>"
LINKS_NOTE_NONE = f"{BULLET} ولا موقع مسموح للأعضاء. حتى ترجع يوتيوب وتيك توك: <code>سماح يوتيوب وتيك توك</code>"
LINKS_ALL_BLOCKED = (f"{BULLET} منعت كل الروابط عن الأعضاء، حتى يوتيوب وتيك توك 🔗\n"
                     f"{BULLET} للرجوع: <code>سماح يوتيوب وتيك توك</code>")
LINKS_UNBLOCKED = f"{BULLET} رجعت المواقع المسموحة ✨"
LINKS_STILL_BLOCKED = "⚠️ «منع كل الروابط» شغّال هسه، فهاي المواقع ما تنفتح إلا بـ <code>سماح يوتيوب وتيك توك</code>"
GUARD_UNDO = "↩️ رجوع لما قبل آخر مستوى"
GUARD_UNDONE = "رجعت الإعدادات مثل ما جانت ✨"
GUARD_UNDO_NONE = "ماكو شي محفوظ أرجعله 🌸"
GUARD_FEATURE_OFF = "⚠️ ميزة الحماية مطفية كلها: <code>تفعيل الحماية</code>"
SCAN_NEED_OWNER = "فحص الصور يحتاج رتبة مالك أو أعلى 🔐"
SCAN_FREE_FAILED = "فحص الصور ما اشتغل بهذا السيرفر 🌸 اكتب: تفعيل فحص الصور، حتى تعرف السبب"
SHIELD_NOT_ON = f"{BULLET} الحماية القصوى مو شغّالة أصلاً 🌸 غيّر المستوى من <code>الحماية</code>"
GUARD_CUSTOM = "✏️ مخصص"
GUARD_NEED_MANAGER = "تعديل الحماية يحتاج رتبة مدير أو أعلى 🔐"
GUARD_LEVEL_SET = f"{BULLET} ضبطت مستوى الحماية على <b>{{level}}</b> ✨"
GUARD_LEVEL_BAD = f"{BULLET} اختار مستوى من: <code>خفيف</code> ، <code>متوازن</code> ، <code>قصوى</code> 🌸"
GUARD_NO_DELETE_RIGHT = f"{BULLET} تنبيه: أحتاج صلاحية «<b>حذف الرسائل</b>» حتى تشتغل الحماية 🔐"

GUARD_NOTICE = f"{BULLET} {{mention}} {{what}} ممنوع هنا 🌸 <i>({{strike}}/{{max}})</i>"
GUARD_MUTED = (
    title("تَـمَّ الـكَـتْـم تِـلْـقَـائِـيًّـا", "🛡") + "\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} السبب: {{why}}\n"
    f"{BULLET} المدة: <b>{{duration}}</b>"
)
GUARD_WHY = {
    "flood": "الإغراق بالرسائل",
    "repeat": "تكرار نفس الرسالة",
    "links": "إرسال الروابط",
    "forward": "التوجيه",
    "mentions": "المنشن الجماعي",
    "lock": "مخالفة الأقفال",
}
GUARD_WHAT = {
    "repeat": "تكرار نفس الرسالة",
    "links": "إرسال الروابط",
    "forward": "التوجيه",
    "mentions": "المنشن الجماعي",
}
GUARD_BOT_KICKED = f"{BULLET} طردت البوت {{bot}} 🤖 لأن إضافة البوتات تحتاج رتبة أدمن أو أعلى"

WHITELIST_ADDED = f"{BULLET} تم السماح بروابط <code>{{domain}}</code> ✨"
WHITELIST_REMOVED = f"{BULLET} تم منع روابط <code>{{domain}}</code> 🌸"
WHITELIST_BAD = f"{BULLET} اكتب النطاق صح رجاءً 🌸 مثال: <code>سماح رابط youtube.com</code>"
WHITELIST_NOT_FOUND = f"{BULLET} النطاق <code>{{domain}}</code> مو موجود بالقائمة"
WHITELIST_HEADER = title("الروابط المسموحة", "🔗") + f"\n{LINE}"
WHITELIST_EMPTY = f"{BULLET} ماكو روابط مسموحة هسه (رابط المجموعة نفسها مسموح دايماً) 🌸"
GUARD_LOG_HEADER = title("سجل الحماية", "📜") + f"\n{LINE}"
GUARD_LOG_EMPTY = f"{BULLET} ماكو مخالفات مسجلة، المجموعة هادئة 🤍"

CAPTCHA_TEXT = (
    title("هلا بيك {mention}", "🌸") + "\n"
    f"{LINE}\n"
    f"{BULLET} حتى أتأكد إنك مو روبوت، اضغط الزر الجوه 👇\n"
    f"{BULLET} عندك <b>{{minutes}} دقايق</b> 🤍"
)
CAPTCHA_BUTTON = "🤍 أنا لست روبوتاً"
CAPTCHA_NOT_YOURS = "هذا الزر مخصص للعضو الجديد بس 🌸"
CAPTCHA_DONE = "تم التحقق، هلا بيك 🤍"
CAPTCHA_EXPIRED = "هذا التحقق خلص وقته 🌸"

# ── السب ───────────────────────────────────────────
SWEAR_MODES = {
    "off": "🔓 مفتوح",
    "delete": "🗑 مسح",
    "warn": "⚠️ إنذار ثم كتم",
    "mute": "🤐 كتم",
    "ban": "🚫 حظر",
}
SWEAR_MODE_HINTS = {
    "delete": "تنمسح الرسالة بس، وتطلع رسالة بالسبب",
    "warn": "تنمسح الرسالة، وإنذارين، والمرة الثالثة كتم",
    "mute": "تنمسح الرسالة وينكتم فوراً، ويطلع السبب: سب أو فشار أو كفر",
    "ban": "تنمسح الرسالة وينحظر من أول مرة",
}
SWEAR_MODES_HELP = (f"{BULLET} الأوضاع: <code>قفل السب بالمسح</code> ⋅ <code>بالانذار</code> ⋅ "
                    "<code>بالكتم</code> ⋅ <code>بالحظر</code>")
SWEAR_LEVELS = {1: "🟢 إهانة (خفيف)", 2: "🟠 مسبة (متوسط)", 3: "🔴 فشار وكفر (شديد)"}
# خيارات أمر الإضافة
SWEAR_LEVEL_WORDS = {"خفيف": 1, "اهانه": 1, "متوسط": 2, "مسبه": 2, "شديد": 3, "فشار": 3}
# نوعين قفل مستقلين: الفشار (+18 والمسبات) والإهانات
SWEAR_SCOPES = {"all": "🤬 السب بنوعيه", "vulgar": "🔞 الفشار +18", "insult": "🙊 الإهانات"}
SWEAR_SCOPE_COVERS = {
    "all": "الفشار +18 والمسبات + الإهانات",
    "vulgar": "الكلام البذيء والجنسي، والمسبات واللعن، والتجاوز على الدين والعرض",
    "insult": "الإهانات والتحقير والتنابز بالألقاب (للذكر والأنثى)",
}
# كلمات اختيارية بعد «قفل السب»: 18 ← الفشار بس
SWEAR_SCOPE_WORDS = {"18": "vulgar", "+18": "vulgar", "18+": "vulgar"}
SWEAR_MODE_WORDS = {"بالمسح": "delete", "بالحذف": "delete", "بالانذار": "warn", "بالإنذار": "warn",
                    "بالتحذير": "warn", "بالكتم": "mute", "بالحظر": "ban"}
SWEAR_IGNORE_WORDS = {"18", "+18", "18+"}
SWEAR_GLOBAL_WORD = "عام"
SWEAR_PLANS = {
    "gradual": "📈 تدريجي",
    "mute": "🤐 كتم متصاعد",
    "ban": "🚫 حظر متصاعد",
    "delete": "🗑 مسح فقط",
    "off": "💤 تجاهل",
}
SWEAR_PLAN_HINTS = {
    "gradual": "تحذير ← تحذير ← كتم ساعة ← كتم يوم ← حظر يوم ← حظر دائم",
    "mute": "كتم ساعة ← يوم ← أسبوع ← دائم",
    "ban": "حظر يوم ← أسبوع ← دائم",
    "delete": "مسح الرسالة بس",
    "off": "ما يسوي شي لهاي الفئة",
}
SWEAR_SOURCES = {"base": "القاموس الأساسي", "global": "القاموس العام", "group": "قاموس المجموعة"}
SWEAR_KINDS = {"exact": "كلمة كاملة", "stem": "كلمة وتصريفاتها", "phrase": "عبارة", "reply": "رد بإهانة"}
# من أحد يغلط على زهو نفسها
ZHOO_INSULTED = (
    f"{BULLET} {{mention}} آني أحترم الكل، وأستاهل نفس الاحترام 🌸",
    f"{BULLET} {{mention}} الكلام الحلو يطلع من ناس حلوين، وانت منهم إن شاء الله 🤍",
    f"{BULLET} {{mention}} عيب، زهو حارسة المجموعة مو مكان للغلط 🛡",
    f"{BULLET} {{mention}} سامحتك هالمرة، بس الأدب زينة 🎀",
    f"{BULLET} {{mention}} آني هنا أخدمكم، والاحترام يبقى بينا 🤍",
)
SWEAR_PERMANENT = "دائم"
SWEAR_STEP_DELETE = "مسح"
SWEAR_STEP_WARN = "تحذير"
SWEAR_LABEL = "🤬 السب"
SWEAR_BTN_SCOPE = {"vulgar": "🔞 الفشار: {mode}", "insult": "🙊 الإهانات: {mode}"}
SWEAR_SUMMARY = "🔞 {vulgar} ⋅ 🙊 {insult}"
SWEAR_REASON = "السب والكلام المسيء"
SWEAR_NOTICE = f"{BULLET} {{mention}} رسالتك انمسحت 🤍 السبب: <b>{{reason}}</b>"
# سبب العقوبة حسب نوع الكلام
SWEAR_REASONS = {"insult": "سب 🤬", "vulgar": "فشار 🔞", "kufr": "كفر ⛔"}
SWEAR_REASON_PLAIN = {"insult": "سب", "vulgar": "فشار", "kufr": "كفر"}
SWEAR_WARNED = (
    title("تَـحْـذِيـر", "⚠️") + "\n"
    f"{BULLET} {{mention}} رسالتك انمسحت 🤍\n"
    f"{BULLET} السبب: <b>{{reason}}</b>\n"
    f"{BULLET} هذا التحذير رقم <b>{{n}}</b>\n"
    f"{BULLET} المرة الجاية: <b>{{next}}</b>"
)
SWEAR_PUNISHED = (
    title("{head}", "{emoji}") + "\n"
    f"{LINE}\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} السبب: <b>{{reason}}</b>\n"
    f"{BULLET} المخالفة رقم: <b>{{n}}</b>\n"
    f"{BULLET} المدة: <b>{{duration}}</b>"
)
SWEAR_LOCK_TITLES = {
    "all": title("تَـمَّ قَـفْـل الـسَّـب", "🤬"),
    "vulgar": title("تَـمَّ قَـفْـل الـفُـشَـار +18", "🔞"),
    "insult": title("تَـمَّ قَـفْـل الإِهَـانَـات", "🙊"),
}
SWEAR_UNLOCK_TITLES = {
    "all": title("تَـمَّ فَـتْـح الـسَّـب", "🔓"),
    "vulgar": title("تَـمَّ فَـتْـح الـفُـشَـار", "🔓"),
    "insult": title("تَـمَّ فَـتْـح الإِهَـانَـات", "🔓"),
}
SWEAR_MODE_SET = (
    title("تَـمَّ قَـفْـل الـسَّـب", "🤬") + f"\n{LINE}\n"
    f"{BULLET} يشمل: الشتائم والإهانات والفشار والكفر (للذكر والأنثى)\n"
    f"{BULLET} الوضع: <b>{{mode}}</b> — {{hint}}\n"
    f"{BULLET} بواسطة: {{actor}}"
)
SWEAR_OTHER_STATE = f"{BULLET} {{scope}}: <b>{{mode}}</b>"
SWEAR_MODE_SMART_HINT = f"{BULLET} العقوبة حسب شدة الكلام وعدد المخالفات ⋅ تتغير من: <code>عقوبات السب</code>"
SWEAR_MODE_OFF = title("تَـمَّ فَـتْـح الـسَّـب", "🔓") + f"\n{BULLET} بواسطة: {{actor}}"
SWEAR_MODE_SAME = f"{BULLET} قفل السب أصلاً على وضع <b>{{mode}}</b> ✨"
SWEAR_LOG_HEADER = title("مُـخَـالَـفَـات الـسَّـب", "🗑") + f"\n{LINE}"
SWEAR_LOG_EMPTY = f"{BULLET} ماكو مخالفات، المجموعة محترمة 🤍"
SWEAR_LOG_STRIKES = f"{BULLET} مخالفات {{mention}} آخر 7 أيام: <b>{{n}}</b>"
SWEAR_LOG_ITEM = (
    "▫️ {mention} ⋅ {action} ⋅ {level}\n"
    f"    {BULLET} الكلمة: <tg-spoiler>{{word}}</tg-spoiler>\n"
    f"    {BULLET} الرسالة: <i>{{text}}</i>\n"
    "    ⏱ <code>{when}</code>"
)
SWEAR_LOG_FOOTER = "<i>الكلام المسيء مخفي •••• حتى ما يطلع من زهو ⋅ الوقت UTC</i>"
SWEAR_LOG_CLEARED = f"{BULLET} انمسح سجل السب ✨"
SWEAR_LOG_USER_CLEARED = f"{BULLET} انمسحت مخالفات {{mention}} ورجعت صفحته بيضة 🤍"
SWEAR_ACTIONS = {"delete": "🗑 مسح", "warn": "⚠️ تحذير", "mute": "🤐 كتم", "ban": "🚫 حظر"}
SWEAR_WORD_ADDED = (
    f"{BULLET} انضافت <tg-spoiler>{{word}}</tg-spoiler> لقاموس {{where}} ✨\n"
    f"{BULLET} الفئة: <b>{{level}}</b> ⋅ النوع: {{kind}}"
)
SWEAR_WHERE_GROUP = "المجموعة"
SWEAR_WHERE_GLOBAL = "العام 🌍 (كل المجموعات)"
SWEAR_WORD_REMOVED = f"{BULLET} انشالت <tg-spoiler>{{word}}</tg-spoiler> من القاموس ✨"
SWEAR_WORD_ALLOWED = f"{BULLET} صارت <tg-spoiler>{{word}}</tg-spoiler> مسموحة بهاي المجموعة ✨"
SWEAR_WORD_NOT_SWEAR = f"{BULLET} هاي الكلمة أصلاً مو سب، ما تحتاج سماح 🌸"
SWEAR_UNALLOWED = f"{BULLET} رجعت <tg-spoiler>{{word}}</tg-spoiler> محظورة مثل قبل ✨"
SWEAR_ALLOW_NOT_FOUND = f"{BULLET} هاي الكلمة مو موجودة بالكلمات المسموحة 🌸"
SWEAR_WORD_BAD = (
    f"{BULLET} اكتب الكلمة أو العبارة بعد الأمر رجاءً 🌸 (من 2 لـ 60 حرف، وأكثر شي 6 كلمات)\n"
    f"{BULLET} مثال: <code>اضافة سب شديد الكلمة</code> ⋅ الفئات: خفيف، متوسط، شديد"
)
SWEAR_WORD_COLLIDES = (
    f"{BULLET} ما ضفتها 🌸 لأن راح تحظر كلام سليم مثل: {{words}}\n"
    f"{BULLET} إذا هي إهانة، ضيفها كعبارة كاملة (مثل: <code>اضافة سب يا ...</code>)"
)
SWEAR_WORD_IN_BASE = f"{BULLET} هاي الكلمة أصلاً موجودة بالقاموس الأساسي ({{level}}) ✨"
SWEAR_WORD_NOT_FOUND = f"{BULLET} هاي الكلمة مو موجودة بقاموس المجموعة 🌸"
SWEAR_WORD_BASE_REMOVE = (
    f"{BULLET} هاي من القاموس الأساسي وما تنحذف 🌸\n"
    f"{BULLET} إذا تريدها مسموحة بمجموعتك: <code>سماح كلمة ...</code>"
)
SWEAR_GLOBAL_DEV_ONLY = f"{BULLET} القاموس العام للمطور بس 🌸"
SWEAR_WORDS_LIMIT = f"{BULLET} قاموس المجموعة وصل الحد ({{n}} كلمة) 🌸 احذف شي قبل لا تضيف"
SWEAR_WORDS_HEADER = title("قَـامُـوس الـسَّـب", "📖") + f"\n{LINE}"
SWEAR_WORDS_BASE = f"{BULLET} القاموس الأساسي: <b>{{n}}</b> ({{detail}})"
SWEAR_WORDS_GLOBAL = f"{BULLET} القاموس العام: <b>{{n}}</b>"
SWEAR_WORDS_GROUP = f"{BULLET} كلمات المجموعة: <b>{{n}}</b>"
SWEAR_WORDS_EMPTY = f"{BULLET} ماكو كلمات مضافة، القاموس الأساسي شغّال 🤍"
SWEAR_WORDS_MORE = "▫️ … و{n} غيرها"
SWEAR_ALLOWED_LABEL = f"{BULLET} كلمات مسموحة (استثناءات):"
SWEAR_NEED_DELETE = f"{BULLET} تنبيه: أحتاج صلاحية «<b>حذف الرسائل</b>» حتى يشتغل قفل السب 🔐"
SWEAR_TEST_HEADER = title("فَـحْـص الـسَّـب", "🔎") + f"\n{LINE}"
SWEAR_TEST_NEED = f"{BULLET} اكتب النص بعد الأمر رجاءً 🌸 مثال: <code>فحص سب مرحبا</code>"
SWEAR_TEST_NORM = f"{BULLET} بعد التطبيع: <tg-spoiler>{{norm}}</tg-spoiler>"
SWEAR_TEST_CLEAN = f"{BULLET} النتيجة: <b>سليمة</b> ✅"
SWEAR_TEST_ALLOWED = f"{BULLET} النتيجة: <b>مسموحة بهاي المجموعة</b> ✨ (استثناء)"
SWEAR_TEST_BLOCKED = (
    f"{BULLET} النتيجة: <b>محظورة</b> 🚫\n"
    f"{BULLET} اللي انكشف: <tg-spoiler>{{found}}</tg-spoiler>\n"
    f"{BULLET} يطابق: <tg-spoiler>{{key}}</tg-spoiler>\n"
    f"{BULLET} الفئة: <b>{{level}}</b> ⋅ {{kind}}\n"
    f"{BULLET} قفل السب: <b>{{scope_mode}}</b>\n"
    f"{BULLET} المصدر: {{source}}\n"
    f"{BULLET} الإجراء هنا: <b>{{action}}</b>"
)
SWEAR_POLICY = (
    title("عُـقُـوبَـات الـسَّـب", "⚖️") + f"\n{LINE}\n"
    "{levels}\n" + f"{LINE}\n"
    "<i>{note}</i>"
)
SWEAR_POLICY_SCOPE = "<b>{scope}</b> ⋅ {mode}"
SWEAR_POLICY_LEVEL = "{level}: <b>{plan}</b>\n    ↫ {hint}"
SWEAR_POLICY_NOTE = ("المخالفات تنحسب آخر 7 أيام ⋅ مشرفين المجموعة: مسح بس بدون عقوبة ⋅ "
                     "اضغط على الفئة حتى تغير عقوبتها")
SWEAR_POLICY_NOTE_FIXED = "عقوبات الفئات تشتغل بوضع «🧠 تدريجي ذكي» بس ⋅ اضغط على الوضع حتى تغيره"
SWEAR_POLICY_FOOT = ("كل نوع يتقفل لوحده: «قفل الفشار» أو «قفل الاهانات» أو «قفل السب» للاثنين ⋅ "
                     "عقوبة الفئة تشتغل بالوضع التدريجي الذكي")
SWEAR_POLICY_NEED_RANK = "تغيير عقوبات السب يحتاج رتبة مدير 🌸"
SWEAR_BTN_MODE = "الوضع: {mode}"

# ── المحادثات بخطوات ────────────────────────────────
CONV_CANCEL_HINT = f"{BULLET} للإلغاء اكتب: <code>الغاء</code>"
CONV_CANCELLED = f"{BULLET} تم الإلغاء 🌸"

# ── اختصارات الأوامر ────────────────────────────────
ALIAS_ASK_OLD = (
    f"{BULLET} تمام 🌸 اكتبلي الأمر القديم\n"
    f"{BULLET} مثلاً: <code>تقييد</code>\n" + CONV_CANCEL_HINT
)
ALIAS_NOT_COMMAND = f"{BULLET} هذا مو أمر من أوامري 🤍 اكتب اسم الأمر بالضبط، مثلاً: <code>تقييد</code>"
ALIAS_ASK_NEW = (
    f"{BULLET} حلو ✨ الأمر القديم: <b>{{old}}</b>\n"
    f"{BULLET} هسه اكتب الأمر الجديد (الاختصار)\n"
    f"{BULLET} مثلاً: <code>تق</code>"
)
ALIAS_BAD = f"{BULLET} الاختصار لازم يكون من كلمة لـ 3 كلمات، وأقل من 25 حرف 🌸 جرب مرة ثانية"
ALIAS_CONFLICT = f"{BULLET} «<b>{{alias}}</b>» هو أصلاً أمر من أوامري، اختار غيره 🌸"
ALIAS_EXISTS = f"{BULLET} الاختصار «<b>{{alias}}</b>» موجود من قبل ويشير لـ «<b>{{old}}</b>» 🌸 اختار غيره"
ALIAS_ADDED = (
    title("تَـمَّ إِضَـافَـة الأَمْـر", "🎀") + "\n"
    f"{LINE}\n"
    f"{BULLET} <code>{{alias}}</code> ← <code>{{old}}</code>\n"
    f"{BULLET} هسه تگدر تستخدم الاختصار، وصلاحياته نفس الأمر الأصلي ✨"
)
ALIAS_ASK_DELETE = f"{BULLET} اكتبلي الاختصار اللي تريد تحذفه 🌸\n" + CONV_CANCEL_HINT
ALIAS_DELETED = f"{BULLET} انحذف الاختصار <code>{{alias}}</code> ✨"
ALIAS_NOT_FOUND = f"{BULLET} ماكو اختصار بهذا الاسم 🌸"
ALIASES_HEADER = title("الأوامر المضافة", "⚡") + f"\n{LINE}"
ALIASES_EMPTY = f"{BULLET} ماكو أوامر مضافة لحد هسه 🌸\n{BULLET} تگدر تضيف بأمر <code>اضف امر</code>"
ALIASES_CLEARED = f"{BULLET} انمسحت كل الأوامر المضافة ✨"
ALIASES_LIMIT = f"{BULLET} وصلت للحد الأقصى ({{n}} اختصار) 🌸 احذف واحد أول"

# ── الردود ─────────────────────────────────────────
REPLY_KINDS = {False: "رد عادي 💬", True: "رد مميز ✨"}
REPLY_ASK_WORD = f"{BULLET} ارسل الكلمة اللي تريد أضيفلها رد 🌸\n" + CONV_CANCEL_HINT
REPLY_ASK_WORD_SPECIAL = (
    f"{BULLET} ارسل الكلمة للرد المميز 🌸\n"
    f"{BULLET} الرد المميز ينرسل حتى لو الكلمة جت بنص كليشة ✨\n" + CONV_CANCEL_HINT
)
REPLY_WORD_BAD = f"{BULLET} الكلمة لازم تكون نص، من كلمة لـ 5 كلمات، وأقل من 50 حرف 🌸 جرب مرة ثانية"
REPLY_WORD_IS_COMMAND = f"{BULLET} «<b>{{word}}</b>» أمر من أوامري، ما يصير يكون رد 🌸 اختار كلمة ثانية"
REPLY_EXISTS = f"{BULLET} الرد «<b>{{word}}</b>» موجود من قبل 🌸 احذفه أول إذا تريد تغيره"
REPLY_ASK_CONTENT = (
    f"{BULLET} تمام ✨ الكلمة: <b>{{word}}</b>\n"
    f"{BULLET} هسه ارسل الرد: نص، يوزر، رابط، صورة، ملصق، متحركة، فيديو، بصمة، صوت، ملف، "
    "أو رسالة محوّلة 🌸"
)
REPLY_ITEM_ADDED = (
    f"{BULLET} تم إضافة الرد ✅ باقي <b>{{left}}</b>\n"
    f"{BULLET} ارسل رد ثاني، أو ارسل <code>تم</code> حتى أحفظ\n"
    f"{BULLET} أو اكتب <code>حذف</code> حتى ينمسح الرد مباشرة وما ينحفظ"
)
REPLY_UNSUPPORTED = f"{BULLET} هذا النوع ما أگدر أحفظه 🌸 جرب نص، صورة، ملصق، فيديو أو ملف"
REPLY_NO_ITEMS = f"{BULLET} بعدك ما ارسلت ولا رد 🌸 ارسل رد، أو اكتب <code>حذف</code>"
REPLY_DISCARDED = f"{BULLET} انمسح الرد وما انحفظ 🌸"
REPLY_SAVED = (
    title("تَـمَّ حِـفْـظ الـرَّد", "🎀") + "\n"
    f"{LINE}\n"
    f"{BULLET} النوع: {{kind}}\n"
    f"{BULLET} الكلمة: <b>{{word}}</b>\n"
    f"{BULLET} عدد الردود: <b>{{count}}</b>"
)
REPLIES_HEADER = {False: title("الردود", "💬") + f"\n{LINE}", True: title("الردود المميزة", "✨") + f"\n{LINE}"}
REPLIES_EMPTY = f"{BULLET} ماكو ردود لحد هسه 🌸\n{BULLET} تگدر تضيف بأمر <code>{{cmd}}</code>"
REPLY_LINE = "▫️ <b>{word}</b> ⋅ {n} رد"
REPLIES_FOOTER = f"{LINE}\n{BULLET} العدد: <b>{{n}}</b>"
REPLY_ASK_DELETE = f"{BULLET} اختار الرد: اكتبلي اسم الرد اللي تريد تحذفه 🌸\n" + CONV_CANCEL_HINT
REPLY_DELETED = f"{BULLET} انحذف الرد <b>{{word}}</b> ✨"
REPLY_NOT_FOUND = f"{BULLET} ماكو رد بهذا الاسم 🌸 تأكد منه بأمر <code>{{cmd}}</code>"
REPLIES_CLEARED = f"{BULLET} انمسحت كل {{kind}} ✨"
REPLIES_LIMIT = f"{BULLET} وصلت للحد الأقصى ({{n}} رد) 🌸 احذف واحد أول"

# ── الملف الشخصي والشكر ─────────────────────────────
PROFILE = (
    title("مَـلَـفّ {name}", "🌸") + "\n"
    f"{LINE}\n"
    f"{BULLET} الرتبة: {{rank}}\n"
    f"{BULLET} المستوى: <b>{{level}}</b> ⋅ {{level_title}}\n"
    f"{BULLET} الرسائل: <b>{{messages}}</b> ⋅ التفاعل: {{activity}}\n"
    f"{BULLET} الشكر: <b>{{thanks}}</b> 🤍\n"
    f"{BULLET} التحذيرات: <b>{{warns}}/{{limit}}</b>\n"
    "{partner}"
    "{economy}"
    f"{BULLET} أول ظهور: <code>{{since}}</code>\n"
    "{rating}"
    f"{LINE}\n"
    f"{BULLET} النبذة: {{bio}}"
)
PROFILE_PARTNER = f"{BULLET} الشريك: {{partner}} 💍\n"
PROFILE_ECONOMY = f"{BULLET} الكاش: <b>{{balance}}</b> 🌸 ⋅ الثروة: <b>{{worth}}</b> 💎 ⋅ 🪐 {{planets}}\n"
PROFILE_SHOP_TITLE = f"{BULLET} اللقب الخاص: <b>{{title}}</b>\n"
PROFILE_RATING = (
    f"{LINE}\n"
    f"{BULLET} التقييم 🌍: {{stars}} <b>{{score}}</b>/10 <i>({{voters}} تقييم بكل المجموعات)</i>\n"
    f"{BULLET} إنسان جميل ✨: <b>{{good}}</b>\n"
    f"{BULLET} إنسان سيئ 👎🏻: <b>{{bad}}</b>\n"
    "{moral}"
)
PROFILE_RATE_HINT = f"{BULLET} <i>قيّمه من الأزرار الجوه 👇</i>"
RATE_NO_SCORE = "—"
BTN_RATE_GOOD = "إنسان جميل ✨ {n}"
BTN_RATE_BAD = "إنسان سيئ 👎🏻 {n}"
RATE_GOOD_DONE = "قيّمته: إنسان جميل ✨"
RATE_BAD_DONE = "قيّمته: إنسان سيئ 👎🏻"
RATE_REMOVED = "انشال تقييمك 🌸"
RATE_SCORE_DONE = "عطيته {n}/10 ⭐"
RATE_SELF = "ما يصير تقيّم نفسك 😄🌸"
RATE_BOT = "البوتات ما تنقيّم 🤖"
RATE_CMD_DONE = f"{BULLET} قيّمت {{mention}} بـ <b>{{n}}/10</b> ⭐"
RATE_CMD_BAD = f"{BULLET} اكتب رقم من 1 لـ 10 ويا الرد رجاءً 🌸 مثال: <code>قيمه 9</code>"
TOP_RATED_HEADER = title("الأعلى تقييماً", "⭐") + f"\n<i>🌍 بكل المجموعات</i>\n{LINE}"
TOP_RATED_EMPTY = f"{BULLET} ماكو تقييمات كافية لحد هسه 🌸 (يحتاج 3 تقييمات على الأقل)"
PROFILE_NO_BIO = "<i>ما مكتوبة بعد</i> ✏️"
BIO_SET = f"{BULLET} انحفظت نبذتك ✨ تطلع بملفك الشخصي"
BIO_DELETED = f"{BULLET} انمسحت نبذتك 🌸"
BIO_BAD = f"{BULLET} اكتب النبذة بعد الأمر رجاءً 🌸 (لحد 200 حرف)"
THANKS_DONE = f"{BULLET} وصل شكرك لـ {{mention}} 🤍 صار عنده <b>{{count}}</b> شكر"
THANKS_SELF = f"{BULLET} ما يصير تشكر نفسك 😄🌸"
THANKS_BOT = f"{BULLET} تسلم 🤍 بس البوتات ما تنحسب بالشكر"
THANKS_AGAIN = f"{BULLET} شكرت {{mention}} قبل شوية 🌸 تگدر تشكره مرة ثانية بعد {{left}}"
THANKS_LIMIT = f"{BULLET} وصلت للحد اليومي من الشكر 🌸 ارجع باچر"
TOP_THANKED_HEADER = title("الأكثر شكراً", "🤍") + f"\n<i>🌍 بكل المجموعات</i>\n{LINE}"
TOP_THANKED_EMPTY = f"{BULLET} ماكو شكر لحد هسه 🌸 اشكر أحد بالرد عليه بكلمة <code>شكر</code>"

# ── الاقتراحات ─────────────────────────────────────
SUGG_STATUS = {
    "new": "🆕 جديد",
    "review": "🔍 قيد المراجعة",
    "accepted": "✅ مقبول",
    "rejected": "❌ مرفوض",
}
SUGGESTION = (
    title("اِقْـتِـرَاح #{id}", "💡") + "\n"
    f"{LINE}\n"
    f"{BULLET} من: {{mention}}\n"
    f"{BULLET} الاقتراح:\n<i>{{text}}</i>\n"
    f"{LINE}\n"
    f"{BULLET} الحالة: <b>{{status}}</b>\n"
    f"{BULLET} التصويت: 👍 <b>{{up}}</b> ⋅ 👎 <b>{{down}}</b>"
    "{decided}"
)
SUGG_DECIDED = f"\n{BULLET} القرار بواسطة: {{actor}}"
SUGG_BAD = f"{BULLET} اكتب الاقتراح بعد الأمر رجاءً 🌸 (من 5 لـ 1000 حرف)"
SUGG_WAIT = f"{BULLET} على كيفك 🌸 تگدر تقترح مرة ثانية بعد {{left}}"
SUGG_VOTED = {1: "صوّتت 👍", -1: "صوّتت 👎", 0: "انلغى صوتك"}
SUGG_NEED_STAFF = "قرار الاقتراحات للأدمن وفوگ بس 🔐"
SUGG_GONE = "هذا الاقتراح ما موجود 🌸"
SUGG_LIST_HEADER = title("آخر الاقتراحات", "💡") + f"\n{LINE}"
SUGG_LIST_EMPTY = f"{BULLET} ماكو اقتراحات لحد هسه 🌸 اقترح بأمر <code>اقتراح</code>"
BTN_SUGG_REVIEW = "🔍 مراجعة"
BTN_SUGG_ACCEPT = "✅ قبول"
BTN_SUGG_REJECT = "❌ رفض"

# ── الشكاوى ────────────────────────────────────────
COMPLAINT_BAD = f"{BULLET} اكتب الشكوى بعد الأمر رجاءً 🌸 (من 5 لـ 1000 حرف)"
COMPLAINT_WAIT = f"{BULLET} شكوتك السابقة وصلت 🌸 تگدر ترسل وحدة ثانية بعد {{left}}"
COMPLAINT_SENT = f"{BULLET} {{mention}} وصلت شكوتك للإدارة بسرية تامة 🤍 رقمها <b>#{{id}}</b>"
COMPLAINT_DM = (
    title("شَـكْـوَى #{id}", "📮") + "\n"
    f"{LINE}\n"
    f"{BULLET} المجموعة: <b>{{group}}</b>\n"
    f"{BULLET} من: {{mention}}\n"
    f"{BULLET} الشكوى:\n<i>{{text}}</i>"
)
COMPLAINT_CLOSED_DM = f"{BULLET} شكوتك <b>#{{id}}</b> بمجموعة <b>{{group}}</b> انحلّت ✅ شكراً لصبرك 🤍"
COMPLAINT_CLOSED = f"{BULLET} انحلّت الشكوى <b>#{{id}}</b> ✅"
COMPLAINT_ALREADY = "هاي الشكوى انحلّت من قبل ✅"
COMPLAINT_NOT_FOUND = f"{BULLET} ماكو شكوى مفتوحة بهذا الرقم 🌸"
COMPLAINTS_HEADER = title("الشكاوى المفتوحة", "📮") + f"\n{LINE}"
COMPLAINTS_EMPTY = f"{BULLET} ماكو شكاوى مفتوحة، الكل مرتاح 🤍"
COMPLAINT_ITEM = "▫️ <b>#{id}</b> ⋅ {mention}\n    <i>{text}</i>"
COMPLAINTS_FOOTER = f"{LINE}\n{BULLET} للحل: <code>حل شكوى رقمها</code>"
COMPLAINT_NEED_STAFF = "حل الشكاوى للمدير وفوگ بس 🔐"
BTN_COMPLAINT_CLOSE = "✅ تم الحل"

# ── التصويت ────────────────────────────────────────
POLL_BAD = (
    f"{BULLET} اكتب السؤال بالسطر الأول، وكل خيار بسطر 🌸 (من 2 لـ 10 خيارات)\n"
    f"{BULLET} مثال:\n<code>تصويت شنو تحبون نسوي؟\nمسابقة\nسهرة\nتحدي</code>"
)
POLL_FAILED = f"{BULLET} ما گدرت أسوي التصويت 🤍 تأكد السؤال أقل من 300 حرف وكل خيار أقل من 100"

# ── الثنائيات ──────────────────────────────────────
PAIRS_OFF = f"{BULLET} الثنائيات معطّلة بهاي المجموعة 🌸 المدير يگدر يفعّلها بأمر <code>تفعيل الثنائيات</code>"
PAIRS_ON = f"{BULLET} تم تفعيل الثنائيات 💍"
PAIRS_DISABLED = f"{BULLET} تم تعطيل الثنائيات 🌸"
PAIR_REQUEST = (
    title("طَـلَـب اِرْتِـبَـاط", "💍") + "\n"
    f"{LINE}\n"
    f"{BULLET} {{from_}} يطلب الارتباط بـ {{to}} 🤍\n"
    f"{BULLET} القرار بإيد {{to}} بس"
)
PAIR_ACCEPTED = title("مَـبْـرُوك", "💍") + f"\n{LINE}\n{BULLET} {{a}} و {{b}} صاروا ثنائي 🤍✨"
PAIR_REJECTED = f"{BULLET} {{to}} اعتذر عن الطلب 🌸"
PAIR_SELF = f"{BULLET} ما يصير ترتبط بنفسك 😄🌸"
PAIR_BOT = f"{BULLET} البوتات ما ترتبط 🤖"
PAIR_YOU_TAKEN = f"{BULLET} انت مرتبط أصلاً 💍 فك ارتباطك أول"
PAIR_THEY_TAKEN = f"{BULLET} {{mention}} مرتبط أصلاً 🌸"
PAIR_NOT_YOURS = "القرار لصاحب الطلب بس 🌸"
PAIR_EXPIRED = "هذا الطلب ما عاد صالح 🌸"
PAIR_NONE = f"{BULLET} انت مو مرتبط 🌸"
PAIR_UNLINKED = f"{BULLET} تم فك الارتباط بين {{a}} و {{b}} 🤍"
PAIR_SHOW = f"{BULLET} شريكك: {{mention}} 💍 من <code>{{since}}</code>"
PAIR_HIDDEN = f"{BULLET} صار ارتباطك مخفي 🙈 ما يطلع بالملف ولا بالقائمة"
PAIR_SHOWN = f"{BULLET} صار ارتباطك ظاهر 💍"
PAIRS_HEADER = title("الثنائيات", "💍") + f"\n{LINE}"
PAIRS_EMPTY = f"{BULLET} ماكو ثنائيات لحد هسه 🌸"
BTN_PAIR_ACCEPT = "💍 قبول"
BTN_PAIR_REJECT = "🙅 رفض"

# ── المستويات ──────────────────────────────────────
LEVEL_CARD = (
    title("مُـسْـتَـوَى {name}", "📈") + "\n"
    f"{LINE}\n"
    f"{BULLET} المستوى: <b>{{level}}</b> ⋅ اللقب: {{title}}\n"
    f"{BULLET} الخبرة: <b>{{xp}}</b> نقطة\n"
    f"{BULLET} التقدم: {{bar}} <b>{{pct}}%</b>\n"
    f"{BULLET} باقي للمستوى {{next}}: <b>{{left}}</b> نقطة\n"
    f"{BULLET} الترتيب بالمجموعة: <b>#{{pos}}</b>\n"
    f"{BULLET} الفوز بالمسابقات: <b>{{wins}}</b> 🏆\n"
    f"{LINE}\n"
    f"{BULLET} الإنجازات: {{badges}}"
)
NO_BADGES = "<i>بعدها، كمّل وتوصل 💪</i>"
LEVEL_UP = f"🎉 {{mention}} وصل للمستوى <b>{{level}}</b> ✨\n{BULLET} اللقب: {{title}}"
LEVELS_OFF = f"{BULLET} المستويات معطّلة بهاي المجموعة 🌸"
LEADERBOARD_HEADERS = {
    "all": title("ترتيب المستويات", "🏆"),
    "week": title("ترتيب الأسبوع", "📅"),
    "month": title("ترتيب الشهر", "🗓"),
    "wins": title("ترتيب المسابقات", "🎯"),
}
LEADERBOARD_UNITS = {"all": "نقطة", "week": "نقطة", "month": "نقطة", "wins": "فوز"}
LEADERBOARD_EMPTY = f"{BULLET} ماكو نشاط بهاي الفترة لحد هسه 🌸"
TITLES_HEADER = title("الألقاب", "🎖") + f"\n{LINE}"
TITLES_LINE = "▫️ من المستوى <b>{level}</b> ← {title}"
TOGGLE_ON = f"{BULLET} تم تفعيل {{what}} ✅"
TOGGLE_OFF = f"{BULLET} تم تعطيل {{what}} ▫️"

# ── الألعاب ────────────────────────────────────────
GAMES_MENU = (
    title("الألـعَـاب", "🎮") + "\n"
    f"{LINE}\n"
    f"{BULLET} <b>17</b> لعبة أسئلة + روليت واكس او وحجرة ورقة مقص، وأول واحد يجاوب صح يفوز بخبرة وزهرات 🏆\n"
    f"{BULLET} اختار لعبة 👇 لعبة وحدة بكل مرة، والأجوبة تنكتب بالمجموعة عادي\n"
    f"{BULLET} اللي بدأ اللعبة يكتب «ماعرف» حتى ينكشف الجواب\n"
    f"{LINE}\n"
    f"🌌 <b>وغيرها:</b> <code>الكون</code> ⋅ <code>الابعاد</code> ⋅ <code>البنك</code> ⋅ <code>السوق</code> ⋅ <code>معلومة</code> ⋅ <code>معلومة كونية</code>"
)
GAMES_OFF = f"{BULLET} الألعاب معطّلة بهاي المجموعة 🌸"
GAME_RUNNING = f"{BULLET} اكو لعبة شغّالة هسه 🎮 جاوبوا عليها أول، أو اكتبوا <code>ايقاف اللعبة</code>"
GAME_COOLDOWN = "على كيفكم 🌸 ثواني وتبدي لعبة جديدة"
GAME_HEADER = {
    "quiz": ("سُـؤَال {level}", "❓"),
    "scramble": ("رَتِّـب الـحُـرُوف", "🔤"),
    "typing": ("أَسْـرَع كِـتَـابَـة", "⚡"),
    "math": ("رِيَـاضِـيَّـات", "➗"),
    "riddle": ("لُـغْـز", "🧩"),
    "daily": ("لُـغْـز الـيَـوْم", "🌟"),
    "duel": ("تَـحَـدِّي", "⚔️"),
    "picture": ("خَـمِّـن الـصُّـورَة", "🖼"),
    "flag": ("عَـلَـم مِـنُـو", "🏳️"),
    "capital": ("الـعَـوَاصِـم", "🏙"),
    "opposite": ("الـعَـكْـس", "↔️"),
    "proverb": ("كَـمِّـل الـمَـثَـل", "📜"),
    "truefalse": ("صَـح لَـو خَـطَـأ", "✅"),
    "count": ("كَـم عَـدَد", "🔢"),
    "split": ("فَـكِّـك الـكَـلِـمَـة", "✂️"),
    "space": ("سُـؤَال كَـوْنِـي", "🔭"),
    "guess": ("خَـمِّـن الـرَّقَـم", "🎯"),
}
GAME_PROMPTS = {
    "quiz": "{question}",
    "scramble": "رتب هاي الحروف وكوّن كلمة:\n\n<b>{question}</b>",
    "typing": "أول واحد يكتب هاي العبارة بالضبط يفوز:\n\n<b>{question}</b>",
    "math": "شكد ناتج:\n\n<b>{question}</b>",
    "riddle": "{question}",
    "daily": "{question}\n\n<i>أول واحد يحله اليوم ياخذ مكافأة كبيرة 🌟</i>",
    "duel": "{a} ضد {b}\nأول واحد منكم يجاوب يفوز:\n\n<b>{question}</b>",
    "picture": "شنو اسم هاي الصورة؟ 👇",
    "flag": "هذا علم أي دولة؟ 👇",
    "capital": "شنو عاصمة <b>{question}</b>؟",
    "opposite": "شنو عكس كلمة:\n\n<b>{question}</b>",
    "proverb": "كمّل المثل:\n\n<b>{question}</b>",
    "truefalse": "<b>{question}</b>\n\nصح لو خطأ؟ <i>(كل واحد إله محاولة وحدة)</i>",
    "count": "كم {emoji} موجود هنا؟ <i>(محاولة وحدة)</i>\n\n{question}",
    "space": "{question}",
    "guess": "فكرت برقم من <b>1</b> لـ <b>100</b> 🤔\nخمّنوه، وآني أگلكم أكبر لو أصغر 🎯",
    "split": "فكّك هاي الكلمة لحروف، وبين كل حرف مسافة:\n\n<b>{question}</b>\n\n<i>مثال: باب ← ب ا ب</i>",
}
TF_WORDS = {True: "صح ✅", False: "خطأ ❌"}
GAME_GIVEUP_HINT = f"\n{BULLET} <i>اللي بدأ اللعبة يگدر يكتب «ماعرف» حتى ينكشف الجواب</i>"
GAME_GAVE_UP = title("انْـكِـشَـف الـجَـوَاب", "👀") + f"\n{BULLET} الجواب: <b>{{answer}}</b>\n{BULLET} الجاية تعرفها إن شاء الله 💪"
GAME_BODY = (
    "\n" + f"{LINE}\n"
    f"{BULLET} الجائزة: <b>{{xp}}</b> نقطة خبرة ⋅ الوقت: <b>{{secs}}</b> ثانية ⏳"
)
QUIZ_LEVELS = {"easy": "سَـهْـل 🟢", "medium": "مُـتَـوَسِّـط 🟡", "hard": "صَـعْـب 🔴"}
GAME_WIN = (
    title("جَـوَاب صَـح", "🎉") + "\n"
    f"{LINE}\n"
    f"{BULLET} الفائز: {{mention}} 🏆\n"
    f"{BULLET} الجواب: <b>{{answer}}</b>\n"
    f"{BULLET} الوقت: <b>{{secs}}</b> ثانية\n"
    f"{BULLET} الجائزة: <b>+{{xp}}</b> نقطة خبرة و <b>+{{xp}}</b> 🌸"
)
GAME_TIMEOUT = title("خِـلَـص الـوَقْـت", "⏰") + f"\n{BULLET} الجواب الصحيح: <b>{{answer}}</b>\n{BULLET} الجاية تكون إلكم 💪"
GAME_STOPPED = f"{BULLET} توقفت اللعبة 🌸 الجواب كان: <b>{{answer}}</b>"
GAME_NONE = f"{BULLET} ماكو لعبة شغّالة هسه 🎮"
GAME_STOP_DENIED = f"{BULLET} اللي بدأ اللعبة أو الأدمن وفوگ بس يگدرون يوقفونها 🌸"
TYPING_COPY = "◈ النسخ واللصق ما يحسب 😄 اكتبها بإيدك"
DAILY_SOLVED = f"{BULLET} لغز اليوم انحل من قبل {{mention}} 🌟 ارجعوا باچر للغز جديد"
DUEL_SELF = f"{BULLET} ما يصير تتحدى نفسك 😄"
DUEL_BOT = f"{BULLET} ما يصير تتحدى بوت 🤖"
BTN_GAMES = {
    "quiz": "❓ سؤال",
    "scramble": "🔤 رتب",
    "typing": "⚡ أسرع",
    "math": "➗ رياضيات",
    "riddle": "🧩 لغز",
    "daily": "🌟 لغز اليوم",
    "picture": "🖼 صور",
    "flag": "🏳️ أعلام",
    "capital": "🏙 عواصم",
    "opposite": "↔️ عكس",
    "proverb": "📜 كمل المثل",
    "truefalse": "✅ صح وخطأ",
    "count": "🔢 كم عدد",
    "split": "✂️ تفكيك",
    "space": "🔭 سؤال كوني",
    "guess": "🎯 خمن الرقم",
}
GAME_SECTIONS = (
    ("━━ 🧠 الثقافة والمعلومات ━━", ("quiz", "space", "capital", "flag", "truefalse", "proverb")),
    ("━━ 🔤 الكلمات والسرعة ━━", ("scramble", "split", "opposite", "typing", "picture")),
    ("━━ 🎯 الذكاء والأرقام ━━", ("math", "count", "guess", "riddle", "daily")),
)
GUESS_UP = "⬆️ أكبر"
GUESS_DOWN = "⬇️ أصغر"

# ── الاقتصاد ───────────────────────────────────────
COIN = "🌸"
CURRENCY = "زهرة"
ECONOMY_OFF = f"{BULLET} الاقتصاد معطّل بهاي المجموعة 🌸"
WALLET = (
    title("مَـحْـفَـظَـة {name}", "👛") + "\n"
    f"{LINE}\n"
    f"{BULLET} الرصيد: <b>{{balance}}</b> {COIN}\n"
    f"{BULLET} مجموع اللي ربحه: <b>{{earned}}</b> {COIN}\n"
    f"{BULLET} سلسلة الأيام: <b>{{streak}}</b> 🔥\n"
    f"{BULLET} الترتيب بالأغنى: <b>#{{pos}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} <i>الزهرات نقاط افتراضية للمتعة بس، مو فلوس حقيقية</i>"
)
DAILY_DONE = (
    title("الـمُـكَـافَـأَة الـيَـوْمِـيَّـة", "🎁") + "\n"
    f"{LINE}\n"
    f"{BULLET} ربحت: <b>+{{amount}}</b> {COIN}\n"
    f"{BULLET} سلسلة الأيام: <b>{{streak}}</b> 🔥 {{bonus}}\n"
    f"{BULLET} رصيدك هسه: <b>{{balance}}</b> {COIN}\n"
    f"{BULLET} ارجع باچر حتى تكبر السلسلة ✨"
)
DAILY_BONUS = "(+{n} مكافأة سلسلة)"
DAILY_WAIT = f"{BULLET} أخذت مكافأتك 🌸 ارجع بعد <b>{{left}}</b>"
MISSIONS_HEADER = title("مَـهَـامّ الـيَـوْم", "🎯") + f"\n{LINE}"
MISSION_LINE = "{mark} {name}  <b>{progress}/{target}</b> ⋅ " + COIN + " {reward}"
MISSIONS_FOOTER = f"{LINE}\n{BULLET} المهام تتجدد كل يوم، والمكافأة تنضاف تلقائياً لما تكملها ✨"
MISSION_DONE = f"🎯 {{mention}} خلص مهمة «{{name}}» وربح <b>+{{reward}}</b> {COIN}"
MISSION_NAMES = {
    "messages": "💬 تفاعل بالمجموعة",
    "win": "🎮 افوز بلعبة",
    "thank": "🤍 اشكر عضو",
}
SHOP_MARK = "الـمَـتْـجَـر"
SHOP = (
    title(SHOP_MARK, "🛍") + "\n"
    f"{LINE}\n"
    f"{BULLET} رصيدك: <b>{{balance}}</b> {COIN}\n"
    f"{BULLET} اضغط على أي عنصر حتى تشتريه وتلبسه مباشرة ✨\n"
    f"{BULLET} اللقب المخصص: اكتب <code>لقب مخصص النص</code>\n"
    f"{LINE}\n"
    f"{BULLET} <i>كل العناصر شكلية، تطلع بملفك الشخصي</i>"
)
SHOP_ITEM_BTN = "{name} ⋅ {price}{coin}"
SHOP_OWNED_BTN = "✅ {name}"
BOUGHT = "اشتريت {name} ولبسته ✨"
EQUIPPED = "لبست {name} ✨"
UNEQUIPPED = "نزعت {name} 🌸"
NO_FUNDS = "رصيدك ما يكفي 🌸 تحتاج {price}{coin} وعندك {balance}{coin}"
NO_FUNDS_TEXT = f"{BULLET} رصيدك ما يكفي 🌸 تحتاج <b>{{price}}</b> {COIN} وعندك <b>{{balance}}</b> {COIN}"
NOT_YOUR_SHOP = "هذا المتجر مو إلك 🌸 اكتب «المتجر» حتى يطلعلك متجرك"
INVENTORY = (
    title("مُـمْـتَـلَـكَـاتِـي", "🎒") + "\n"
    f"{LINE}\n"
    f"{BULLET} اللقب: {{title}}\n"
    f"{BULLET} الإطار: {{frame}}\n"
    f"{LINE}\n"
    f"{BULLET} اضغط على أي عنصر حتى تلبسه أو تنزعه ✨"
)
INVENTORY_EMPTY = f"{BULLET} ما عندك ممتلكات لحد هسه 🌸 روح للمتجر بأمر <code>المتجر</code>"
NOTHING = "ماكو"
CUSTOM_TITLE_BAD = f"{BULLET} اكتب اللقب بعد الأمر رجاءً 🌸 (من 2 لـ 20 حرف) مثال: <code>لقب مخصص ملك الضحك</code>"
CUSTOM_TITLE_SWEAR = f"{BULLET} هذا اللقب بيه كلام مو مقبول 🌸 اختار لقب ثاني"
CUSTOM_TITLE_DONE = f"{BULLET} صار لقبك: <b>{{title}}</b> ✨ وانخصم <b>{{price}}</b> {COIN}"
TRANSFER_DONE = (
    title("تَـمَّ الـتَّـحْـوِيـل", "💸") + "\n"
    f"{LINE}\n"
    f"{BULLET} من: {{from_}}\n"
    f"{BULLET} إلى: {{to}}\n"
    f"{BULLET} المبلغ: <b>{{amount}}</b> {COIN}\n"
    f"{BULLET} الرسوم: <b>{{fee}}</b> {COIN}"
)
TRANSFER_BAD = f"{BULLET} اكتب المبلغ ويا الرد على الشخص رجاءً 🌸 مثال: <code>تحويل 100</code>"
TRANSFER_SELF = f"{BULLET} ما يصير تحوّل لنفسك 😄"
TRANSFER_BOT = f"{BULLET} البوتات ما تستلم زهرات 🤖"
TRANSFER_NEW = f"{BULLET} حتى تگدر تحوّل، لازم يكون عندك {{n}} رسالة بالمجموعة على الأقل 🌸"
HISTORY_HEADER = title("سِـجِـلّ الـمَـحْـفَـظَـة", "📒") + f"\n{LINE}"
HISTORY_EMPTY = f"{BULLET} ماكو حركات لحد هسه 🌸"
TX_KINDS = {
    "daily": "🎁 مكافأة يومية", "mission": "🎯 مهمة", "game": "🎮 فوز بلعبة", "levelup": "📈 ترقية مستوى",
    "transfer_in": "📥 تحويل وارد", "transfer_out": "📤 تحويل صادر", "buy": "🛍 شراء",
    "admin_give": "👑 إضافة من الإدارة", "admin_take": "👑 خصم من الإدارة",
    "dev_give": "💎 هدية من المطوّرة", "dev_take": "💎 خصم من المطوّرة", "dev_split": "🎉 توزيع من المطوّرة",
    "dev_reset": "💎 تصفير الحساب", "merge": "🌍 دمج الحسابات", "planet_refund": "🪐 استرجاع سعر كوكب",
    "bank_bonus": "🏦 هدية فتح الحساب", "deposit": "🔐 إيداع بالبنك", "withdraw": "💵 سحب من البنك",
    "interest": "📈 فائدة البنك", "tip": "💵 بخشيش", "treasure": "💰 كنز", "wheel": "🎡 عجلة الحظ",
    "luck": "🎲 حظ", "invest": "📊 استثمار", "speculate": "📉 مضاربة", "shield": "🛡 حماية",
    "planet_buy": "🪐 شراء كوكب", "planet_sell": "🪐 بيع كوكب", "asset_buy": "🛍 شراء من السوق",
    "asset_sell": "💸 بيع للسوق", "passive": "💰 أرباح يومية",
    "dim_buy": "🌀 شراء مورد", "dim_sell": "🌀 بيع مورد", "dim_travel": "🚀 رسوم سفر", "dim_upgrade": "📦 توسيع المخزن",
    "dim_event": "🎁 حدث بالطريق", "stock_buy": "📈 شراء أسهم", "stock_sell": "📉 بيع أسهم",
    "auction_fee": "🏛 عمولة مزاد", "dice": "🎲 ضربة حلوة", "birthday": "🎂 هدية عيد ميلاد", "gift": "🎁 هدية", "barter_in": "🤝 مقايضة (وارد)", "barter_out": "🤝 مقايضة (صادر)",
    "item_buy": "🧙 شراء من التاجر", "item_sell": "🎒 بيع غرض", "item_comm": "🪐 عمولة متجر كوكبك",
    "rob_in": "🥷 زرف ناجح", "rob_out": "🥷 انزرف منه", "rob_fine": "🚓 غرامة زرف", "rob_comp": "🚓 تعويض زرف",
}
RICH_HEADER = title("الأَغْـنَـى", "💰")
ADMIN_GIVE = f"{BULLET} انضاف <b>{{amount}}</b> {COIN} لـ {{mention}} ✨ رصيده هسه <b>{{balance}}</b> {COIN}"
ADMIN_TAKE = f"{BULLET} انخصم <b>{{amount}}</b> {COIN} من {{mention}} 🌸 رصيده هسه <b>{{balance}}</b> {COIN}"
ADMIN_AMOUNT_BAD = f"{BULLET} اكتب المبلغ ويا الرد رجاءً 🌸 (من 1 لـ 100000)"

# ── القفل والفتح ───────────────────────────────────
LOCK_PANEL = (
    title("الأقفال", "🔒") + "\n"
    f"{LINE}\n"
    f"{BULLET} 🔒 مقفول ⋅ 🔓 مفتوح\n"
    f"{BULLET} اضغط على أي نوع حتى تقفله أو تفتحه ✨\n"
    f"{BULLET} زر السب يتنقل بين: مفتوح ← مسح ← كتم ← حظر\n"
    f"{LINE}\n"
    f"{BULLET} 🌟 المميز يكدر يرسل الصور والفيديو والملصقات حتى لو مقفولة\n"
    f"{BULLET} 🛡 الملفات والصوتيات والروابط وغيرها: للمشرفين بس"
)
LOCKED = title("تَـمَّ الـقَـفْـل", "🔒") + f"\n{BULLET} {{what}}\n{BULLET} بواسطة: {{actor}}"
UNLOCKED = title("تَـمَّ الـفَـتْـح", "🔓") + f"\n{BULLET} {{what}}\n{BULLET} بواسطة: {{actor}}"
ALL_TYPES = "✨ جميع الأنواع"
ALREADY_LOCKED = f"{BULLET} {{what}} مقفولة من قبل 🔒"
ALREADY_UNLOCKED = f"{BULLET} {{what}} مفتوحة من قبل 🔓"
LOCK_NOTICE = f"{BULLET} {{mention}} <b>{{what}}</b> مقفولة هسه بالمجموعة 🔒"
LOCK_NEED_RIGHTS = f"{BULLET} أحتاج صلاحية «<b>حذف الرسائل</b>» حتى تشتغل الأقفال 🔐"
LOCK_CHAT_NEED_RIGHTS = f"{BULLET} أحتاج صلاحية «<b>حظر المستخدمين</b>» حتى أقفل الدردشة 🔐"
LOCK_NEED_RANK = "تعديل الأقفال يحتاج رتبة أدمن أو أعلى 🔐"
REACTION_NOTICE = f"{BULLET} {{mention}} الرياكت مقفول بالمجموعة 🌸 شلت تفاعلك"

# ── الأقفال v2: الأوضاع والصفحات ─────────────────────
LOCK_MODES = {
    "delete": ("🗑", "مسح"),
    "warn": ("⚠️", "تحذير"),
    "mute": ("🔇", "كتم ساعة"),
    "restrict": ("⛓", "تقييد"),
    "kick": ("👢", "طرد"),
    "native": ("🚫", "منع"),
}
LOCK_PAGES = {"media": "🖼 الوسائط", "content": "📝 المحتوى", "behavior": "🛡 السلوك"}
LOCK_PANEL_V2 = (
    title("الأقفال", "🔒") + "\n"
    f"{LINE}\n"
    f"{BULLET} الصفحة: <b>{{page}}</b> ⋅ الأقفال الفعالة: <b>{{count}}</b>\n"
    f"{BULLET} اضغط على أي نوع حتى يتنقل: 🔓 مفتوح ← 🗑 مسح ← ⚠️ تحذير ← 🔇 كتم ← ⛓ تقييد ← 👢 طرد\n"
    f"{BULLET} المسح متدرج: بعد 3 مخالفات بنص ساعة يصير كتم ساعة\n"
    f"{LINE}\n"
    f"{BULLET} 🌟 المميز يكدر يرسل الصور والفيديو والملصقات حتى لو مقفولة\n"
    f"{BULLET} 🛡 الملفات والصوتيات والروابط وغيرها: للمشرفين بس"
)
LOCKED_MODE = title("تَـمَّ الـقَـفْـل", "🔒") + f"\n{BULLET} {{what}}\n{BULLET} العقوبة: <b>{{mode}}</b>\n{BULLET} بواسطة: {{actor}}"
ALREADY_LOCKED_MODE = f"{BULLET} {{what}} مقفولة من قبل بوضع <b>{{mode}}</b> 🔒"
LOCK_MODE_NOT_ALLOWED = f"{BULLET} هذا القفل ما يقبل هالوضع 🌸 الأوضاع المتاحة: {{modes}}"
LOCK_STRIKE_NOTICE = f"{BULLET} {{mention}} <b>{{what}}</b> مقفولة هسه بالمجموعة 🔒 <i>({{strike}}/{{max}})</i>"
LOCK_PUNISHED = (
    title("{head}", "{emoji}") + "\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} السبب: <b>{{what}}</b> مقفولة\n"
    "{extra}"
)
LOCK_WARNED = f"{BULLET} التحذيرات: <b>{{count}}/{{limit}}</b>\n"
LOCK_WHY = "مخالفة الأقفال"
JOIN_KICKED = f"{BULLET} الدخول مقفول هسه 🔒 طلعت {{mention}} تلقائياً"
BOTS_ADDER_KICKED = f"{BULLET} وطردت {{mention}} اللي ضافه، لأن إضافة البوتات مقفولة بالطرد 👢"
EDIT_LOCK_NOTICE = f"{BULLET} {{mention}} التعديل مقفول بالمجموعة 🔒 انمسحت رسالتك المعدّلة"
HELP_LOCK_TYPES = (
    f"\n{BULLET} <b>الوسائط:</b> الصور، الفيديو، المتحركات، الملصقات، البصمات، الصوتيات، الملفات، النرد، القصص، "
    "الجهات، المواقع، الاستفتاءات\n"
    f"{BULLET} <b>المحتوى:</b> الكتابة، الروابط، المعرفات، التاك، التوجيه، الانلاين، الكلايش، "
    "الإيرانية، الإباحي، العنف، جمثون، الإعلانات، الأرقام، اللغات الغريبة، الإيموجي الكثير، المخفي\n"
    f"{BULLET} <b>السلوك:</b> التعديل، تعديل الميديا، التكرار، الرياكت، الإشعارات، الدخول، البوتات، الدردشة، "
    "القنوات، الأسماء المسيئة\n"
    f"{BULLET} <b>الأوضاع:</b> <code>قفل الصور</code> (منع من تيليجرام 🚫) ، <code>قفل الصور بالمسح</code> ، "
    "<code>بالتحذير</code> ، <code>بالكتم</code> ، <code>بالتقييد</code> ، <code>بالطرد</code>\n"
    f"{BULLET} <b>كل الوسائط مرة وحدة:</b> <code>قفل الوسائط</code> ، <code>فتح الوسائط</code>\n"
    f"{BULLET} السب: <code>قفل السب</code> ، <code>قفل السب بالكتم</code> ، <code>قفل السب بالحظر</code>"
)

# ── الميزات (تفعيل / تعطيل) ──────────────────────────
FEATURE_ON = f"{BULLET} تم تفعيل <b>{{what}}</b> ✅"
FEATURE_OFF_DONE = f"{BULLET} تم تعطيل <b>{{what}}</b> ▫️"
FEATURE_ALREADY_ON = f"{BULLET} <b>{{what}}</b> مفعّلة من قبل ✅"
FEATURE_ALREADY_OFF = f"{BULLET} <b>{{what}}</b> معطّلة من قبل ▫️"
FEATURE_DISABLED = f"{BULLET} هذا الأمر معطّل بهاي المجموعة 🌸"
FEATURES_PANEL = (
    title("الـمِـيـزَات", "🎛") + "\n"
    f"{LINE}\n"
    f"{BULLET} اضغط على أي ميزة حتى تشغّلها أو تطفيها ✨\n"
    f"{BULLET} أو بالأوامر: <code>تفعيل الكت</code> ، <code>تعطيل المنشن</code>\n"
    f"{LINE}\n"
    f"{BULLET} الميزات المعطّلة تبقى شغّالة للمالك وفوگ 👑"
)
FEATURES_HINT = f"{BULLET} اكتب اسم الميزة بعد الأمر 🌸 أو افتح <code>الميزات</code> حتى تشوفها كلها"

# ── ضافني وافتاري واطردني ────────────────────────────
WHO_ADDED = f"{BULLET} {{mention}} ضافه: {{adder}} 🤍"
WHO_ADDED_SELF = f"{BULLET} {{mention}} دخل بنفسه (بالرابط) 🔗"
WHO_ADDED_UNKNOWN = f"{BULLET} ما أعرف منو ضاف {{mention}} 🌸 (دخل قبل ما أصير بالمجموعة)"
AVATAR_CAPTION = f"{BULLET} صورة {{mention}} 📸 ⋅ عنده <b>{{count}}</b> صورة"
AVATAR_NONE = f"{BULLET} {{mention}} ما عنده صورة، أو مخفيها 🌸"
KICKME_ASK = f"{BULLET} {{mention}} متأكد تريد تطلع من المجموعة؟ 🥺"
KICKME_ADMIN = f"{BULLET} انت من الإدارة، ما أگدر أطلعك 🌸"
KICKME_DONE = f"{BULLET} طلّعت {{mention}} مثل ما طلب 👋 الله وياه"
KICKME_STAY = f"{BULLET} زين سويت 🤍 خلّيك ويانه"
KICKME_NOT_YOURS = "هذا الزر لصاحب الطلب بس 🌸"
BTN_KICKME_YES = "👋 إي، طلعني"
BTN_KICKME_NO = "🤍 لا، أبقى"

# ── المنشن للكل ─────────────────────────────────────
MENTION_HEADER = title("نِـدَاء لِـلـكُـلّ", "📣") + "\n{text}\n" + f"{LINE}\n"
MENTION_RUNNING = f"{BULLET} اكو منشن شغّال هسه 🌸 انتظره يخلص أو اكتب <code>ايقاف المنشن</code>"
MENTION_STOPPED = f"{BULLET} وگفت المنشن 🌸"
MENTION_NONE = f"{BULLET} ماكو منشن شغّال 🌸"
MENTION_EMPTY = f"{BULLET} ماكو أعضاء نشطين أنادي عليهم 🌸"
MENTION_DONE = f"{BULLET} خلص النداء ✅ ناديت <b>{{n}}</b> عضو"

# ── التسلية والكت ───────────────────────────────────
FUN_RATIO = f"{BULLET} {{what}} {{who}}: <b>{{pct}}%</b> {{emoji}}\n{BULLET} {{bar}}"
FUN_LOVE = f"{BULLET} نسبة الحب بين {{a}} و {{b}}: <b>{{pct}}%</b> 💞\n{BULLET} {{bar}}"
FUN_LOVE_NEED = f"{BULLET} رد على رسالة الشخص حتى أحسب نسبة الحب 💞"
FUN_LUCK = f"{BULLET} حظ {{mention}} اليوم: <b>{{luck}}</b>"
FUN_CHOICE = f"{BULLET} زهو تختار: <b>{{choice}}</b> ✨"
FUN_CHOICE_BAD = f"{BULLET} اكتب الخيارات بينهن «او» 🌸 مثال: <code>زهو اختاري شاي او قهوة</code>"
KT_TITLE = title("كَـت", "💭")

# ── الخدمية ─────────────────────────────────────────
TIME_TEXT = f"{BULLET} الساعة هسه ببغداد: <b>{{time}}</b> 🕰"
CALC_RESULT = f"{BULLET} <code>{{expr}}</code> = <b>{{result}}</b> 🧮"
CALC_BAD = f"{BULLET} ما فهمت العملية 🌸 مثال: <code>احسب (5 + 3) × 2</code>"

# ── يوتيوب ─────────────────────────────────────────
YT_NEED_QUERY = (f"{BULLET} اكتب اللي تدور عليه بعد الأمر 🌸 مثال: <code>يوت زيارة عاشوراء</code>\n"
                 f"{BULLET} وتگدر تحط رابط، وأدزلك الفيديو والصوت 🎬🎧")
YT_SEARCHING = f"{BULLET} دا أدور على «<b>{{query}}</b>» 🔎"
YT_RESULTS = (
    title("نَـتَـائِـج الـبَـحْـث", "🎧") + "\n"
    f"{LINE}\n"
    f"{BULLET} «<b>{{query}}</b>»\n"
    f"{BULLET} اختار اللي تريده وأدزه إلك صوت 🎵"
)
YT_NONE = f"{BULLET} ما لگيت شي بهذا الاسم 🌸 جرب كلمات ثانية"
YT_DOWNLOADING = f"{BULLET} دا أحمّل «<b>{{title}}</b>» ⏳ ثواني وتوصلك..."
YT_TOO_LONG = f"{BULLET} هذا المقطع طويل (<b>{{dur}}</b>)، الحد الأقصى ساعة وحدة 🌸"
YT_TOO_BIG = f"{BULLET} الملف أكبر من حد تيليجرام (50 ميگا) 🌸 اختار مقطع أقصر"
YT_LIVE = f"{BULLET} هذا بث مباشر، ما أگدر أحمّله 🌸"
YT_FAILED = f"{BULLET} ما گدرت أحمّله 🤍 يمكن يوتيوب حاجبه أو النت ضعيف، جرب بعد شوية"
YT_NO_LIB = f"{BULLET} ميزة يوتيوب تحتاج مكتبة <code>yt-dlp</code> — لازم تنزلها من Pip"
YT_BUSY = f"{BULLET} اكو تحميل شغّال هسه بالمجموعة، انتظره يخلص 🌸"
YT_WAIT = f"{BULLET} على كيفك 🌸 تگدر تطلب مرة ثانية بعد <b>{{left}}</b>"
YT_NOT_YOURS = "هاي النتائج لصاحب الطلب بس 🌸 اكتب «يوت» واللي تريده"
YT_EXPIRED = "هاي النتائج قديمة 🌸 ابحث من جديد"
YT_BTN_VIDEO = "🎬 أريده فيديو"
YT_ALL_LONG = f"{BULLET} اللي لگيته كله أطول من ساعة أو بث مباشر 🌸 جرب اسم أدق"
YT_CAPTION = f"🎧 <b>{{title}}</b>\n{BULLET} {{channel}} ⋅ ⏱ {{dur}}\n{BULLET} طلبها: {{mention}}"

# ── الذكاء الاصطناعي ───────────────────────────────
AI_NO_KEY = f"{BULLET} الذكاء الاصطناعي يحتاج مفتاح Claude من المطور (<code>ANTHROPIC_API_KEY</code>) 🔐"
AI_OFF = f"{BULLET} الذكاء الاصطناعي مطفي بهاي المجموعة 🌸 المالك يگدر يشغّله بأمر <code>تفعيل الذكاء</code>"
AI_ENABLED = (
    title("تَـمَّ تَـفْـعِـيـل الـذَّكَـاء", "🧠") + "\n"
    f"{LINE}\n"
    f"{BULLET} هسه تگدرون تسألوني: <code>اسأل شنو قوانين المجموعة؟</code>\n"
    f"{BULLET} وأگدر ألخص النقاش: <code>لخص</code>\n"
    f"{LINE}\n"
    f"⚠️ <b>للشفافية:</b>\n"
    f"{BULLET} الأسئلة، والرسائل اللي تطلبون تلخيصها، تنرسل لخدمة <b>Claude</b> من شركة Anthropic حتى أفهمها\n"
    f"{BULLET} أحتفظ بآخر 150 رسالة <b>بالذاكرة بس</b> (ما تنحفظ بقاعدة البيانات)، وتنمسح إذا انطفى الذكاء أو رجع البوت يشتغل\n"
    f"{BULLET} للإيقاف بأي وقت: <code>تعطيل الذكاء</code>\n"
    f"{BULLET} بواسطة: {{actor}}"
)
AI_DISABLED = f"{BULLET} انطفى الذكاء، ومسحت كل الرسائل المؤقتة 🌸"
AI_ALREADY_ON = f"{BULLET} الذكاء شغّال من قبل 🧠"
AI_ALREADY_OFF = f"{BULLET} الذكاء مطفي من قبل 🌸"
AI_THINKING = f"{BULLET} دا أفكر 🧠..."
AI_ANSWER = "🧠 {answer}"
AI_REFUSED = f"{BULLET} هذا الطلب ما أگدر أجاوب عليه 🌸"
AI_QUOTA_GROUP = f"{BULLET} خلصت حصة الذكاء اليومية للمجموعة (<b>{{n}}</b> طلب) 🌸 ترجع باچر"
AI_QUOTA_GLOBAL = f"{BULLET} الذكاء وصل حده اليومي على البوت كله 🌸 ارجعوا باچر"
AI_WAIT = f"{BULLET} على كيفك 🌸 تگدر تطلب مرة ثانية بعد <b>{{left}}</b>"
AI_ERR_KEY = f"{BULLET} مفتاح الذكاء مو صحيح أو انتهى رصيده 🔐 المطور لازم يتأكد منه"
AI_ERR_BUSY = f"{BULLET} خدمة الذكاء مزدحمة هسه، جرب بعد شوية 🌸"
AI_ERR_NET = f"{BULLET} ما گدرت أوصل لخدمة الذكاء 🤍 تأكد من النت أو الـ VPN"
AI_ERR = f"{BULLET} صار خلل بخدمة الذكاء، جرب بعد شوية 🤍"
AI_NO_LIB = f"{BULLET} الذكاء يحتاج مكتبة <code>anthropic</code> — المطور لازم ينزلها من Pip"
AI_NEED_QUESTION = f"{BULLET} اكتب سؤالك بعد الأمر 🌸 مثال: <code>اسأل شنو قوانين المجموعة؟</code>"
AI_SUMMARY = title("مُـلَـخَّـص الـنِّـقَـاش", "📝") + f"\n<i>آخر {{n}} رسالة</i>\n{LINE}\n{{text}}"
AI_SUMMARY_FEW = f"{BULLET} الرسائل قليلة للتلخيص 🌸 أحتاج 10 رسائل على الأقل من بعد ما اشتغل الذكاء"
AI_KB_SET = f"{BULLET} انحفظت معلومات المجموعة للذكاء ✨ هسه أجاوب منها"
AI_KB_DELETED = f"{BULLET} انمسحت معلومات الذكاء 🌸"
AI_KB_SHOW = title("مَـعْـلُـومَـات الـذَّكَـاء", "📚") + f"\n{LINE}\n{{text}}"
AI_KB_EMPTY = f"{BULLET} ماكو معلومات مضافة 🌸 (القوانين تنحسب تلقائياً)\n{BULLET} للإضافة: <code>تعيين معلومات الذكاء النص</code>"
AI_KB_BAD = f"{BULLET} اكتب المعلومات بعد الأمر رجاءً 🌸 (لحد 3000 حرف)"
AI_REPLY_NEED = f"{BULLET} رد على الرسالة اللي تريد أقترحلها رد 🌸"
AI_REPLY = title("رَد مُـقْـتَـرَح", "💡") + f"\n<i>اقتراح بس، وما نفذت أي عقوبة</i>\n{LINE}\n{{text}}"
AI_IDEAS = title("أَفْـكَـار فَـعَـالِـيَّـات", "🎉") + f"\n{LINE}\n{{text}}"
AI_CLASSIFY = title("تَـصْـنِـيـف الاقْـتِـرَاحَـات", "🗂") + f"\n{LINE}\n{{text}}"
AI_CLASSIFY_NONE = f"{BULLET} ماكو اقتراحات أصنفها 🌸"
AI_SETTINGS = title("مُـسَـاعِـد الإِعْـدَادَات", "⚙️") + f"\n<i>هاي توصيات بس، نفّذ اللي يعجبك</i>\n{LINE}\n{{text}}"
AI_SETTINGS_NEED = f"{BULLET} وصفلي مجموعتك بعد الأمر 🌸 مثال: <code>ساعدني بالاعدادات مجموعة دراسية فيها 500 عضو وبيها سبام روابط</code>"
AI_LIMIT_SET = f"{BULLET} صار حد الذكاء لهاي المجموعة <b>{{n}}</b> طلب باليوم ✨"
AI_LIMIT_BAD = f"{BULLET} اكتب رقم من 1 لـ 1000 🌸 مثال: <code>حد الذكاء 50</code>"
AI_USAGE = (
    title("اِسْـتِـهْـلَاك الـذَّكَـاء", "📊") + "\n"
    f"{LINE}\n"
    f"{BULLET} النموذج: <code>{{model}}</code> ⋅ المفتاح: {{key}}\n"
    f"{BULLET} اليوم: <b>{{t_req}}</b> طلب ⋅ <b>{{t_in}}</b> دخل ⋅ <b>{{t_out}}</b> خرج\n"
    f"{BULLET} آخر 30 يوم: <b>{{m_req}}</b> طلب ⋅ التكلفة التقريبية: <b>${{cost}}</b>\n"
    f"{BULLET} الحد اليومي للبوت كله: <b>{{limit}}</b> طلب\n"
    f"{BULLET} المجموعات المفعّل بيها: <b>{{groups}}</b>"
)

# ── الأذكار ────────────────────────────────────────
AZKAR_TITLE = title("ذِكْـر", "📿")

# ── الترحيب والتوديع ───────────────────────────────
DEFAULT_WELCOME = (
    "✿ هلا وميت هلا {الاسم} 🌸\n"
    "─── ⋆⋅🤍⋅⋆ ───\n"
    "◈ نوّرت {المجموعة} 🤍\n"
    "◈ انت العضو رقم {العدد}\n"
    "◈ نتمنالك وقت حلو ويانه ✨"
)
DEFAULT_GOODBYE = "◈ مع السلامة {الاسم} 🤍 الله وياك، ونتمنالك كل الخير ✨"
TEMPLATE_VARS = (
    f"{BULLET} المتغيرات اللي تگدر تستخدمها:\n"
    "    <code>{الاسم}</code> اسم العضو بمنشن\n"
    "    <code>{اليوزر}</code> يوزر العضو\n"
    "    <code>{الايدي}</code> ايدي العضو\n"
    "    <code>{المجموعة}</code> اسم المجموعة\n"
    "    <code>{العدد}</code> عدد الأعضاء"
)
WELCOME_STATUS = (
    title("{kind}", "👋") + "\n"
    f"{LINE}\n"
    f"{BULLET} الحالة: {{state}}\n"
    f"{BULLET} القالب: {{custom}}\n"
    f"{LINE}\n"
    f"{BULLET} معاينة:\n\n{{preview}}"
)
STATE_ON = "مفعّل ✅"
STATE_OFF = "معطّل ▫️"
TEMPLATE_CUSTOM = "مخصص ✏️"
TEMPLATE_DEFAULT = "افتراضي 🌸"
WELCOME_SET = f"{BULLET} انحفظ قالب {{kind}} ✨ وهاي معاينته:\n\n{{preview}}"
WELCOME_RESET = f"{BULLET} رجّعت {{kind}} للقالب الافتراضي 🌸"
WELCOME_ON = f"{BULLET} تم تفعيل {{kind}} ✅"
WELCOME_OFF = f"{BULLET} تم تعطيل {{kind}} ▫️"
WELCOME_EMPTY = f"{BULLET} اكتب نص القالب بعد الأمر رجاءً 🌸\n" + "{vars}"
WELCOME_TOO_LONG = f"{BULLET} القالب كلش طويل، الحد الأقصى 1000 حرف 🌸"
BTN_RULES = "📜 القوانين"

# ── القوانين والرابط والإحصائيات ─────────────────────
RULES_TEXT = title("قوانين {title}", "📜") + f"\n{LINE}\n{{rules}}"
RULES_EMPTY = (
    f"{BULLET} هاي المجموعة بعدها ما عدها قوانين 🌸\n"
    f"{BULLET} المدير يگدر يضيفها بأمر <code>تعيين القوانين</code>"
)
RULES_NEED_TEXT = f"{BULLET} اكتب القوانين بعد الأمر رجاءً 🌸"
RULES_SET = f"{BULLET} انحفظت القوانين ✨ أي عضو يگدر يشوفها إذا كتب <code>القوانين</code>"
RULES_DELETED = f"{BULLET} انمسحت القوانين 🌸"
RULES_ALERT_MORE = "\n… اكتب «القوانين» حتى تشوفها كاملة"
LINK_TEXT = "✦ 『 <a href=\"{link}\"><b>{title}</b></a> 』"
GROUP_USER_TEXT = "✦ 『 <a href=\"{link}\"><b>@{user}</b></a> 』"
GROUP_USER_PRIVATE = (f"{BULLET} المجموعة <b>خاصة</b> 🔒 فما عدها يوزر\n"
                      f"{BULLET} للرابط اكتب: <code>الرابط</code>")
LINK_NONE = f"{BULLET} ماكو رابط هسه، وأحتاج صلاحية «<b>دعوة المستخدمين</b>» حتى أسوي واحد 🔐"
LINK_SET = f"{BULLET} انحفظ الرابط ✨"
LINK_BAD = f"{BULLET} الرابط مو صحيح 🌸 لازم يبدأ بـ <code>https://t.me/</code>"
LINK_DELETED = f"{BULLET} انمسح الرابط المحفوظ 🌸"
STATS_TEXT = (
    title("إحصائيات {title}", "📊") + "\n"
    f"{LINE}\n"
    f"{BULLET} الأعضاء: <b>{{members}}</b>\n"
    f"{BULLET} طاقم الإدارة: <b>{{staff}}</b>\n"
    f"{BULLET} الرسائل المحسوبة: <b>{{messages}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} المحظورين: <b>{{banned}}</b> ⋅ المكتومين: <b>{{muted}}</b>\n"
    f"{BULLET} مخالفات الحماية (24 ساعة): <b>{{guard24}}</b>\n"
    f"{BULLET} السب المحذوف (24 ساعة): <b>{{swear24}}</b>\n"
    f"{BULLET} المستوى: {{level}} ⋅ الأقفال الفعالة: <b>{{locks}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} الأكثر تفاعلاً:\n{{top}}"
)

# ── إيقاف وتعطيل زهو ───────────────────────────────
BOT_PAUSED = (
    title("تَـمَّ إِيـقَـاف زَهـو", "🌙") + "\n"
    f"{LINE}\n"
    f"{BULLET} الحماية باقية شغّالة بصمت: أمسح السب والمقفولات بسرعة، بدون كتم ولا ردود\n"
    f"{BULLET} لتشغيل كل الخدمات اكتب: <code>/فتح زهو</code>\n"
    f"{BULLET} بواسطة: {{actor}}"
)
BOT_PAUSED_REPLY = (
    f"{BULLET} البوت تم إيقاف نص خدماته 🌙\n"
    f"{BULLET} لتشغيلها اكتب: <code>/فتح زهو</code>"
)
BOT_RESUMED = title("تَـمَّ تَـشْـغِـيـل زَهـو", "✨") + f"\n{BULLET} رجعت كل الخدمات 🤍\n{BULLET} بواسطة: {{actor}}"
BOT_DISABLED = (
    title("تَـمَّ تَـعْـطِـيـل الـبُـوت", "💤") + "\n"
    f"{LINE}\n"
    f"{BULLET} الحماية والردود كلها متوقفة\n"
    f"{BULLET} للتفعيل اكتب: <code>/تفعيل البوت</code>\n"
    f"{BULLET} بواسطة: {{actor}}"
)
BOT_ENABLED = title("تَـمَّ تَـفْـعِـيـل الـبُـوت", "✨") + f"\n{BULLET} رجعت الحماية وكل الخدمات 🤍\n{BULLET} بواسطة: {{actor}}"
BOT_ALREADY_PAUSED = f"{BULLET} زهو موقوفة من قبل 🌙"
BOT_ALREADY_DISABLED = f"{BULLET} البوت معطّل من قبل 💤"
BOT_ALREADY_ON = f"{BULLET} زهو شغّالة أصلاً ✨"
BOT_QUIET_ALERT = "زهو موقوفة بهاي المجموعة 🌙"

# ── لوحة الإعدادات ─────────────────────────────────
SETTINGS_PANEL = (
    title("إعدادات {title}", "⚙️") + "\n"
    f"{LINE}\n"
    f"{BULLET} اضغط على أي خيار حتى تعدّله ✨\n"
    f"{BULLET} التحذيرات: الحد <b>{{limit}}</b> ⋅ العقوبة <b>{{action}}</b>\n"
    f"{BULLET} الحماية: {{level}} ⋅ الأقفال الفعالة: <b>{{locks}}</b>\n"
    f"{BULLET} السب: <b>{{swear}}</b>"
)
SETTINGS_NEED_MANAGER = "تعديل الإعدادات يحتاج رتبة مدير أو أعلى 🔐"
BTN_WELCOME = "👋 الترحيب"
BTN_GOODBYE = "🌙 التوديع"
BTN_LOCKS = "🔒 الأقفال"
BTN_PROTECT = "🛡 الحماية"
BTN_WARN_LIMIT = "⚠️ حد التحذيرات: {n}"
BTN_WARN_ACTION = "⚖️ العقوبة: {a}"
BTN_LOCK_ALL = "🔒 قفل الكل"
BTN_UNLOCK_ALL = "🔓 فتح الكل"

# ── المالك ─────────────────────────────────────────
OWNER_PANEL = (
    title("مركز المالك", "👑") + "\n"
    f"{LINE}\n"
    f"{BULLET} المجموعات الفعّالة: <b>{{active}}</b> من <b>{{groups}}</b>\n"
    f"{BULLET} المستخدمين: <b>{{users}}</b>\n"
    f"{BULLET} وقت التشغيل: <b>{{uptime}}</b>\n"
    f"{BULLET} الإصدار: <code>{{version}}</code>\n"
    f"{BULLET} وضع الصيانة: {{maintenance}}\n"
    f"{BULLET} الأخطاء من التشغيل: <b>{{errors}}</b>"
)
MAINT_STATE_ON = "مفعّل 🛠"
MAINT_STATE_OFF = "مطفي ✅"
OWNER_ONLY = "هذا القسم بس لمطور زهو 🔐"
MAINTENANCE_ON = f"{BULLET} تفعّل وضع الصيانة 🛠"
MAINTENANCE_OFF = f"{BULLET} انطفى وضع الصيانة، ورجعنا نشتغل ✨"
AUDIT_HEADER = title("آخر العمليات", "📋") + f"\n{LINE}"
AUDIT_EMPTY = f"{BULLET} ماكو عمليات مسجلة لحد هسه 🌸"
AUDIT_FOOTER = "<i>الوقت بتوقيت UTC</i>"
GROUPS_HEADER = title("آخر المجموعات", "🌸") + f"\n{LINE}"
GROUPS_EMPTY = f"{BULLET} ماكو مجموعات لحد هسه"
NO_TITLE = "بدون اسم"
NEW_GROUP_NOTICE = (
    title("مجموعة جديدة", "🎀") + f"\n{LINE}\n"
    f"{BULLET} <b>{{title}}</b>\n"
    f"{BULLET} النوع: {{kind}} ⋅ الأعضاء: <b>{{members}}</b>\n"
    f"{BULLET} الايدي: <code>{{chat_id}}</code>\n"
    f"{BULLET} بواسطة: {{by}}"
)
GROUP_PUBLIC = "عامة 🌍"
GROUP_PRIVATE = "خاصة 🔒"
DEV_BTN_ENTER = "🚪 دخول المجموعة"
DEV_CARD_REQUEST = f"{BULLET} اضغط الزر وقدّم طلب، وأقبلك مباشرة ✨"
DEV_CARD_NO_LINK = f"{BULLET} ما عندي صلاحية «دعوة المستخدمين» بيها، فما أگدر أسوي رابط. إذا انطوني إياها أدزه إلك 🔐"
DEV_JOIN_FAILED = f"{BULLET} ما گدرت أقبل طلبك بـ <b>{{title}}</b>، أحتاج صلاحية «دعوة المستخدمين» 🔐"
DEV_ENTER_USAGE = f"{BULLET} اكتب ايدي المجموعة: <code>دخول مجموعة -100123456789</code>\n{BULLET} الايديات بأمر <code>مجموعاتي</code>"
DEV_ENTER_NOT_FOUND = f"{BULLET} ما لگيت هاي المجموعة، يمكن طلعت منها 🌸"
LEFT_GROUP_NOTICE = title("طلعت من مجموعة", "🤍") + f"\n{BULLET} {{title}}\n{BULLET} <code>{{chat_id}}</code>"
ERROR_NOTICE = "⚠️ <b>خطأ</b>\n<code>{error}</code>\n" + f"{BULLET} المكان: {{where}}"

# ── الإذاعة ────────────────────────────────────────
BC_TARGETS = {"groups": "👥 المجموعات", "users": "👤 المستخدمين", "all": "🌐 الكل"}
BC_ASK_TARGET = (
    title("الإِذَاعَـة", "📢") + "\n"
    f"{LINE}\n"
    f"{BULLET} المجموعات الفعّالة: <b>{{groups}}</b>\n"
    f"{BULLET} المستخدمين اللي بدوا محادثة ويايه: <b>{{users}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} منو تريد توصله الإذاعة؟"
)
BC_ASK_CONTENT = (
    f"{BULLET} تمام ✨ الجمهور: <b>{{target}}</b>\n"
    f"{BULLET} هسه دزلي رسالة الإذاعة (نص، صورة، فيديو، ملف، أو أي شي)\n" + "{cancel}"
)
BC_CONFIRM = (
    title("مُـعَـايَـنَـة الإِذَاعَـة", "👀") + "\n"
    f"{LINE}\n"
    f"{BULLET} فوگ تشوف شكل الرسالة بالضبط\n"
    f"{BULLET} الجمهور: <b>{{target}}</b> ⋅ العدد: <b>{{count}}</b>\n"
    f"{BULLET} الوقت المتوقع: <b>{{eta}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} متأكد تريد ترسلها؟"
)
BC_PRESS_BUTTON = f"{BULLET} اضغط «إرسال» أو «إلغاء» فوگ 🌸"
BC_STARTED = f"{BULLET} بديت الإرسال ⏳ أبلغك أول ما أخلص"
BC_BUSY = "اكو إذاعة شغّالة هسه، انتظرها تخلص 🌸"
BC_EXPIRED = "هاي الإذاعة انتهت أو انلغت 🌸"
BC_CANCELLED = f"{BULLET} انلغت الإذاعة 🌸"
BC_DONE = (
    title("خِـلْـصَـت الإِذَاعَـة", "✅") + "\n"
    f"{LINE}\n"
    f"{BULLET} وصلت: <b>{{sent}}</b>\n"
    f"{BULLET} ما وصلت: <b>{{failed}}</b> <i>(طلعوني أو حظروني)</i>\n"
    f"{BULLET} الوقت: <b>{{secs}}</b>"
)
BC_EMPTY = f"{BULLET} ماكو أحد بهذا الجمهور لحد هسه 🌸"
LESS_THAN_MINUTE = "أقل من دقيقة"
BTN_BC_SEND = "✅ إرسال"
BTN_BC_CANCEL = "✖️ إلغاء"

# ── النسخ الاحتياطي ─────────────────────────────────
BACKUP_CAPTION = (
    title("نُـسْـخَـة اِحْـتِـيَـاطِـيَّـة", "💾") + "\n"
    f"{BULLET} المجموعات: <b>{{groups}}</b> ⋅ المستخدمين: <b>{{users}}</b>\n"
    f"{BULLET} إصدار القاعدة: <b>{{version}}</b> ⋅ الحجم: <b>{{size}}</b>\n"
    f"{BULLET} السلامة: ✅ مفحوصة\n"
    f"{BULLET} <i>احتفظ بيها، وللاستعادة: <code>استعادة نسخة</code></i>"
)
BACKUP_WORKING = f"{BULLET} دا أسوي نسخة احتياطية ⏳"
BACKUP_FAILED = f"{BULLET} ما گدرت أسوي النسخة 🤍 شوف السجل"
RESTORE_ASK = (
    title("اِسْـتِـعَـادَة نُـسْـخَـة", "♻️") + "\n"
    f"{LINE}\n"
    f"{BULLET} دزلي ملف النسخة (ينتهي بـ <code>.db</code>)\n"
    f"{BULLET} قبل الاستعادة راح أسوي نسخة أمان من الحالية، فما يضيع شي\n" + "{cancel}"
)
RESTORE_NEED_FILE = f"{BULLET} لازم تدزلي ملف <code>.db</code> 🌸 (أقل من 20 ميگا)"
RESTORE_BAD_FILE = f"{BULLET} هذا الملف مو نسخة صالحة من زهو 🤍 (فشل فحص السلامة)"
RESTORE_CONFIRM = (
    title("فَـحْـص الـنُّـسْـخَـة", "🔍") + "\n"
    f"{LINE}\n"
    f"{BULLET} السلامة: ✅\n"
    f"{BULLET} المجموعات: <b>{{groups}}</b> ⋅ المستخدمين: <b>{{users}}</b>\n"
    f"{BULLET} إصدار القاعدة: <b>{{version}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} ⚠️ الاستعادة تبدل كل البيانات الحالية بهاي النسخة. متأكد؟"
)
RESTORE_DONE = (
    title("تَـمَّـت الاِسْـتِـعَـادَة", "✅") + "\n"
    f"{BULLET} رجعت البيانات من النسخة بنجاح 🤍\n"
    f"{BULLET} نسخة الأمان من قبل الاستعادة: <code>{{pre}}</code>"
)
RESTORE_FAILED = f"{BULLET} فشلت الاستعادة، ورجّعت البيانات مثل ما جانت 🤍"
RESTORE_MEMORY = f"{BULLET} الاستعادة تحتاج قاعدة بيانات بملف 🌸"
BTN_RESTORE_GO = "♻️ استعادة"

# ── التقارير ────────────────────────────────────────
REPORT_GLOBAL = (
    title("تَـقْـرِيـر زَهـو", "📊") + "\n"
    f"<i>آخر {{days}} أيام</i>\n"
    f"{LINE}\n"
    f"{BULLET} المجموعات الفعّالة: <b>{{groups}}</b> ⋅ جديدة: <b>+{{new_groups}}</b>\n"
    f"{BULLET} المستخدمين: <b>{{users}}</b> ⋅ جدد: <b>+{{new_users}}</b>\n"
    f"{BULLET} بدوا محادثة بالخاص: <b>{{started}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} العقوبات: <b>{{punish}}</b> ⋅ السب المحذوف: <b>{{swear}}</b>\n"
    f"{BULLET} إجراءات الحماية: <b>{{guard}}</b> ⋅ الأخطاء من التشغيل: <b>{{errors}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} أنشط المجموعات:\n{{top}}"
)
REPORT_GROUP = (
    title("تَـقْـرِيـر {title}", "📊") + "\n"
    f"<i>آخر {{days}} أيام</i>\n"
    f"{LINE}\n"
    f"{BULLET} الأعضاء: <b>{{members}}</b> ⋅ جدد: <b>+{{new}}</b>\n"
    f"{BULLET} الأعضاء النشطين: <b>{{active}}</b>\n"
    f"{BULLET} الخبرة المكتسبة: <b>{{xp}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} العقوبات: <b>{{punish}}</b> ⋅ السب المحذوف: <b>{{swear}}</b>\n"
    f"{BULLET} إجراءات الحماية: <b>{{guard}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} الأنشط بهالفترة:\n{{top}}"
)
REPORT_NONE = "    —"
EXPORT_SENT = f"{BULLET} دزيتلك ملف الأعضاء بالخاص 📩"
EXPORT_NEED_START = f"{BULLET} ما گدرت أدزلك بالخاص 🌸 ابدأ محادثة ويايه أول (<code>/start</code>) وارجع جرب"
EXPORT_CAPTION = f"{BULLET} أعضاء <b>{{title}}</b> ⋅ <b>{{n}}</b> عضو 📄"

# ── فحص النظام ──────────────────────────────────────
HEALTH = (
    title("فَـحْـص الـنِّـظَـام", "🩺") + "\n"
    f"{LINE}\n"
    f"{BULLET} قاعدة البيانات: {{db}} ⋅ الحجم: <b>{{size}}</b>\n"
    f"{BULLET} اتصال تيليجرام: {{tg}} ⋅ <b>{{ping}}</b>\n"
    f"{BULLET} المهام المجدولة: <b>{{jobs}}</b>\n"
    f"{BULLET} آخر نسخة احتياطية: <b>{{backup}}</b>\n"
    f"{BULLET} وقت التشغيل: <b>{{uptime}}</b> ⋅ الأخطاء: <b>{{errors}}</b>\n"
    f"{BULLET} الإصدارات: زهو <code>{{version}}</code> ⋅ بايثون <code>{{py}}</code> ⋅ PTB <code>{{ptb}}</code>"
)
HEALTH_OK = "✅ سليمة"
HEALTH_BAD = "❌ بيها مشكلة"

# ── المساعدين ──────────────────────────────────────
HELPER_ADDED = f"{BULLET} صار <code>{{id}}</code> مساعد للمطور ✨ (يشوف اللوحة والتقارير والفحص بس)"
HELPER_REMOVED = f"{BULLET} انشال <code>{{id}}</code> من المساعدين 🌸"
HELPER_BAD = f"{BULLET} اكتب ايدي الشخص بعد الأمر رجاءً 🌸 مثال: <code>رفع مساعد 123456789</code>"
HELPER_NOT_FOUND = f"{BULLET} هذا مو من المساعدين 🌸"
HELPERS_HEADER = title("مُـسَـاعِـدِيـن الـمُـطَـوِّر", "🧑‍💻") + f"\n{LINE}"
HELPERS_EMPTY = f"{BULLET} ماكو مساعدين لحد هسه 🌸"
DEV_ONLY = "هذا للمطور بس 🔐"

# ── الأزرار ────────────────────────────────────────
BTN_COMMANDS = "📜 الأوامر"
BTN_ADD = "🎀 أضفني لمجموعتك"
BTN_ABOUT = "🤍 عن زهو"
BTN_OWNER = "👑 مركز المالك"
BTN_BACK = "↩️ رجوع"
BTN_CLOSE = "✖️ إغلاق"
BTN_REFRESH = "🔄 تحديث"
BTN_HOME = "🏠 الرئيسية"
BTN_AUDIT = "📋 آخر العمليات"
BTN_GROUPS = "🌸 المجموعات"
BTN_MAINT_ON = "🛠 تفعيل الصيانة"
BTN_MAINT_OFF = "✅ إيقاف الصيانة"
BTN_BROADCAST = "📢 إذاعة"
BTN_BACKUP = "💾 نسخة احتياطية"
BTN_REPORT = "📊 تقرير"
BTN_HEALTH = "🩺 فحص النظام"


# ── معلومات المجموعة والمنشئ ─────────────────────────
GROUP_INFO = (
    title("مَـعْـلُـومَـات الـمَـجْـمُـوعَـة", "🏡") + f"\n{LINE}\n"
    f"{BULLET} الاسم: <b>{{title}}</b>\n"
    f"{BULLET} الايدي: <code>{{id}}</code>\n"
    f"{BULLET} اليوزر: {{username}}\n"
    f"{BULLET} الأعضاء: <b>{{members}}</b> ⋅ المشرفين: <b>{{admins}}</b>\n"
    f"{BULLET} المنشئ: {{creator}}\n"
    f"{LINE}\n"
    f"{BULLET} زهو: {{state}}\n"
    f"{BULLET} الحماية: {{guard}} ⋅ الأقفال: <b>{{locks}}</b>\n"
    f"{BULLET} السب: {{swear}}\n"
    f"{BULLET} الاشتراك الإجباري: {{channels}}\n"
    f"{BULLET} صلاحيات زهو: {{rights}}"
)
GROUP_NO_USERNAME = "خاصة 🔒"
GROUP_CREATOR_HIDDEN = "مخفي 🌸"
GROUP_CHANNELS_NONE = "مطفي"
GROUP_CHANNELS_COUNT = "<b>{n}</b> قناة"
GROUP_RIGHTS_FULL = "✅ كاملة"
GROUP_RIGHTS_MISSING = "⚠️ ناقصها: {names}"
GROUP_BOT_NOT_ADMIN = "⚠️ مو مشرفة"
GROUP_STATES = {"on": "🟢 شغّالة", "paused": "⏸ موقوفة", "disabled": "⛔ معطّلة"}
BOT_RIGHT_NAMES = {
    "can_delete_messages": "حذف الرسائل",
    "can_restrict_members": "حظر المستخدمين",
    "can_invite_users": "دعوة المستخدمين",
    "can_pin_messages": "تثبيت الرسائل",
    "can_change_info": "تغيير المعلومات",
}
CREATOR_TEXT = title("مُـنْـشِـئ الـمَـجْـمُـوعَـة", "👑") + f"\n{LINE}\n{BULLET} {{mention}}"
CREATOR_HIDDEN = f"{BULLET} منشئ المجموعة مخفي 🌸"

# ── إنشاء رابط ─────────────────────────────────────
LINK_CREATED = (
    title("تَـمَّ إِنْـشَـاء الـرَّابِـط", "🔗") + f"\n{LINE}\n"
    "{link}\n"
    f"{BULLET} صار هذا رابط المجموعة الحالي ✨"
)
LINK_NEED_INVITE = f"{BULLET} أحتاج صلاحية «<b>دعوة المستخدمين</b>» حتى أسوي رابط 🔐"

# ── كليشة الايدي ───────────────────────────────────
# المتغيرات (مع صيغها البديلة) ← مفتاح القيمة
ID_TPL_VARS = {
    "الاسم": "name", "اليوزر": "username", "المعرف": "username", "الايدي": "id",
    "الرتبة": "rank", "الرتبه": "rank", "الرسائل": "messages", "التفاعل": "activity",
    "المجموعة": "group", "المجموعه": "group",
}
ID_TPL_HELP = (
    title("كَـلِـيـشَـة الايـدي", "🪪") + f"\n{LINE}\n"
    f"{BULLET} اكتب الكليشة بعد الأمر، وحط المتغيرات بين قوسين:\n"
    "<code>{الاسم}</code> <code>{اليوزر}</code> <code>{الايدي}</code> <code>{الرتبة}</code> "
    "<code>{الرسائل}</code> <code>{التفاعل}</code> <code>{المجموعة}</code>\n"
    f"{BULLET} مثال:\n"
    "<code>تعيين الايدي\n✨ {الاسم}\n🆔 {الايدي}\n🎖 {الرتبة}\n💌 {الرسائل}</code>"
)
ID_TPL_SET = f"{BULLET} انحفظت كليشة الايدي ✨ هاي معاينتها:"
ID_TPL_RESET = f"{BULLET} رجعت كليشة الايدي الأصلية 🌸"
ID_TPL_DEFAULT = f"{BULLET} المجموعة تستخدم الكليشة الأصلية ✨"
ID_TPL_CURRENT = f"{BULLET} الكليشة الحالية:\n<code>{{tpl}}</code>"
ID_TPL_BAD = f"{BULLET} الكليشة لازم تكون من 5 لـ 800 حرف، وبيها متغير واحد على الأقل مثل <code>{{الاسم}}</code> 🌸"

# ── الاشتراك الإجباري ───────────────────────────────
FSUB_NOTICE = f"{BULLET} {{mention}} حتى تكدر تكتب بالمجموعة، اشترك بالقناة أولاً 🤍 وبعدها اضغط «اشتركت»"
FSUB_BTN_JOIN = "📢 {title}"
FSUB_BTN_CHECK = "✅ اشتركت"
FSUB_OK = "تم التحقق، تكدر تكتب هسه 🤍"
FSUB_NOT_YET = "بعدك ما مشترك بكل القنوات 🌸"
FSUB_NOT_YOURS = "هذا الزر لصاحب الرسالة بس 🌸"
FSUB_ADDED = (
    title("تَـمَّ إِضَـافَـة الـقَـنَـاة", "📢") + f"\n{LINE}\n"
    f"{BULLET} القناة: <b>{{title}}</b>\n"
    f"{BULLET} هسه الأعضاء لازم يشتركون بيها حتى يكتبون (المشرفين مستثنين) 🌸"
)
FSUB_REMOVED = f"{BULLET} انشالت القناة <b>{{title}}</b> من الاشتراك الإجباري ✨"
FSUB_CLEARED = f"{BULLET} انطفى الاشتراك الإجباري وانشالت كل القنوات 🌸"
FSUB_NOT_FOUND = f"{BULLET} هاي القناة مو مضافة 🌸 شوف <code>القنوات</code>"
FSUB_EXISTS = f"{BULLET} هاي القناة مضافة من قبل ✨"
FSUB_LIMIT = f"{BULLET} أكثر شي {{n}} قنوات 🌸 احذف وحدة قبل لا تضيف"
FSUB_NEED_ARG = f"{BULLET} اكتب يوزر القناة أو ايديها 🌸 مثال: <code>اضف قناه @channel</code>"
FSUB_BAD_CHANNEL = f"{BULLET} ما لگيت هاي القناة 🌸 تأكد من اليوزر (@...) أو الايدي (-100...)"
FSUB_NOT_CHANNEL = f"{BULLET} هذا مو قناة 🌸 الاشتراك الإجباري للقنوات بس"
FSUB_BOT_NOT_ADMIN = f"{BULLET} لازم ترفعني مشرفة بالقناة أولاً حتى أكدر أتأكد من المشتركين 🔐"
FSUB_NO_LINK = f"{BULLET} القناة خاصة وما كدرت أسوي إلها رابط 🌸 انطيني صلاحية «دعوة المستخدمين» بالقناة"
FSUB_LIST_HEADER = title("قَـنَـوَات الاشْـتِـرَاك", "📢") + f"\n{LINE}"
FSUB_LIST_EMPTY = f"{BULLET} الاشتراك الإجباري مطفي، ماكو قنوات 🌸"
FSUB_LIST_ITEM = "▫️ <a href=\"{link}\">{title}</a> ⋅ <code>{id}</code>"

# ── التحميل (تيك توك + ساوند كلاود) ────────────────
DL_NEED_URL = f"{BULLET} حط الرابط بعد الأمر 🌸 مثال: <code>{{example}}</code>"
DL_BAD_URL = f"{BULLET} هذا مو رابط {{site}} 🌸"
DL_SITES = {"youtube": "يوتيوب", "tiktok": "تيك توك", "instagram": "انستغرام", "facebook": "فيسبوك", "x": "تويتر",
            "soundcloud": "ساوند كلاود"}
DL_LIMIT_LABELS = {"youtube": "ساعة", "soundcloud": "ساعة"}
DL_LIMIT_DEFAULT = "15 دقيقة"
DL_VIDEO_TOO_BIG = f"{BULLET} الفيديو أكبر من حد تيليجرام (50 ميگا)، فدزيتلك الصوت بس 🌸"
DL_NO_AUDIO = f"{BULLET} وصلك الفيديو، بس ما گدرت أطلع صوته لحاله 🌸"
DL_EXAMPLES = {"tiktok": "تيك https://vm.tiktok.com/...", "soundcloud": "ساوند https://soundcloud.com/..."}
DL_DOWNLOADING = f"{BULLET} دا أحمّل من {{site}} ⏳ ثواني وتوصلك..."
DL_TOO_LONG = f"{BULLET} المقطع طويل (<b>{{dur}}</b>)، الحد الأقصى {{limit}} 🌸"
DL_FAILED = f"{BULLET} ما گدرت أحمّله 🤍 يمكن الرابط خاص أو محذوف أو النت ضعيف"
DL_CAPTION_VIDEO = f"🎬 {{title}}\n{BULLET} طلبه: {{mention}}"
DL_CAPTION_AUDIO = f"🎧 <b>{{title}}</b>\n{BULLET} {{artist}} ⋅ ⏱ {{dur}}\n{BULLET} طلبها: {{mention}}"


# ── ردود السلام ────────────────────────────────────
GREET_OFF = (
    title("تَـمَّ إِيـقَـاف رُدُود الـسَّـلَام", "🔕") + f"\n{LINE}\n"
    f"{BULLET} زهو ما راح ترد على السلام والترحيب وصباح ومساء الخير وغيرها\n"
    f"{BULLET} الأوامر والحماية والأقفال والطرد والحظر كلها شغّالة عادي 🛡\n"
    f"{BULLET} حتى ترجعها: <code>تشغيل ردود السلام</code>"
)
GREET_ON = (
    title("تَـمَّ تَـشْـغِـيـل رُدُود الـسَّـلَام", "🔔") + f"\n{LINE}\n"
    f"{BULLET} رجعت زهو ترد على السلام والترحيب وصباح ومساء الخير 🤍"
)
GREET_ALREADY_OFF = f"{BULLET} ردود السلام موقوفة من قبل 🔕"
GREET_ALREADY_ON = f"{BULLET} ردود السلام شغّالة من قبل 🔔"


# ── حالة الأقفال (شنو مقفول وشنو مفتوح) ─────────────
LOCK_STATUS_HEADER = title("حَـالَـة الـمَـجْـمُـوعَـة", "🔐") + f"\n{LINE}"
LOCK_STATUS_LOCKED_HEAD = "🔒 <b>الأشياء الموقوفة:</b>"
LOCK_STATUS_LOCKED_ITEM = "  {emoji} تم إيقاف <b>{name}</b> ⋅ {mode}{vip}"
LOCK_STATUS_VIP_MARK = " ⋅ 🌟"
LOCK_STATUS_NONE_LOCKED = "  ✨ ماكو شي موقوف، كلشي مسموح"
LOCK_STATUS_OPEN_HEAD = "🔓 <b>الأشياء المسموحة:</b>"
LOCK_STATUS_SWEAR = "🤬 <b>السب:</b> {summary}"
LOCK_STATUS_FEATURES_OFF = "⚙️ <b>الميزات المعطّلة:</b> {names}"
LOCK_STATUS_FOOTER = (
    "<i>🌟 = المميز يكدر يرسلها حتى لو موقوفة ⋅ الباقي للمشرفين بس\n"
    "للتغيير: «قفل الصور» ، «فتح الصور» ، أو «الاقفال» للأزرار</i>"
)


# ── مالك زهو ───────────────────────────────────────
DEV_JOINED = (
    title("نَـوَّرْت يَـا مَـالِـك زَهْـو", "👑") + f"\n{LINE}\n"
    f"{BULLET} {{mention}} مطوّر زهو ومالكها دخل المجموعة 🤍\n"
    f"{BULLET} إله كل الصلاحيات هنا: الأوامر والعقوبات والإعدادات 🛡"
)


# ── الصلاحيات المخصصة ──────────────────────────────
CAP_REVOKED = f"{BULLET} صلاحية «<b>{{cap}}</b>» مسحوبة منك بهاي المجموعة 🌸"
PERM_HINT = f"{BULLET} تكدر تعدل صلاحياته من الأزرار جوه 👇"
PERM_PANEL = (
    title("الـصَّـلَاحِـيَّـات", "🎛") + f"\n{LINE}\n"
    f"{BULLET} الرتبة: {{rank}}\n"
    f"{BULLET} ✅ مسموح ⋅ ▫️ ممنوع ⋅ ✏️ مخصص (مو حسب الرتبة)\n"
    f"{BULLET} اضغط على أي صلاحية حتى تشغلها أو تطفيها"
)
PERM_OF = f"{BULLET} صلاحيات {{mention}}"
PERM_BTN_RESET = "↺ حسب الرتبة"
PERM_MINE = (
    title("صَـلَاحِـيَّـاتِـي", "🎛") + f"\n{LINE}\n"
    f"{BULLET} الرتبة: {{rank}}\n"
    f"{BULLET} ✅ تكدر: {{on}}\n"
    f"{BULLET} ▫️ ما تكدر: {{off}}"
)
PERM_NOT_ALLOWED = "تكدر تعدل صلاحيات اللي رتبتهم أقل منك بس 🌸"
PERM_PROTECTED = "هذا الشخص محمي، صلاحياته ما تتغير 🛡"
PERM_YOU_LACK = "ما تكدر تنطي أو تسحب صلاحية انت ما عندك 🌸"
PERM_RESET_DONE = "رجعت صلاحياته حسب رتبته ✨"
RANK_TG_PROMOTED = f"{BULLET} وصار مشرف بتيليجرام كمان (حذف، حظر، تثبيت، دعوة) 🛡"
RANK_TG_FAILED = (f"{BULLET} صار مشرف بزهو، بس ما كدرت أرفعه مشرف بتيليجرام 🌸 "
                  "أحتاج صلاحية «<b>إضافة مشرفين</b>»")
RANK_TG_DEMOTED = f"{BULLET} وانشال إشرافه بتيليجرام كمان 🔻"
RANK_TG_FAILED_WHY = f"⚠️ صار مشرف بزهو، بس ما گدرت أرفعه مشرف بتيليجرام:\n{BULLET} {{why}}"
RANK_TG_RETRY_OK = f"{BULLET} {{mention}} صار مشرف بتيليجرام هسه 🛡✅"
TG_PROMOTE_WHY = {
    "not_admin": "زهو مو مشرفة بالمجموعة. ارفعوها مشرفة أول",
    "no_promote": "زهو تحتاج صلاحية «<b>إضافة مشرفين</b>». من إعدادات المجموعة ← المشرفين ← زهو ← فعّلوها، وبعدين عيدوا الأمر",
    "not_member": "الشخص مو موجود بالمجموعة",
    "other_admin": "الشخص مشرف أصلاً، ورفعه مشرف ثاني، فبس اللي رفعه يگدر يعدّله",
    "is_bot": "ما يصير أرفع بوت مشرف بهالطريقة",
    "unknown": "تيليجرام رفض الطلب. تأكدوا من صلاحيات زهو وعيدوا الأمر",
}
RANK_ALL_REVOKED = f"{BULLET} انسحبت كل صلاحياته، صار عضو عادي ✨"


# ── المسح والمنع والتنظيف ──────────────────────────
CLEAR_RANK_DONE = f"{BULLET} نزلت <b>{{n}}</b> من {{what}} لأعضاء، وانسحبت صلاحياتهم ✨"
CLEAR_RANK_EMPTY = f"{BULLET} ماكو {{what}} بالمجموعة 🌸"
CLEAR_ALL_CONFIRM = (
    title("مَـسْـح الـرُّتَـب", "⚠️") + f"\n{LINE}\n"
    f"{BULLET} راح أنزل <b>كل الرتب</b> اللي تحت رتبتك ({{rank}}) لأعضاء، وأسحب كل صلاحياتهم\n"
    f"{BULLET} متأكد؟"
)
BTN_CONFIRM_CLEAR = "✅ اي، امسح"
BTN_CANCEL_CLEAR = "✖️ لا، الغي"
CLEAR_ALL_CANCELLED = f"{BULLET} تم الإلغاء، محد تغيرت رتبته 🌸"
CLEAR_ALL_NEED_RANK = "مسح الكل يحتاج رتبة مالك أو أعلى 🌸"
CLEAR_ALL_DONE = title("تَـمَّ مَـسْـح الـرُّتَـب", "🧹") + f"\n{BULLET} نزل <b>{{n}}</b> شخص لعضو عادي ✨"
CLEAR_LIST_DONE = f"{BULLET} انفكت القيود عن <b>{{n}}</b> من {{what}} ✨"
CLEAR_LIST_EMPTY = f"{BULLET} ماكو {{what}} حالياً 🌸"
PURGE_HINT = f"{BULLET} اكتب العدد (مثل <code>مسح 50</code>) أو رد على رسالة بكلمة <code>مسح</code> 🌸"
PURGE_DONE = "🧹 انمسحت <b>{n}</b> رسالة"
FILTER_HINT = (f"{BULLET} رد على ملصق أو متحركة أو صورة أو فيديو بكلمة <code>منع</code>، "
               "أو اكتب: <code>منع الكلمة</code> 🌸")
FILTER_ADDED = title("تَـمَّ الـمَـنْـع", "⛔") + f"\n{BULLET} {{what}}\n{BULLET} أي أحد يرسله تنمسح رسالته (المشرفين مستثنين)"
FILTER_EXISTS = f"{BULLET} هذا ممنوع من قبل ⛔"
FILTER_REMOVED = f"{BULLET} رجع <b>{{what}}</b> مسموح ✨"
FILTER_NOT_FOUND = f"{BULLET} هذا مو موجود بقائمة المنع 🌸"
FILTER_NOTICE = f"{BULLET} {{mention}} هذا ممنوع بالمجموعة ⛔ رسالتك انمسحت"
FILTER_LIST_HEADER = title("قَـائِـمَـة الـمَـنْـع", "⛔") + f"\n{LINE}"
FILTER_LIST_EMPTY = f"{BULLET} ماكو شي ممنوع 🌸"
FILTER_KINDS = {"sticker": "🧸 ملصقات", "animation": "🎞 متحركات", "photo": "🖼 صور", "video": "🎬 فيديوهات",
                "word": "✍️ كلمات"}
FILTER_CLEARED = f"{BULLET} انمسحت قائمة المنع (<b>{{n}}</b>) ✨"
BOTS_HEADER = title("الـبُـوتَـات", "🤖") + f"\n{LINE}"
BOTS_EMPTY = f"{BULLET} ما لگيت بوتات غيري 🌸"
BOTS_FOOTER = "<i>🛡 = مشرف ⋅ تيليجرام ما يخلي البوتات تشوف كل الأعضاء، فأعرض اللي أعرفهم بس</i>"
BOTS_KICKED = f"{BULLET} انطرد <b>{{n}}</b> بوت 🤖 ⋅ ما كدرت على <b>{{failed}}</b> (مشرفين ما رفعتهم آني)"
DELETED_SCANNING = f"{BULLET} دا أفحص الأعضاء عن الحسابات المحذوفة ⏳"
DELETED_BUSY = f"{BULLET} الفحص شغّال هسه، انتظره يخلص 🌸"
DELETED_DONE = (
    title("طَـرْد الـمَـحْـذُوفِـيـن", "👻") + f"\n{LINE}\n"
    f"{BULLET} فحصت: <b>{{checked}}</b> عضو\n"
    f"{BULLET} انطرد: <b>{{n}}</b> حساب محذوف\n"
    "<i>أفحص الأعضاء اللي أعرفهم بس (تيليجرام ما يعطي البوتات قائمة كاملة)</i>"
)
LIFT_ALL_DONE = (
    title("تَـمَّ رَفْـع الـقُـيُـود", "🕊") + f"\n{LINE}\n"
    f"{BULLET} العضو: {{mention}}\n"
    f"{BULLET} انفك عنه الحظر والكتم والتقييد\n"
    f"{BULLET} بواسطة: {{actor}}"
)
RIGHT_DELETE = "حذف الرسائل"


# ── صورة واسم وبايو المجموعة ───────────────────────
CHAT_INFO_NEED_RIGHT = f"{BULLET} أحتاج صلاحية «<b>تغيير معلومات المجموعة</b>» حتى أكدر أغيرها 🔐"
CHAT_INFO_FAILED = f"{BULLET} ما كدرت أغيرها 🌸 تأكد من صلاحياتي وجرب مرة ثانية"
CHAT_PHOTO_ASK = f"{BULLET} ارسل الصورة الجديدة للمجموعة هسه 🖼\n{BULLET} للإلغاء اكتب: <code>الغاء</code>"
CHAT_PHOTO_NEED = f"{BULLET} أنتظر صورة 🖼 ارسلها، أو اكتب <code>الغاء</code>"
CHAT_PHOTO_TOO_BIG = f"{BULLET} الصورة كبيرة هوايه 🌸 اختار وحدة أصغر من 10 ميگا"
CHAT_PHOTO_DONE = title("تَـغَـيَّـرَت صُـورَة الـمَـجْـمُـوعَـة", "🖼") + f"\n{BULLET} بواسطة: {{actor}}"
CHAT_TITLE_ASK = f"{BULLET} اكتب الاسم الجديد للمجموعة ✍️\n{BULLET} للإلغاء اكتب: <code>الغاء</code>"
CHAT_TITLE_BAD = f"{BULLET} الاسم لازم يكون من 1 لـ {{n}} حرف 🌸"
CHAT_TITLE_DONE = (title("تَـغَـيَّـر اسْـم الـمَـجْـمُـوعَـة", "✏️") + f"\n{BULLET} الاسم الجديد: <b>{{title}}</b>"
                   f"\n{BULLET} بواسطة: {{actor}}")
CHAT_BIO_ASK = f"{BULLET} اكتب البايو الجديد للمجموعة 📝\n{BULLET} للإلغاء اكتب: <code>الغاء</code>"
CHAT_BIO_BAD = f"{BULLET} البايو أطول من {{n}} حرف 🌸 اختصره شوية"
CHAT_BIO_SAME = f"{BULLET} هذا نفس البايو الحالي ✨"
CHAT_BIO_DONE = (title("تَـغَـيَّـر بَـايُـو الـمَـجْـمُـوعَـة", "📝") + f"\n{BULLET} البايو: <i>{{bio}}</i>"
                 f"\n{BULLET} بواسطة: {{actor}}")
CHAT_TEXT_NEED = f"{BULLET} أنتظر نص 🌸 اكتبه، أو اكتب <code>الغاء</code>"


# ── كشف عضو ────────────────────────────────────────
INSPECT = (
    title("كَـشْـف عُـضْـو", "🔎") + f"\n{LINE}\n"
    "👤 الاسم: {name}\n"
    "🆔 الايدي: <code>{id}</code>\n"
    "🔗 اليوزر: {username}\n"
    "🪪 النوع: {kind}\n"
    f"{LINE}\n"
    "🎖 الرتبة: {rank}\n"
    "🛡 بتيليجرام: {tg}\n"
    "{custom}"
    f"{LINE}\n"
    "💬 الرسائل: <b>{messages}</b> ⋅ الترتيب: <b>{position}</b>\n"
    "⚡ التفاعل: {activity}\n"
    "⭐ المستوى: <b>{level}</b> ({xp} خبرة) ⋅ 🏆 فوز بالألعاب: <b>{wins}</b>\n"
    "🤍 الشكر: <b>{thanks}</b> ⋅ 📊 التقييم: {rating} ⋅ ✨ {good} ⋅ 👎🏻 {bad}\n"
    "{economy}"
    f"{LINE}\n"
    "⚠️ التحذيرات: <b>{warns}/{limit}</b>\n"
    "🤬 السب: <b>{swear}</b> مرة{swear_detail} ⋅ آخر 7 أيام: <b>{swear_week}</b>\n"
    "🚫 العقوبات: {punish}\n"
    "⛓ الحالية: {active}\n"
    f"{LINE}\n"
    "📅 أول ظهور: <code>{first}</code> ⋅ 🕐 آخر تفاعل: <code>{last}</code>\n"
    "👋 ضافه: {added}"
)
INSPECT_KIND_USER = "حساب شخصي 🙋"
INSPECT_KIND_BOT = "بوت 🤖"
INSPECT_TG = {
    "tg_owner": "صاحب المجموعة 🏛", "tg_admin": "مشرف 🛡", "tg_member": "عضو ✅",
    "tg_restricted": "مقيّد ⛓", "tg_muted": "مكتوم 🔇", "tg_left": "طالع من المجموعة 🚪",
    "tg_banned": "محظور 🚫", "unknown": "—",
}
INSPECT_CUSTOM_PERMS = "🎛 صلاحيات مخصصة: {perms}\n"
INSPECT_ECONOMY = "💰 الرصيد: <b>{balance}</b>\n"
INSPECT_NO_RATING = "ماكو"
INSPECT_SWEAR_LEVELS = {1: "🟢", 2: "🟠", 3: "🔴"}
INSPECT_PUNISH_KINDS = {"ban": "حظر", "kick": "طرد", "mute": "كتم", "restrict": "تقييد"}
INSPECT_CLEAN = "سجله نظيف ✨"
INSPECT_NO_ACTIVE = "ماكو ✅"
INSPECT_SELF_JOINED = "دخل بنفسه (بالرابط)"
INSPECT_UNKNOWN = "—"


# ── مراقبة «ش» (مخفية) ─────────────────────────────
WATCH_ON = "تم التفعيل ✅"
WATCH_OFF = "تم الإيقاف ▫️"
WATCH_ALERT = (
    title("تَـنْـبِـيـه أَمْـنِـي", "🚨") + f"\n{LINE}\n"
    f"{BULLET} {{actor}} طرد/حظر <b>{{n}}</b> أعضاء خلال أقل من 10 دقايق\n"
    f"{BULLET} نزلت رتبته لعضو وانسحبت صلاحياته للتحقيق بالموضوع 🔍\n"
    f"{BULLET} {{owner}} بس انت تكدر ترجّع رتبته"
)
WATCH_NO_OWNER = "صاحب المجموعة"
WATCH_LOCKED = f"{BULLET} {{mention}} رتبته موقوفة للتحقيق 🔍 بس صاحب المجموعة يكدر يرفعه"


# ── الإعداد السريع ─────────────────────────────────
QS_PANEL = (
    title("الإِعْـدَاد الـسَّـرِيـع", "⚡") + f"\n{LINE}\n"
    "{items}\n" + f"{LINE}\n"
    f"{BULLET} <i>اضغط الزر حتى أطبّق الموصى به: الحماية المتوازنة ⭐ + الترحيب</i>\n"
    f"{BULLET} <i>القوانين والرابط: <code>ضع قوانين</code> ⋅ <code>انشاء رابط</code></i>"
)
QS_BOT = "{mark} صلاحيات زهو: {state}"
QS_GUARD = "{mark} الحماية: <b>{state}</b>"
QS_SWEAR = "{mark} قفل السب: <b>{state}</b>"
QS_LOCKS = "{mark} الأقفال الأساسية: <b>{on} من {total}</b>"
QS_RAID = "{mark} صد الهجوم: <b>{state}</b>"
QS_WELCOME = "{mark} الترحيب: <b>{state}</b>"
QS_RULES = "{mark} القوانين: <b>{state}</b>"
QS_LINK = "{mark} الرابط: <b>{state}</b>"
QS_ON = "شغّال"
QS_OFF = "مطفي"
QS_SET = "موجود"
QS_UNSET = "ماكو"
QS_BTN_APPLY = "⚡ طبّق الإعداد الموصى به"
QS_APPLIED = "تم ✨ الحماية المتوازنة والترحيب. واللي جان أقوى يبقى مثل ما هو"


# ── المميز المشكوك فيه ─────────────────────────────
SUSPECT_ON = f"{BULLET} تم رفع {{mention}} مميز م ⭐"
SUSPECT_OFF = f"{BULLET} انشال الشك عن {{mention}} وبقى مميز عادي ✨"
SUSPECT_NOT = f"{BULLET} {{mention}} مو مشكوك فيه أصلاً 🌸"
SUSPECT_LIST_HEADER = title("الـمَـشْـكُـوك فِـيـهِـم", "🔍") + f"\n{LINE}"
SUSPECT_LIST_EMPTY = f"{BULLET} ماكو أحد مشكوك فيه 🌸"


# ── قاموس المطور العام ─────────────────────────────
DEV_SWEAR_ADDED = (
    title("تَـمَّـت الإِضَـافَـة", "🌍") + f"\n{LINE}\n"
    f"{BULLET} الكلمة انضافت للقاموس العام وصارت تنحظر فوراً بكل المجموعات ✅\n"
    f"{BULLET} الفئة: <b>{{level}}</b> ⋅ {{kind}}\n"
    f"{BULLET} <i>الكلمة نفسها ما تنكتب هنا حتى ما يطلع سب من زهو</i>"
)
DEV_SWEAR_REENABLED = f"{BULLET} الكلمة جانت موقوفة، ورجعت تنحظر بكل المجموعات ✅"
DEV_SWEAR_REMOVED = f"{BULLET} انشالت الكلمة من القاموس العام، وما عادت تنحظر ✨"
DEV_SWEAR_DISABLED = f"{BULLET} توقفت الكلمة، وما عادت تنحظر بأي مجموعة ✨ (ترجعها بـ <code>اضف كلمة سب جديدة</code>)"

# ── ردود زهو المضافة ────────────────────────────────
ZR_SCOPE = {True: "بكل المجموعات 🌍", False: "بهاي المجموعة 🏘"}
ZR_ASK_WORD = (
    f"{title('إِضَـافَـة رَد لِـزَهـو', '💬')}\n{LINE}\n"
    f"{BULLET} النطاق: <b>{{scope}}</b>\n"
    f"{BULLET} ارسل الكلام اللي تريد زهو ترد عليه 🌸\n"
    f"{BULLET} مثال: <code>زهو تحبين الورد</code>\n" + CONV_CANCEL_HINT
)
ZR_WORD_BAD = f"{BULLET} الكلام لازم يكون نص، من كلمة لـ 6 كلمات، وأقل من 60 حرف 🌸 جرب مرة ثانية"
ZR_WORD_IS_COMMAND = f"{BULLET} «<b>{{word}}</b>» أمر من أوامري، ما يصير يكون رد 🌸 اختار كلام ثاني"
ZR_BAD_CONTENT = f"{BULLET} هذا الكلام بيه ألفاظ ما تليق بزهو 🌸 اكتب غيره"
ZR_ASK_REPLY = (
    f"{BULLET} زين ✨ هسه ارسل رد زهو على «<b>{{word}}</b>»\n"
    f"{BULLET} تگدر ترسل لحد 10 ردود، كل رد برسالة، وزهو تختار وحد كل مرة بدون تكرار\n"
    f"{BULLET} اكتب <code>{{name_tag}}</code> بالرد حتى ينكتب اسم الشخص\n"
    f"{BULLET} من تخلص اكتب <code>تم</code>"
)
ZR_REPLY_BAD = f"{BULLET} الرد لازم يكون نص وأقل من 500 حرف 🌸"
ZR_REPLY_ADDED = f"{BULLET} انضاف الرد ✅ ارسل رد ثاني، أو اكتب <code>تم</code> <i>(باقي {{left}})</i>"
ZR_NO_REPLIES = f"{BULLET} بعدك ما ارسلت ولا رد 🌸 ارسل رد، أو اكتب <code>الغاء</code>"
ZR_SAVED = (
    f"{title('تَـمَّ حِـفْـظ الـرَد', '✅')}\n{LINE}\n"
    f"{BULLET} الكلام: <b>{{word}}</b>\n"
    f"{BULLET} عدد الردود: <b>{{count}}</b>\n"
    f"{BULLET} النطاق: <b>{{scope}}</b>"
)
ZR_LIMIT = f"{BULLET} وصلت للحد الأعلى ({{n}} رد) 🌸 امسح شي قديم أول"
ZR_DEL_NEED = f"{BULLET} اكتب الكلام ويه الأمر 🌸 مثال: <code>{{cmd}} زهو تحبين الورد</code>"
ZR_DELETED = f"{BULLET} انمسحت ردود زهو على «<b>{{word}}</b>» {{scope}} ✨"
ZR_NOT_FOUND = f"{BULLET} ماكو رد مضاف على هذا الكلام {{scope}} 🌸"
ZR_LIST_TITLE = title("رُدُود زَهـو الـمُـضَـافَـة", "💬")
ZR_LIST_GLOBAL = f"{BULLET} <b>بكل المجموعات</b> 🌍"
ZR_LIST_GROUP = f"{BULLET} <b>بهاي المجموعة</b> 🏘"
ZR_LIST_LINE = "▫️ {word} ⋅ {n} رد"
ZR_LIST_EMPTY = f"{BULLET} ماكو ردود مضافة بعد 🌸"

# ── لا تردي عليه / ردي عليه ─────────────────────────
NOREPLY_ON = f"{BULLET} تمام 🤍 بعد ما أرد على سوالف {{mention}}، والأوامر تبقى شغّالة"
NOREPLY_ALREADY = f"{BULLET} أصلاً ما أرد على سوالف {{mention}} 🌸"
NOREPLY_OFF = f"{BULLET} تمام ✨ رجعت أرد على {{mention}}"
NOREPLY_NOT = f"{BULLET} آني أصلاً أرد على {{mention}} 🌸"
NOREPLY_OTHERS_RANK = f"{BULLET} تگدر تستخدمها على نفسك بس 🌸 على غيرك تحتاج رتبة <b>{{rank}}</b>"

# ── صور لعبة «صور» ──────────────────────────────────
PIC_ASK_PHOTO = (
    f"{title('إِضَـافَـة صُـورَة لِـلُّـعْـبَـة', '🖼')}\n{LINE}\n"
    f"{BULLET} النطاق: <b>{{scope}}</b>\n"
    f"{BULLET} ارسل الصورة هسه 📸\n" + CONV_CANCEL_HINT
)
PIC_NOT_PHOTO = f"{BULLET} ارسل صورة 📸 مو ملف ولا ملصق"
PIC_ASK_NAME = (
    f"{BULLET} حلوة ✨ هسه اكتب اسم الصورة\n"
    f"{BULLET} إذا إلها أكثر من اسم افصل بينهم بـ <code>،</code>\n"
    f"{BULLET} مثال: <code>برج إيفل، ايفل</code>"
)
PIC_NAME_BAD = f"{BULLET} الاسم لازم يكون نص قصير (لحد 4 كلمات) 🌸 جرب مرة ثانية"
PIC_SAVED = (
    f"{title('تَـمَّ حِـفْـظ الـصُّـورَة', '✅')}\n{LINE}\n"
    f"{BULLET} الاسم: <b>{{name}}</b> ⋅ الأسماء المقبولة: <b>{{n}}</b>\n"
    f"{BULLET} النطاق: <b>{{scope}}</b>\n"
    f"{BULLET} جربها بأمر <code>صور</code> 🎮"
)
PIC_LIMIT = f"{BULLET} وصلت للحد الأعلى ({{n}} صورة) 🌸 امسح شي قديم أول"
PIC_DEL_NEED = f"{BULLET} اكتب اسم الصورة ويه الأمر 🌸 مثال: <code>{{cmd}} برج إيفل</code>"
PIC_NOT_FOUND = f"{BULLET} ماكو صورة مضافة بهذا الاسم 🌸"
PIC_DELETED = f"{BULLET} انمسحت صورة «<b>{{name}}</b>» ✨ <i>({{n}})</i>"
PIC_LIST = (
    f"{title('صُـوَر الـلُّـعْـبَـة', '🖼')}\n{LINE}\n"
    f"{BULLET} صور هاي المجموعة: <b>{{group}}</b>\n{{names}}\n"
    f"{BULLET} صور عامة لكل المجموعات: <b>{{everywhere}}</b>\n"
    f"{BULLET} وفوگها <b>67</b> صورة إيموجي جاهزة 🌸"
)

# ── بنك زهو 🏦 ─────────────────────────────────────
BANK_MENU = (
    title("بَـنْـك زَهـو", "🏦") + "\n"
    "🌍 <i>حسابك واحد بكل المجموعات: فلوسك وأملاكك وكواكبك وأسهمك تمشي وياك وين ما رحت</i>\n"
    f"{LINE}\n"
    f"💳 <b>الحساب</b>\n"
    f"{BULLET} <code>انشاء حساب بنكي</code> ⋅ تفتح حساب وتختار بطاقتك (+500 هدية)\n"
    f"{BULLET} <code>حسابي</code> ⋅ بطاقتك وفلوسك وترتيبك\n"
    f"{BULLET} <code>ايداع 500</code> ⋅ <code>ايداع الكل</code> ⋅ فلوس البنك محمية من الزرف 🔐\n"
    f"{BULLET} <code>سحب 500</code> ⋅ <code>سحب الكل</code>\n"
    f"{BULLET} <code>الفائدة</code> ⋅ 2% كل يوم على فلوس البنك 📈\n"
    f"{LINE}\n"
    f"🎁 <b>الكسب</b>\n"
    f"{BULLET} <code>راتب</code> ⋅ كل يوم 🔥\n"
    f"{BULLET} <code>بخشيش</code> ⋅ كل 10 دقايق 💵\n"
    f"{BULLET} <code>كنز</code> ⋅ كل 3 ساعات 💰\n"
    f"{BULLET} <code>عجلة الحظ</code> ⋅ لفّة مجانية كل يوم 🎡\n"
    f"{LINE}\n"
    f"🎲 <b>ألعاب البنك</b>\n"
    f"{BULLET} <code>حظ 500</code> ⋅ يا تضاعفها يا تخسرها\n"
    f"{BULLET} <code>استثمار 500</code> ⋅ ربح غالباً وخسارة قليلة\n"
    f"{BULLET} <code>مضاربة 500</code> ⋅ ربح كبير أو خسارة كبيرة\n"
    f"{LINE}\n"
    f"🥷 <b>الزرف</b>\n"
    f"{BULLET} <code>زرف</code> بالرد ⋅ تزرف من الكاش اللي بالمحفظة\n"
    f"{BULLET} <code>حماية</code> ⋅ درع 6 ساعات ضد الزرف 🛡\n"
    f"{LINE}\n"
    f"🏆 <code>الأغنى</code> ⋅ <code>توب الحرامية</code> ⋅ <code>حركاتي</code> ⋅ <code>تحويل</code>\n"
    f"{LINE}\n"
    f"🌍 <b>عوالم ثانية</b>\n"
    f"{BULLET} <code>السوق</code> ⋅ سيارات وعقارات ومجوهرات وشركات 🏙\n"
    f"{BULLET} <code>الكون</code> ⋅ 30 ألف كوكب للبيع والشراء 🌌\n"
    f"{BULLET} <code>الابعاد</code> ⋅ تجارة بين 7 أبعاد 🌀\n"
    f"{BULLET} <code>مقايضة</code> بالرد ⋅ بدّل أي شي بأي شي 🤝\n"
    f"{BULLET} <code>البورصة</code> ⋅ أسهم 10 شركات تتحرك كل ساعة 📈\n"
    f"{BULLET} <code>مزاد</code> ⋅ مزاد علني على أي شي 🏛\n"
    f"{BULLET} <code>ارباحي</code> ⋅ <code>ثروتي</code> ⋅ <code>وصف</code> أي شي 📖\n"
    f"<i>كلها فلوس افتراضية للمتعة بس 🌸</i>"
)
BANK_NAMES = {
    "tip": "البخشيش", "treasure": "الكنز", "wheel": "عجلة الحظ", "interest": "الفائدة", "luck": "الحظ",
    "invest": "الاستثمار", "speculate": "المضاربة", "rob": "الزرف",
}
BANK_CMD = {"luck": "حظ", "invest": "استثمار", "speculate": "مضاربة"}
BANK_WAIT = f"{BULLET} {{what}} يرجع بعد <b>{{left}}</b> ⏳"
BANK_NO_ACCOUNT = f"{BULLET} ما عندك حساب ببنك زهو 🏦 اكتب <code>انشاء حساب بنكي</code> وخذ هدية 500 {COIN}"
BANK_THEY_NO_ACCOUNT = f"{BULLET} {{mention}} ما عنده حساب بنكي 🏦"
BANK_HAS_ACCOUNT = f"{BULLET} عندك حساب من قبل 🌸"
BANK_CHOOSE_CARD = (
    title("فَـتْـح حِـسَـاب بِـبَـنْـك زَهـو", "🏦") + "\n"
    f"{LINE}\n"
    f"{BULLET} اختار شكل بطاقتك 👇\n"
    f"{BULLET} وأول ما تفتح الحساب توصلك هدية <b>{{bonus}}</b> {COIN} 🎁"
)
BANK_CHOOSE_NEW_CARD = f"{BULLET} اختار شكل بطاقتك الجديدة 👇"
BANK_NOT_YOURS = "هاي الأزرار مو إلك 🌸 اكتب الأمر بنفسك"
BANK_OPENED = title("تَـمَّ فَـتْـح حِـسَـابَـك", "🎉") + f"\n{BULLET} وصلتك هدية <b>{{bonus}}</b> {COIN} بالمحفظة 🎁"
BANK_CARD_CHANGED = title("تَـمَّ تَـغْـيِـيـر الـبِـطَـاقَـة", "✨")
BANK_CARD = (
    "╭─── 🏦 <b>بَـنْـك زَهـو</b> ───╮\n"
    "  {card}\n"
    "  <code>{no}</code>\n"
    "╰──────────────────╯\n"
    f"{BULLET} صاحب الحساب: {{name}}\n"
    f"{BULLET} الكاش بالمحفظة: <b>{{cash}}</b> {COIN}\n"
    f"{BULLET} رصيد البنك: <b>{{bank}}</b> {COIN} 🔐\n"
    f"{BULLET} المجموع: <b>{{total}}</b> {COIN}\n"
    f"{BULLET} الترتيب بالأغنى: <b>#{{pos}}</b>\n"
    f"{BULLET} الحماية: {{shield}}"
)
BANK_SHIELD_ON = "🛡 شغّالة (باقي <b>{left}</b>)"
BANK_SHIELD_OFF = "▫️ ماكو"
BANK_NEED_REPLY = f"{BULLET} اكتب <code>{{cmd}}</code> بالرد على رسالة الشخص 🌸"
BANK_MOVE_BAD = f"{BULLET} اكتب المبلغ 🌸 مثال: <code>{{cmd}} 500</code> أو <code>{{cmd}} الكل</code>"
BANK_NO_CASH = f"{BULLET} الكاش اللي بمحفظتك ما يكفي 🌸 عندك <b>{{have}}</b> {COIN}"
BANK_NO_BANK = f"{BULLET} رصيد البنك ما يكفي 🌸 عندك <b>{{have}}</b> {COIN}"
BANK_DEPOSITED = (
    title("تَـمَّ الإِيـدَاع", "🔐") + "\n"
    f"{BULLET} المبلغ: <b>{{amount}}</b> {COIN}\n"
    f"{BULLET} رصيد البنك: <b>{{bank}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN}\n"
    f"{BULLET} <i>فلوس البنك محد يگدر يزرفها 🛡</i>"
)
BANK_WITHDRAWN = (
    title("تَـمَّ الـسَّـحْـب", "💵") + "\n"
    f"{BULLET} المبلغ: <b>{{amount}}</b> {COIN}\n"
    f"{BULLET} رصيد البنك: <b>{{bank}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_INTEREST_LOW = f"{BULLET} الفائدة تحتاج بالبنك <b>{{n}}</b> {COIN} على الأقل 🌸 سوّي <code>ايداع</code> أول"
BANK_INTEREST = (
    title("فَـائِـدَة الـبَـنْـك", "📈") + "\n"
    f"{BULLET} ربحت <b>+{{amount}}</b> {COIN} ({{pct}}% من <b>{{bank}}</b>)\n"
    f"{BULLET} انضافت للكاش بمحفظتك ✨"
)
BANK_TIP = (
    f"{BULLET} {{mention}} لگيت بخشيش <b>+{{amount}}</b> {COIN} 💵 ⋅ الكاش: <b>{{cash}}</b>",
    f"{BULLET} {{mention}} واحد كريم انطاك بخشيش <b>+{{amount}}</b> {COIN} 🤍 ⋅ الكاش: <b>{{cash}}</b>",
    f"{BULLET} {{mention}} بخشيش حلال <b>+{{amount}}</b> {COIN} ✨ ⋅ الكاش: <b>{{cash}}</b>",
)
BANK_TREASURE = f"{BULLET} {{mention}} لگيت صندوق صغير 📦 بيه <b>+{{amount}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b>"
BANK_TREASURE_BIG = f"{BULLET} {{mention}} لگيت كنز حلو 💰 بيه <b>+{{amount}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b>"
BANK_TREASURE_GOLD = (
    title("كَـنْـز ذَهَـبِـي", "👑") + "\n"
    f"{BULLET} {{mention}} يا حظك! لگيت كنز ذهبي بيه <b>+{{amount}}</b> {COIN} 🎉\n"
    f"{BULLET} الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_WHEEL = (
    title("عَـجَـلَـة الـحَـظ", "🎡") + "\n"
    f"{LINE}\n"
    "🔄 {strip}\n"
    f"{LINE}\n"
    f"{BULLET} {{mention}} {{prize}}\n"
    f"{BULLET} <i>لفّتك الجاية بعد 24 ساعة</i>"
)
BANK_WHEEL_MONEY = f"وگفت العجلة على <b>{{amount}}</b> {COIN} 🎉"
BANK_WHEEL_SHIELD = "وگفت العجلة على <b>حماية مجانية {hours} ساعات</b> 🛡"
BANK_BET_BAD = (
    f"{BULLET} اكتب مبلغ من <b>{{lo}}</b> لـ <b>{{hi}}</b> {COIN} 🌸\n"
    f"{BULLET} مثال: <code>{{cmd}} 500</code> أو <code>{{cmd}} الكل</code>"
)
BANK_LUCK_WIN = (
    title("الـحَـظ وِيَّـاك", "🎲") + "\n"
    f"{BULLET} {{mention}} ربحت <b>+{{amount}}</b> {COIN} 🎉\n"
    f"{BULLET} الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_LUCK_LOSE = (
    title("مُـو حَـظَّـك", "🎲") + "\n"
    f"{BULLET} {{mention}} خسرت <b>-{{amount}}</b> {COIN} 🌧\n"
    f"{BULLET} الكاش: <b>{{cash}}</b> {COIN} ⋅ <i>المرة الجاية أحلى</i>"
)
BANK_INVEST_WIN = (
    title("اسْـتِـثْـمَـار نَـاجِـح", "📊") + "\n"
    f"{BULLET} {{mention}} استثمرت <b>{{amount}}</b> {COIN} وربحت <b>{{pct}}%</b>\n"
    f"{BULLET} الربح: <b>+{{change}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN} 📈"
)
BANK_INVEST_LOSE = (
    title("الـسُّـوگ نَـازِل", "📊") + "\n"
    f"{BULLET} {{mention}} استثمرت <b>{{amount}}</b> {COIN} وخسرت <b>{{pct}}%</b>\n"
    f"{BULLET} الخسارة: <b>-{{change}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN} 📉"
)
BANK_SPEC_WIN = (
    title("مُـضَـارَبَـة رَابْـحَـة", "🚀") + "\n"
    f"{BULLET} {{mention}} ضاربت بـ <b>{{amount}}</b> {COIN} وطلعت رابح <b>{{pct}}%</b>\n"
    f"{BULLET} الربح: <b>+{{change}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_SPEC_LOSE = (
    title("مُـضَـارَبَـة خَـاسْـرَة", "📉") + "\n"
    f"{BULLET} {{mention}} ضاربت بـ <b>{{amount}}</b> {COIN} وخسرت <b>{{pct}}%</b>\n"
    f"{BULLET} الخسارة: <b>-{{change}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_ROB_SELF = f"{BULLET} تزرف نفسك؟ 😄 لا عاد"
BANK_ROB_BOT = f"{BULLET} البوتات ما عدهم كاش 🤖"
BANK_ROB_SHIELD = f"{BULLET} {{victim}} عنده حماية 🛡 ما تگدر تزرفه هسه"
BANK_ROB_RECENT = f"{BULLET} {{victim}} انزرف قبل شوية 🌸 خلّيه يرتاح"
BANK_ROB_POOR = f"{BULLET} {{victim}} ما عنده كاش يستاهل الزرف 😅 (يمكن حاطها بالبنك 🔐)"
BANK_ROB_NEED_CASH = f"{BULLET} حتى تزرف لازم يكون بمحفظتك <b>{{n}}</b> {COIN} على الأقل (احتياط للغرامة 🚓)"
BANK_ROB_WIN = (
    title("زَرْفَـة نَـاجْـحَـة", "🥷") + "\n"
    f"{BULLET} {{robber}} زرف <b>{{amount}}</b> {COIN} من {{victim}} 💸\n"
    f"{BULLET} <i>نصيحة: حطوا فلوسكم بالبنك بأمر «ايداع» 🔐</i>"
)
BANK_ROB_FAIL = (
    title("انْـكِـشَـفَـت الـزَّرْفَـة", "🚓") + "\n"
    f"{BULLET} {{robber}} حاول يزرف {{victim}} وانلزم 😅\n"
    f"{BULLET} دفع غرامة <b>{{amount}}</b> {COIN} تعويض لـ {{victim}}"
)
BANK_SHIELD_HAVE = f"{BULLET} عندك حماية شغّالة 🛡 باقي <b>{{left}}</b>"
BANK_SHIELD_BOUGHT = (
    title("تَـمَّ تَـفْـعِـيـل الـحِـمَـايَـة", "🛡") + "\n"
    f"{BULLET} محد يگدر يزرفك <b>{{hours}}</b> ساعات\n"
    f"{BULLET} السعر: <b>{{price}}</b> {COIN} ⋅ الكاش: <b>{{cash}}</b> {COIN}"
)
BANK_THIEVES_HEADER = title("تُـوب الـحَـرَامِـيَّـة", "🥷")

# ── قوائم العقوبات بالأزرار ─────────────────────────
PL_NAMES = {"ban": "الـمَـحْـظُـورِيـن", "mute": "الـمَـكْـتُـومِـيـن", "restrict": "الـمُـقَـيَّـدِيـن",
            "warn": "الـمُـحَـذَّرِيـن"}
PL_HEADER = title("{name}", "📋") + f" <i>({{n}})</i>\n{LINE}"
PL_PAGE = f"{BULLET} الصفحة <b>{{page}}</b> من <b>{{pages}}</b>"
PL_BTN_ALL = {"ban": "🧹 الغاء حظر الكل", "mute": "🧹 الغاء كتم الكل", "restrict": "🧹 الغاء تقييد الكل",
              "warn": "🧹 مسح تحذيرات الكل"}
PL_BTN_ONE = {
    "ban": "🕊 الغاء حظر {i}. {name}  {left}",
    "mute": "🔊 الغاء كتم {i}. {name}  {left}",
    "restrict": "✨ الغاء تقييد {i}. {name}  {left}",
    "warn": "🤍 مسح تحذيرات {i}. {name}  {left}",
}
PL_BTN_PREV = "◀️ السابق"
PL_BTN_NEXT = "التالي ▶️"
PL_BTN_REFRESH = "🔄 تحديث"
PL_BTN_PANEL = "📋 كل العقوبات"
PL_BTN_CONFIRM = "✅ اي، فك عن الكل"
PL_BTN_CANCEL = "↩️ رجوع"
PL_CONFIRM = {
    "ban": title("تَـأْكِـيـد", "⚠️") + f"\n{LINE}\n{BULLET} راح أفك الحظر عن <b>{{n}}</b> شخص مرة وحدة\n{BULLET} متأكد؟",
    "mute": title("تَـأْكِـيـد", "⚠️") + f"\n{LINE}\n{BULLET} راح أفك الكتم عن <b>{{n}}</b> شخص مرة وحدة\n{BULLET} متأكد؟",
    "restrict": title("تَـأْكِـيـد", "⚠️") + f"\n{LINE}\n{BULLET} راح أفك التقييد عن <b>{{n}}</b> شخص مرة وحدة\n{BULLET} متأكد؟",
    "warn": title("تَـأْكِـيـد", "⚠️") + f"\n{LINE}\n{BULLET} راح أمسح تحذيرات <b>{{n}}</b> شخص مرة وحدة\n{BULLET} متأكد؟",
}
PL_DONE_ONE = {
    "ban": "🕊 انفك الحظر عن {who} ⋅ بواسطة {actor}",
    "mute": "🔊 انفك الكتم عن {who} ⋅ بواسطة {actor}",
    "restrict": "✨ انفك التقييد عن {who} ⋅ بواسطة {actor}",
    "warn": "🤍 انمسحت تحذيرات {who} ⋅ بواسطة {actor}",
}
PL_DONE_ONE_ALERT = {"ban": "انفك الحظر 🕊", "mute": "انفك الكتم 🔊", "restrict": "انفك التقييد ✨",
                     "warn": "انمسحت التحذيرات 🤍"}
PL_DONE_ALL = {
    "ban": "🧹 انفك الحظر عن <b>{n}</b> شخص ⋅ بواسطة {actor}",
    "mute": "🧹 انفك الكتم عن <b>{n}</b> شخص ⋅ بواسطة {actor}",
    "restrict": "🧹 انفك التقييد عن <b>{n}</b> شخص ⋅ بواسطة {actor}",
    "warn": "🧹 انمسحت تحذيرات <b>{n}</b> شخص ⋅ بواسطة {actor}",
}
PL_WORKING = "لحظات ⏳"
PL_EMPTY_ALERT = "القائمة فارغة هسه 🌸"
PL_NOT_ALLOWED = "هذا يحتاج رتبة {rank} أو أعلى 🔐"
PL_PANEL = (
    title("الـعُـقُـوبَـات", "⚖️") + "\n"
    f"{LINE}\n"
    f"🚫 المحظورين: <b>{{ban}}</b>\n"
    f"🔇 المكتومين: <b>{{mute}}</b>\n"
    f"⛓ المقيّدين: <b>{{restrict}}</b>\n"
    f"⚠️ المحذّرين: <b>{{warn}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} اختار قائمة حتى تشوفها وتفك عن أي شخص بضغطة 👇"
)
PL_PANEL_BTN = {"ban": "🚫 المحظورين ({n})", "mute": "🔇 المكتومين ({n})", "restrict": "⛓ المقيّدين ({n})",
                "warn": "⚠️ المحذّرين ({n})"}

# ── المنع من تيليجرام ───────────────────────────────
LOCK_NATIVE_NOTE = (f"{BULLET} 🚫 هسه تيليجرام نفسه يمنعها: زرها ينطفي عند الأعضاء ويطلعلهم «لا يُسمح بإرسال …»\n"
                    f"{BULLET} <i>المشرفين بس يگدرون يرسلون. إذا تريد المميزين هم يرسلون اكتب «بالمسح» بآخر الأمر</i>")
LOCK_NATIVE_SHARED = f"{BULLET} <i>تنبيه: تيليجرام يمنع المتحركات والملصقات والانلاين سوا بنفس الصلاحية</i>"
MEDIA_LOCKED = (
    title("تَـمَّ قَـفْـل الـوَسَـائِـط", "🚫") + "\n"
    f"{LINE}\n"
    f"{BULLET} الصور، الفيديو، المتحركات، الملصقات، البصمات، الصوتيات، الملفات، الاستفتاءات\n"
    f"{BULLET} الأعضاء يطلعلهم: <b>«لا يُسمح بإرسال الوسائط في هذه المجموعة»</b>\n"
    f"{BULLET} بواسطة: {{actor}}"
)
MEDIA_UNLOCKED = title("تَـمَّ فَـتْـح الـوَسَـائِـط", "✅") + f"\n{BULLET} رجعت كل الوسائط مسموحة 🌸\n{BULLET} بواسطة: {{actor}}"
LOCK_NATIVE_FALLBACK = (f"⚠️ <b>قفلتها بالمسح مؤقتاً</b>: يگدرون يرسلون وأنا أمسح وراهم، لأن ما عندي صلاحية "
                        f"<b>«حظر المستخدمين»</b>.\n"
                        f"{BULLET} حتى يصير <b>منع نهائي</b> من تيليجرام: إعدادات المجموعة ← المشرفين ← زهو ← فعّلوا "
                        f"«حظر المستخدمين»، وبعدها اكتبوا <code>منع نهائي</code> 🚫")
LOCK_NATIVE_NOTE_REACT = (f"{BULLET} 🚫 هسه تيليجرام نفسه يمنع الرياكت: الأعضاء ما يگدرون يتفاعلون أبد\n"
                          f"{BULLET} <i>المشرفين بس يگدرون يتفاعلون (هذا من تيليجرام)</i>")
LOCK_UPGRADE_DONE = (title("مَـنْـع نِـهَـائِـي", "🚫") + "\n" + LINE + "\n"
                     "{items}\n" + LINE + "\n"
                     f"{BULLET} هسه تيليجرام نفسه يمنعها، فالأعضاء ما يگدرون يرسلونها أصلاً\n"
                     f"{BULLET} بواسطة: {{actor}}")
LOCK_UPGRADE_NONE = (f"{BULLET} كل الأقفال اللي تقبل المنع صايرة منع نهائي من قبل ✅\n"
                     f"{BULLET} <i>المتحركات والملصقات تبقى بالمسح لأن تيليجرام يمنعهن سوا. إذا تريد تمنعهن: "
                     f"<code>قفل الملصقات بالمنع</code></i>")
LOCK_UPGRADE_NO_RIGHTS = (f"{BULLET} ما گدرت 🌸 أحتاج صلاحية <b>«حظر المستخدمين»</b>:\n"
                          "إعدادات المجموعة ← المشرفين ← زهو ← فعّلوها، وبعدها عيدوا <code>منع نهائي</code>")

# ── قوائم الرتب بالأزرار ────────────────────────────
RL_HEADER = title("{plural}", "✨") + " <i>({n})</i>\n" + f"{LINE}"
RL_BTN_ALL = "🧹 تنزيل كل {plural}"
RL_BTN_ONE = "⬇️ تنزيل {i}. {name}"
RL_BTN_CONFIRM = "✅ اي، نزّلهم كلهم"
RL_CONFIRM = (title("تَـأْكِـيـد", "⚠️") + f"\n{LINE}\n"
              f"{BULLET} راح أنزّل <b>{{n}}</b> من {{plural}} لأعضاء عاديين، وتنسحب صلاحياتهم\n{BULLET} متأكد؟")
RL_DONE_ONE = "⬇️ انزل {who} من {rank} لعضو ⋅ بواسطة {actor}"
RL_DONE_ALL = "🧹 انزل <b>{n}</b> من {plural} ⋅ بواسطة {actor}"
RL_DONE_ALERT = "تم التنزيل ⬇️"
RL_DENIED = {
    "self": "ما يصير تنزّل نفسك 🌸",
    "protected": "هذا الشخص محمي وما ينزل 🛡",
    "target_higher": "رتبته أعلى منك أو مثلك 🔐",
    "same": "هو أصلاً عضو 🌸",
    "below_floor": "هذا مشرف بتيليجرام، شيل إشرافه من إعدادات المجموعة أول 🌸",
}

# ── قناة السجل 📒 ───────────────────────────────────
LOG_ACTIONS = {
    "staff_left": "🚪 غادر صاحب رتبة", "staff_kicked": "👢 انطرد صاحب رتبة",
    "staff_demoted": "⚠️ انشال إشراف من تيليجرام", "staff_promoted": "🛡 مشرف جديد من تيليجرام",
    "ban": "🚫 حظر", "kick": "👢 طرد", "mute": "🔇 كتم", "restrict": "⛓ تقييد", "warn": "⚠️ تحذير",
    "unban": "🕊 فك حظر", "unmute": "🔊 فك كتم", "unrestrict": "✨ فك تقييد", "unwarn": "🤍 مسح تحذيرات",
    "unban_all": "🧹 فك حظر الكل", "unmute_all": "🧹 فك كتم الكل", "unrestrict_all": "🧹 فك تقييد الكل",
    "unwarn_all": "🧹 مسح تحذيرات الكل", "rank_change": "🎖 تغيير رتبة", "ranks_clear": "🧹 مسح رتب",
    "lift_all": "🧹 رفع كل القيود", "guard_mute": "🛡 كتم تلقائي من الحماية", "guard_bot": "🤖 طرد بوت",
    "watch_triggered": "🚨 تنبيه أمني (ش)", "bot_state": "⏯ حالة زهو", "lock": "🔒 قفل", "unlock": "🔓 فتح",
    "chat_title": "✏️ تغيير اسم المجموعة", "chat_photo": "🖼 تغيير صورة المجموعة", "chat_bio": "📝 تغيير البايو",
    "purge": "🗑 مسح رسائل", "kick_bots": "🤖 طرد البوتات", "kick_deleted": "👻 طرد المحذوفين",
    "raid_on": "🛡 صد هجوم", "raid_off": "🔓 انهاء الهجوم",
    "fed_ban": "🔗 حظر من الاتحاد", "fed_unban": "🔗 فك حظر من الاتحاد", "pin": "📌 تثبيت",
}
LOG_SWEAR = "🤬 عقوبة سب ⋅ {kind}"
LOG_AUTO = "🤖 عقوبة تلقائية (التحذيرات) ⋅ {kind}"
LOG_BY_ZHOO = "زهو 🤖"
LOG_HEAD = title("سِـجِـل {title}", "📒")
LOG_LINE_ACTION = f"{BULLET} العملية: <b>{{v}}</b>"
LOG_LINE_TARGET = f"{BULLET} على: {{v}}"
LOG_LINE_ACTOR = f"{BULLET} بواسطة: {{v}}"
LOG_LINE_REASON = f"{BULLET} السبب: {{v}}"
LOG_LINE_DURATION = f"{BULLET} المدة: {{v}}"
LOG_LINE_RANK = f"{BULLET} من {{old}} ← {{new}}"
LOG_LINE_LOCK = f"{BULLET} النوع: {{v}}"
LOG_LINE_COUNT = f"{BULLET} العدد: <b>{{v}}</b>"
LOG_LINE_STATE = f"{BULLET} الحالة: {{v}}"
LOG_LINE_TIME = f"{BULLET} الوقت: <code>{{v}}</code>"
LOG_TEST = title("قَـنَـاة الـسِّـجِـل", "📒") + f"\n{BULLET} من هسه كل عقوبة وتغيير رتبة بمجموعة «{{title}}» توصل هنا ✨"
LOG_SET_HOW = (
    f"{BULLET} ضيف زهو مشرفة بالقناة أول، وبعدين اكتب واحد من هذني 🌸\n"
    f"{BULLET} <code>تعيين قناة السجل @يوزر_القناة</code>\n"
    f"{BULLET} <code>تعيين قناة السجل -100xxxxxxxxxx</code>\n"
    f"{BULLET} أو حوّل رسالة من القناة للمجموعة واكتب الأمر بالرد عليها"
)
LOG_SET_FAILED = f"{BULLET} ما گدرت أرسل للقناة 🌸 تأكد إن زهو مشرفة بيها ومعها صلاحية النشر"
LOG_SET_DONE = title("تَـمَّ تَـعْـيِـيـن قَـنَـاة الـسِّـجِـل", "📒") + f"\n{BULLET} أرسلت رسالة تجربة للقناة ✨"
LOG_SHOW = f"{BULLET} قناة السجل: {{v}} 📒"
LOG_NONE = f"{BULLET} ماكو قناة سجل لهاي المجموعة 🌸 اكتب <code>تعيين قناة السجل</code>"
LOG_CLEARED = f"{BULLET} توقف إرسال السجل للقناة ✨"

# ── صد الهجوم 🛡 ────────────────────────────────────
RAID_ON = (
    title("صَـد هُـجُـوم", "🛡") + "\n"
    f"{LINE}\n"
    f"{BULLET} دخل عدد كبير من الحسابات مرة وحدة، وطردتهم: <b>{{n}}</b>\n"
    f"{BULLET} الدخول مقفول <b>{{minutes}}</b> دقايق، وأي واحد يدخل ينطرد\n"
    f"{BULLET} للفتح قبل الوقت: <code>انهاء الهجوم</code>\n"
    f"{BULLET} تنبيه: {{owners}}"
)
RAID_NONE = f"{BULLET} ماكو هجوم هسه 🌸 الدخول مفتوح"
RAID_ENDED = f"{BULLET} انفتح الدخول ✨ بواسطة {{actor}}"
RAID_TOGGLED = {
    True: f"{BULLET} تم تفعيل صد الهجوم 🛡 إذا دخل <b>{{n}}</b> حساب خلال <b>{{secs}}</b> ثانية أطردهم وأقفل الدخول",
    False: f"{BULLET} تم تعطيل صد الهجوم ▫️",
}

# ── الوضع الليلي 🌙 ─────────────────────────────────
NIGHT_ON = (
    title("الـوَضْـع الـلَّـيْـلِـي", "🌙") + "\n"
    f"{LINE}\n"
    f"{BULLET} الدردشة تنقفل الساعة <b>{{start}}</b> وتنفتح الساعة <b>{{end}}</b> (توقيت بغداد)\n"
    f"{BULLET} لتغيير الوقت: <code>تفعيل الوضع الليلي 1 7</code>"
)
NIGHT_BAD = f"{BULLET} اكتب ساعتين من 0 لـ 23 🌸 مثال: <code>تفعيل الوضع الليلي 2 8</code>"
NIGHT_OFF = f"{BULLET} تم تعطيل الوضع الليلي ☀️"
NIGHT_STATUS = f"{BULLET} الوضع الليلي 🌙 من <b>{{start}}</b> لـ <b>{{end}}</b>"
NIGHT_STATUS_OFF = f"{BULLET} الوضع الليلي مطفي 🌸 اكتب <code>تفعيل الوضع الليلي 2 8</code>"
NIGHT_START = (title("تُـصْـبِـحُـون عَـلَـى خَـيْـر", "🌙") + f"\n{BULLET} الدردشة انقفلت لحد الساعة <b>{{end}}</b>\n"
               f"{BULLET} نوم العوافي للجميع 🤍")
NIGHT_END = title("صَـبَـاح الـخَـيْـر", "☀️") + f"\n{BULLET} الدردشة انفتحت، نهاركم سعيد 🌸"

# ── انتهاء التحذيرات ────────────────────────────────
WARN_EXPIRY_DAYS = "<b>{n}</b> يوم"
WARN_EXPIRY_NEVER = "<b>ما تنتهي</b>"
WARN_EXPIRY_SHOW = f"{BULLET} مدة التحذيرات: {{v}} ⏳"
WARN_EXPIRY_SET = f"{BULLET} تم ✅ مدة التحذيرات صارت: {{v}}"
WARN_EXPIRY_BAD = f"{BULLET} اكتب عدد أيام من 0 لـ 365 🌸 مثال: <code>مدة التحذيرات 7</code>"

# ── قصدك؟ ───────────────────────────────────────────
DID_YOU_MEAN = f"{BULLET} قصدك <code>{{cmd}}</code>؟ 🌸"

# ── تشغيل زهو ───────────────────────────────────────
STARTED = f"✅ <b>زهو اشتغلت</b> ⋅ <code>{{version}}</code>\n{BULLET} المجموعات: <b>{{groups}}</b>"
STARTED_EMPTY_DB = (f"⚠️ <b>قاعدة البيانات فارغة!</b>\n{BULLET} إذا هذا تحديث، يمكن الاستضافة مسحت مجلد data\n"
                    f"{BULLET} ارسلي ملف آخر نسخة احتياطية هنا بأمر الاستعادة حتى ترجع الرتب والإعدادات")

# ── الكون 🌌 ────────────────────────────────────────
SP_UNIVERSE = (
    title("الـكَـوْن", "🌌") + "\n"
    f"{LINE}\n"
    f"{BULLET} المجرات: <b>{{galaxies}}</b> ⋅ الكواكب: <b>{{planets}}</b> 🪐\n"
    f"{BULLET} الكواكب المملوكة: <b>{{owned}}</b> ⋅ كواكبك: <b>{{mine}}</b>\n"
    f"{LINE}\n"
    f"🏷 <b>التخفيضات هسه:</b> {{sale}}\n"
    f"⏳ تتبدل بعد: <b>{{left}}</b>\n"
    f"{LINE}\n"
    f"{BULLET} افتح <b>دليل المجرات</b>، أو استكشف كوكب عشوائي 👇"
)
SP_LINE_CODE = f"{BULLET} الكود: <code>{{code}}</code>"
SP_LINE_GALAXY = f"{BULLET} المجرة: {{g}}"
SP_LINE_KIND = f"{BULLET} النوع: {{kind}} ⋅ {{rarity}}"
SP_LINE_SIZE = f"{BULLET} القطر: <b>{{d}}</b> كم ⋅ 🌙 الأقمار: <b>{{moons}}</b>{{rings}}"
SP_RINGS = " ⋅ 💫 إله حلقات"
SP_LINE_TEMP = f"{BULLET} الحرارة: <b>{{t}}°م</b> ⋅ {{life}}"
SP_LIFE = {True: "🌱 بيه حياة", False: "🌑 ماكو حياة"}
SP_LINE_PRICE = "💰 السعر: <b>{price}</b> 🌸"
SP_LINE_PRICE_SALE = "🔥 السعر: <b>{price}</b> 🌸 بدل <s>{old}</s> (تخفيض <b>{off}%</b>)"
SP_LINE_VALUE = "💰 قيمته بالسوق: <b>{price}</b> 🌸 ⋅ يتباع للبنك بـ <b>{sell}</b>"
SP_LINE_INCOME = "📈 الدخل اليومي: <b>{n}</b> 🌸"
SP_LINE_FREE = "🟢 متاح للشراء"
SP_LINE_OWNER = "👑 المالك: {who}"
SP_LINE_LISTED = "🏷 معروض للبيع بـ <b>{price}</b> 🌸"
SP_BTN_BUY = "🛒 شراء بـ {price} 🌸"
SP_BTN_BUY_LISTED = "🏷 شراء من المالك بـ {price} 🌸"
SP_BTN_SELL = "💸 بيع للبنك بـ {price}"
SP_BTN_SELL_CONFIRM = "✅ اي، بيعه بـ {price}"
SP_BTN_EXPLORE = "🔭 استكشاف"
SP_BTN_EXPLORE_HERE = "🔭 استكشف بهاي المجرة"
SP_BTN_GALAXY = "🌌 المجرة"
SP_BTN_UNIVERSE = "🌌 الكون"
SP_BTN_RARE = {"legendary": "🟡 الأسطورية", "epic": "🟣 الملحمية"}
SP_BTN_MINE = "🪐 كواكبي"
SP_BTN_SALES = "🏷 التخفيضات"
SP_BTN_MARKET = "🛍 سوق اللاعبين"
SP_BTN_EMPERORS = "👑 أباطرة الكون"
SP_G_PLANETS = f"{BULLET} الكواكب: <b>{{n}}</b> ⋅ المملوكة هنا: <b>{{owned}}</b>"
SP_G_MARKET = f"{BULLET} السوق اليوم: {{arrow}} <b>{{pct}}%</b>"
SP_G_LEVEL = f"{BULLET} مستوى الأسعار: <b>×{{mult}}</b>"
SP_G_SALE = "🔥 <b>عليها تخفيض {off}%</b> لمدة {left}"
SP_G_NO_SALE = f"{BULLET} ماكو تخفيض هسه ⏳"
SP_GALAXY_BAD = f"{BULLET} ما لگيت هالمجرة 🌸 اكتب اسمها أو رقمها، مثل: <code>مجرة أندروميدا</code> أو <code>مجرة 2</code>"
SP_CODE_BAD = f"{BULLET} اكتب كود الكوكب 🌸 مثال: <code>{{example}}</code>"
SP_EXPLORE_SLOW = "على كيفك، التلسكوب يحتاج ثواني 🔭"
SP_BOUGHT = (title("مُـبَـارَك الـكَـوْكَـب", "🪐") + f"\n{BULLET} {{who}} صار يملك <b>{{name}}</b> <code>{{code}}</code> 🎉\n"
             f"{BULLET} الكاش الباقي: <b>{{cash}}</b> 🌸")
SP_TRADED = (title("صَـفْـقَـة كَـوْنِـيَّـة", "🤝") + f"\n{BULLET} {{who}} اشترى <b>{{name}}</b> <code>{{code}}</code> "
             f"من {{seller}} بـ <b>{{price}}</b> 🌸")
SP_ALREADY_OWNED = f"{BULLET} الكوكب <code>{{code}}</code> إله مالك 🌸 شوف إذا معروض بـ <code>سوق الكواكب</code>"
SP_LIMIT = f"{BULLET} وصلت للحد الأعلى: <b>{{n}}</b> كوكب 🪐"
SP_SOLD = f"{BULLET} انباع <b>{{name}}</b> <code>{{code}}</code> للبنك المركزي بـ <b>{{price}}</b> 🌸 💸"
SP_NOT_YOURS = f"{BULLET} الكوكب <code>{{code}}</code> مو إلك 🌸"
SP_LIST_HOW = f"{BULLET} اكتب الكود والسعر 🌸 مثال: <code>عرض كوكب 2-1250 50000</code>"
SP_LIST_RANGE = f"{BULLET} السعر لازم يكون بين 10 و <b>{{hi}}</b> 🌸"
SP_LISTED = (f"{BULLET} انعرض <b>{{name}}</b> <code>{{code}}</code> بسوق اللاعبين بـ <b>{{price}}</b> 🌸 🏷\n"
             f"{BULLET} <i>تنخصم عمولة {{fee}}% من البيع</i>")
SP_UNLISTED = f"{BULLET} انسحب الكوكب <code>{{code}}</code> من السوق ✨"
SP_NOT_LISTED = f"{BULLET} هذا الكوكب مو معروض، أو مو إلك 🌸"
SP_MINE_EMPTY = f"{BULLET} {{who}} ما عنده كواكب بعد 🪐 اكتب <code>الكون</code> أو <code>استكشاف</code>"
SP_MINE_HEAD = (title("إِمْـبِـرَاطُـورِيَّـة", "👑") + "\n"
                f"{BULLET} {{who}}\n{BULLET} الكواكب: <b>{{n}}</b> ⋅ القيمة: <b>{{value}}</b> 🌸\n"
                f"{BULLET} الدخل اليومي: <b>{{income}}</b> 🌸 (استلمه بأمر <code>ارباحي</code>)")
SP_SALES_HEAD = title("تَـخْـفِـيـضَـات الـكَـوْن", "🏷")
SP_SALE_LINE = "🔥 {g} <code>مجرة {num}</code> ⋅ تخفيض <b>{off}%</b>"
SP_SALES_LEFT = "⏳ التخفيضات الجاية بعد: <b>{left}</b>"
SP_SALES_TIP = "💡 <i>اشتري بالتخفيض وبيع بعدين للبنك (85% من السوق) وتطلع رابح</i>"
SP_MARKET_HEAD = title("سُـوق الـكَـوَاكِـب", "🛍")
SP_MARKET_EMPTY = f"{BULLET} ماكو كواكب معروضة هسه 🌸 اعرض كوكبك بأمر <code>عرض كوكب الكود السعر</code>"
SP_EMPERORS_HEAD = title("أَبَـاطِـرَة الـكَـوْن", "👑")
SP_RARE_HEAD = title("كَـوَاكِـب نَـادْرَة", "✨") + f"\n{BULLET} {{rarity}} المتاحة بمجرة {{g}} 👇"
SP_RARE_NONE = f"{BULLET} كل الكواكب النادرة بهاي المجرة انشرت 😅 جرب مجرة ثانية"
SP_FACT_TITLE = title("مَـعْـلُـومَـة كَـوْنِـيَّـة", "🔭")
FACT_TITLE = title("هَـل تَـعْـلَـم", "💡")
SP_ALERT_OWNED = "هذا الكوكب انشرى قبلك 😅"
SP_ALERT_LIMIT = "وصلت للحد الأعلى ({n} كوكب) 🪐"
SP_ALERT_FUNDS = "الكاش ما يكفي 🌸 تحتاج {price} وعندك {have}"
SP_ALERT_BOUGHT = "مبارك الكوكب 🪐🎉"
SP_ALERT_NOT_LISTED = "هذا الكوكب مو معروض هسه 🌸"
SP_ALERT_SELF = "هذا كوكبك أصلاً 😄"
SP_ALERT_NOT_YOURS = "هذا الكوكب مو إلك 🌸"
SP_ALERT_SOLD = "انباع الكوكب 💸"

# ── سوق الممتلكات 🏙 ───────────────────────────────
MK_HOME = (
    title("سُـوق الـمُـمْـتَـلَـكَـات", "🏙") + "\n"
    f"{LINE}\n"
    f"{BULLET} الأسعار تتحرك كل يوم: اشتري رخيص وبيع غالي 📊\n"
    f"{BULLET} العقارات والشركات تعطيك دخل يومي (<code>ارباحي</code>)\n"
    f"{BULLET} البيع بـ 90% من سعر اليوم\n"
    f"{LINE}\n"
    f"{BULLET} اختار قسم 👇"
)
MK_LINE = "{emoji} <b>{name}</b> ⋅ {price} 🌸 ⋅ {arrow} {pct}%"
MK_LINE_INCOME = " ⋅ 💰 {n}/يوم"
MK_LINE_OWNED = " ⋅ 📦 عندك {n}"
MK_TIP = "💡 <i>للشراء بعدد: <code>شراء خاتم 5</code> ⋅ للبيع: <code>بيع خاتم 5</code></i>"
MK_BTN_BUY = "🛒 {emoji} {name}"
MK_BTN_SELL = "💸 بيع بـ {price}"
MK_BTN_HOME = "🏙 الأقسام"
MK_ITEM_BAD = f"{BULLET} ما لگيت هالشي بالسوق 🌸 اكتب <code>السوق</code> وشوف الأسماء، مثال: <code>{{cmd}} لامبورغيني</code>"
MK_QTY_BAD = f"{BULLET} العدد لازم من 1 لـ {{n}} 🌸"
MK_BOUGHT = (title("مُـبَـارَك", "🛍") + f"\n{BULLET} {{who}} اشترى {{qty}} × {{emoji}} <b>{{name}}</b> بـ <b>{{total}}</b> 🌸\n"
             f"{BULLET} الكاش الباقي: <b>{{cash}}</b> 🌸")
MK_SOLD = f"{BULLET} {{who}} باع {{qty}} × {{emoji}} <b>{{name}}</b> بـ <b>{{total}}</b> 🌸 💸"
MK_NOT_OWNED = f"{BULLET} ما عندك عدد كافي من <b>{{name}}</b> 🌸 (عندك {{n}})"
MK_MINE_EMPTY = f"{BULLET} {{who}} ما عنده أملاك بعد 🌸 اكتب <code>السوق</code>"
MK_MINE_HEAD = title("أَمْـلَاك", "📦") + "\n{who}"
MK_MINE_TOTAL = "💼 القيمة اليوم: <b>{value}</b> 🌸 ⋅ {icon} الربح/الخسارة: <b>{pl}</b>"
MK_ALERT_BOUGHT = "اشتريت {name} 🛍 الكاش: {cash}"
MK_ALERT_FUNDS = "الكاش ما يكفي 🌸 السعر {price} وعندك {have}"
MK_ALERT_SOLD = "بعت {name} بـ {total} 💸"
MK_ALERT_NONE = "ما عندك هذا 🌸"
INCOME_NONE = f"{BULLET} ما عندك دخل يومي بعد 🌸 اشتري كواكب (<code>الكون</code>) أو عقارات وشركات (<code>السوق</code>)"
INCOME_WAIT = f"{BULLET} أرباحك (<b>{{total}}</b> 🌸) تجهز بعد <b>{{left}}</b> ⏳"
INCOME_DONE = (
    title("أَرْبَـاحُـك الـيَـوْمِـيَّـة", "💰") + "\n"
    f"{LINE}\n"
    f"🪐 الكواكب: <b>{{planets}}</b> 🌸\n"
    f"🏢 العقارات والشركات: <b>{{assets}}</b> 🌸\n"
    f"📈 توزيعات الأسهم: <b>{{divs}}</b> 🌸\n"
    f"{LINE}\n"
    f"{BULLET} المجموع: <b>+{{total}}</b> 🌸 ⋅ الكاش هسه: <b>{{cash}}</b>"
)
WORTH = (
    title("الـثَّـرْوَة", "💼") + "\n"
    f"{BULLET} {{who}}\n"
    f"{LINE}\n"
    f"👛 الكاش: <b>{{cash}}</b> 🌸\n"
    f"🏦 البنك: <b>{{bank}}</b> 🌸\n"
    f"📦 الأملاك: <b>{{assets}}</b> 🌸\n"
    f"🪐 الكواكب: <b>{{planets}}</b> 🌸\n"
    f"📈 الأسهم: <b>{{stocks}}</b> 🌸\n"
    f"🎒 الأغراض: <b>{{items}}</b> 🌸\n"
    f"{LINE}\n"
    f"💎 المجموع: <b>{{total}}</b> 🌸"
)

# ── تجارة الأبعاد 🌀 ─────────────────────────────────
DM_HOME_HEAD = title("تِـجَـارَة الأَبْـعَـاد", "🌀")
DM_HERE = "📍 {who} هسه بـ <b>{dim}</b>\n<i>{about}</i>"
DM_TRAVELLING = ("🚀 {who} مسافر لـ <b>{dest}</b> ⋅ يوصل بعد <b>{left}</b>\n"
                 "⏩ <i>تريد توصل هسه؟ اكتب <code>تخطي السفر</code></i>")
DM_CARGO_LINE = "📦 المخزن: <b>{load}</b> / {cap}"
DM_HOME_TIP = ("💡 <i>اشتري الموارد بالبعد اللي ينتجها (رخيصة)، سافر، وبيعها بالبعد اللي يطلبها (غالية). "
               "انتبه من قراصنة الأبعاد 🏴‍☠️</i>")
DM_BTN_MARKET = "🏪 سوق البعد"
DM_BTN_CARGO = "📦 مخزني"
DM_BTN_HOME = "🌀 الأبعاد"
DM_BTN_BUY = "🛒 {res} ⋅ {price}"
DM_BTN_SELL = "💸 بيع {res} ⋅ {price}"
DM_MK_SELLS = "🛒 <b>يبيع (رخيص):</b>"
DM_MK_WANTS = "🔥 <b>يطلب (يشتري غالي):</b>"
DM_MK_YOURS = "📦 <b>حمولتك (سعرها هنا):</b>"
DM_MK_LINE = "   {res} ⋅ <b>{price}</b> 🌸"
DM_MK_LINE_HOT = "   {res} ⋅ يشتريه بـ <b>{price}</b> 🌸"
DM_MK_LINE_MINE = "   {res} × {qty} ⋅ <b>{price}</b> 🌸 للوحدة"
DM_MK_TIP = "💡 <i>بعدد: <code>شراء رمل الزمن 5</code> ⋅ <code>بيع رمل الزمن 5</code> ⋅ الأسعار تتبدل كل ساعة</i>"
DM_CARGO_HEAD = title("الـمَـخْـزَن", "📦") + "\n{who}"
DM_CARGO_EMPTY = f"{BULLET} المخزن فارغ 🌸 روح لـ <code>سوق البعد</code> واشتري"
DM_UPGRADE_HINT = "⬆️ <code>توسيع المخزن</code> (+{step}) بـ <b>{cost}</b> 🌸"
DM_UPGRADED = f"{BULLET} توسع مخزنك ✨ السعة هسه <b>{{cap}}</b> وحدة 📦"
DM_UPGRADE_MAX = f"{BULLET} مخزنك بأعلى سعة (<b>{{cap}}</b>) 📦"
DM_DIM_BAD = f"{BULLET} ما لگيت هالبعد 🌸 الأبعاد: {{names}}"
DM_DEPARTED = (title("انْـطِـلَاق", "🚀") + f"\n{BULLET} {{who}} سافر لـ <b>{{dim}}</b>\n"
               f"{BULLET} الرحلة: <b>{{minutes}}</b> دقيقة ⋅ الرسوم: <b>{{fee}}</b> 🌸\n{BULLET} أخبرك من توصل 🌌")
DM_BOUGHT = "🛒 اشتريت <b>{qty}</b> × {res} بـ <b>{total}</b> 🌸 ⋅ الكاش: {cash}"
DM_SOLD = "💸 بعت <b>{qty}</b> × {res} بـ <b>{total}</b> 🌸 ⋅ {icon} الربح: <b>{profit}</b> ⋅ الكاش: {cash}"
DM_ERR_TRAVELLING = f"{BULLET} انت بالطريق 🚀 توصل بعد <b>{{left}}</b>"
DM_ERR_FUNDS = f"{BULLET} الكاش ما يكفي 🌸 عندك <b>{{have}}</b>"
DM_ERR_NOT_HERE = f"{BULLET} {{res}} ما ينباع بـ {{dim}} 🌸 شوف <code>وصف</code> المورد حتى تعرف وين ينباع"
DM_ERR_CAP = f"{BULLET} مخزنك ما يكفي 📦 المكان الفارغ: <b>{{free}}</b> ⋅ <code>توسيع المخزن</code>"
DM_ERR_NONE = f"{BULLET} ما عندك عدد كافي من {{res}} 🌸 (عندك {{have}})"
DM_ERR_HERE = f"{BULLET} انت أصلاً بـ {{dim}} 😄"
DM_EV_CALM = "🌌 وصلت <b>{dim}</b> بسلام ✨"
DM_EV_STORM = "🌪 عاصفة أبعاد أخّرت الرحلة شوية، بس وصلت <b>{dim}</b> سالم"
DM_EV_PIRATES = "🏴‍☠️ <b>قراصنة الأبعاد</b> هاجموك بالطريق لـ {dim} وأخذوا <b>{pct}%</b> من حمولتك: {lost}"
DM_EV_TREASURE = "🎁 لگيت صندوق طايف بين الأبعاد بيه {res} × <b>{qty}</b>، ووصلت {dim}"
DM_EV_MERCHANT = "🧙 تاجر غريب بالطريق لـ {dim} انطاك <b>{n}</b> 🌸 هدية وگال «التجارة أمانة»"

# ── المقايضة 🤝 ────────────────────────────────────
TR_HEAD = title("عَـرْض مُـقَـايَـضَـة", "🤝")
TR_FROM = "📤 {who} ينطي:"
TR_TO = "📥 {who} ينطي:"
TR_WAITING = f"{BULLET} بانتظار رد {{who}} ⏳ (العرض ينتهي بعد {{minutes}} دقايق)"
TR_BTN_ACCEPT = "✅ قبول"
TR_BTN_DECLINE = "❌ رفض"
TR_BTN_CANCEL = "🗑 الغاء العرض"
TR_HOW = (
    f"{BULLET} اكتب المقايضة بالرد على الشخص 🌸\n"
    f"{BULLET} <code>مقايضة خاتم 2 مقابل 5000</code>\n"
    f"{BULLET} <code>مقايضة كوكب 2-1250 + 1000 مقابل لامبورغيني</code>\n"
    f"{BULLET} <code>مقايضة رماد العنقاء 3 مقابل ألماسة</code>\n"
    f"{BULLET} <i>تگدر تبدل: كاش، أملاك السوق، كواكب، موارد الأبعاد (لحد 4 أشياء بكل طرف)</i>"
)
TR_SELF = f"{BULLET} المقايضة تكون ويه عضو ثاني 🌸"
TR_BAD_GOODS = f"{BULLET} ما فهمت بعض الأشياء 🌸 اكتب الاسم مثل ما هو بالسوق، والكوكب بكوده، والكاش رقم"
TR_YOU_MISSING = f"{BULLET} ما عندك: {{good}} 🌸"
TR_YOU_MISSING_ALERT = "ما عندك كل اللي بالطلب 🌸"
TR_EXPIRED = "هذا العرض انتهى ⏳"
TR_ONLY_OWNER = "بس صاحب العرض يگدر يلغيه 🌸"
TR_ONLY_TARGET = "هذا العرض مو إلك 🌸"
TR_CANCELLED = "🗑 <b>انلغى العرض</b>"
TR_DECLINED = "❌ <b>{who} رفض العرض</b>"
TR_DONE = "✅ <b>تمت المقايضة</b> 🎉 كل واحد استلم حقه"
TR_FAIL = "⚠️ <b>ما تمت</b>: {good} ما موجود هسه"
TR_FAIL_FROM = "⚠️ <b>ما تمت</b>: {who} ما عنده {good} هسه"

# ── الوصف 📖 ────────────────────────────────────────
DESC_ITEM = (title("{name}", "{emoji}") + f"\n{LINE}\n<i>{{desc}}</i>\n{LINE}\n"
             f"{BULLET} القسم: {{cat}}\n{BULLET} سعر اليوم: <b>{{price}}</b> 🌸 ⋅ يتباع بـ <b>{{sell}}</b>{{extra}}")
DESC_INCOME = "\n" + f"{BULLET} الدخل اليومي: <b>{{n}}</b> 🌸"
DESC_RES = (title("{label}", "🌀") + f"\n{LINE}\n<i>{{desc}}</i>\n{LINE}\n"
            f"{BULLET} السعر الأساسي: <b>{{base}}</b> 🌸\n{BULLET} ينباع رخيص بـ: {{made}}\n{BULLET} ينطلب غالي بـ: {{wanted}}")
DESC_DIM = (title("{label}", "🌀") + f"\n{LINE}\n<i>{{desc}}</i>\n{LINE}\n"
            f"{BULLET} السفر: <b>{{minutes}}</b> دقيقة ⋅ الرسوم: <b>{{fee}}</b> 🌸\n{BULLET} الخطر: {{risk}}\n"
            f"{BULLET} ينتج: {{made}}\n{BULLET} يطلب: {{wanted}}")
DESC_RISK = ("🟢 آمن", "🟡 متوسط", "🔴 خطير (قراصنة)")
DESC_GALAXY = (title("مَـجَـرَّة {name}", "{emoji}") + f"\n{LINE}\n<i>{{desc}}</i>\n{LINE}\n"
               f"{BULLET} الكواكب: <b>{{n}}</b> ⋅ مستوى الأسعار: <b>×{{mult}}</b>")
DESC_PLANET = (title("{name}", "🪐") + f"\n{LINE}\n{BULLET} الكود: <code>{{code}}</code> ⋅ {{g}}\n"
               f"{BULLET} النوع: {{kind}} ⋅ {{rarity}}\n{BULLET} قيمته: <b>{{price}}</b> 🌸 ⋅ الدخل: <b>{{income}}</b> 🌸/يوم")
DESC_NONE = f"{BULLET} ما عندي وصف لـ «{{q}}» 🌸 جرب اسم شي من <code>السوق</code> أو <code>الابعاد</code> أو <code>الكون</code>"

# ── البورصة 📈 ──────────────────────────────────────
STK_HEAD = title("الـبُـورْصَـة", "📈") + " <i>(آخر 24 ساعة)</i>"
STK_LINE = "{emoji} <b>{name}</b> <code>{ticker}</code> ⋅ {price} 🌸 ⋅ {pct}{flag}"
STK_TIP = ("💡 <i>اضغط رمز الشركة حتى تشوف الرسم والتوزيعات ⋅ <code>شراء سهم زهو 10</code> ⋅ "
           "الأسعار تتحرك كل ساعة، والعمولة 1%</i>")
STK_CARD_PRICE = "💰 السعر: <b>{price}</b> 🌸 ⋅ ساعة: {h1} ⋅ يوم: {d1}"
STK_CARD_CHART = "📊 <code>{spark}</code>"
STK_CARD_RANGE = f"{BULLET} أقل/أعلى سعر باليوم: <b>{{lo}}</b> ⋅ <b>{{hi}}</b>"
STK_CARD_INFO = f"{BULLET} القطاع: {{sector}} ⋅ التوزيع اليومي: <b>{{div}}</b> 🌸/سهم ⋅ المساهمين هنا: <b>{{holders}}</b>"
STK_CARD_MINE = "💼 عندك <b>{qty}</b> سهم ⋅ قيمتها <b>{value}</b> 🌸 ⋅ الربح: <b>{pl}</b>"
STK_NEWS_GOOD = "📰🔥 <b>خبر حلو اليوم:</b> السهم طاير"
STK_NEWS_BAD = "📰❄️ <b>خبر سيئ اليوم:</b> السهم نازل"
STK_BTN_BUY = "🟢 شراء {n}"
STK_BTN_SELL = "🔴 بيع {n}"
STK_BTN_SELL_ALL = "🔴 بيع الكل"
STK_BTN_BOARD = "📈 البورصة"
STK_BAD = f"{BULLET} ما لگيت هالشركة 🌸 الرموز: {{names}}"
STK_BOUGHT = "🟢 اشتريت <b>{qty}</b> سهم من {name} بـ <b>{total}</b> 🌸 (ويه العمولة)"
STK_SOLD = "🔴 بعت <b>{qty}</b> سهم من {name} بـ <b>{total}</b> 🌸 ⋅ {icon} الربح: <b>{pl}</b>"
STK_QTY_BAD = f"{BULLET} العدد لازم من 1 لحد {{n}} سهم 🌸"
STK_NO_FUNDS = f"{BULLET} الكاش ما يكفي 🌸 تحتاج <b>{{need}}</b> وعندك <b>{{have}}</b>"
STK_NOT_OWNED = f"{BULLET} ما عندك عدد كافي من أسهم {{name}} 🌸 (عندك {{have}})"
STK_MINE_EMPTY = f"{BULLET} {{who}} ما عنده أسهم بعد 🌸 اكتب <code>البورصة</code>"
STK_MINE_HEAD = title("الـمَـحْـفَـظَـة الاسْـتِـثْـمَـارِيَّـة", "💼") + "\n{who}"
STK_MINE_LINE = "{emoji} <code>{ticker}</code> × <b>{qty}</b> ⋅ {value} 🌸 ⋅ {pl}"
STK_MINE_TOTAL = ("💎 القيمة: <b>{value}</b> 🌸 ⋅ {icon} الربح: <b>{pl}</b>\n"
                  "💰 توزيعاتك اليومية: <b>{div}</b> 🌸 (تستلمها بـ <code>ارباحي</code>)")

# ── المزاد العلني 🏛 ─────────────────────────────────
AU_HEAD = title("الـمَـزَاد الـعَـلَـنِـي", "🏛")
AU_GOOD = "🎁 المعروض: {good}"
AU_SELLER = "👤 البائع: {who}"
AU_TOP = "🔝 أعلى مزايدة: <b>{amount}</b> 🌸 ⋅ {who} <i>({n} مزايدة)</i>"
AU_START = "🏷 يبدي من: <b>{amount}</b> 🌸 ⋅ <i>بعد محد زايد</i>"
AU_LEFT = "⏳ الوقت الباقي: <b>{left}</b>"
AU_ENDING = "يخلص هسه"
AU_HOW = "💡 <i>اضغط زر، أو اكتب <code>زايد {min}</code> أو أكثر</i>"
AU_HOW_START = (
    f"{BULLET} اكتب شنو تريد تعرض 🌸\n"
    f"{BULLET} <code>مزاد كوكب 2-1250</code>\n"
    f"{BULLET} <code>مزاد ألماسة 1 بسعر 40000</code>\n"
    f"{BULLET} <code>مزاد رماد العنقاء 5 لمدة 15</code>\n"
    f"{BULLET} <i>تگدر تعرض: كواكب، أملاك السوق، موارد الأبعاد</i>"
)
AU_MINUTES_BAD = f"{BULLET} مدة المزاد من {{lo}} لـ {{hi}} دقيقة 🌸"
AU_RUNNING = f"{BULLET} اكو مزاد شغّال هسه 🏛 اكتب <code>المزاد</code> حتى تشوفه"
AU_NONE = f"{BULLET} ماكو مزاد شغّال هسه 🌸 افتح واحد بـ <code>مزاد</code>"
AU_ENDED = "المزاد خلص ⏳"
AU_SELLER_BID = "ما يصير تزايد على مزادك 😄"
AU_LEADING = "انت أعلى مزايد أصلاً 🔝"
AU_LOW = "لازم تزايد بـ {min} 🌸 أو أكثر"
AU_FUNDS = "الكاش ما يكفي 🌸 عندك {have}"
AU_BID_OK = "✅ زايدت بـ {amount} 🌸"
AU_BID_HOW = f"{BULLET} اكتب المبلغ 🌸 مثال: <code>زايد {{min}}</code>"
AU_SOLD = "🔨 <b>بيع!</b> الفائز {who} بـ <b>{amount}</b> 🌸 ⋅ عمولة المزاد: {fee} 🎉"
AU_NO_BIDS = "🔨 <b>خلص المزاد</b> ومحد زايد 🌸 البضاعة رجعت لصاحبها"
AU_CANCELLED_SELLER = "⚠️ <b>انلغى المزاد</b>: البائع ما عنده البضاعة هسه"
AU_CANCELLED = f"{BULLET} انلغى المزاد بواسطة {{who}} 🌸"
AU_CANCEL_DENIED = f"{BULLET} البائع يلغيه بس إذا محد زايد، والأدمن وفوگ بأي وقت 🌸"

# ── قائمة الأوامر (الشكل الجديد) ─────────────────────
HELP_RULE = "━━━━━━━━━━━━━━"
HELP_BLOCK = "『 {title} 』\n{cmds}"
HELP_OTHER = "أخرى"
HELP_OVERVIEW = (
    "✦ <b>ZHOO</b> 🎀\n\n"
    "أهلاً بك، هذه قائمة أوامر زهو 🌸\n"
    "رتبتك: {rank}\n\n"
    "{blocks}\n\n"
    f"{HELP_RULE}\n"
    "👇 هاي أهم الأوامر، والباقي تلگاها بالأزرار\n"
    "💡 لشرح أي أمر: <code>شرح حظر</code>\n"
    "<b>ZHOO BOT</b>"
)
HELP_HUB = f"✦ <b>{{title}}</b> {{emoji}}\n\n{{blocks}}\n\n{HELP_RULE}\n👇 اختار القسم حتى تشوف كل أوامره"
HELP_DOWNLOAD_HINT = (
    "\n\n『 بدون أمر 』\nدز الرابط لحاله ويوصلك الفيديو والصوت 🎬🎧\n"
    "يوتيوب | تيك توك | انستغرام | فيسبوك | تويتر | ساوند كلاود (صوت)"
)
HELP_SECTION_HEAD = "✦ <b>أوامر {title}</b> {emoji}"
HELP_FOOTER = (
    f"\n\n{HELP_RULE}\n"
    "💡 لشرح أي أمر: <code>شرح</code> + اسمه\n"
    "<b>ZHOO BOT</b>"
)
HELP_LOCK_MODES_SHORT = "\n\n💡 <i>بعد أي قفل: بالمسح | بالتحذير | بالكتم | بالتقييد | بالطرد | بالمنع</i>"
EXPLAIN_HEAD = "✦ <b>{name}</b>"
EXPLAIN = (
    "{head}\n"
    f"{LINE}\n"
    "📖 {desc}\n"
    "{usage}"
    "🔐 يحتاج: {rank}\n"
    "{aliases}"
    "📂 القسم: {section}"
)
EXPLAIN_USAGE = "✍️ الاستخدام: <code>{name}</code> ‹ {usage} ›\n"
EXPLAIN_ALIASES = "🔁 أسماء ثانية: {names}\n"
EXPLAIN_EVERYONE = "الكل 👥"
EXPLAIN_NONE = f"{BULLET} ما لگيت أمر بهذا الاسم 🌸 اكتب <code>الاوامر</code> وشوف القائمة"
EXPLAIN_NEED = f"{BULLET} اكتب اسم الأمر 🌸 مثال: <code>شرح حظر</code>"


def rank_text(rank) -> str:
    from zhoo.core.ranks import rank_label
    return rank_label(rank)

# ── التسلية والتثبيت ────────────────────────────────
HONESTY_TITLE = title("صَـرَاحَـة", "💬")
HONESTY_HINT = "<i>جاوب بصراحة، وخلي الكل يعرفك أكثر 🌸</i>"
WISDOM_TITLE = title("حِـكْـمَـة", "📜")
WOULD_TEXT = (
    title("لَـو خَـيَّـرُوك", "🤔") + "\n"
    f"{LINE}\n"
    "1️⃣ <b>{a}</b>\n"
    "<code>{bar1}</code> {p1}% ⋅ {n1}\n\n"
    "2️⃣ <b>{b}</b>\n"
    "<code>{bar2}</code> {p2}% ⋅ {n2}\n"
    f"{LINE}\n"
    "🗳 صوّتوا من الأزرار ⋅ الأصوات: <b>{total}</b>"
)
WOULD_VOTED = "صوّتت للخيار {n} ✅"
WOULD_SAME = "انت أصلاً مختار هذا 🌸"
WOULD_EXPIRED = "هذا السؤال قديم، اكتب «لو خيروك» لسؤال جديد 🌸"
STAR_TODAY = title("نُـجُـوم الـيَـوْم", "🌟") + f"\n{LINE}\n{{lines}}\n{LINE}\n<i>سولفوا وتفاعلوا حتى تصيرون نجوم باچر ✨</i>"
STAR_NONE = f"{BULLET} بعد ماكو تفاعل اليوم 🌸 سولفوا وأول واحد يصير نجم اليوم ✨"
PIN_NEED_REPLY = f"{BULLET} اكتب <code>تثبيت</code> بالرد على الرسالة اللي تريد تثبتها 📌"
PIN_NEED_RIGHTS = f"{BULLET} ما عندي صلاحية «تثبيت الرسائل» 🌸 انطوني ياها وجربوا مرة ثانية"
PIN_FAILED = f"{BULLET} ما گدرت 🌸 تأكد من صلاحياتي وإن الرسالة موجودة"
PINNED = f"{BULLET} تم التثبيت 📌 بواسطة {{actor}}"
UNPINNED = f"{BULLET} انشال التثبيت ✨ بواسطة {{actor}}"
UNPINNED_ALL = f"{BULLET} انشالت كل التثبيتات 🧹 بواسطة {{actor}}"

# ── الزخرفة ──────────────────────────────────────────
DECO_TITLE = title("زَخْـرَفَـة", "✨")
DECO_HINT = "<i>اضغط على الشكل اللي يعجبك وينسخ لحاله 🌸</i>"
DECO_NEED = f"{BULLET} اكتب الاسم ويه الأمر 🌸 مثال: <code>زخرفة زهو</code> أو <code>زخرفة Zhoo</code>"
DECO_BAD = f"{BULLET} ما أزخرف هيج كلام 🌸"

# ── الهمسة 🤫 ───────────────────────────────────────
WHISPER_HOW = (f"{BULLET} اكتب الهمسة بالرد على الشخص 🌸\n{BULLET} مثال: <code>همسة لا تنسى موعدنا</code>\n"
               f"{BULLET} <i>لحد {{n}} حرف، وأمسح رسالتك حتى محد يشوف الكلام</i>")
WHISPER_SELF = f"{BULLET} الهمسة تكون لعضو ثاني 🌸"
WHISPER_LONG = f"{BULLET} الهمسة طويلة 🌸 أكثر شي {{n}} حرف"
WHISPER_SENT = "🤫 <b>همسة</b> من {a} إلى {b}\n<i>بس هو يگدر يقراها</i>"
WHISPER_BTN = "📩 اقرأ الهمسة"
WHISPER_READ = "✅ <i>انقرت</i>"
WHISPER_GONE = "هاي الهمسة ما موجودة 🌸"
WHISPER_NOT_YOURS = "هاي الهمسة مو إلك 🤫"

# ── النرد وأخواته 🎲 ────────────────────────────────
DICE_RESULT = "{who} ⋅ {text}{extra}"
DICE_REWARD = " ⋅ <b>+{n}</b> 🌸"
DICE_SLOW = "على كيفك 🌸 ثواني وترمي مرة ثانية"

# ── القرعة 🎟 ───────────────────────────────────────
DRAW_NUMBER = title("قُـرْعَـة", "🎟") + f"\n{BULLET} من <b>{{lo}}</b> لـ <b>{{hi}}</b>\n🎯 الرقم الفائز: <b>{{n}}</b>"
DRAW_PICK = title("قُـرْعَـة", "🎟") + f"\n{BULLET} بين <b>{{n}}</b> خيارات\n🎯 طلع: <b>{{pick}}</b>"
DRAW_MEMBER = title("الـمَـحْـظُـوظ", "🎯") + f"\n{BULLET} من بين <b>{{n}}</b> عضو متفاعل\n🎉 {{who}}"
DRAW_EMPTY = f"{BULLET} ماكو أعضاء متفاعلين هالأسبوع حتى أختار 🌸"
DRAW_HOW = (f"{BULLET} شلون تستخدم القرعة 🌸\n{BULLET} <code>قرعة احمد، علي، سارة</code>\n"
            f"{BULLET} <code>قرعة 1 100</code>\n{BULLET} <code>قرعة</code> لحالها = عضو عشوائي")

# ── عمري 🎂 ─────────────────────────────────────────
AGE = (
    title("عُـمْـرَك", "🎂") + "\n"
    f"{LINE}\n"
    f"{BULLET} <b>{{y}}</b> سنة و <b>{{m}}</b> شهر و <b>{{d}}</b> يوم\n"
    f"{BULLET} عشت <b>{{days}}</b> يوم لحد هسه ✨\n"
    f"{BULLET} انولدت يوم <b>{{weekday}}</b>\n"
    f"{BULLET} {{left}}"
)
AGE_LEFT = "عيد ميلادك الجاي بعد <b>{n}</b> يوم 🎉"
AGE_TODAY = "اليوم عيد ميلادك! كل عام وانت بخير 🎂🎉"
AGE_HOW = f"{BULLET} اكتب تاريخ ميلادك 🌸 مثال: <code>عمري 12-5-2000</code>"

# ── أدوات النص ───────────────────────────────────────
REVERSE_NEED = f"{BULLET} اكتب الكلام ويه الأمر 🌸 مثال: <code>اقلب زهو حلوة</code>"
COUNT_NEED = f"{BULLET} اكتب النص ويه الأمر، أو رد على رسالة 🌸"
COUNT = ("🔢 الرموز: <b>{chars}</b> ⋅ الحروف: <b>{letters}</b>\n"
         "📝 الكلمات: <b>{words}</b> ⋅ الأسطر: <b>{lines}</b>")

# ── التذكير ⏰ ──────────────────────────────────────
REMIND_HOW = (f"{BULLET} شلون التذكير 🌸\n{BULLET} <code>ذكرني بعد 10د اشرب ماي</code>\n"
              f"{BULLET} <code>ذكرني 2س عندي اجتماع</code>\n{BULLET} الوحدات: د دقيقة ⋅ س ساعة ⋅ ي يوم ⋅ ا أسبوع")
REMIND_RANGE = f"{BULLET} مدة التذكير من دقيقة لحد 30 يوم 🌸"
REMIND_BAD_TEXT = f"{BULLET} اكتب كلام تذكير مهذب ولحد {{n}} حرف 🌸"
REMIND_LIMIT = f"{BULLET} عندك {{n}} تذكيرات شغّالة 🌸 خلي يوصل واحد أو اكتب <code>الغاء تذكيراتي</code>"
REMIND_SET = "⏰ تمام، راح أذكرك بعد <b>{after}</b>:\n<i>{text}</i>"
REMIND_FIRE = "⏰ <b>تذكير</b> {who}\n{text}"
REMIND_NONE = f"{BULLET} ما عندك تذكيرات 🌸"
REMIND_LIST = title("تَـذْكِـيـرَاتِـك", "⏰")
REMIND_CLEARED = f"{BULLET} انلغت <b>{{n}}</b> تذكيرات ✨"

# ── أعياد الميلاد 🎂 ────────────────────────────────
BDAY_HOW = f"{BULLET} اكتب يوم وشهر ميلادك 🌸 مثال: <code>عيد ميلادي 12-5</code> (السنة اختيارية)"
BDAY_SAVED = f"🎂 انحفظ عيد ميلادك: <b>{{d}} {{m}}</b>\n{BULLET} {{left}}"
BDAY_SHOW = "🎂 عيد ميلادك: <b>{d} {m}</b> ⋅ باقي <b>{left}</b> يوم"
BDAY_LEFT = "باقي <b>{n}</b> يوم، وراح أهنيك بيومه 🎉"
BDAY_TODAY = "اليوم عيد ميلادك! كل عام وانت بخير 🎉"
BDAY_TODAY_SHORT = "<b>اليوم!</b> 🎉"
BDAY_IN = "بعد {n} يوم"
BDAY_NEED_REPLY = f"{BULLET} اكتبها بالرد على الشخص 🌸"
BDAY_THEIR = f"🎂 عيد ميلاد {{who}}: <b>{{d}} {{m}}</b>\n{BULLET} {{left}}"
BDAY_THEIR_NONE = f"{BULLET} {{who}} بعده ما حفظ عيد ميلاده 🌸"
BDAY_LIST_TITLE = title("أَعْـيَـاد الـمِـيـلَاد الـجَـايَـة", "🎉")
BDAY_LIST_EMPTY = f"{BULLET} ماكو أعياد ميلاد خلال 30 يوم 🌸 احفظ عيد ميلادك بـ <code>عيد ميلادي 12-5</code>"
BDAY_GREETING = (
    title("عِـيـد مِـيـلَاد سَـعِـيـد", "🎂") + "\n"
    f"{LINE}\n"
    "{who} 🎉\n"
    "كل عام وانت بخير، وعسى أيامك كلها فرح ونجاح 🤍\n"
    "{gift}"
)
BDAY_GIFT = "🎁 هدية مني: <b>+{n}</b> 🌸"

# ── اتحاد المجموعات 🔗 ─────────────────────────────
FED_NAME_NEED = f"{BULLET} اكتب اسم للاتحاد 🌸 مثال: <code>انشاء اتحاد مجموعات زهو</code>"
FED_ALREADY = f"{BULLET} هاي المجموعة أصلاً باتحاد 🔗 اكتب <code>الاتحاد</code> حتى تشوفه"
FED_CREATED = (
    title("تَـمَّ إِنْـشَـاء الاتِّـحَـاد", "🔗") + "\n"
    f"{LINE}\n"
    f"{BULLET} الاسم: <b>{{name}}</b>\n"
    f"{BULLET} الكود: <code>{{code}}</code>\n"
    f"{LINE}\n"
    f"{BULLET} بمجموعتك الثانية اكتب: <code>انضمام اتحاد {{code}}</code>\n"
    f"{BULLET} من هسه اللي ينحظر بوحدة، ينحظر بكل مجموعات الاتحاد 🛡\n"
    f"{BULLET} <i>بس انت تگدر تضم مجموعات، فالكود ما يضر لو أحد شافه</i>"
)
FED_NOT_FOUND = f"{BULLET} ما لگيت اتحاد بهذا الكود 🌸"
FED_NOT_OWNER = f"{BULLET} بس صاحب الاتحاد يگدر يسوي هذا 🔐"
FED_FULL = f"{BULLET} الاتحاد وصل للحد الأعلى: <b>{{n}}</b> مجموعة 🌸"
FED_JOINED = "🔗 انضمت المجموعة لاتحاد <b>{name}</b> ⋅ صار بيه <b>{n}</b> مجموعات 🛡"
FED_NONE = f"{BULLET} هاي المجموعة مو باتحاد 🌸 صاحبها يگدر يكتب <code>انشاء اتحاد الاسم</code>"
FED_INFO = (
    title("اتِّـحَـاد {name}", "🔗") + "\n"
    f"{LINE}\n"
    f"{BULLET} المجموعات: <b>{{n}}</b>\n"
    "{groups}\n"
    f"{LINE}\n"
    f"{BULLET} الحظر وفك الحظر ينطبق على الكل (عدا إدارة كل مجموعة)\n"
    "{code}"
)
FED_CODE_LINE = f"{BULLET} الكود (يبين إلك بس): <code>{{code}}</code>"
FED_LEFT = f"{BULLET} طلعت المجموعة من الاتحاد ✨"
FED_DELETED = f"{BULLET} انحذف اتحاد <b>{{name}}</b> 🗑"
FED_REASON = "حظر من الاتحاد (مجموعة {group})"

# ── الهدايا 🎁 ──────────────────────────────────────
GIFT_CATALOG = title("الـهَـدَايَـا", "🎁")
GIFT_HOW = "💡 <i>بالرد على الشخص: <code>هدية وردة</code> أو <code>هدية دبدوب كل عام وانت بخير</code></i>"
GIFT_SELF = f"{BULLET} الهدية تكون لعضو ثاني 🌸"
GIFT_BAD_NOTE = f"{BULLET} اكتب رسالة حلوة ويه الهدية 🌸"
GIFT_SENT = title("هَـدِيَّـة", "💝") + "\n{a} أهدى {b}\n🎁 <b>{gift}</b>"
GIFT_NOTE = "💌 <i>{note}</i>"
GIFT_NONE = f"{BULLET} {{who}} بعد ما وصلته هدايا 🌸"
GIFT_BOX = (
    title("صُـنْـدُوق الـهَـدَايَـا", "🎁") + "\n"
    "{who}\n"
    f"{LINE}\n"
    "🎁 الهدايا: <b>{total}</b> ⋅ قيمتها: <b>{value}</b> 🌸\n"
    "{items}\n"
    "💝 أكثر واحد أهداه: {top}"
)
GIFT_TOP = title("تُـوب الـهَـدَايَـا", "🏆")

# ── مركز الترتيبات 🏆 ───────────────────────────────
BOARDS_HUB = (
    "✦ <b>الترتيبات</b> 🏆\n\n"
    "『 التفاعل 』\n"
    "<code>المتفاعلين</code> | <code>نجم اليوم</code> | <code>الاكثر شكرا</code> | <code>الاعلى تقييما</code>\n\n"
    "『 المستويات 』\n"
    "<code>ترتيب المستويات</code> | <code>ترتيب الاسبوع</code> | <code>ترتيب الشهر</code>\n\n"
    "『 الألعاب 』\n"
    "<code>ترتيب المسابقات</code>\n\n"
    "『 الثروة 』\n"
    "<code>الاغنى</code> | <code>توب الحرامية</code> | <code>اباطرة الكون</code> | <code>توب الهدايا</code>\n\n"
    "━━━━━━━━━━━━━━\n"
    "💡 اضغط على أي واحد حتى ينسخ، ودزه\n"
    "<b>ZHOO BOT</b>"
)
NAME_KICKED = f"{BULLET} طردت حساب اسمه بيه إعلان أو كلام مسيء 🪪🛡"

# ── درع المجموعة 🛡 ولوحة الحالة ─────────────────────
SHIELD_GUARD_NAMES = {"flood": "🌊 منع التكرار السريع", "repeat": "🔁 منع الرسائل المكررة",
                      "mentions": "🏷 منع المنشن الجماعي", "captcha": "🤖 تحقق الأعضاء الجدد"}
SHIELD_SWEAR = "🤬 قفل السب"
SHIELD_RAID = "🛡 صد الهجوم"
SHIELD_ALREADY = "✨ كلشي شغّال من قبل"
SHIELD_ON = (
    "✦ <b>حماية المجموعة</b> 🛡\n\n"
    "『 اشتغل 』\n"
    "{items}\n\n"
    "━━━━━━━━━━━━━━\n"
    "💡 تشوف كلشي بأمر <code>الحالة</code> ⋅ وترجعها مثل قبل بـ <code>الغاء حماية مجموعتي</code>\n"
    "👤 بواسطة: {actor}"
)
SHIELD_OFF = f"{BULLET} رجعت الحماية مثل ما جانت قبل ✨ (تغيّر <b>{{n}}</b> شي) ⋅ بواسطة {{actor}}"
SHIELD_NEED_RIGHTS = ("⚠️ <b>مهم:</b> انطوني صلاحيات «حذف الرسائل» و«حظر المستخدمين» "
                      "حتى تشتغل الحماية كاملة")
STATUS_SCAN = "👁 فحص الصور والفيديو"
# ── فحص الصور والفيديو والملصقات ──
SCAN_ON = (
    title("عَـيْـن زَهْـو", "👁") + f"\n{LINE}\n"
    f"{BULLET} هسه أفحص الصور والفيديوهات والمتحركات والملصقات، وأمسح <b>الإباحي</b> و<b>مشاهد القتل والتعذيب</b>\n"
    f"{BULLET} للعقوبة الأقوى: <code>قفل الاباحي بالكتم</code> ⋅ <code>قفل العنف بالطرد</code>\n"
    f"{BULLET} المشرفين ما تشملهم\n"
    f"{LINE}\n"
    f"⚠️ <b>للشفافية:</b> وسائط الأعضاء تنرسل لخدمة Claude (Anthropic) حتى تنفحص. زهو تحفظ النتيجة بس، مو الصورة\n"
    f"{BULLET} بواسطة {{actor}}"
)
SCAN_OFF = f"{BULLET} وگفت فحص الصور والفيديو 🌸 بواسطة {{actor}}"
SCAN_ON_FREE = (
    title("عَـيْـن زَهْـو", "👁") + f"\n{LINE}\n"
    f"{BULLET} هسه أفحص الصور والفيديوهات والمتحركات والملصقات، وأمسح <b>الإباحي</b> مجاناً\n"
    f"{BULLET} للعقوبة الأقوى: <code>قفل الاباحي بالكتم</code>\n"
    f"{BULLET} المشرفين ما تشملهم\n"
    f"{LINE}\n"
    f"🔒 الفحص عندي بالسيرفر، والصور ما تنرسل لأي خدمة ثانية\n"
    f"⚠️ مشاهد القتل والتعذيب ما يكشفها الفحص المجاني\n"
    f"{BULLET} بواسطة {{actor}}"
)
SCAN_CLOUD_FAILED = f"{BULLET} مفتاح Claude موجود بس ما اشتغل، فأستخدم الفحص المجاني\n{{why}}"
SCAN_LOCAL_ERRORS = {
    "lib": f"{BULLET} مكتبة <code>onnxruntime</code> مو مثبتة بالاستضافة",
    "ffmpeg": f"{BULLET} برنامج ffmpeg مو موجود بالاستضافة",
    "download": f"{BULLET} ما گدرت أنزل ملفات الفحص، جرب بعد شوية",
    "image": f"{BULLET} ما گدرت أقرأ صورة التجربة",
}
SCAN_TEST_FAILED = f"{BULLET} جربت الفحص وما اشتغل، فما شغّلته 🌸\n{{why}}"
SCAN_NO_FFMPEG = "⚠️ برنامج ffmpeg مو موجود، فالفيديو أفحص صورته المصغرة بس"
SCAN_HINT = {
    "porn": f"{BULLET} هذا القفل يشوف الكلام والروابط بس. حتى أفحص الصور والفيديو: <code>تفعيل فحص الصور</code> 👁",
    "gore": f"{BULLET} هذا القفل يحتاج فحص Claude (مفتاح من المطور) ويا <code>تفعيل فحص الصور</code>. الفحص المجاني يكشف الإباحي بس 👁",
}
SCAN_ALERTS = {
    "key": "⚠️ <b>فحص Claude وگف:</b> المفتاح مرفوض، تأكدي منه ومن الرصيد. هسه أستخدم الفحص المجاني (الإباحي بس)",
    "quota_global": ("⚠️ <b>فحص Claude وصل الحد اليومي</b> (الحد {limit}، والمجموعة الوحدة نصه)، ويرجع باچر. هسه أستخدم الفحص المجاني (الإباحي بس)\n"
                     "تگدرين تزيديه بـ <code>ZHOO_SCAN_DAILY_LIMIT</code>"),
}
SCAN_USAGE = "\n👁 فحص الصور بـ Claude: اليوم <b>{today}</b> من {limit} ⋅ آخر 30 يوم <b>{month}</b> ⋅ تقريباً <b>${cost}</b>"
STATUS_HEAD = "✦ <b>حالة {title}</b> 📊\nزهو: {state}"
STATUS_PROTECT = "🛡 الحماية"
STATUS_SWEAR = "قفل السب"
STATUS_NIGHT = "🌙 الوضع الليلي"
STATUS_FSUB = "📢 الاشتراك الإجباري"
STATUS_FED = "🔗 اتحاد المجموعات"
STATUS_LOG = "📒 قناة السجل"
STATUS_LOCKS = "🔒 الأقفال ({n}/{total})"
STATUS_OPEN = "مفتوح"
STATUS_FEATURES = "⚙️ الميزات"
STATUS_FOOTER = (
    "\n\n━━━━━━━━━━━━━━\n"
    "✅ شغّال ⋅ ▫️ مطفي\n"
    "💡 غيّر الحماية من لوحة وحدة: <code>الحماية</code>\n"
    "<b>ZHOO BOT</b>"
)

# ── أوامر البوتات الثانية 🤖 ─────────────────────────
BOTCMD_NEED_BOT = f"{BULLET} اكتب يوزر البوت 🌸 مثال: <code>مسح اوامر البوت @SomeBot</code>"
BOTCMD_NEED_CMD = f"{BULLET} اكتب الأمر 🌸 مثال: <code>سماح امر /dice</code>"
BOTCMD_SAME = f"{BULLET} هذا الإعداد موجود أصلاً 🌸"
BOTCMD_BLOCKED = "🤖🚫 من هسه أي أمر لـ <code>@{name}</code> ينمسح"
BOTCMD_UNBLOCKED = "✅ رجعت أوامر <code>@{name}</code>"
BOTCMD_ALLOW_BOT = "✅ <code>@{name}</code> مسموح حتى لو أوامر البوتات مقفولة"
BOTCMD_ALLOW_CMD = "✅ الأمر <code>/{name}</code> مسموح بكل البوتات"
BOTCMD_UNALLOW = f"{BULLET} انشال <code>{{name}}</code> من المسموحين ✨"
BOTCMD_LOCKED = (
    "✦ <b>قفل أوامر البوتات</b> 🤖\n\n"
    "كل أوامر البوتات الثانية تنمسح هسه (الإدارة مستثناة)\n\n"
    "『 تخلي شي معيّن 』\n"
    "<code>سماح بوت @GameBot</code> ⋅ بوت كامل\n"
    "<code>سماح امر /dice</code> ⋅ أمر معيّن بأي بوت\n\n"
    "💡 <i>تيليجرام ما يخلي البوتات تشوف رسائل بعضها، فأمسح الأمر قبل ما البوت يرد</i>"
)
BOTCMD_UNLOCKED = f"{BULLET} انفتحت أوامر البوتات ✨ (البوتات الممنوعة بالاسم تبقى ممنوعة)"
BOTCMD_STATUS = (
    "✦ <b>أوامر البوتات</b> 🤖\n\n"
    "『 القفل العام 』\n{lock}\n\n"
    "『 بوتات ممنوعة 』\n{blocked}\n\n"
    "『 بوتات مسموحة 』\n{bots}\n\n"
    "『 أوامر مسموحة 』\n{cmds}"
)

# ── أقفال المواضيع 🧵 ───────────────────────────────
TOPIC_NEED = f"{BULLET} اكتب الأمر داخل الموضوع نفسه 🧵 (المجموعة لازم تكون بالمواضيع)"
TOPIC_NOT_SUPPORTED = f"{BULLET} قفل <b>{{what}}</b> يشمل المجموعة كلها، ما ينقفل لموضوع وحده 🌸"
TOPIC_LOCKED = "🧵🔒 انقفلت <b>{what}</b> بهذا الموضوع بس ⋅ {mode}"
TOPIC_UNLOCKED = "🧵🔓 انفتحت <b>{what}</b> بهذا الموضوع بس ✨"
TOPIC_NATIVE_WARN = ("⚠️ بس {what} ممنوعة من تيليجرام نفسه بكل المجموعة. حتى تنفتح هنا، "
                     "اكتب أول <code>قفل {what} بالمسح</code> (بالموضوع العام)")
TOPIC_TITLE = title("أَقْـفَـال الـمَـوْضُـوع", "🧵")
TOPIC_OPEN = "🔓 مفتوح هنا"
TOPIC_NONE = f"{BULLET} هذا الموضوع يتبع أقفال المجموعة 🌸 تگدر تكتب <code>قفل الصور هنا</code> أو <code>فتح الصور هنا</code>"
TOPIC_HINT = "💡 <i>الباقي يتبع أقفال المجموعة ⋅ <code>مسح اقفال الموضوع</code> يرجّعه مثل المجموعة</i>"
TOPIC_RESET = f"{BULLET} رجع الموضوع يتبع أقفال المجموعة ✨ (انشال <b>{{n}}</b>)"

# ── الروليت 🔫 ───────────────────────────────────────
RU_LOBBY = (
    "✦ <b>الروليت</b> 🔫\n\n"
    "『 اللاعبين ({n}/{max}) 』\n"
    "{players}\n\n"
    "━━━━━━━━━━━━━━\n"
    "🔫 اضغط «انضم» حتى تدخل ⋅ يحتاج {min} لاعبين على الأقل\n"
    "▶️ اللي فتحها (أو الأدمن) يبدي، وإذا ما بداها تبدي لحالها بعد دقيقتين"
)
RU_BTN_JOIN = "🔫 انضم ({n})"
RU_BTN_START = "▶️ ابدأ"
RU_RUNNING = f"{BULLET} اكو روليت شغّال هسه 🔫 انضم من الزر"
RU_CANCELLED = f"{BULLET} انلغى الروليت، محد انضم كفاية 🌸"
RU_OVER = "هذا الروليت خلص 🔫 افتح واحد جديد بـ «روليت»"
RU_ALREADY = "انت أصلاً داخل 😄"
RU_FULL = "الروليت امتلى 🌸"
RU_JOINED = "انضميت 🔫 حظ موفق"
RU_ONLY_STARTER = "بس اللي فتح الروليت أو الأدمن يگدر يبديه 🌸"
RU_NEED_MORE = "يحتاج {n} لاعبين على الأقل 🌸"
RU_STARTED = "🔫 <b>بدأ الروليت!</b> {n} لاعبين ⋅ آخر واحد يبقى يفوز 👑"
RU_BANG = (
    "💥 طاخ! {who} طلع من اللعبة ⋅ باقي <b>{left}</b>",
    "💥 {who} ما حالفه الحظ ⋅ باقي <b>{left}</b>",
    "🔫 الطلقة جات على {who} ⋅ باقي <b>{left}</b>",
    "💨 {who} وداعاً، نشوفك باللعبة الجاية ⋅ باقي <b>{left}</b>",
)
RU_WIN = title("الـفَـائِـز", "👑") + "\n{who} نجى من <b>{n}</b> لاعبين 🎉{prize}"
RU_PRIZE = "\n🎁 الجائزة: <b>+{n}</b> 🌸"

# ── حجرة ورقة مقص ✊ ─────────────────────────────────
RPS_VS_ZHOO = "✦ <b>حجرة ورقة مقص</b> ✊✋✌️\n\n{who} ضد زهو 🎀\nاختار من الأزرار 👇"
RPS_DUEL = "✦ <b>تحدي حجرة ورقة مقص</b> ⚔️\n\n{a} ضد {b}\nكل واحد يختار بالسر من الأزرار 🤫"
RPS_RESULT_ZHOO = "✦ <b>حجرة ورقة مقص</b>\n\n{who}: {you}\nزهو: {zhoo}\n━━━━━━━━━━━━━━\n{verdict}{prize}"
RPS_RESULT_DUEL = "✦ <b>تحدي حجرة ورقة مقص</b> ⚔️\n\n{a}: {ca}\n{b}: {cb}\n━━━━━━━━━━━━━━\n{verdict}"
RPS_YOU_WIN = "🎉 <b>فزت!</b>"
RPS_ZHOO_WIN = "😄 <b>زهو فازت</b> هالمرة"
RPS_DRAW = "🤝 <b>تعادل</b>"
RPS_DUEL_WIN = "🏆 الفائز: {who}{prize}"
RPS_PRIZE = " ⋅ <b>+{n}</b> 🌸"
RPS_NOT_YOURS = "هاي اللعبة مو إلك 🌸"
RPS_OVER = "هذا التحدي خلص 🌸"
RPS_ALREADY = "اخترت من قبل 🤫"
RPS_PICKED = "اخترت {choice} 🤫 ننتظر الثاني"

# ── اكس او ❌⭕ ──────────────────────────────────────
XO_TEXT = "✦ <b>اكس او</b> ❌⭕\n\n❌ {x}\n⭕ {o}\n━━━━━━━━━━━━━━\n{status}"
XO_ZHOO = "زهو 🎀"
XO_TURN = "الدور على {mark} {who}"
XO_DRAW = "🤝 <b>تعادل</b>"
XO_WIN = "🏆 الفائز: {who}{prize}"
XO_ZHOO_WINS = "😄 <b>زهو فازت</b>، جرب مرة ثانية"
XO_OVER = "هاي اللعبة خلصت 🌸"
XO_NOT_YOURS = "هاي اللعبة مو إلك 🌸"
XO_WAIT = "مو دورك، انتظر شوية ⏳"
XO_TAKEN = "هالمربع مأخوذ 🌸"

JOKE_TITLE = title("نُـكْـتَـة", "😂")

# ── ملاحظات المجموعة 📝 ─────────────────────────────
NOTE_HOW = (f"{BULLET} شلون تحفظ ملاحظة 🌸\n{BULLET} بالرد على أي رسالة: <code>حفظ ملاحظة القوانين</code>\n"
            f"{BULLET} أو بالنص: <code>حفظ ملاحظة الرابط https://t.me/...</code>\n"
            f"{BULLET} <i>الاسم كلمة وحدة (لحد 30 حرف)، والكل يطلبها بـ <code>#الاسم</code></i>")
NOTE_BAD = f"{BULLET} ما أحفظ هيج كلام 🌸"
NOTE_LIMIT = f"{BULLET} وصلتوا للحد الأعلى ({{n}} ملاحظة) 🌸 احذفوا شي قديم"
NOTE_SAVED = "📝 انحفظت الملاحظة ✅ تنطلب بـ <code>#{name}</code>"
NOTE_UPDATED = "📝 تحدّثت الملاحظة <code>#{name}</code> ✨"
NOTE_NOT_FOUND = f"{BULLET} ما لگيت ملاحظة بهذا الاسم 🌸 اكتب <code>الملاحظات</code> حتى تشوفها"
NOTE_DELETED = f"{BULLET} انحذفت الملاحظة ✨"
NOTES_EMPTY = f"{BULLET} ماكو ملاحظات بعد 🌸 الأدمن يحفظ بـ <code>حفظ ملاحظة الاسم</code>"
NOTES_LIST = "✦ <b>الملاحظات</b> 📝 <i>({n})</i>\n\n{items}\n\n━━━━━━━━━━━━━━\n💡 اكتب <code>#الاسم</code> حتى تطلع"
NOTES_CLEARED = f"{BULLET} انمسحت <b>{{n}}</b> ملاحظات 🧹"

# ── البلاغات 🚨 ─────────────────────────────────────
REPORT_HOW = f"{BULLET} اكتب <code>ابلاغ</code> بالرد على الرسالة المسيئة 🚨 (وتگدر تكتب السبب وياها)"
REPORT_INVALID = f"{BULLET} ما يصير تبلغ على هذا 🌸"
REPORT_SLOW = f"{BULLET} انتظر شوية قبل بلاغ ثاني 🌸"
REPORT_NO_REASON = "ما مكتوب"
REPORT_SENT = (
    "✦ <b>بلاغ للإدارة</b> 🚨\n\n"
    "👤 المُبلِّغ: {reporter}\n"
    "⚠️ على: {target}\n"
    "📝 السبب: {reason}\n"
    "🔗 <a href=\"{link}\">الرسالة</a>\n\n"
    "🛡 {tags}"
)
REPORT_BTN_DELETE = "🗑 حذف الرسالة"
REPORT_BTN_MUTE = "🔇 كتم ساعة"
REPORT_BTN_IGNORE = "✅ تجاهل"
REPORT_DONE_DELETE = "🗑 انحذفت الرسالة ⋅ بواسطة {who}"
REPORT_DONE_GONE = "🗑 الرسالة محذوفة من قبل ⋅ {who}"
REPORT_DONE_MUTE = "🔇 انمسحت الرسالة وانكتم صاحبها ساعة ⋅ بواسطة {who}"
REPORT_DONE_IGNORE = "✅ انتهى البلاغ بدون إجراء ⋅ {who}"
REPORT_MUTE_REASON = "بلاغ من الأعضاء"

# ── الوقت والتواريخ 🌍 ──────────────────────────────
CLOCK_CITY = "✦ <b>{city}</b> 🕰\n\n⏰ الساعة: <b>{time}</b>\n📅 {weekday} {day} {month}\n🧭 {diff}"
CLOCK_SAME = "نفس توقيت بغداد"
CLOCK_AHEAD = "قدام بغداد بـ {h} ساعة"
CLOCK_BEHIND = "ورا بغداد بـ {h} ساعة"
CLOCK_UNKNOWN = f"{BULLET} ما أعرف هالمدينة 🌸 جرب: لندن، دبي، اسطنبول، نيويورك، ديترويت، سيدني، طوكيو..."
CLOCK_NO_TZ = f"{BULLET} السيرفر ناقصه ملفات المناطق الزمنية 🌸 (حلها: تثبيت المكتبات من requirements.txt)"
CLOCK_WORLD = "✦ <b>الساعة بالعالم</b> 🌍\n\n{lines}\n\n━━━━━━━━━━━━━━\n💡 <code>الوقت في</code> + أي مدينة"
COUNTDOWN_HOW = f"{BULLET} اكتب التاريخ 🌸 مثال: <code>كم باقي على 1-1-2027</code> أو <code>كم باقي على 25-12</code>"
COUNTDOWN_LEFT = ("✦ <b>العد التنازلي</b> ⏳\n\n📅 {when}\n⏳ باقي <b>{days}</b> يوم\n"
                  "🗓 يعني {weeks} أسبوع و {rest} يوم")
COUNTDOWN_TODAY = "✦ <b>العد التنازلي</b> ⏳\n\n📅 {when}\n🎉 <b>اليوم!</b>"
COUNTDOWN_PAST = "✦ <b>العد التنازلي</b> ⏳\n\n📅 {when}\n⌛ صارله <b>{days}</b> يوم من فات"

# ── الأوسمة 🏅 ⋅ المقارنة ⚖️ ⋅ سجل الأسماء 🪪 ─────────
BADGES = (title("الأَوْسِـمَـة", "🏅") + "\n{who} ⋅ <b>{n}/{total}</b> وسام\n" + LINE + "\n{lines}\n" + LINE
          + "\n🥉 برونزي ⋅ 🥈 فضي ⋅ 🥇 ذهبي ⋅ 💎 ماسي")
BADGE_LINE = "{tier} {emoji} <b>{name}</b>\n   {bar} <code>{v}/{need}</code> {unit} ← {next}"
BADGE_MAX = "{tier} {emoji} <b>{name}</b> ⋅ وصل للقمة 👑 <code>{v}</code> {unit}"
COMPARE = title("الـمُـقَـارَنَـة", "⚖️") + "\n{a}  ⚔️  {b}\n" + LINE + "\n{lines}\n" + LINE + "\n{verdict}"
COMPARE_WIN = "🏆 الأقوى: {who} ⋅ <b>{a}</b> مقابل <b>{b}</b>"
COMPARE_DRAW = "🤝 تعادل ⋅ <b>{n}</b> لكل واحد"
COMPARE_SELF = "⚖️ رد على عضو ثاني حتى أقارنكم 🌸"
NAMES = title("سِـجِـلّ الأَسْـمَـاء", "🪪") + "\n{who} ⋅ <b>{n}</b>\n" + LINE + "\n{lines}"
NAMES_NONE = "🪪 ما عندي أسماء محفوظة لـ {who} بعد."

# ── تقييم الأخلاق 🌿 ⋅ ترتيبي العالمي 🌍 ─────────────────
MORAL_CARD = (title("الأَخْـلَاق", "🌿") + "\n{who}\n" + LINE
              + "\n{stars} <b>{score}</b>/5 <i>({n} تقييم بكل المجموعات)</i>\n{label}\n" + LINE
              + "\n{dist}\n" + LINE + "\n✨ أكثر صفاته: {traits}")
MORAL_CARD_EMPTY = title("الأَخْـلَاق", "🌿") + "\n{who}\n" + LINE + "\n☆☆☆☆☆ محد قيّم أخلاقه بعد 🌱"
MORAL_HINT = "👇 <i>اختار النجوم، وبعدها الصفة اللي تميّزه</i>"
MORAL_LABEL = ("👑 أخلاق عالية", "🌿 خلوق ومحترم", "🙂 أخلاقه زينة", "🌱 يحتاج شوية اهتمام")
MORAL_LABEL_NONE = "🌱 ماكو تقييم بعد"
MORAL_NO_TRAITS = "—"
MORAL_SELF = "🌿 ما ينفع تقيّم أخلاقك بنفسك 🌸"
MORAL_DONE = "انحفظ تقييمك {stars} 🌿"
MORAL_TRAIT_DONE = "انحفظت الصفة: {trait}"
MORAL_STARS_FIRST = "🌿 اختار النجوم أول، وبعدها الصفة."
MORAL_TOP = title("تُـوب الأَخْـلَاق", "🌿") + "\n" + LINE + "\n{lines}"
MORAL_TOP_EMPTY = "🌿 بعد ماكو أحد عنده {n} تقييمات أخلاق أو أكثر."
PROFILE_MORAL = f"{BULLET} الأخلاق 🌿: {{stars}} <b>{{score}}</b>/5 <i>({{n}})</i>\n"
GLOBAL_RANK = (title("تَـرْتِـيـبِـي الـعَـالَـمِـي", "🌍") + "\n{who}\n" + LINE + "\n{lines}\n" + LINE
               + "\n<i>🌍 الترتيب بين كل لاعبين زهو بكل المجموعات</i>")

# ── أدوات المطور للاقتصاد 💎 ─────────────────────────
DG_USAGE = (title("الإِعْـطَـاء", "💎") + "\n" + LINE + "\n"
            "بالرد أو باليوزر، وبعده الشي:\n"
            "▫️ <code>اعطاء 5000</code> ⋅ <code>اعطاء 50k</code>\n"
            "▫️ <code>اعطاء خاتم 3</code> ⋅ <code>اعطاء لامبورغيني</code>\n"
            "▫️ <code>اعطاء كوكب 2-1250</code>\n"
            "▫️ <code>اعطاء رماد العنقاء 5</code>\n"
            "▫️ <code>اعطاء سهم زهو 10</code>\n"
            "▫️ <code>اعطاء خبرة 500</code> ⋅ <code>اعطاء فوز 10</code>\n"
            "▫️ <code>اعطاء غرض W1S</code> ⋅ أي غرض أو غريبة برمزها\n"
            "▫️ لنفسك: <code>اعطيني 50000</code> ⋅ ولوحة بأزرار: <code>لوحة المطورة</code>\n"
            "▫️ تجمعهن بـ +: <code>اعطاء 10000 + خاتم 2 + خبرة 300</code>\n"
            "▫️ ونفس الشي بـ <code>خصم</code>")
DG_GIVEN = title("تَـمَّ الإِعْـطَـاء", "💎") + "\n{who}\n" + LINE + "\n{goods}\n" + LINE + "\n💵 كاشه هسه: <b>{cash}</b> 🌸"
DG_TAKEN = title("تَـمَّ الـخَـصْـم", "💎") + "\n{who}\n" + LINE + "\n{goods}\n" + LINE + "\n💵 كاشه هسه: <b>{cash}</b> 🌸"
DG_NOT_ENOUGH = "⚠️ ما عنده كفاية من {good} (عنده <b>{have}</b>)، فما تغيّر ولا شي."
DG_PLANET_TAKEN = "⚠️ هذا الكوكب إله صاحب. اخصميه منه أول، وبعدين اعطيه."
DG_PLANET_HIS = "🪐 هذا الكوكب أصلاً إله."
DG_PLANET_NOT_HIS = "⚠️ هذا الكوكب مو إله، فما تغيّر شي."
DG_BOT = "🤖 البوتات ما عندها حسابات."
DG_STATEMENT = title("كَـشْـف الـحِـسَـاب", "📒") + "\n{who} ⋅ <code>{id}</code>\n" + LINE + "\n{body}"
DG_ST_MONEY = "💵 الكاش: <b>{cash}</b> ⋅ 🏦 البنك: <b>{bank}</b>\n💎 الثروة كلها: <b>{worth}</b>"
DG_ST_STATS = "⭐ الخبرة: <b>{xp}</b> ⋅ 🏆 الفوز: <b>{wins}</b> ⋅ 🔥 السلسلة: <b>{streak}</b>"
DG_ST_TX = "📒 آخر الحركات:\n"
DG_SPLIT_USAGE = "🎉 اكتب المبلغ لكل شخص، مثل: <code>توزيع 1000</code>"
DG_SPLIT_NONE = "🎉 ماكو أحد متفاعل هالأسبوع بالمجموعة."
DG_SPLIT_DONE = (title("تَـوْزِيـع", "🎉") + "\n" + LINE
                 + "\nوصل <b>{amount}</b> 🌸 لـ <b>{n}</b> شخص من المتفاعلين هالأسبوع\n💰 المجموع: <b>{total}</b> 🌸")
DG_RESET_ASK = (title("تَـصْـفِـيـر حِـسَـاب", "⚠️") + "\n{who}\n" + LINE + "\n{body}\n" + LINE
                + "\n⚠️ راح ينمسح كل هذا وما يرجع. متأكدة؟")
DG_RESET_YES = "✅ اي، صفّري"
DG_RESET_NO = "↩️ لا، رجوع"
DG_RESET_DONE = "🧹 انصفّر حساب <code>{id}</code>."
DG_RESET_CANCELLED = "↩️ انلغى التصفير، وما تغيّر شي."
DG_ONLY_DEV = "هذا الزر للمطورة بس 💎"

# ── القمر 🌙 ──────────────────────────────────────────
MOON = (title("الـقَـمَـر الـيَـوْم", "🌙") + "\n" + LINE + "\n"
        "{emoji} <b>{name}</b> ⋅ {trend}\n"
        "💡 النور: <b>{pct}%</b>\n{bar}\n"
        "🗓 عمر القمر: <b>{age}</b> يوم\n" + LINE + "\n"
        "🌕 البدر الجاي: {full}\n"
        "🌑 المحاق الجاي: {new}\n" + LINE + "\n"
        "<i>⏰ بتوقيت بغداد، ومحسوب فلكياً</i>")
MOON_WHEN = "<b>{day}</b> <code>{date}</code> حوالي <code>{time}</code> ({rel})"
MOON_TODAY = "اليوم"
MOON_TOMORROW = "باچر"
MOON_IN_DAYS = "بعد {n} يوم"
MOON_WAXING = "يكبر 📈"
MOON_WANING = "يصغر 📉"


# ── دليل المجرات والكواكب 📚 ────────────────────────
SP_CAT_HEAD = (title("دَلِـيـل الـمَـجَـرَّات", "📚") + "\n"
               f"{BULLET} <b>{{galaxies}}</b> مجرة ⋅ <b>{{planets}}</b> كوكب 🪐\n"
               "📄 الصفحة <b>{page}</b> من <b>{pages}</b>\n" + LINE)
SP_CAT_LINE = "<b>{n}.</b> {emoji} <b>{name}</b> ⋅ {shape}\n      🪐 {count} ⋅ 💰 ×{mult}{sale}"
SP_CAT_SALE = " ⋅ 🔥 <b>-{off}%</b>"
SP_CAT_FOOT = LINE + "\n👇 <i>اضغط المجرة حتى تفتحها بصورتها وكواكبها</i>"
SP_G_SHAPE = f"{BULLET} الشكل: {{shape}} ⋅ الرقم: <b>{{num}}</b> من {{total}}"
SP_PG_HEAD = (title("كَـوَاكِـب {name}", "🪐") + "\n"
              "📄 الصفحة <b>{page}</b> من <b>{pages}</b> ⋅ الكواكب <b>{a}</b>–<b>{b}</b> من {count}\n" + LINE)
SP_PG_LINE = "<b>{n}.</b> {rarity} {kind} <b>{name}</b> <code>{code}</code>\n      {status}"
SP_PG_FREE = "🟢 {price} 🌸"
SP_PG_FREE_SALE = "🔥 {price} 🌸 <s>{old}</s>"
SP_PG_OWNED = "👤 مملوك"
SP_PG_LISTED = "🏷 معروض بـ {price} 🌸"
SP_PG_FOOT = LINE + "\n👇 <i>اضغط الكوكب حتى تشوف بطاقته وتشتريه</i>"
SP_BROWSE_BAD = (f"{BULLET} اكتب اسم المجرة أو رقمها 🌸\n"
                 "مثال: <code>كواكب مجرة 2</code> أو <code>كواكب مجرة بابل 5</code> (5 = رقم الصفحة)")
SP_TYPES_HEAD = (title("دَلِـيـل الـكَـوَاكِـب", "🪐") + "\n"
                 f"{BULLET} بالكون <b>{{planets}}</b> كوكب، من <b>{{types}}</b> نوع 👇\n" + LINE)
SP_TYPES_LINE = "<b>{n}.</b> {emoji} <b>{name}</b> ⋅ {d1}–{d2} ألف كم ⋅ {t1}~{t2}°م"
SP_TYPES_RARE = LINE + "\n<b>✨ الندرة:</b>"
SP_TYPES_RARE_LINE = "{emoji} {name} ⋅ {pct}% ⋅ {lo}–{hi} 🌸"
SP_TYPES_FOOT = LINE + "\n💡 <i>الأنواع ☣️ ⚙️ ⛈ 🌈 🌑 تلگاها بالمجرات الجديدة بس</i>"
SP_BTN_BROWSE = "🪐 تصفّح كواكب المجرة"
SP_BTN_AROUND = "🧭 الكواكب اللي حواليه"
SP_BTN_CATALOG = "📚 دليل المجرات"
SP_BTN_TYPES = "🪐 أنواع الكواكب"
SP_BTN_PREV_G = "◀️ المجرة السابقة"
SP_BTN_NEXT_G = "المجرة التالية ▶️"
SP_BTN_RANDOM_G = "🎲 مجرة عشوائية"
SP_BTN_RANDOM_PAGE = "🎲 صفحة عشوائية"
SP_BTN_PAGE = "📄 {page}/{pages}"

# ── الشمس اليوم ☀️ ───────────────────────────────────
SUN = (title("الشَّـمْـس الـيَـوْم", "☀️") + "\n"
       "{city} ⋅ <b>{day}</b> <code>{date}</code>\n" + LINE + "\n"
       "🌅 أول نور: <b>{dawn}</b>\n"
       "🌄 الشروق: <b>{sunrise}</b>\n"
       "🌞 الظهر الشمسي: <b>{noon}</b> ⋅ أعلى ارتفاع <b>{maxalt}°</b>\n"
       "🌇 الغروب: <b>{sunset}</b>\n"
       "🌆 آخر نور: <b>{dusk}</b>\n" + LINE + "\n"
       "⏳ طول النهار: <b>{length}</b> {change}\n"
       "{now}\n"
       "{next}")
SUN_ALWAYS_UP = "ما تغيب اليوم ☀️"
SUN_ALWAYS_DOWN = "ما تطلع اليوم 🌙"
SUN_NO_DUSK = "ما يصير ظلام كامل"
SUN_NO_LIGHT = "ما يطلع نور"
SUN_LONGER = "<i>(أطول من أمس بـ {m})</i>"
SUN_SHORTER = "<i>(أقصر من أمس بـ {m})</i>"
SUN_SAME = "<i>(نفس أمس تقريباً)</i>"
SUN_ABOVE = "☀️ الشمس هسه فوق الأفق بـ <b>{a}°</b>"
SUN_BELOW = "🌙 الشمس هسه تحت الأفق بـ <b>{a}°</b>"
SUN_NEXT_RISE = "⏰ الشروق الجاي بعد: <b>{left}</b>"
SUN_NEXT_SET = "⏰ الغروب بعد: <b>{left}</b>"
SUN_HM = "{h} و{m}"
HOURS_FORMS = ("ساعة", "ساعتين", "{n} ساعات", "{n} ساعة")
MINUTES_FORMS = ("دقيقة", "دقيقتين", "{n} دقايق", "{n} دقيقة")
SUN_UNKNOWN = (f"{BULLET} ما عندي هالمدينة 🌸 جرّب محافظة عراقية مثل <code>الشمس البصرة</code>، "
               "أو عاصمة مثل <code>الشمس لندن</code>")
SUN_NO_TZ = f"{BULLET} السيرفر ناقصه ملفات المناطق الزمنية 🌸 لازم تنصب مكتبة <code>tzdata</code>"

# ── المجموعة الشمسية 🪐 ──────────────────────────────
SOLAR_HEAD = (title("الـمَـجْـمُـوعَـة الـشَّـمْـسِـيَّـة", "☀️") + "\n"
              f"{BULLET} <b>8</b> كواكب تدور حول الشمس، من الأقرب للأبعد 👇\n" + LINE)
SOLAR_LINE = "<b>{n}.</b> {emoji} <b>{name}</b> ⋅ {d} كم ⋅ {dist} مليون كم من الشمس"
SOLAR_FOOT = LINE + "\n👇 <i>اضغط الكوكب حتى تشوف بطاقته</i>\n💡 <i>جرّب: <code>وزني بالكواكب 70</code> و <code>عمري بالكواكب 12-5-2000</code></i>"
SOLAR_CARD = ("{head}\n"
              f"{BULLET} <i>{{fact}}</i>\n" + LINE + "\n"
              "📏 القطر: <b>{d}</b> كم ⋅ {ratio}\n"
              "☀️ البعد عن الشمس: <b>{dist}</b> مليون كم\n"
              "🔄 طول اليوم: <b>{day}</b>\n"
              "🗓 طول السنة: <b>{year}</b>\n"
              "🌡 الحرارة: <b>{temp}</b>\n"
              "{weight}" + LINE + "\n"
              "📚 <i>الأرقام من وكالة ناسا</i>")
SOLAR_RATIO_BIG = "أكبر من الأرض <b>{x}</b> مرة"
SOLAR_RATIO_SMALL = "<b>{x}%</b> من قطر الأرض"
SOLAR_RATIO_EARTH = "هذا كوكبنا 💙"
SOLAR_WEIGHT = "⚖️ اللي وزنه 70 كغ بالأرض، يصير وزنه هناك مثل <b>{w}</b> كغ\n"
SOLAR_BTN_ALL = "☀️ المجموعة الشمسية"

# ── عمري ووزني بالكواكب 🪐 ────────────────────────────
PLANET_AGE = (title("عُـمْـرَك بِـالـكَـوَاكِـب", "🪐") + "\n"
              f"{BULLET} عشت <b>{{days}}</b> يوم أرضي 🌍\n" + LINE + "\n"
              "{lines}\n" + LINE + "\n"
              "🎂 أقرب عيد ميلاد كوكبي: على <b>{soon}</b> بعد <b>{left}</b> يوم")
PLANET_AGE_LINE = "{emoji} {name}: <b>{age}</b> سنة ⋅ عيده بعد <b>{left}</b> يوم"
PLANET_AGE_HOW = (f"{BULLET} اكتب تاريخ ميلادك 🌸 مثال: <code>عمري بالكواكب 12-5-2000</code>")
PLANET_AGE_FUTURE = f"{BULLET} هذا التاريخ ما صار بعد 😅"
PLANET_WEIGHT = (title("وَزْنَـك بِـالـفَـضَـاء", "⚖️") + "\n"
                 f"{BULLET} وزنك بالأرض: <b>{{w}}</b> كغ 🌍\n" + LINE + "\n"
                 "{lines}\n" + LINE + "\n"
                 "💡 <i>كتلتك نفسها ما تتغير، بس الجاذبية تختلف فيصير وزنك مثل هالأرقام</i>")
PLANET_WEIGHT_LINE = "{emoji} {name}: <b>{w}</b> كغ"
PLANET_WEIGHT_HOW = f"{BULLET} اكتب وزنك بالكيلو 🌸 مثال: <code>وزني بالكواكب 70</code>"

# ── تحويل الوحدات 📏 ─────────────────────────────────
UNITS_RESULT = "{emoji} <b>{a}</b> {ua} = <b>{b}</b> {ub}"
UNITS_MISMATCH = f"{BULLET} ما ينفع أحوّل من <b>{{a}}</b> لـ <b>{{b}}</b> 🌸 لأن نوعهم مختلف"
UNITS_HOW = (title("تَـحْـوِيـل الـوَحَـدَات", "📏") + "\n"
             f"{BULLET} اكتب الرقم والوحدة والوحدة اللي تريدها 👇\n"
             "<code>تحويل وحدات 5 كم ميل</code>\n"
             "<code>تحويل وحدات 70 كيلو باوند</code>\n"
             "<code>تحويل وحدات 100 فهرنهايت مئوية</code>\n" + LINE + "\n"
             "📏 الطول: متر، كم، سم، ملم، ميل، ميل بحري، قدم، إنش، ياردة\n"
             "⚖️ الوزن: كيلو، غرام، طن، باوند، أونصة، قيراط\n"
             "🧪 الحجم: لتر، مل، غالون، متر مكعب، برميل\n"
             "🗺 المساحة: متر مربع، دونم، هكتار، إيكر، كم2\n"
             "🚀 السرعة: كم/س، م/ث، ميل/س، عقدة\n"
             "🌡 الحرارة: مئوية، فهرنهايت، كلفن\n"
             "⏱ الوقت: ثانية، دقيقة، ساعة، يوم، أسبوع\n"
             "💾 البيانات: بايت، كيلوبايت، ميغا، غيغا، تيرا")
UNITS_NOTE_DUNAM = "\n💡 <i>الدونم العراقي = 2,500 متر مربع</i>"
UNITS_NOTE_DATA = "\n💡 <i>محسوبة على أساس 1024 (مثل ما يحسبها الموبايل والكمبيوتر)</i>"
UNITS_NOTE_GALLON = "\n💡 <i>الغالون الأمريكي = 3.785 لتر</i>"
SOLAR_TITLES = {"mercury": "عُـطَـارِد", "venus": "الـزُّهَـرَة", "earth": "الأَرْض", "mars": "الـمَـرِّيـخ",
                "jupiter": "الـمُـشْـتَـرِي", "saturn": "زُحَـل", "uranus": "أُورَانُـوس", "neptune": "نِـبْـتُـون"}
SUN_NO_DAY = "ما بيه نهار"

# ── التاريخ المفصل 📅 ─────────────────────────────────
DATE_FULL = (title("الـتَّـارِيـخ", "📅") + "\n"
             "<b>{weekday}</b> ⋅ <b>{day} {month} {year}</b> ⋅ <code>{iso}</code>\n" + LINE + "\n"
             "🔢 اليوم رقم <b>{doy}</b> من <b>{ydays}</b> ⋅ الأسبوع <b>{week}</b>\n"
             "⏳ باقي على السنة الجديدة: <b>{left}</b>\n"
             "📊 مضى من السنة: <b>{pct}%</b>\n{bar}\n"
             "{leap}")
DATE_LEAP = "🗓 سنة كبيسة (شباط 29 يوم)"
DATE_NOT_LEAP = "🗓 سنة بسيطة (شباط 28 يوم)"
DAYS_FORMS = ("يوم", "يومين", "{n} أيام", "{n} يوم")

# ── القبلة 🕋 ─────────────────────────────────────────
DIRECTIONS = ("الشمال", "الشمال الشرقي", "الشرق", "الجنوب الشرقي", "الجنوب", "الجنوب الغربي", "الغرب",
              "الشمال الغربي")
QIBLA = (title("اتِّـجَـاه الـقِـبْـلَـة", "🕋") + "\n"
         "{city}\n" + LINE + "\n"
         "🧭 الاتجاه: <b>{deg}°</b> من الشمال ⋅ نحو <b>{dir}</b>\n"
         "📏 المسافة لمكة المكرمة: <b>{km}</b> كم\n" + LINE + "\n"
         "💡 <i>الدرجة تنحسب من الشمال الحقيقي ويه عقارب الساعة. بوصلة الموبايل تأشر للشمال المغناطيسي، "
         "والفرق بالعراق كم درجة بس</i>")
QIBLA_IN_MECCA = f"{BULLET} انت بمكة المكرمة 🕋 القبلة هي الكعبة نفسها"
QIBLA_UNKNOWN = (f"{BULLET} ما عندي هالمدينة 🌸 جرّب محافظة عراقية مثل <code>القبلة البصرة</code>، "
                 "أو عاصمة مثل <code>القبلة لندن</code>")

# ── المسافة بين مدينتين 📏 ─────────────────────────────
DISTANCE = (title("الـمَـسَـافَـة", "📏") + "\n"
            "{a} ← {b}\n" + LINE + "\n"
            "📏 <b>{km}</b> كم ⋅ <b>{mi}</b> ميل\n"
            "🧭 الاتجاه من {a_name}: <b>{deg}°</b> نحو <b>{dir}</b>\n"
            "🕐 {tz}\n"
            "⚡ الضوء يقطعها بـ <b>{light}</b> ملّي ثانية\n" + LINE + "\n"
            "💡 <i>هذا أقصر خط على سطح الأرض (مثل طريق الطيارة)، مو طريق السيارات</i>")
DISTANCE_TZ_SAME = "نفس الوقت بالمدينتين"
DISTANCE_TZ_AHEAD = "{b} گدام {a} بـ {h}"
DISTANCE_TZ_BEHIND = "{b} ورا {a} بـ {h}"
DISTANCE_SAME = f"{BULLET} هذني نفس المدينة 😄"
DISTANCE_HOW = (f"{BULLET} اكتب مدينتين 🌸 مثال: <code>المسافة بين بغداد ولندن</code> "
                "أو <code>المسافة البصرة الموصل</code>")

# ── الأرقام الرومانية 🏛 ────────────────────────────────
ROMAN_TO = "🏛 <b>{n}</b> بالروماني = <code>{r}</code>"
ROMAN_FROM = "🏛 <code>{r}</code> = <b>{n}</b>"
ROMAN_HOW = (f"{BULLET} اكتب رقم من 1 لـ 3999، أو رقم روماني 🌸\n"
             "مثال: <code>روماني 2026</code> أو <code>روماني MMXXVI</code>")

# ── عني: يوزري واسمي والبايو والبرج ─────────────────────
WHO_USERNAME = f"{BULLET} يوزر {{who}}: <code>@{{username}}</code>"
WHO_NO_USERNAME = f"{BULLET} {{who}} ما عنده يوزر 🌸"
WHO_NAME = (f"{BULLET} اسم {{who}}:\n<code>{{name}}</code>\n"
            f"{BULLET} عدد الحروف: {{n}}")
WHO_BIO = title("الـبَـايُـو", "📝") + "\n" + LINE + "\n{who}\n\n{bio}"
WHO_NO_BIO = f"{BULLET} {{who}} ما كاتب بايو بحسابه 🌸"
WHO_BIO_HIDDEN = (f"{BULLET} ما گدرت أشوف بايو {{who}} 🌸\n"
                  f"{BULLET} يمكن مخفي بالخصوصية، أو بعده ما حاچاني بالخاص.")
DELETE_LINK = (title("حَـذْف الـحِـسَـاب", "🗑") + "\n" + LINE + "\n"
               f"{BULLET} رابط حذف حساب تيليجرام الرسمي:\nhttps://my.telegram.org/delete\n\n"
               f"{BULLET} تكتب رقمك، ويوصلك كود داخل تيليجرام.\n"
               f"⚠️ الحذف نهائي: تروح كل الرسائل والمجموعات والقنوات وما ترجع.\n"
               f"🤍 إذا تريد راحة بس، تگدر تطلع من الجهاز بدل الحذف.")
MEMBERS_COUNT = f"{BULLET} عدد أعضاء المجموعة: <b>{{n}}</b> 👥"
MEMBERS_COUNT_FAIL = f"{BULLET} ما گدرت أجيب العدد هسه، جرّب بعد شوية 🌸"
FUN_FRIEND = f"{BULLET} نسبة الصداقة بين {{a}} و {{b}}: <b>{{pct}}%</b> 🫶\n{BULLET} {{bar}}"
FUN_FRIEND_NEED = f"{BULLET} رد على رسالة الشخص حتى أحسب نسبة الصداقة 🫶"
ADVICE_TEXT = f"{BULLET} نصيحة زهو إلك {{who}}:\n\n{{advice}}"
HUG_TEXT = "{emoji} {a} حضن {b}"
ROSE_TEXT = "{emoji} {a} أهدى وردة لـ {b}"
HUG_NEED = f"{BULLET} رد على رسالة الشخص 🌸"
HUG_SELF = f"{BULLET} هاي إلك مني 🤍 {{emoji}}"
ZODIAC_TEXT = (title("الـبُـرْج", "✨") + "\n" + LINE + "\n"
               "{who}\n"
               f"{BULLET} البرج: <b>{{sign}}</b> {{symbol}}\n"
               f"{BULLET} من {{start}} لحد {{end}}\n"
               f"{BULLET} العنصر: {{element}} {{element_emoji}}")
ZODIAC_HOW = (f"{BULLET} اكتب يوم وشهر ميلادك، مثل: <code>برجي 12-5</code> 🌸\n"
              f"{BULLET} أو احفظ عيد ميلادك بـ <code>عيد ميلادي 12-5</code> وبعدها اكتب <code>برجي</code> بس.")

# ── المشنقة 🪢 ─────────────────────────────────────
HG_BOARD = (title("الـمِـشْـنَـقَـة", "🪢") + "\n" + LINE + "\n"
            f"{BULLET} الفئة: {{category}}\n\n"
            "<b>{word}</b>\n\n"
            f"{BULLET} أوراق الوردة: {{lives}}\n"
            f"{BULLET} حروف غلط: {{used}}\n"
            "{status}")
HG_RUNNING = f"{BULLET} اكو مشنقة شغالة هسه، كمّلوها أول 🪢"
HG_OVER = "هاي اللعبة خلصت 🌸"
HG_USED = "هذا الحرف انجرب 🌸"
HG_YES = "✅ صح!"
HG_NO = "❌ ماكو"
HG_WIN = ("\n🎉 الكلمة انكشفت! آخر حرف من {who}{prize}\n"
          f"{BULLET} أكثر من ساعد: {{helpers}}")
HG_LOSE = "\n🥀 وگعت كل أوراق الوردة! الكلمة طالعة فوگ 🌸"

# ── سباق الخيل 🏇 ──────────────────────────────────
RACE_LOBBY = (title("سِـبَـاق الـخَـيْـل", "🏇") + "\n" + LINE + "\n"
              "{bet}\n\n{horses}\n\n"
              f"{BULLET} اختار حصانك من الأزرار ⋅ اللاعبين: {{n}} (أقل شي {{min}})")
RACE_BET = f"{BULLET} الرهان: <b>{{bet}}</b> 🌸 لكل واحد، واللي يراهن على الفايز ياخذ الصندوق"
RACE_FREE = f"{BULLET} سباق مجاني للمتعة 🌸"
RACE_BTN_START = "🏁 ابدأ السباق"
RACE_BAD_BET = f"{BULLET} الرهان لازم رقم من 0 لـ {{max}} 🌸 مثال: <code>سباق 500</code>"
RACE_RUNNING = f"{BULLET} اكو سباق شغال هسه 🏇"
RACE_CANCELLED = f"{BULLET} السباق انلغى، ما اكتمل العدد 🌸"
RACE_NEED_CASH = "تحتاج {bet} 🌸 بمحفظتك حتى تدخل"
RACE_PICKED = "اخترت {horse} 🏇"
RACE_NO_CASH = f"{BULLET} {{who}} طلعوا من السباق لأن ما عندهم {{bet}} 🌸"
RACE_TRACK = title("الـسِّـبَـاق", "🏇") + "\n" + LINE + "\n<code>{track}</code>"
RACE_WIN = (title("الـفَـائِـز", "🏆") + "\n" + LINE + "\n"
            f"{BULLET} الحصان الفايز: <b>{{horse}}</b>\n"
            f"{BULLET} الرابحين: {{who}}\n{{prize}}")
RACE_SHARE = f"{BULLET} كل رابح أخذ <b>{{each}}</b> 🌸 من صندوق {{pot}}"
RACE_NONE = "محد راهن عليه"
RACE_NOBODY = (f"{BULLET} فاز <b>{{horse}}</b>، بس محد راهن عليه 🌸\n"
               f"{BULLET} رجعت الفلوس لكل واحد.")

# ── الوظائف 💼 ─────────────────────────────────────
JOBS_LIST = (title("الـوَظَـائِـف", "💼") + "\n" + LINE + "\n{jobs}\n\n"
             f"{BULLET} تختار بـ <code>وظيفة طبيب</code> ⋅ وتداوم بـ <code>اشتغل</code> كل ساعة\n"
             f"{BULLET} كل ما تداوم أكثر تنفتحلك وظايف أعلى، وراتبك يزيد 1% لكل 10 دوامات")
JOB_NEED = " ⋅ 🔒 تحتاج {n} دوام"
JOB_UNKNOWN = f"{BULLET} ما عرفت هاي الوظيفة 🌸 شوف <code>الوظائف</code>"
JOB_LOCKED = f"{BULLET} {{job}} تحتاج {{need}} دوام، وانت عندك {{works}} 🌸 داوم بوظيفة أبسط أول"
JOB_TAKEN = (f"{BULLET} مبروك {{who}} 🎉 صرت {{job}}\n"
             f"{BULLET} الراتب: {{lo}}–{{hi}} 🌸 ⋅ اكتب <code>اشتغل</code> كل ساعة")
WORK_NO_JOB = f"{BULLET} ما عندك وظيفة بعد 🌸 اختار وحدة من <code>الوظائف</code>"
WORK_WAIT = f"{BULLET} خلصت دوامك 🌸 الدوام الجاي بعد {{left}}"
WORK_DONE = (f"{BULLET} {{who}} داوم {{job}} 💼\n"
             f"{BULLET} الراتب: <b>+{{pay}}</b> 🌸 (زيادة الخبرة {{bonus}}%)\n"
             f"{BULLET} كاشك: {{cash}} 🌸 ⋅ الدوامات: {{works}}{{unlocked}}")
WORK_UNLOCKED = "\n🔓 انفتحتلك: {jobs}"
MY_JOB = (title("وَظِـيـفَـتِـي", "💼") + "\n" + LINE + "\n{who}\n"
          f"{BULLET} الوظيفة: {{job}}\n"
          f"{BULLET} الراتب: {{lo}}–{{hi}} 🌸 + {{bonus}}%\n"
          f"{BULLET} الدوامات: {{works}} ⋅ مجموع الرواتب: {{earned}} 🌸\n{{next}}")
MY_JOB_NEXT = f"{BULLET} الوظيفة الجاية: {{job}} بعد {{n}} دوام"
MY_JOB_TOP = f"{BULLET} وصلت لأعلى وظيفة 🚀"

SP_G_ADDRESS = f"{BULLET} 📍 العنوان الكوني: <code>{{addr}}</code>"

# ── الامتيازات: الخصم والتخطي ───────────────────────
PERK_SAVED = f"\n{BULLET} 💎 وفّرت {{saved}} 🌸 بخصم تقييمك ({{pct}}%)"
PERK_ACTIVE = f"\n{BULLET} 💎 خصم تقييمك ({{pct}}%) محسوب"
PERK_CARD = (title("امْـتِـيَـازَاتِـي", "💎") + "\n" + LINE + "\n{who}\n"
             f"{BULLET} تقييم أخلاقك: ⭐ {{avg}} ({{n}} تقييم)\n{{now}}\n\n"
             "『 الدرجات 』\n{tiers}\n\n"
             f"{BULLET} الخصم يشمل: الكواكب، السوق، الحماية، وتخطي الانتظار\n"
             f"{BULLET} خلي الناس تقيّمك بـ <code>قيم اخلاقه</code> 🌿")
PERK_NOW = f"{BULLET} درجتك: <b>{{name}}</b> ⋅ خصم <b>{{pct}}%</b> على مشترياتك"
PERK_NONE = f"{BULLET} بعدك ما وصلت لدرجة خصم 🌸"
PERK_TIER_ROW = "{mark} {name}: ⭐ {lo}+ ويه {need} تقييمات أو أكثر ⋅ خصم {pct}%"
SKIP_BTN = "⏩ تخطي الانتظار بـ {cost} 🌸"
SKIP_BTN_NAMED = "⏩ {what} ⋅ {cost} 🌸"
SKIP_ROW = f"{BULLET} {{what}}: باقي {{left}} ⋅ التخطي بـ <b>{{cost}}</b> 🌸"
SKIP_LIST = (title("تَـخَـطِّـي الانْـتِـظَـار", "⏩") + "\n" + LINE + "\n{rows}{disc}\n\n"
             f"{BULLET} اضغط الزر وتخلص فوراً")
SKIP_NOTHING = f"{BULLET} ما عندك أي انتظار هسه 🌸"
SKIP_HOW = (f"{BULLET} شنو تريد تتخطى؟ 🌸\n"
            "<code>تخطي الدوام</code> ⋅ <code>تخطي الكنز</code> ⋅ <code>تخطي البخشيش</code> ⋅ "
            "<code>تخطي العجلة</code> ⋅ <code>تخطي السفر</code>\n"
            f"{BULLET} أو <code>تخطي</code> لحالها حتى تشوف كل انتظاراتك")
SKIP_DONE = f"{BULLET} ⏩ {{who}} تخطى انتظار {{what}} بـ {{cost}} 🌸\n{BULLET} كاشك: {{cash}} 🌸"
SKIP_NONE = "ما عندك انتظار على {what} هسه 🌸"
SKIP_NOT_YOURS = "هذا الزر مو إلك 🌸"
SKIP_ALERT = "⏩ تم! دفعت {cost} 🌸"
SKIP_FUNDS = "تحتاج {cost} 🌸 وعندك {cash} 🌸"

# ── تخصيص البطاقة البنكية 💳 ─────────────────────────
CARD_ON = "✅ ظاهر"
CARD_OFF = "▫️ مخفي"
CARD_F_NAME = "الاسم"
CARD_F_USER = "اليوزر"
CARD_F_ID = "الايدي"
CARD_F_NUMBER = "رقم البطاقة"
CARD_FIELD_NAMES = {"name": "الاسم", "user": "اليوزر", "id": "الايدي", "number": "رقم البطاقة"}
CARD_PANEL = (
    title("تَـخْـصِـيـص الـبِـطَـاقَـة", "💳") + "\n"
    f"{LINE}\n"
    f"{BULLET} الاسم: {{name}}\n"
    f"{BULLET} اليوزر: {{user}}\n"
    f"{BULLET} الايدي: {{id}}\n"
    f"{BULLET} رقم البطاقة: {{number}}\n"
    f"{BULLET} النص: {{title}}\n"
    f"{LINE}\n"
    "👇 <i>اضغط أي زر حتى تشيله أو ترجعه، والصورة تتحدث بمكانها</i>\n"
    "✍️ <i>لنص على البطاقة:</i> <code>نص البطاقة ملكة زهو</code>"
)
CARD_TITLE_IS = "«<b>{t}</b>»"
CARD_TITLE_NONE = "▫️ ماكو"
CARD_BTN_STYLE = "🎨 تغيير شكل البطاقة"
CARD_BTN_DEL_TITLE = "🗑 حذف النص"
CARD_BTN_BACK = "↩️ رجوع"
CARD_SHOWN = "✅ رجع للبطاقة"
CARD_HIDDEN = "▫️ انشال من البطاقة"
CARD_NO_ACCOUNT = "ما عندك حساب بنكي 🌸 اكتب «انشاء حساب بنكي»"
CARD_DONE_HIDE = title("تَـمَّ", "✨") + f"\n{BULLET} شلت <b>{{what}}</b> من بطاقتك 🌸"
CARD_DONE_SHOW = title("تَـمَّ", "✨") + f"\n{BULLET} رجّعت <b>{{what}}</b> على بطاقتك 🌸"
CARD_ALREADY_HIDDEN = f"{BULLET} <b>{{what}}</b> أصلاً مو مكتوب على بطاقتك 🌸"
CARD_ALREADY_SHOWN = f"{BULLET} <b>{{what}}</b> أصلاً مكتوب على بطاقتك 🌸"
CARD_HINT = "💡 <i>لكل الخيارات بالأزرار:</i> <code>تخصيص البطاقة</code>"
CARD_CUSTOM_TIP = "\n\n💡 <i>تريد تغيّر شنو ينكتب على الصورة؟</i> <code>تخصيص البطاقة</code>"
CARD_NUMBER_HIDDEN = "🔒 •••• •••• •••• ••••"
CARD_TITLE_USAGE = (f"{BULLET} اكتب النص بعد الأمر 🌸 مثال: <code>نص البطاقة ملكة زهو</code>\n"
                    f"{BULLET} أطول شي <b>{{max}}</b> حرف")
CARD_TITLE_LONG = f"{BULLET} النص طويل 🌸 أطول شي <b>{{max}}</b> حرف"
CARD_TITLE_BAD = f"{BULLET} ما أگدر أكتب هذا النص على البطاقة 🌸 بدون روابط أو يوزرات أو كلام مو حلو"
CARD_TITLE_CHARS = f"{BULLET} اكتب النص بالعربي أو الإنگليزي أو بالأرقام 🌸"
CARD_TITLE_SET = title("تَـمَّ", "✨") + f"\n{BULLET} انكتب النص على بطاقتك 🌸"
CARD_TITLE_DELETED = title("تَـمَّ", "✨") + f"\n{BULLET} انمسح النص من بطاقتك 🌸"
CARD_TITLE_DELETED_SHORT = "🗑 انمسح النص"
CARD_NO_TITLE = f"{BULLET} ماكو نص على بطاقتك 🌸 تگدر تكتب واحد: <code>نص البطاقة ملكة زهو</code>"

# ── صور التفاعل 🖼 ──────────────────────────────────
WELCOME_IMG_ON = f"{BULLET} صار الترحيب ينرسل ويه <b>صورة</b> باسم العضو الجديد 🌸"
WELCOME_IMG_OFF = f"{BULLET} الترحيب رجع <b>كلام بس</b> بدون صورة 🌸"
PODIUM_HEAD = "الأكثر تفاعلا"
PODIUM_MSGS = "{n} رسالة"
LEVEL_IMG_LEFT = "باقي {left} للمستوى {next}"
LEVEL_IMG_LABEL = "المستوى"
WELCOME_IMG_HI = "أهلا وسهلا"
WELCOME_IMG_NEW = "عضو جديد"

# ── حذف الترحيب بعد ما يشوفه صاحبه 👀 ───────────────
WSEEN_BTN = "🌸 شكراً زهو"
WSEEN_NOT_YOURS = "هذا الترحيب مو إلك 🌸"
WSEEN_THANKS = "العفو، نورت 🤍 الترحيب ينحذف بعد {n} ثانية"
WSEEN_ON = (title("حَـذْف الـتَّـرْحِـيـب", "👀") + f"\n{LINE}\n"
            f"{BULLET} الترحيب يبقى لحد ما يشوفه صاحبه، وبعدها ينحذف بـ <b>{{n}}</b> ثانية\n"
            f"{BULLET} زهو تعرف إنه شافه لما يكتب أي شي، أو يضغط «🌸 شكراً زهو» تحت ترحيبه")
WSEEN_OFF = f"{BULLET} الترحيب صار يبقى وما ينحذف 🌸"
WSEEN_THANKS_NOW = "العفو، نورت 🤍"
WSEEN_ON_NOW = (title("حَـذْف الـتَّـرْحِـيـب فَـوْراً", "⚡") + f"\n{LINE}\n"
                f"{BULLET} الترحيب يبقى لحد ما صاحبه يكتب أول رسالة، وبنفس اللحظة <b>ينحذف</b>\n"
                f"{BULLET} أو يضغط «🌸 شكراً زهو» تحت ترحيبه")
PIC_STAR = "نجوم اليوم"
PIC_XP = "{n} خبرة"
PIC_RICH = "الأغنى"
PIC_MORALS = "أحسن أخلاق"
PIC_ALL_GROUPS = "بكل المجموعات"
PIC_BOARDS = {"all": "ترتيب المستويات", "week": "نجوم الأسبوع", "month": "نجوم الشهر", "wins": "أبطال الألعاب"}
PIC_CONGRATS = "مبروك الترقية"
PIC_G_MEMBERS = "الأعضاء"
PIC_G_ADMINS = "المشرفين"
PIC_G_MESSAGES = "الرسائل"
PIC_G_ACTIVE = "المتفاعلين"
PIC_G_LOCKS = "الأقفال"
PIC_G_GUARD = "الحماية"

# ── إصلاح القيود العالقة ─────────────────────────────
FIX_SCANNING = f"{BULLET} دا أفحص الأعضاء عن القيود العالقة ⏳"
FIX_DONE = (
    title("إِصْـلَاح الـقُـيُـود", "🔧") + f"\n{LINE}\n"
    f"{BULLET} فحصت: <b>{{checked}}</b> عضو\n"
    f"{BULLET} انفكت القيود العالقة عن: <b>{{n}}</b>\n"
    "<i>المكتومين والمقيدين بعقوبة ما انلمسوا 🌸</i>"
)
LOCK_SYNC_OK = f"{BULLET} صلاحيات تيليجرام مطابقة لأقفال زهو بالضبط ✅"
LOCK_SYNC_DONE = (title("مُـزَامَـنَـة الأَقْـفَـال", "🔄") + f"\n{LINE}\n"
                  "صحّحت هالصلاحيات حتى تطابق أقفال زهو:\n{items}\n"
                  f"{LINE}\n<i>💡 إذا أعضاء معينين بقوا ممنوعين:</i> <code>اصلاح القيود</code>")
PERM_FIELD_NAMES = {
    "can_edit_tag": "🏷 تعديل الوسم",
    "can_send_messages": "💬 الكتابة", "can_send_photos": "🖼 الصور", "can_send_videos": "🎬 الفيديو",
    "can_send_video_notes": "🎬 الفيديو", "can_send_voice_notes": "🎙 البصمات", "can_send_audios": "🎵 الصوتيات",
    "can_send_documents": "📁 الملفات", "can_send_polls": "📊 الاستفتاءات",
    "can_send_other_messages": "🎭 الملصقات والمتحركات", "can_add_web_page_previews": "🔗 معاينة الروابط",
    "can_react_to_messages": "❤️ الرياكت",
}

# ── متجر الأبعاد والأغراض 🧙 ─────────────────────────
IT_SHOP_TITLE = "متجر التاجر بين الأبعاد"
IT_SHOP_HEAD = title("مَـتْـجَـر الـتَّـاجِـر", "🧙")
IT_SHOP_PLACE = f"{BULLET} المكان: <b>{{place}}</b>"
IT_SHOP_VIEW = f"{BULLET} القسم: <b>{{view}}</b>"
IT_SHOP_TIMER = "⏳ يتجدد المتجر بعد: <b>{left}</b>"
IT_SHOP_LINE = "{n}. {icon} {name} ⋅ <b>{price}</b> 🌸"
IT_SHOP_SIG = "⭐ كنوز الكوكب: ما تنباع بأي مكان ثاني"
IT_SHOP_AWAY = "🚀 هذا التاجر ب{dim}. تگدر تتفرج، بس حتى تشتري لازم تسافر له"
IT_SHOP_OWNER = "👑 صاحب الكوكب: {who} ⋅ ياخذ 5% من كل بيعة، وإله خصم 10% بمتجر كوكبه"
IT_SHOP_TIP = "💡 اضغط رقم الغرض حتى تشوف تفاصيله وتشتريه"
IT_VIEW_ALL = "✨ الواجهة"
IT_DIM_BAD = f"{BULLET} ما لگيت هذا البعد 🌸 الأبعاد: {{names}}"
IT_PLANET_BAD = f"{BULLET} اكتب رمز الكوكب رجاءً 🌸 مثال: <code>متجر الكوكب 2-1250</code>"
IT_TRAVELLING = "🚀 انت بالطريق لـ {dest}، فهذا متجر البعد اللي رايح له"
IT_MERCHANT_LINES = (
    "أهلاً بالمسافر 🌌 عندي بضاعة من عوالم ما تنتهي",
    "بضاعتي ما تلگاها بأي مكان ثاني، اختار براحتك",
    "الأسعار هنا ثابتة، بس البضاعة تتبدل كل 6 ساعات",
    "كل غرض هنا إله قصة، وانت ممكن تكون فصلها الجاي",
)

IT_CARD_RARITY = "{icon} <b>{rarity}</b> ⋅ {cat}"
IT_CARD_EFFECT = "✨ التأثير: <b>{effect}</b>"
IT_CARD_POWER = "💪 القوة: <b>{power}</b>"
IT_CARD_ORIGIN = "🌍 المصدر: {origin}"
IT_CARD_PRICE = "💰 السعر: <b>{price}</b> 🌸"
IT_CARD_PRICE_OFF = "💰 السعر: <s>{old}</s> ← <b>{price}</b> 🌸 (خصم {pct}%)"
IT_CARD_SELL = "💸 يرجع بالبيع: <b>{sell}</b> 🌸"
IT_CARD_CODE = "🔖 الرمز: <code>{code}</code>"
IT_CARD_HAVE = "🎒 عندك منه: <b>{n}</b>"
IT_CARD_BOUGHT = "✅ اشتريته من هالدفعة"
IT_BAD_CODE = f"{BULLET} ما لگيت هذا الغرض 🌸 الرمز يبدي بـ Z أو X، مثل <code>غرض Z1A2B3C</code>"

IT_BTN_BUY = "🛒 شراء بـ {price} 🌸"
IT_BTN_BACK = "↩️ رجوع للمتجر"
IT_BTN_BAG = "🎒 حقيبتي"
IT_BTN_GIFT = "🎁 هدية التاجر"
IT_BTN_PLANET = "🪐 بطاقة الكوكب"
IT_BTN_SHOP = "🧙 متجر التاجر"
IT_BTN_PLANET_SHOP = "🛒 متجر الكوكب"
IT_BTN_SELL1 = "💸 بيع 1 بـ {price}"
IT_BTN_SELL_ALL = "💸 بيع الكل ({n})"
IT_BTN_OPEN = "🎁 افتح الصندوق"
IT_BTN_BAG_BACK = "↩️ رجوع للحقيبة"
IT_BTN_PREV = "◀️ السابق"
IT_BTN_NEXT = "التالي ▶️"

IT_A_BOUGHT = "✅ اشتريت {name} بـ {price} 🌸"
IT_A_FUNDS = "رصيدك ما يكفي 🌸 تحتاج {price} وعندك {have}"
IT_A_ONCE = "اشتريت هذا الغرض من هالدفعة 🌸 ينتظرك بالتجديد الجاي"
IT_A_STALE = "المتجر تجدد ⏳ افتحه من جديد"
IT_A_AWAY = "هذا التاجر ب{dim} 🚀 سافر له أول حتى تشتري"
IT_A_ROAD = "انت بالطريق 🚀 انتظر لحد ما توصل"
IT_A_FULL = "حقيبتك مليانة 🎒 بيع شي أول"
IT_A_SOLD = "💸 بعت {n} من {name} بـ {total} 🌸"
IT_A_NONE = "ما عندك هذا الغرض 🌸"
IT_A_NOT_YOURS = "هاي مو حقيبتك 🌸"
IT_BOUGHT_NOTE = "✅ اشتريت <b>{name}</b> بـ <b>{price}</b> 🌸 ⋅ رصيدك هسه <b>{cash}</b> 🌸"

IT_BAG_HEAD = title("الـحَـقِـيـبَـة", "🎒")
IT_BAG_WHO = f"{BULLET} {{who}}"
IT_BAG_STATS = "📦 الأغراض: <b>{kinds}</b> نوع ⋅ <b>{count}</b> قطعة\n💪 القوة: <b>{power}</b>\n💸 قيمتها بالبيع: <b>{value}</b> 🌸"
IT_BAG_LINE = "{n}. {icon} {name} ×{qty}"
IT_BAG_EMPTY = f"{BULLET} {{who}} حقيبته فارغة 🎒 اكتب <code>متجر الابعاد</code> وشوف شنو يبيع التاجر"
IT_BAG_PAGE = "📄 صفحة {page} من {pages}"
IT_BAG_TIP = "💡 اضغط رقم الغرض حتى تبيعه أو تفتحه"
IT_BAG_TITLE = "حقيبة {name}"
IT_BAG_BADGE = "الكمية {qty}"

IT_SELL_BAD = f"{BULLET} اكتب رمز الغرض والعدد رجاءً 🌸 مثال: <code>بيع غرض Z1A2B3C 2</code>"
IT_SOLD = "💸 بعت <b>{n}</b> من <b>{name}</b> بـ <b>{total}</b> 🌸 ⋅ رصيدك هسه <b>{cash}</b> 🌸"
IT_NOT_OWNED = f"{BULLET} ما عندك من هذا الغرض غير <b>{{have}}</b> 🌸"
IT_GIFT_BAD = f"{BULLET} رد على الشخص واكتب رمز الغرض 🌸 مثال: <code>اهداء غرض Z1A2B3C</code>"
IT_GIFT_SELF = f"{BULLET} ما تگدر تهدي نفسك 🌸"
IT_GIFT_BOT = f"{BULLET} البوتات ما عدها حقيبة 🌸"
IT_GIFT_DONE = "🎁 {giver} أهدى <b>{n}</b> من <b>{name}</b> لـ {target} 🤍"
IT_GIFT_FULL = f"{BULLET} حقيبة {{target}} مليانة 🎒"

IT_OPEN_BAD = f"{BULLET} اكتب رمز الصندوق رجاءً 🌸 مثال: <code>فتح صندوق Z1A2B3C</code>"
IT_OPEN_NOT_CHEST = f"{BULLET} هذا الغرض مو صندوق 🌸"
IT_OPENED = "🎁 {who} فتح <b>{chest}</b> وطلعله:\n{icon} <b>{name}</b> ({rarity})"
IT_OPENED_UP = "✨ حظك حلو! طلع أندر من الصندوق نفسه"

IT_DAILY_GOT = "🎁 التاجر أهدى {who}:\n{icon} <b>{name}</b> ({rarity})\n💸 يسوى بالبيع: <b>{sell}</b> 🌸"
IT_DAILY_WAIT = f"{BULLET} أخذت هدية التاجر اليوم 🌸 ترجع بعد <b>{{left}}</b>"

IT_POWER = (
    title("الـقُـوَّة", "💪") + "\n"
    f"{BULLET} {{who}}\n"
    f"{LINE}\n"
    "💪 القوة: <b>{power}</b>\n"
    "🏅 الترتيب: <b>#{pos}</b> من {total}\n"
    "{best}"
)
IT_POWER_BEST = "⭐ أقوى أغراضه:"
IT_POWER_NONE = "🎒 ما عنده أغراض بعد، والقوة تجي من الأغراض"
IT_TOP_HEAD = title("أَقْـوَى الـمُـسَـافِـرِيـن", "💪")
IT_TOP_LINE = "{medal} {name} ⋅ 💪 <b>{power}</b>"
IT_TOP_EMPTY = f"{BULLET} محد عنده أغراض بعد 🌸"
IT_TOP_PIC = "أقوى المسافرين"
IT_TOP_SUB = "بكل المجموعات"

IT_GUIDE = (
    title("دَلِـيـل الأَغْـرَاض", "📚") + "\n"
    f"{LINE}\n"
    "🧿 كل غرض إله اسم ووصف وصورة وقوة وسعر\n"
    "🔢 عدد الأغراض المختلفة: أكثر من <b>{variety}</b>\n"
    "🪐 وكل كوكب من الـ <b>{planets}</b> إله 3 كنوز باسمه\n"
    f"{LINE}\n"
    "『 الندرة 』\n{rarities}\n"
    f"{LINE}\n"
    "『 الأقسام 』\n{cats}\n"
    f"{LINE}\n"
    "『 وين تلگاها 』\n"
    "🧙 <code>متجر الابعاد</code>: تاجر البعد اللي انت بيه، وكل بعد إله بضاعته\n"
    "🛒 <code>متجر الكوكب 2-1250</code>: كل كوكب إله متجر وكنوز خاصة\n"
    "🎁 <code>هدية التاجر</code>: غرض مجاني كل يوم\n"
    "⏳ كل المتاجر تتجدد كل 6 ساعات"
)
IT_GUIDE_RARITY = "{icon} {name} ⋅ من {lo} لـ {hi} 🌸"
IT_GUIDE_ODD = "🌀 والغرائب: <b>{n}</b> شي غريب ما موجود بأي مكان ثاني ⋅ اكتب <code>غرائب</code>"
IT_GUIDE_CAT = "{emoji} {name}: {types}"

# ── البيع: فوري أو بسعر أعلى ⏳ ─────────────────────
IT_SELL_HEAD = "『 البيع 』"
IT_SELL_NOW_LINE = "⚡ فوري: <b>{price}</b> 🌸"
IT_SELL_WAIT_LINE = "⏳ بعد {mins} دقايق: <b>{price}</b> 🌸"
IT_SELL_SLOW_LINE = "🐢 بعد {mins} دقيقة: <b>{price}</b> 🌸 (وأحياناً زبون كريم يزيد {bonus}%)"
IT_BTN_SELL_NOW = "⚡ بيع فوري ⋅ {price}"
IT_BTN_SELL_WAIT = "⏳ {mins} دقايق ⋅ {price}"
IT_BTN_SELL_SLOW = "🐢 {mins} دقيقة ⋅ {price}"
IT_BTN_SELL_ALL_NOW = "⚡ بيع الكل فوري ({n}) ⋅ {price}"
IT_A_LISTED = "⏳ عرضت {name} عند التاجر ⋅ توصلك {total} 🌸 بعد {left}"
IT_A_PENDING_FULL = "عندك {n} مبيعات بالانتظار 🌸 انتظر لحد ما وحدة تخلص"
IT_LISTED = ("⏳ عرضت <b>{n}</b> من <b>{name}</b> عند التاجر\n"
             "💰 توصلك <b>{total}</b> 🌸 بعد <b>{left}</b>\n"
             "💡 تگدر تلغيها قبل ما تخلص من <code>مبيعاتي</code>")
IT_SALE_DONE = "💸 {who} انباع غرضك <b>{name}</b> ×{n} ووصلك <b>{total}</b> 🌸"
IT_SALE_BONUS = "🤝 زبون كريم زادك <b>{bonus}</b> 🌸"
IT_SALES_HEAD = title("الـمَـبِـيـعَـات", "⏳")
IT_SALES_LINE = "{n}. {icon} {name} ×{qty} ⋅ <b>{total}</b> 🌸 ⋅ باقي {left}"
IT_SALES_EMPTY = f"{BULLET} {{who}} ما عنده مبيعات بالانتظار 🌸"
IT_SALES_TOTAL = "💰 المجموع اللي راح يوصل: <b>{total}</b> 🌸"
IT_SALES_TIP = "💡 الإلغاء يرجّع الغرض لحقيبتك"
IT_BTN_SALES = "⏳ مبيعاتي ({n})"
IT_BTN_SALE_CANCEL = "↩️ الغاء {n}"
IT_A_SALE_CANCELLED = "↩️ انلغى البيع ورجع الغرض لحقيبتك"
IT_A_SALE_GONE = "هاي البيعة خلصت أو انلغت 🌸"
IT_BAG_PENDING = "⏳ مبيعات بالانتظار: <b>{n}</b> ⋅ توصلك <b>{total}</b> 🌸"
IT_BTN_ALL = "✨ الكل"
IT_BTN_QUICK = "🧹 بيع كل الشائع فوري"
IT_QUICK_ASK = "🧹 راح تبيع كل الأغراض الشائعة (<b>{n}</b> قطعة) فوري بـ <b>{total}</b> 🌸\nمتأكد؟"
IT_BTN_YES = "✅ اي، بيع"
IT_BTN_NO = "↩️ لا"
IT_QUICK_DONE = "🧹 بعت <b>{n}</b> قطعة شائعة بـ <b>{total}</b> 🌸"
IT_QUICK_NONE = "ماكو أغراض شائعة بالحقيبة 🌸"
IT_SELL_BAD2 = (f"{BULLET} اكتب رمز الغرض رجاءً 🌸 أمثلة:\n"
                "<code>بيع غرض Z1A2B3C</code> ⚡ فوري\n"
                "<code>بيع غرض Z1A2B3C 2 بتأني</code> ⏳ بعد 10 دقايق\n"
                "<code>بيع غرض Z1A2B3C الكل بصبر</code> 🐢 بعد 30 دقيقة")


# ── الغرائب 🌀 ──────────────────────────────────────
ODD_TAB = "🌀 غرائب"
ODD_HEAD = (
    title("الـغَـرَائِـب", "🌀") + "\n"
    f"{LINE}\n"
    "أشياء ما إلها وجود بأي مكان ثاني: قنينة بيها عاصفة نايمة، وساعة تمشي للوراء، وبذرة تطلع شجرتها مبارح 🌙\n"
    "🔢 عدد الغرائب بكل الكون: <b>{total}</b>\n"
    f"{LINE}\n"
    "『 وين تلگاها 』\n"
    "🌀 <b>الأبعاد</b>: كل بعد إله 8 غرائب بقصصها ⋅ تبويب «🌀 غرائب» بـ <code>متجر الابعاد</code>\n"
    "🌌 <b>المجرات</b>: كل مجرة إلها 8 غرائب ما تتكرر بغيرها ⋅ <code>غرائب مجرة 1</code>\n"
    "🪐 <b>الكواكب</b>: كل كوكب إله غريبتين من طبيعته ⋅ تبويب «🌀 غرائب» بـ <code>متجر الكوكب 2-1250</code>\n"
    "🛒 غرائب المجرة تنباع بمتاجر كواكبها، كل متجر يعرض 4 منها وتتبدل كل 6 ساعات\n"
    f"{LINE}\n"
    "『 الأبعاد وغرائبها 』\n{dims}\n"
    f"{LINE}\n"
    "🎒 غرائبك: <b>{mine}</b> ⋅ المجرات اللي كملت غرائبها: <b>{full}</b>"
)
ODD_DIM_LINE = "{label}: {names}"
ODD_G_HEAD = title("غَـرَائِـب مَـجَـرَّة", "🌀") + " {emoji} <b>{name}</b>"
ODD_G_LINE = "{n}. {mark} {icon} {name} ⋅ <b>{price}</b> 🌸"
ODD_G_PROGRESS = "🎒 جمعت <b>{have}</b> من <b>{total}</b>\n{bar}"
ODD_G_FULL = "🏆 كملت كل غرائب هاي المجرة! انت من جامعي غرائب {name} 👑"
ODD_G_WHERE = "🛒 تنباع بمتاجر كواكب المجرة (كل متجر يعرض 4 وتتبدل كل 6 ساعات) ⋅ مثال: <code>متجر الكوكب {code}</code>"
ODD_G_TIP = "💡 اضغط رقم الغريبة حتى تشوف صورتها وقصتها"
ODD_G_PIC = "غرائب مجرة {name}"
ODD_G_SUB = "جمعت {have} من {total}"
ODD_G_FOOT = "ZHOO ⋅ غرائب الكون"
ODD_G_BAD = f"{BULLET} ما لگيت هاي المجرة 🌸 مثال: <code>غرائب مجرة 1</code> أو <code>غرائب مجرة بابل</code>"
ODD_OWNED = "✅ عندك"
ODD_BTN_GALAXY = "🌀 غرائب المجرة"
ODD_BTN_PREV = "◀️ المجرة السابقة"
ODD_BTN_NEXT = "المجرة التالية ▶️"
ODD_BTN_BACK_G = "🌌 بطاقة المجرة"
ODD_BTN_DIM = "{emoji} {name}"
ODD_BTN_FIRST = "🌌 غرائب درب التبانة"


# ── تنبيهات الإدارة 🚪 ──────────────────────────────
SW_LEFT = "↢ هنالك {who} غادر قروبك 🚪"
SW_KICKED = "↢ هنالك {who} انطرد من قروبك 👢"
SW_DEMOTED = "↢ هنالك مشرف انشال إشرافه من تيليجرام ⚠️"
SW_PROMOTED = "↢ هنالك مشرف جديد انرفع من تيليجرام 🛡"
SW_NAME = "↢ اسمه ↢ {v}"
SW_ID = "↢ ايديه ↢ <code>{v}</code>"
SW_USER = "↢ يوزره ↢ @{v}"
SW_RANK = "↢ رتبته ↢ {v}"
SW_BY = "↢ بواسطة ↢ {v}"
SW_GROUP = "↢ بقروبك ↤ 『{v}』"
SW_TIME = "↢ الوقت ↢ {v}"
SW_NO_DM = "\n<i>💡 ما گدرت أوصل لخاص المالكين، فخليت التنبيه هنا. افتحوا خاص زهو حتى يوصلكم بالخاص.</i>"
SW_TG_ADMIN = "🛡 مشرف بتيليجرام"
SW_RANK_WORD = {10: "مميز", 20: "أدمن", 30: "مشرف", 40: "مدير", 50: "منشئ", 60: "مالك", 65: "مالك أساسي",
                70: "صاحب المجموعة", 100: "مطور"}
SW_TOGGLED = {
    True: f"{BULLET} تم تفعيل تنبيهات الإدارة 🚪\nإذا غادر أو انطرد صاحب رتبة، أو تغيّر مشرف من تيليجرام، يوصل للمالكين بالخاص.",
    False: f"{BULLET} تم تعطيل تنبيهات الإدارة 🔕",
}


# ── لوحة المطورة 💎 ──────────────────────────────────
DG_SELF_USAGE = (title("اِعْـطَـاء نَـفْـسِـك", "💎") + "\n" + LINE + "\n"
                 "▫️ <code>اعطيني 50000</code> ⋅ <code>اعطيني 1m</code>\n"
                 "▫️ <code>اعطيني لامبورغيني</code> ⋅ <code>اعطيني كوكب 2-1250</code>\n"
                 "▫️ <code>اعطيني غرض W1S</code> ⋅ <code>اعطيني خبرة 5000</code>\n"
                 "▫️ تجمعهن بـ +: <code>اعطيني 100000 + خبرة 500 + فوز 5</code>\n"
                 "▫️ وبالأزرار: <code>لوحة المطورة</code>")
DG_BAG_FULL = "🎒 الحقيبة مليانة أو العدد تجاوز الحد، فما تغيّر شي."
DG_PANEL = (title("لَـوْحَـة الـمُـطَـوِّرَة", "💎") + "\n{who}\n" + LINE + "\n"
            "💵 الكاش: <b>{cash}</b> 🌸\n"
            "🏦 البنك: <b>{bank}</b> 🌸\n"
            "💎 الثروة كلها: <b>{worth}</b> 🌸\n"
            "⭐ الخبرة: <b>{xp}</b> ⋅ 🏆 الفوز: <b>{wins}</b>\n"
            "🪐 الكواكب: <b>{planets}</b> ⋅ 🎒 أنواع الأغراض: <b>{items}</b>\n"
            + LINE + "\n👇 اضغطي وينشحن حسابج فوراً")
DG_PANEL_GOT = "✅ وصلج:\n{goods}"
DG_PANEL_NO_PLANET = "🪐 ما لگيت كوكب أسطوري حر هسه، جربي مرة ثانية."
DG_BTN_XP = "⭐ +5000 خبرة"
DG_BTN_WINS = "🏆 +10 فوز"
DG_BTN_ITEM = "🎁 غرض أسطوري"
DG_BTN_ODD = "🌀 غريبة خالدة"
DG_BTN_PLANET = "🪐 كوكب أسطوري"
DG_BTN_REFRESH = "🔄 تحديث"

ODD_MINE_HEAD = title("مَـجْـمُـوعَـة الـغَـرَائِـب", "🌀") + "\n{who}"
ODD_MINE_DIMS = "🌍 غرائب الأبعاد: <b>{n}</b> من {total}\n{bar}"
ODD_MINE_DIM_LINE = "   ▫️ {label}: {n} من 8"
ODD_MINE_GALS = "🌌 غرائب المجرات: <b>{n}</b> من {total}\n{bar}"
ODD_MINE_GAL_LINE = "   ▫️ {emoji} {name}: {n} من {total}{mark}"
ODD_MINE_PLANETS = "🪐 غرائب الكواكب: <b>{n}</b>"
ODD_MINE_FULL = "🏆 مجرات كملت غرائبها: <b>{full}</b>"
ODD_MINE_EMPTY = "💡 بعدك ما جمعت ولا غريبة. ابدأ من <code>غرائب</code> أو تبويب «🌀 غرائب» بأي متجر"


# ── الصناعة ⚒ ───────────────────────────────────────
CR_HEAD = (title("الـحَـدَّاد", "⚒") + "\n"
           "<i>جيب موارد من الأبعاد، وادفع أجرة الحداد، ويطلعلك غرض لحقيبتك. وأحياناً تطلع تحفة أندر ✨</i>")
CR_LINE = "{n}. {emoji} <b>{name}</b>{ready}\n   🎁 {out} ⋅ {rarity} ⋅ 💵 الأجرة: <b>{fee}</b> 🌸"
CR_PART = "{mark} {res} {got}/{q}"
CR_UP = " (و{pct}% تحفة {icon})"
CR_TIP = "💵 كاشك: <b>{cash}</b> 🌸\n💡 <code>اصنع 1</code> أو اضغط الوصفة ⋅ الموارد تجيبها من <code>سوق البعد</code>"
CR_PICK = f"{BULLET} اكتب رقم الوصفة أو اسمها، مثل <code>اصنع 1</code> 🌸"
CR_NO_RES = f"{BULLET} ما عندك موارد كافية ⚒\nتحتاج: {{need}}\n💡 تشتريها من <code>سوق البعد</code>"
CR_NO_FUNDS = f"{BULLET} أجرة الحداد <b>{{fee}}</b> 🌸 وما عندك كفاية."
CR_DONE = "⚒ صنعت <b>{recipe}</b> وطلع: <b>{name}</b> ⋅ الأجرة {fee} 🌸"
CR_MASTER = "✨ <b>تحفة!</b> صنعت <b>{recipe}</b> وطلع أندر من المتوقع: <b>{name}</b> 🎉"
CR_BTN_DIMS = "🌀 الأبعاد"
CR_A_DONE = "⚒ صنعت {name}"


# ── الفلوس والعملة 💱 ──────────────────────────────
MW_HEAD = title("فُـلُـوسَـك", "🔢") + "\n{who}"
MW_CASH = "💵 الكاش: <b>{n}</b> {sym}\n<i>{words}</i>"
MW_BANK = "🏦 البنك: <b>{n}</b> {sym}\n<i>{words}</i>"
MW_TOTAL = "💎 الثروة كلها: <b>{n}</b> {sym}\n<i>{words}</i>"
MW_NUMBER = "🔢 <b>{n}</b>\n<i>{words}</i>"
MW_BAD = f"{BULLET} اكتب رقم صحيح رجاءً 🌸 مثال: <code>احسب الرقم 1700474</code>"
CUR_SHOW = "💱 عملة زهو: {emoji} <b>{name}</b> ⋅ الرمز <b>{sym}</b>"
CUR_USAGE = (title("تَـغْـيِـيـر الـعُـمْـلَـة", "💱") + "\n" + LINE + "\n"
             "▫️ <code>تغيير العملة الى دينار عراقي</code> ⋅ IQD 🇮🇶\n"
             "▫️ <code>تغيير العملة الى دولار</code> ⋅ $ 💵\n"
             "▫️ <code>تغيير العملة الى زهرات</code> ⋅ 🌸\n"
             "<i>تتغير عند الكل وبكل المجموعات</i>")
CUR_DONE = ("✅ تغيّرت عملة زهو عند الكل إلى {emoji} <b>{name}</b> ({sym})\n"
            "مثال: <b>{example}</b>\n<i>{words}</i>")
TRANSFER_LIMIT = f"{BULLET} أعلى تحويل بالمرة الوحدة <b>{{max}}</b> 🌸"
GIFT_MANY = f"{BULLET} تگدر تهدي لحد <b>{{max}}</b> هدية بالمرة الوحدة 🎁"


# ── الوسوم 🏷 ─────────────────────────────────────
TAG_ASK = "🏷 ارسل الوسم الجديد لـ {who}\n<i>لحد {max} حرف ⋅ بدون إيموجي ⋅ واكتب «الغاء» حتى تتراجع</i>"
TAG_ASK_SELF = "🏷 ارسل وسمك الجديد\n<i>لحد {max} حرف ⋅ بدون إيموجي ⋅ واكتب «الغاء» حتى تتراجع</i>"
TAG_DONE = "✅ صار وسم {who}: <b>{tag}</b> 🏷"
TAG_CLEARED = "🧹 انمسح وسم {who}"
TAG_SHOW = "🏷 وسم {who}: <b>{tag}</b>"
TAG_NONE = "🏷 {who} ما عنده وسم بعد"
TAG_EMPTY = f"{BULLET} اكتب الوسم رجاءً 🌸 مثال: <code>اضف وسم نجمة</code>"
TAG_NEED_TEXT = f"{BULLET} ارسل الوسم كتابة رجاءً 🌸 (أو «الغاء»)"
TAG_TRY_AGAIN = "<i>ارسل وسم ثاني، أو «الغاء»</i>"
TAG_TOO_LONG = f"{BULLET} الوسم طويل 🌸 تيليجرام يقبل لحد <b>{{max}}</b> حرف"
TAG_NO_EMOJI = f"{BULLET} تيليجرام ما يقبل إيموجي بالوسم 🌸 اكتبه حروف بس"
TAG_NO_LINKS = f"{BULLET} ما ينفع رابط أو يوزر بالوسم 🌸"
TAG_BAD_WORD = f"{BULLET} هذا الوسم بيه كلمة ما تليق 🌸 اختار غيره رجاءً"
TAG_HIGHER = f"{BULLET} ما تگدر تغيّر وسم شخص رتبته مثلك أو أعلى 🌸"
TAG_NOT_BOT = f"{BULLET} البوتات ما إلها وسم 🌸"
TAG_OWNER = f"{BULLET} صاحب المجموعة يغيّر لقبه بنفسه من إعدادات تيليجرام 🌸"
TAG_ADMIN_FAIL = (f"{BULLET} هذا مشرف، ووسمه هو لقب الإشراف 🌸 تيليجرام يخليني أغيّره بس للمشرفين اللي رفعتهم آني.\n"
                  "<i>غيّره من إعدادات المجموعة ← المشرفين، أو نزّله وخليني أرفعه</i>")
TAG_BOT_NOT_ADMIN = f"{BULLET} لازم أكون مشرفة بالمجموعة حتى أغيّر الوسوم 🌸"
TAG_NEED_RIGHT = (f"{BULLET} ناقصتني صلاحية <b>«إدارة الوسوم»</b> 🌸\n"
                  "<i>إعدادات المجموعة ← المشرفين ← زهو ← فعّلوها</i>")
TAG_NOT_MEMBER = f"{BULLET} هذا الشخص مو موجود بالمجموعة 🌸"
TAG_FAIL = f"{BULLET} ما گدرت أغيّر الوسم هسه 🌸 جرب بعد شوية"
TAG_LOCKED = f"{BULLET} الوسوم مقفولة بهاي المجموعة 🔒 اطلب من الإدارة تغيّره إلك"
TAGS_LOCKED = "🔒 انقفلت الوسوم ⋅ الأعضاء ما يگدرون يغيرون وسمهم\n<i>بواسطة {actor}</i>"
TAGS_OPENED = "🔓 انفتحت الوسوم ⋅ كل عضو يگدر يضيف وسمه بـ <code>اضف وسم</code>\n<i>بواسطة {actor}</i>"
TAGS_ALREADY_LOCKED = f"{BULLET} الوسوم مقفولة من قبل 🔒"
TAGS_ALREADY_OPEN = f"{BULLET} الوسوم مفتوحة من قبل 🔓"
TAGS_STATE_LOCKED = "🔒 مقفولة ⋅ بس الإدارة تغيّرها"
TAGS_STATE_OPEN = "🔓 مفتوحة ⋅ كل عضو يغيّر وسمه"
TAGS_INFO = (title("الـوُسُـوم", "🏷") + "\n"
             "الوسم يطلع جنب اسم العضو بالمجموعة\n"
             "◈ الحالة: {state}\n" + LINE + "\n"
             "『 الأعضاء 』\n"
             "<code>اضف وسم</code> | <code>وسمي</code> | <code>مسح وسمي</code> | <code>وسمه</code>\n"
             "『 الإدارة 』\n"
             "<code>تعديل وسمه</code> | <code>مسح وسمه</code> | <code>قفل الوسوم</code> | <code>فتح الوسوم</code>\n"
             "<i>لحد {max} حرف ⋅ بدون إيموجي</i>")

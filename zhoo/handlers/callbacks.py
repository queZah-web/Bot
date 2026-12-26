"""معالجة ضغطات الأزرار (قوائم الأوامر، شاشة البداية، مركز المالك)."""
from __future__ import annotations

import logging

from telegram import Chat, InlineKeyboardMarkup, Message, Update
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from zhoo.core.topics import TopicContext, bot_for
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import Services, get_services
from zhoo.core.fmt import mention
from zhoo.handlers.views import about_text, help_main_text
from zhoo.systems import channels, cleanup, quicksetup, ranks, youtube
from zhoo.systems import botstate, economy, extras, features, feedback, games, group, locks, owner, protect, punish, social
from zhoo.keyboards.menus import (HUB_MAP, SECTION_MAP, hub_keyboard, hub_rank, hub_text, back_to_start_keyboard, help_main_keyboard,
                                  section_keyboard, section_text,
                                  start_keyboard)

log = logging.getLogger(__name__)

STALE = T.STALE


async def _edit(msg: Message, text: str, markup: InlineKeyboardMarkup | None) -> None:
    try:
        await msg.edit_text(text, reply_markup=markup)
    except BadRequest as e:
        if "not modified" not in str(e).lower():
            raise


class _Query:
    """غلاف يضمن الرد على الضغطة مرة وحدة بالضبط."""

    def __init__(self, raw):
        self.raw = raw
        self.from_user = raw.from_user
        self.answered = False

    async def answer(self, text: str | None = None, show_alert: bool = False) -> None:
        if self.answered:
            return
        self.answered = True
        try:
            await self.raw.answer(text, show_alert=show_alert)
        except BadRequest:  # الضغطة قديمة
            pass


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.callback_query is None:
        return
    q = _Query(update.callback_query)
    svc = get_services(context)
    user = q.from_user
    msg = q.raw.message
    if not isinstance(msg, Message):  # رسالة قديمة جداً ما نكدر نعدلها
        await q.answer(STALE, show_alert=True)
        return
    bot = bot_for(context.bot, msg)   # بالمواضيع: الرد يروح لنفس الموضوع
    ctx = TopicContext(context, bot) if bot is not context.bot else context

    is_dev = svc.perms.is_developer(user.id)
    if not is_dev and not svc.button_limiter.hit(user.id):
        await q.answer(T.SLOW_DOWN)
        return
    if svc.maintenance and not is_dev and not (q.raw.data or "").startswith("c:"):  # التحقق يشتغل دائماً
        await q.answer(T.MAINTENANCE.replace("⌯ ", ""), show_alert=True)
        return

    if svc.restoring:
        await q.answer(T.MAINTENANCE.replace(f"{T.BULLET} ", ""), show_alert=True)
        return
    parts = (q.raw.data or "").split(":")
    kind = parts[0]
    if msg.chat.type != Chat.PRIVATE and kind != "c" and await botstate.is_quiet(svc, msg.chat.id):
        await q.answer(T.BOT_QUIET_ALERT, show_alert=True)
        return
    try:
        if kind == "h" and len(parts) == 3:
            await _help(q, msg, svc, ctx, parts[1], parts[2])
        elif kind == "s" and len(parts) == 2:
            await _start(q, msg, svc, ctx, parts[1])
        elif kind == "o" and len(parts) == 2:
            await owner.on_owner_button(q, msg, svc, ctx, parts[1])
        elif kind == "bc" and len(parts) == 3:
            await owner.on_broadcast_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "rs" and len(parts) == 2:
            await owner.on_restore_button(q, msg, svc, parts[1])
        elif kind == "g" and len(parts) == 4:
            await protect.on_panel_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "qs" and len(parts) == 3:
            await quicksetup.on_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "cr" and len(parts) == 3:
            await cleanup.on_clear_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "pm" and len(parts) == 3:
            await ranks.on_perm_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "fs" and len(parts) == 2:
            await channels.on_button(q, msg, svc, bot, parts[1])
        elif kind == "l" and len(parts) == 4:
            await locks.on_panel_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "st" and len(parts) == 4:
            await group.on_settings_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "r" and len(parts) == 2:
            await group.on_rules_button(q, msg, svc)
        elif kind == "sg" and len(parts) == 3:
            await feedback.on_suggestion_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "cp" and len(parts) == 3:
            await feedback.on_complaint_button(q, msg, svc, bot, parts[1])
        elif kind == "yt" and len(parts) == 3:
            await youtube.on_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "yv" and len(parts) == 3:
            from zhoo.systems import media
            await media.on_video_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "ft" and len(parts) == 3:
            await features.on_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "km" and len(parts) == 3:
            await extras.on_kickme_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "sh" and len(parts) == 4:
            await economy.on_shop_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "bk" and len(parts) == 3:
            from zhoo.systems import bank
            await bank.on_card_button(q, msg, svc, parts[1], parts[2])
        elif kind == "gm" and len(parts) == 2:
            await games.on_menu_button(q, msg, svc, ctx, parts[1])
        elif kind == "rt" and len(parts) == 4:
            await social.on_rating_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "pr" and len(parts) == 4:
            await social.on_pair_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "c" and len(parts) == 2:
            await protect.on_captcha_button(q, msg, svc, bot, parts[1])
        elif kind == "sk" and len(parts) == 4:
            from zhoo.systems import stocks
            await stocks.on_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "rb" and len(parts) == 4:
            from zhoo.systems import notes
            await notes.on_report_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "ru" and len(parts) == 3:
            from zhoo.systems import playroom
            await playroom.on_roulette_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "rp" and len(parts) == 4:
            from zhoo.systems import playroom
            await playroom.on_rps_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "dg" and len(parts) == 3:
            from zhoo.systems import devgive
            await devgive.on_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "mo" and len(parts) == 4:
            from zhoo.systems import morals
            await morals.on_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "xo" and len(parts) == 3:
            from zhoo.systems import playroom
            await playroom.on_xo_button(q, msg, svc, parts[1], parts[2])
        elif kind == "hg" and len(parts) == 3:
            from zhoo.systems import arcade
            await arcade.on_hangman_button(q, msg, svc, parts[1], parts[2])
        elif kind == "hr" and len(parts) == 3:
            from zhoo.systems import arcade
            await arcade.on_race_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "cd" and len(parts) == 4:
            from zhoo.systems import bankcard
            await bankcard.on_button(q, msg, svc, parts[1], parts[2], parts[3])
        elif kind == "wd" and len(parts) == 2:
            from zhoo.systems import welcome_seen
            await welcome_seen.on_button(q, msg, svc, bot, parts[1])
        elif kind == "tw" and len(parts) == 3:
            from zhoo.systems import perks
            await perks.on_skip_button(q, msg, svc, parts[1], parts[2])
        elif kind == "ws" and len(parts) == 2:
            from zhoo.systems import tools
            await tools.on_whisper_button(q, msg, svc, parts[1])
        elif kind == "wy" and len(parts) == 3:
            from zhoo.systems import fun
            await fun.on_would_button(q, msg, parts[1], parts[2])
        elif kind == "au" and len(parts) == 3:
            from zhoo.systems import auction
            await auction.on_button(q, msg, svc, bot, parts[1], parts[2])
        elif kind == "dm" and len(parts) == 3:
            from zhoo.systems import dims
            await dims.on_button(q, msg, svc, ctx, parts[1], parts[2])
        elif kind == "tr" and len(parts) == 3:
            from zhoo.systems import trade
            await trade.on_button(q, msg, svc, parts[1], parts[2])
        elif kind == "it" and len(parts) == 4:
            from zhoo.systems import bazaar
            await bazaar.on_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "sp" and len(parts) == 4:
            from zhoo.systems import space
            await space.on_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "ss" and len(parts) == 2:
            from zhoo.systems import sky
            await sky.on_solar_button(q, msg, svc, bot, parts[1])
        elif kind == "mk" and len(parts) == 3:
            from zhoo.systems import market
            await market.on_button(q, msg, svc, parts[1], parts[2])
        elif kind == "rl" and len(parts) == 4:
            from zhoo.systems import rank_lists
            await rank_lists.on_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "pl" and len(parts) == 4:
            from zhoo.systems import punish_lists
            await punish_lists.on_button(q, msg, svc, bot, parts[1], parts[2], parts[3])
        elif kind == "p" and len(parts) == 3:
            await punish.on_undo_button(q, msg, svc, bot, parts[1], parts[2])
        else:
            await q.answer(STALE)
    finally:
        # نجاوب دائماً حتى ما يبقى مؤشر التحميل
        await q.answer()


async def _help(q, msg: Message, svc: Services, context, uid_raw: str, section: str) -> None:
    if not uid_raw.isdigit() or int(uid_raw) != q.from_user.id:
        await q.answer(T.HELP_NOT_YOURS, show_alert=True)
        return
    private = msg.chat.type == Chat.PRIVATE
    rank = await svc.perms.rank_of(context.bot, msg.chat.id, q.from_user.id, private=private)
    uid = q.from_user.id

    if section == "close":
        try:
            await msg.delete()
        except BadRequest:
            await _edit(msg, "✖️", None)
        return
    if section == "main":
        await _edit(msg, help_main_text(rank, private), help_main_keyboard(uid, rank, private=private))
        return

    if section.startswith("@"):
        hub = HUB_MAP.get(section[1:])
        if hub is None or rank < hub_rank(hub):
            await q.answer(STALE)
            return
        await _edit(msg, hub_text(hub, registry, rank, private=private), hub_keyboard(uid, hub, rank))
        return

    sec = SECTION_MAP.get(section)
    if sec is None:
        await q.answer(STALE)
        return
    if rank < sec.min_rank:
        await q.answer(T.OWNER_ONLY, show_alert=True)
        return
    await _edit(msg, section_text(sec, registry, rank, private=private), section_keyboard(uid, sec.key))


async def _start(q, msg: Message, svc: Services, context, action: str) -> None:
    user = q.from_user
    if msg.chat.type != Chat.PRIVATE:
        await q.answer(STALE)
        return
    if action == "home":
        await _edit(msg, T.START_PRIVATE.format(name=mention(user.id, user.first_name)),
                    start_keyboard(context.bot.username, svc.perms.is_staff(user.id)))
    elif action == "help":
        rank = await svc.perms.rank_of(context.bot, msg.chat.id, user.id, private=True)
        await _edit(msg, help_main_text(rank, True), help_main_keyboard(user.id, rank, private=True))
    elif action == "about":
        await _edit(msg, await about_text(svc), back_to_start_keyboard())
    else:
        await q.answer(STALE)

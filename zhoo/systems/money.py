"""الفلوس 💱: «احسب فلوسي» (الرقم ويه كتابته بالحروف) وتغيير عملة زهو عند الكل (للمطورة بس)."""
from __future__ import annotations

from zhoo.core import currency as C
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext
from zhoo.core.fmt import mention
from zhoo.core.ranks import Rank
from zhoo.core.scope import GLOBAL
from zhoo.systems import economy

S = "economy"
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
MAX_WORDS = 10 ** 18


@registry.command("money_words", ("احسب فلوسي", "احسب فلوسه", "احسب فلوسها", "احسب الرقم", "اكتب الرقم"),
                  section=S, args="text", usage="(أو رقم)",
                  description="فلوسك رقماً وكتابةً بالحروف (أو أي رقم تكتبه) 🔢", order=3)
async def cmd_money_words(cx: CommandContext) -> None:
    raw = cx.raw_args.translate(_DIGITS).replace(",", "").replace("٬", "").strip()
    c = C.current()
    if raw:
        if not raw.isdigit() or int(raw) >= MAX_WORDS:
            await cx.reply(T.MW_BAD)
            return
        n = int(raw)
        await cx.reply(T.MW_NUMBER.format(n=f"{n:,}", words=C.words(n)))
        return
    if not await economy._guard(cx):
        return
    from zhoo.systems import market
    reply = cx.message.reply_to_message
    text = cx.message.text.strip()
    target = reply.from_user if text.endswith(("ه", "ها")) and reply and reply.from_user else cx.user
    nw = await market.net_worth(cx.services, GLOBAL, target.id)
    lines = [T.MW_HEAD.format(who=mention(target.id, target.full_name)), T.LINE,
             T.MW_CASH.format(n=f"{nw['cash']:,}", sym=c.symbol, words=C.amount_words(nw["cash"], c))]
    if nw["bank"]:
        lines.append(T.MW_BANK.format(n=f"{nw['bank']:,}", sym=c.symbol, words=C.amount_words(nw["bank"], c)))
    if nw["total"] != nw["cash"]:
        lines.append(T.MW_TOTAL.format(n=f"{nw['total']:,}", sym=c.symbol, words=C.amount_words(nw["total"], c)))
    await cx.reply("\n".join(lines))


@registry.command("currency_show", ("العملة", "العمله", "عملة زهو"), section=S, args="none",
                  description="عملة زهو الحالية 💱", order=4)
async def cmd_currency(cx: CommandContext) -> None:
    c = C.current()
    await cx.reply(T.CUR_SHOW.format(emoji=c.emoji, name=c.name, sym=c.symbol))


@registry.command("currency_set", ("تغيير العملة", "تغيير العمله", "غير العملة", "غير العمله"), section="dev",
                  min_rank=Rank.DEVELOPER, where="any", args="text", usage="الى دينار عراقي / دولار / زهرات",
                  description="تغيّر عملة زهو عند الكل: زهرات 🌸 ⋅ دينار عراقي IQD ⋅ دولار $", order=70)
async def cmd_currency_set(cx: CommandContext) -> None:
    raw = cx.raw_args.strip()
    for pre in ("الى ", "إلى ", "الي ", "لـ ", "ل "):
        if raw.startswith(pre):
            raw = raw[len(pre):]
            break
    c = C.find(raw)
    if c is None:
        await cx.reply(T.CUR_USAGE)
        return
    old = C.current()
    await cx.services.bot_settings.set(C.KEY, c.key)
    C.set_current(c.key)
    await cx.services.audit.log("currency_set", chat_id=cx.chat.id, actor_id=cx.user.id,
                                details={"from": old.key, "to": c.key})
    await cx.reply(T.CUR_DONE.format(emoji=c.emoji, name=c.name, sym=c.symbol,
                                     example=f"{1_700_474:,} {c.symbol}", words=C.amount_words(1_700_474, c)))

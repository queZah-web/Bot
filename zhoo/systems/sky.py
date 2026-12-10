"""القمر اليوم 🌙: طوره الحقيقي بصورة مرسومة، ونسبة نوره، وعمره، ومتى البدر والمحاق الجايين (بتوقيت بغداد)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from zhoo.core import moon
from zhoo.core import space_art
from zhoo.core import texts as T
from zhoo.core.commands import registry
from zhoo.core.context import CommandContext

BAGHDAD = timezone(timedelta(hours=3))
DAYS = ("الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")


def _when(dt: datetime, now: datetime) -> str:
    local = dt.astimezone(BAGHDAD)
    days = (local.date() - now.astimezone(BAGHDAD).date()).days
    rel = T.MOON_TODAY if days == 0 else T.MOON_TOMORROW if days == 1 else T.MOON_IN_DAYS.format(n=days)
    return T.MOON_WHEN.format(day=DAYS[local.weekday()], date=local.strftime("%d-%m-%Y"),
                              time=local.strftime("%H:%M"), rel=rel)


def moon_text(now: datetime) -> tuple[str, float]:
    e = moon.elongation(now)
    emoji, name = moon.phase(e)
    pct = moon.illumination(e) * 100
    full, new = moon.next_phase(180, now), moon.next_phase(0, now)
    bar = round(pct / 10)
    text = T.MOON.format(emoji=emoji, name=name, pct=f"{pct:.0f}", bar="🌕" * bar + "🌑" * (10 - bar),
                         age=f"{moon.age_days(e):.1f}", trend=T.MOON_WAXING if e < 180 else T.MOON_WANING,
                         full=_when(full, now), new=_when(new, now))
    return text, e


@registry.command("moon", ("القمر", "القمر اليوم", "طور القمر", "متى البدر"), section="space",
                  description="طور القمر الحقيقي اليوم بصورته، ومتى البدر والمحاق الجايين 🌙", order=40)
async def cmd_moon(cx: CommandContext) -> None:
    from zhoo.systems import space
    now = datetime.now(timezone.utc)
    text, e = moon_text(now)
    step = round(e / 4) % 90                          # 90 صورة بكل الدورة، كل وحدة ترتسم مرة وحدة بس
    await space._send_card(cx.bot, cx.services, cx.chat.id, f"moon{step}", lambda: space_art.moon_png(step * 4),
                           text, None, cx.message.message_id)

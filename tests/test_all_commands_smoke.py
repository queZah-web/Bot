"""كل أمر مسجل ينجرب بدون ما يطيح: من المالك ومن عضو، بالرد وبدونه، بالمجموعة وبالخاص."""
import pytest
from telegram import Chat

from zhoo.core.commands import registry
from tests.test_flow import ALI, CREATOR, DEV, GROUP, SARA, env, say  # noqa: F401

SKIP = {"youtube", "tiktok", "soundcloud"}          # تحتاج إنترنت
NAMES = sorted({c.display_name for c in registry.commands if c.key not in SKIP})


async def _try(env, user, text, **kw):
    svc = env[0]
    svc.command_limiter._hits.clear()
    svc.flood.reset((GROUP, user))
    svc.conversations.end(GROUP, user)
    svc.conversations.end(user, user)
    await say(env, user, text, **kw)


@pytest.mark.parametrize("name", NAMES)
async def test_command_never_crashes(env, name, monkeypatch):
    from zhoo.systems import tools

    async def no_sleep(_):
        return None
    monkeypatch.setattr(tools.asyncio, "sleep", no_sleep)
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    for user, kw in ((CREATOR, {}), (CREATOR, {"reply_to": ALI}), (ALI, {}), (ALI, {"reply_to": SARA}),
                     (DEV, {"chat_type": Chat.PRIVATE}), (ALI, {"chat_type": Chat.PRIVATE})):
        await _try(env, user, name, **kw)
        svc.games.pop(GROUP, None)


ARG_NAMES = sorted({c.display_name for c in registry.commands if c.key not in SKIP and c.args != "none"})
BAD_ARGS = ("abc", "0", "-5", "@nobody_here", "١٢٣٤٥", "999999999999999", "؟؟", "ا" * 400, "2-99999", "<b>x</b>")


@pytest.mark.parametrize("name", ARG_NAMES)
async def test_command_survives_bad_input(env, name, monkeypatch):
    from zhoo.systems import tools

    async def no_sleep(_):
        return None
    monkeypatch.setattr(tools.asyncio, "sleep", no_sleep)
    svc = env[0]
    await svc.groups.upsert(GROUP, "g", None)
    for arg in BAD_ARGS:
        for user in (CREATOR, ALI):
            await _try(env, user, f"{name} {arg}")
            svc.games.pop(GROUP, None)

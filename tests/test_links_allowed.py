"""روابط يوتيوب وتيك توك مسموحة للأعضاء، وخيار منع الكل."""
import pytest
from telegram import Chat, Message, MessageEntity, User

from zhoo.core import guards
from zhoo.systems import locks, protect, protection
from tests.test_flow import ALI, CREATOR, GROUP, env, say  # noqa: F401


@pytest.fixture
async def ready(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await protection.apply(svc, bot, GROUP, "medium", CREATOR)
    return svc


async def blocked(svc, url):
    chat = Chat(GROUP, Chat.SUPERGROUP, title="g")
    msg = Message(5, None, chat, from_user=User(ALI, "A", False), text=url,
                  entities=[MessageEntity(MessageEntity.URL, 0, len(url))])
    return "links" in await locks._violations(svc, msg, chat)


GOOD = ("https://youtu.be/dQw4w9WgXcQ", "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "https://m.youtube.com/shorts/abc",
        "https://vm.tiktok.com/ZMabc/", "https://www.tiktok.com/@u/video/1", "youtube.com/watch?v=1")
BAD = ("https://evil.com", "https://t.me/spam", "https://evil.com?x=.youtube.com", "https://evil.com#.tiktok.com",
       "https://youtube.com@evil.com/", "https://youtube.com.evil.com/", "https://notyoutube.com/", "https://evil.com/youtube.com",
       "https://evil.com\\\\.youtube.com", "https://www.youtube.com/redirect?q=https://evil.com",
       "https://www.tiktok.com/link/v2?target=https://evil.com")


async def test_default_sites_allowed_others_not(ready):
    assert not [u for u in GOOD if await blocked(ready, u)]
    assert not [u for u in BAD if not await blocked(ready, u)]
    assert await blocked(ready, "https://youtu.be/dQw4w9WgXcQ https://t.me/spam")


async def test_member_link_survives_and_block_all(env, ready):
    bot = env[1]
    bot.calls.clear()
    await say(env, ALI, GOOD[0])
    assert not any(c[0] == "delete" for c in bot.calls)
    await say(env, CREATOR, "سماح رابط example.com")
    assert "منعت كل الروابط" in await say(env, CREATOR, "منع كل الروابط")
    assert all([await blocked(ready, u) for u in GOOD + ("https://example.com",)])
    assert "شغّال هسه" in await say(env, CREATOR, "الروابط المسموحة")
    ready.command_limiter._hits.clear()
    out = await say(env, CREATOR, "سماح يوتيوب وتيك توك")
    assert "example.com" in out and "youtube.com" in out
    assert not await blocked(ready, GOOD[0]) and not await blocked(ready, "https://example.com")
    assert "رتبة" in await say(env, ALI, "منع كل الروابط")


async def test_block_one_site(env, ready):
    assert "تم منع" in await say(env, CREATOR, "منع رابط youtube.com")
    assert await blocked(ready, GOOD[0]) and await blocked(ready, GOOD[1]) and not await blocked(ready, GOOD[3])
    await say(env, CREATOR, "سماح رابط youtu.be")
    assert not await blocked(ready, GOOD[0]) and not await blocked(ready, GOOD[1])


async def test_block_all_locks_open_links(env):
    svc, bot, _ = env
    await svc.groups.upsert(GROUP, "g", None)
    await protect.set_block_all(svc, bot, GROUP, True, CREATOR)
    assert await locks.get_mode(svc, GROUP, "links") == "delete"
    from zhoo.core.ranks import Rank
    await protect._toggle(svc, bot, GROUP, "links", CREATOR, Rank.OWNER)       # فتح الروابط يلغي منع الكل
    assert not await protect.blocks_all_links(svc, GROUP)


async def test_lock_reply_says_what_is_allowed(env):
    await env[0].groups.upsert(GROUP, "g", None)
    assert "youtube.com" in await say(env, CREATOR, "قفل الروابط")


def test_split_link_keeps_query():
    assert guards.split_link("https://T.me/Zhoo?start=1") == ("t.me", "zhoo?start=1")

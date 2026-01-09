import asyncio
import json
import os
import random
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    InlineQuery,
    InlineQueryResultArticle,
    InlineQueryResultCachedSticker,
    InputTextMessageContent,
    CallbackQuery,
)
from aiogram.client.default import DefaultBotProperties

# ================== CONFIG ==================

BOT_TOKEN = "8437853291:AAFbcfxzxRwRJg8dZkI7XU0r_gTo9CpLCH4"
ADMIN_ID = 7953380478         # your telegram user id
REPORT_GROUP_ID = -1003625335610   # private log group id

START_PHOTO = "AgACAgUAAxkBAAPkaV1tUugv8eHgNrKtyED2YiJtW34AAsALaxv4BuhWGGI7T-gyevgBAAMCAAN4AAM4BA"
GROUP_PHOTO = START_PHOTO

DATA_FILE = "mahiru_data.json"

# ============================================

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()


# ================== DATABASE ==================

def init_db():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({
                "users": [],
                "groups": [],
                "anime": {}
            }, f, indent=4)

def load():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

init_db()

# ================== UTILS ==================

def now():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")

async def safe_answer_photo(m: Message, photo, caption, kb=None):
    try:
        await m.answer_photo(photo=photo, caption=caption, reply_markup=kb)
    except:
        await m.answer(caption, reply_markup=kb)

# ================== TEXTS ==================

START_TEXT = (
    "<b>Hey {user} 👋</b>\n\n"
    "🎌 <b>Welcome to Mahiru Anime Provider</b>\n\n"
    "I help you find anime instantly in groups & private chats.\n\n"
    "<b>📌 Commands</b>\n"
    "• <code>/anime Demon Slayer</code> – Get anime instantly\n"
    "• <code>/animelist</code> – View available anime list\n"
    "• Inline Mode – <code>@MahiruAnimeBot anime</code>\n\n"
    "✨ Add me to your group and enjoy free anime.\n\n"
    "<b>Provided By @Team_Sahuu</b>"
)

GROUP_TEXT = (
    "🎌 <b>Mahiru Anime Provider Activated!</b>\n\n"
    "I can now provide anime instantly in this group.\n\n"
    "<b>📌 How to Use</b>\n"
    "• <code>/anime FullNameofAnime</code>\n"
    "• <code>/animelist</code> <b>To Get All List Of Anime Which Are Added in Hindi</b>\n"
    "• Inline Method <code>@MahiruAnimeBot</code> AnimeName Eg:- Naruto,Demon Slayer Etc...\n\n"
    "✨ Enjoy anime with your friends.\n\n"
    "<b>Provided By @Team_Sahuu</b>"
)

# ================== START ==================

@dp.message(CommandStart())
async def start(m: Message):
    d = load()

    if m.chat.type == "private":
        if m.from_user.id not in d["users"]:
            d["users"].append(m.from_user.id)
            save(d)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📢Join Main Channel", url="https://t.me/Team_Sahuu"),
            InlineKeyboardButton(text="🆘Support Channel", url="https://t.me/Sahu_Bots_Support")
        ],
        [
            InlineKeyboardButton(
                text="➕ Add Me To Group",
                url=f"https://t.me/MahiruAnimeBot?startgroup=true"
            )
        ]
    ])

    await safe_answer_photo(
        m,
        START_PHOTO,
        START_TEXT.format(user=m.from_user.first_name),
        kb
    )

# ================== GROUP ADD ==================

WELCOME_EMOJIS = ["👋", "🎉", "✨", "🔥", "💫", "🌸", "😄"]

@dp.message(F.new_chat_members)
async def added_to_group(m: Message):
    me = await bot.me()
    if me.id not in [u.id for u in m.new_chat_members]:
        return

    d = load()
    if m.chat.id not in d["groups"]:
        d["groups"].append(m.chat.id)
        save(d)

    await safe_answer_photo(m, GROUP_PHOTO, GROUP_TEXT)

    try:
        await bot.send_message(
            REPORT_GROUP_ID,
            f"➕ <b>Bot Added</b>\n"
            f"Group: {m.chat.title}\n"
            f"ID: <code>{m.chat.id}</code>\n"
            f"By: {m.from_user.first_name}\n"
            f"Time: {now()}"
        )
    except:
        pass

# ---- NORMAL USERS WELCOME ----
    for user in m.new_chat_members:
        if user.id == me.id:
            continue

        emoji = random.choice(WELCOME_EMOJIS)
        try:
            await m.reply(
                f"{emoji} <b>Welcome {user.first_name}!</b>\n"
                f"Enjoy anime with us 🎌"
            )
        except:
            pass
            
# ================== ADD / DEL ANIME ==================

@dp.message(Command("add"))
async def add_anime(m: Message):
    if m.from_user.id != ADMIN_ID:
        return

    raw = m.text.replace("/add", "", 1).strip()
    raw = " ".join(raw.splitlines())

    parts = [p.strip() for p in raw.split("|") if p.strip()]

    if len(parts) != 4:
        return await m.reply(
            "❌ <b>Correct Format:</b>\n\n"
            "/add Anime Name | keyword1, keyword2 | STICKER_ID | LINK\n\n"
            "<b>Example:</b>\n"
            "/add The Angel Next Door Spoils Me Rotten | angel next door, spoils, rotten | STICKER_ID | https://link"
        )

    name, keywords, sticker, link = parts

    # ✅ ONLY admin-defined keywords (Rose style)
    keys = [k.strip().lower() for k in keywords.split(",") if k.strip()]

    if not keys:
        return await m.reply("❌ At least one keyword is required.")

    d = load()

    d["anime"][name.lower()] = {
        "name": name,
        "keys": keys,
        "sticker": sticker,
        "link": link
    }

    save(d)

    await m.reply(
        "✅ <b>Anime Added</b>\n\n"
        f"🎌 <b>Name:</b> {name}\n"
        f"🔑 <b>Keywords:</b> {', '.join(keys)}\n\n"
        "📌 <i>Only these keywords will trigger this anime</i>"
    )

@dp.message(Command("del"))
async def del_anime(m: Message):
    if m.from_user.id != ADMIN_ID:
        return

    name = m.text.replace("/del", "").strip().lower()
    d = load()

    if name in d["anime"]:
        del d["anime"][name]
        save(d)
        await m.reply("✅ Deleted.")
    else:
        await m.reply("❌ Not found.")

# ================== ANIME SEARCH ==================

@dp.message(Command("anime"))
async def anime_search(m: Message):
    query = m.text.replace("/anime", "", 1).strip().lower()
    if not query:
        return await m.reply("❌ Example: /anime Naruto Or Demon Slayer...")

    # -------- LOG USER SEARCH --------
    try:
        chat_name = m.chat.title if m.chat.title else "Private Chat"
        await bot.send_message(
            REPORT_GROUP_ID,
            f"🔍 <b>Anime Search</b>\n\n"
            f"👤 User: {m.from_user.first_name}\n"
            f"🆔 User ID: <code>{m.from_user.id}</code>\n"
            f"💬 Chat: {chat_name}\n"
            f"🆔 Chat ID: <code>{m.chat.id}</code>\n"
            f"🔑 Keyword: <code>{query}</code>\n"
            f"⏰ Time: {now()}"
        )
    except:
        pass

    d = load()
    matches = []

    for a in d["anime"].values():
        if any(query == k or query in k for k in a["keys"]) or query == a["name"].lower():
            matches.append(a)

    # ❌ No match
    if not matches:
        return await m.reply("❌ No anime found Please Enter Full And Correct Name...")

    # ✅ Only one match → show anime
    if len(matches) == 1:
        a = matches[0]
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎬 Watch & Download", url=a["link"])],
            [InlineKeyboardButton(text="📢 Join Main Channel", url=MAIN_CHANNEL)]
        ])
        return await m.answer_sticker(a["sticker"], reply_markup=kb)

    # 🔍 Multiple matches → suggest full names
    text = f"🔎 <b>Multiple anime found for</b> <code>{query}</code>\n\n"
    buttons = []

    for a in matches:
        text += f"• {a['name']}\n"
        buttons.append([
            InlineKeyboardButton(
                text=a["name"],
                callback_data=f"animepick:{a['name'].lower()}"
            )
        ])

    await m.reply(
        text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )
    
# ================== CALLBACK HANDLER ==================
    
@dp.callback_query(F.data.startswith("animepick:"))
async def anime_pick(c: CallbackQuery):
    name = c.data.split("animepick:", 1)[1]

    d = load()
    a = d["anime"].get(name)

    if not a:
        return await c.answer("Anime not found.", show_alert=True)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 Watch & Download", url=a["link"])],
        [InlineKeyboardButton(text="📢 Join Main Channel", url=MAIN_CHANNEL)]
    ])

    await c.message.edit_text(
        f"🎌 <b>{a['name']}</b>",
        reply_markup=kb
    )

# ================== ANIMELIST ==================

@dp.message(Command("animelist"))
async def animelist(m: Message):
    d = load()
    names = sorted(d["anime"].keys())

    if not names:
        return await m.reply("❌ No anime added yet.")

    text = "<b>📜 Anime List</b>\n\n"
    for i, n in enumerate(names, 1):
        text += f"{i}. {n.title()}\n"

    if m.chat.type in ["group", "supergroup"]:
        msg = await m.reply(text)
        await asyncio.sleep(60)
        try:
            await msg.delete()
            await m.delete()
        except:
            pass
    else:
        await m.reply(text)

# ================== INLINE MODE ==================

MAIN_CHANNEL = "https://t.me/Team_Sahuu"  # FIXED LINK

@dp.inline_query()
async def inline_mixed(query: InlineQuery):
    q = query.query.lower().strip()
    d = load()

    results = []

    if not q:
        await query.answer([], cache_time=1)
        return

    # ---------- AD RESULT (FIRST) ----------
    results.append(
        InlineQueryResultArticle(
            id="ad",
            title="🔥 Anime Download Hub",
            description="🎬Watch & Download Anime in Hindi For Free",
            input_message_content=InputTextMessageContent(
                message_text=(
                    "🔥 <b>Anime Download Hub</b>\n\n"
                    "• Fast And First Uploader\n"
                    "• Multi & HD Qualities\n"
                    "• Daily Updates And Latest Animes\n\n"
                    "👇 Join Our Main Channel For More Hindi Anime Updates Noww❗"
                ),
                parse_mode="HTML"
            ),
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="📢Join Main Channel", url=MAIN_CHANNEL)]
                ]
            )
        )
    )

    # ---------- ANIME RESULTS ----------
    for a in d["anime"].values():
        if q in a["name"].lower() or any(q in k for k in a["keys"]):

            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🎬Watch & Download",
                            url=a["link"]
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            text="📢Join Main Channel",
                            url=MAIN_CHANNEL
                        )
                    ]
                ]
            )

            # 🎌 STICKER RESULT
            results.append(
                InlineQueryResultCachedSticker(
                    id=f"stk_{len(results)}",
                    sticker_file_id=a["sticker"],
                    reply_markup=keyboard
                )
            )

            # 📄 ARTICLE RESULT (NAME BESIDE EFFECT)
            results.append(
                InlineQueryResultArticle(
                    id=f"art_{len(results)}",
                    title=a["name"],
                    description="Tap to get watch & download links",
                    input_message_content=InputTextMessageContent(
                        message_text=f"🎌 <b>{a['name']}</b>",
                        parse_mode="HTML"
                    ),
                    reply_markup=keyboard
                )
            )

        if len(results) >= 10:
            break

    await query.answer(results, cache_time=1)

# ================== BROADCAST ==================

@dp.message(Command("broadcast"))
async def broadcast(m: Message):
    if m.from_user.id != ADMIN_ID:
        return

    if not m.reply_to_message:
        return await m.reply("❗ Reply to a message to broadcast.")

    d = load()

    users = d.get("users", [])
    groups = d.get("groups", [])

    if not isinstance(users, list):
        users = []
    if not isinstance(groups, list):
        groups = []

    targets = list(set(users) | set(groups))

    su = sg = fail = pin = 0

    for chat_id in targets:
        try:
            msg = await m.reply_to_message.copy_to(chat_id)
            if chat_id < 0:
                sg += 1
                try:
                    await msg.pin(disable_notification=True)
                    pin += 1
                except:
                    pass
            else:
                su += 1
        except:
            fail += 1

    await m.reply(
        f"📢 <b>Broadcast Report</b>\n\n"
        f"Users: {su}\n"
        f"Groups: {sg}\n"
        f"Pinned: {pin}\n"
        f"Failed: {fail}"
    )

# ================== BAN/UNBAN ==================

@dp.message(Command("ban"))
async def ban_user(m: Message):
    if m.chat.type not in ("group", "supergroup"):
        return

    member = await bot.get_chat_member(m.chat.id, m.from_user.id)
    if member.status not in ("administrator", "creator"):
        return await m.reply("❌ Admins only.")

    if not m.reply_to_message:
        return await m.reply("❗ Reply to a user to ban.")

    try:
        await bot.ban_chat_member(m.chat.id, m.reply_to_message.from_user.id)
        await m.reply("🚫 User banned.")
    except Exception as e:
        await m.reply(f"❌ Failed: {e}")

@dp.message(Command("unban"))
async def unban_user(m: Message):
    if m.chat.type not in ("group", "supergroup"):
        return

    member = await bot.get_chat_member(m.chat.id, m.from_user.id)
    if member.status not in ("administrator", "creator"):
        return await m.reply("❌ Admins only.")

    if not m.reply_to_message:
        return await m.reply("❗ Reply to a user to unban.")

    try:
        await bot.unban_chat_member(m.chat.id, m.reply_to_message.from_user.id)
        await m.reply("✅ User unbanned.")
    except Exception as e:
        await m.reply(f"❌ Failed: {e}")

# ================== MUTE/UNMUTE ==================

from datetime import timedelta
from aiogram.types import ChatPermissions

@dp.message(Command("mute"))
async def mute_user(m: Message):
    if m.chat.type not in ("group", "supergroup"):
        return

    member = await bot.get_chat_member(m.chat.id, m.from_user.id)
    if member.status not in ("administrator", "creator"):
        return await m.reply("❌ Admins only.")

    if not m.reply_to_message:
        return await m.reply("❗ Reply to a user to mute.")

    try:
        await bot.restrict_chat_member(
            m.chat.id,
            m.reply_to_message.from_user.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=datetime.now() + timedelta(days=1)
        )
        await m.reply("🔇 User muted.")
    except Exception as e:
        await m.reply(f"❌ Failed: {e}")

@dp.message(Command("unmute"))
async def unmute_user(m: Message):
    if m.chat.type not in ("group", "supergroup"):
        return

    member = await bot.get_chat_member(m.chat.id, m.from_user.id)
    if member.status not in ("administrator", "creator"):
        return await m.reply("❌ Admins only.")

    if not m.reply_to_message:
        return await m.reply("❗ Reply to a user to unmute.")

    try:
        await bot.restrict_chat_member(
            m.chat.id,
            m.reply_to_message.from_user.id,
            permissions=ChatPermissions(can_send_messages=True)
        )
        await m.reply("🔊 User Unmuted.")
    except Exception as e:
        await m.reply(f"❌ Failed: {e}")

# ================== RUN ==================

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

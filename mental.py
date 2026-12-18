# 𝐀𝐑𝐘𝐀&𝐌𝐄𝐍𝐓𝐀𝐋 — FULL FIXED FILE (Part 1/4)
import logging
import asyncio
import os
import json
import random
import time
import re
import sys
import io
from typing import Set, Dict, List, Any, Optional
from datetime import datetime, timezone, timedelta

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from telegram import (
    Update, ChatPermissions, InlineKeyboardButton, InlineKeyboardMarkup,
    ChatMemberUpdated,
)
from telegram.error import RetryAfter, TimedOut, NetworkError, BadRequest, Forbidden
from telegram.ext import (
    Application, MessageHandler, filters, ContextTypes, CallbackQueryHandler,
    ChatMemberHandler,
)

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.CRITICAL)
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.CRITICAL)
logging.getLogger("telegram").setLevel(logging.CRITICAL)

# ═══════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════
TOKENS_FILE = "Arya&Mental_tokens.json"
GROUPS_FILE = "Arya&Mental_groups.json"
SUDO_FILE   = "Arya&Mental_sudo.json"

OWNER_ID = int(os.environ.get("OWNER_ID", "5998290148") or "8583328957")
OWNER_USERNAME = "@student_hu @suddhu_gang"

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR  = os.path.join(SCRIPT_DIR, "hosted_files")
LOG_DIR     = os.path.join(SCRIPT_DIR, "host_logs")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

MENU_VIDEO_URL = "https://files.catbox.moe/94yu73.mp4"
OVER_VIDEO_URL = "https://files.catbox.moe/la36h6.mp4"

GLOBAL_DELAY = 0.05
FLOOD_PAUSE_UNTIL = 0.0
STAGGER_GAP = 10.0

BASE_TOKENS = [
    "9069447809:AAFjB3BNdmtew3LibngO6hd_R7Xu4zH1Bj0",
    "9244829202:AAECmODvzr1fcVvyxDAGgubc08ed7yA90Wo",
    "9062950245:AAGYd_j58qsPgmTvN5D4aDhYXg12IStKv-I",
    "8927542742:AAEI6NddWDewCygE1XYgTJfB3fhpUNL5W5c",
    "9123418877:AAEeUYVv8ONp9WPCSEzQnM4czViROSGD2o4",
    "9173795551:AAHLgzS_BPhiQ1B9S90wR-plGFtk_MwyH_o",
    "8864885428:AAFmE4l_oh_bteDq_l_Fb3DLEahFS8sceNU",
    "9123235693:AAG0wYdZGpoAA9lmhfNAOR7sKd7TjBPG80Y",
    "9046169116:AAH9LzbwoqCge_ddZc_AOhetGeC4AJJ0-oI",
    "9296474275:AAGcvvfzLacoHWQJOUXLwpqaShqQnhUBcMk"
]


IST = timezone(timedelta(hours=5, minutes=30))
def _ist_now_str() -> str: return datetime.now(IST).strftime("%H:%M:%S")
def _ist_full_str() -> str: return datetime.now(IST).strftime("%d-%m-%Y %H:%M:%S IST")

# ═══════════════════════════════════════════════════════════
# MASS MESSAGES
# ═══════════════════════════════════════════════════════════
MASS_AO_BETA = (
    "☠️𝐀ᵍᵍʸᵃ 𝐁ᵗᵃᵒ 𝐊ⁱˢˢᵏᵉ 𝐒ᵃᵗʰ 𝐆ᵃᵐᵉ 𝐎ⁿ 𝐊ʳⁿᵃ 𝐇ᵃⁱ???☠️\n\n"
    "☠️☠️☠️𝐀ᵖⁿᵉ  𝐁ʰᵃⁱʸᵒ 𝐊ᵒᵒ 𝐕ⁱ 𝐁ᵘˡᵃᵃ ˡᵘ????☠️☠️☠️\n\n"
    "☠️☠️☠️☠️𓆩\\ 𝐀ʀʏᴀ..ᵗʰᵉ ˡⁱᵛⁱⁿᵍ ˢᵃⁱᵗᵃⁿ /𓆪 ☠️☠️☠️☠️"
)
MASS_BULAO_SABKO = "☠️☠️☠️ 𝐁ʰᵃⁱˡᵒ𝐠 𝐀ᵃᵍʸᵉ 𝐆ᵃᵐᵉ 𝐎ⁿ 𝐊ᵃʳᵉ 𝐒ⁱʳ☠️☠️☠️"

# ═══════════════════════════════════════════════════════════
# PROMOTE PERMS
# ═══════════════════════════════════════════════════════════
PROMOTE_PERMS = {
    'can_change_info': True, 'can_delete_messages': True,
    'can_invite_users': True, 'can_restrict_members': True,
    'can_pin_messages': True, 'can_promote_members': True,
    'can_manage_video_chats': True, 'can_manage_topics': True,
}
_ADMIN_RIGHTS_KEYS = [
    "can_change_info", "can_delete_messages", "can_invite_users",
    "can_restrict_members", "can_pin_messages", "can_promote_members",
    "can_manage_video_chats", "can_manage_topics",
    "can_post_messages", "can_edit_messages",
]

# ═══════════════════════════════════════════════════════════
# NC PATTERNS (USER NEW)
# ═══════════════════════════════════════════════════════════
_L1 = "𒐫𒈙𒐫👑𒐫𒈙𒐫👑𒐫𒈙𒐫👑"
_H = "𒐫𒐫𒐫❤𒐫𒐫𒐫🧡𒐫𒐫𒐫💛𒐫𒐫𒐫💚𒐫𒐫𒐫💙𒐫𒐫𒐫💜𒐫𒐫𒐫🤎𒐫𒐫𒐫🖤𒐫𒐫𒐫🤍𒐫𒐫𒐫🩷𒐫𒐫𒐫🩵𒐫𒐫𒐫🩶"
NC1_EMOJIS = [
    (_L1 + "\n") * 16 + _L1 + " ",
    ("𒐫𒐫𒐫✅\n") * 60,
    ("𒐫𒐫𒐫💢\n") * 40,
    (_H + "\n") * 2 + _H.replace("🩶", "💙") + " ",
]
NC1_WORDS = [
    "ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ ᴄʜᴜᴛ","ʀɴᴅʏᴘᴜᴛʀᴀ","ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʙʜᴏꜱᴅᴀ","ᴍᴀᴅᴀʀᴄʜᴏᴅ","ᴍᴀᴀ ᴋᴇ ʟᴀɴᴅ","ʙʜᴇɴᴄʜᴏᴅ","ʙʜᴇɴ ᴋᴇ ʙʜᴏꜱᴅᴇ","ʙʜᴏꜱᴅɪᴋᴇ","ᴛᴇʀᴇ ʙᴀᴀᴘ ᴋɪ ᴄʜᴜᴛ","ᴄʜᴀᴍᴀʀ","ʀᴀɴᴅʏ","ʜᴀʀᴀᴍɪ","ᴛᴀᴛᴛɪ ᴋᴇ ᴋᴇᴇᴅᴇ"
]
NC1_PATTERN = "{text} {word}  {emoji}"

_b2 = "𒀰𒐫𒀰𒐫𒀰𒐫❤𒀰𒐫𒀰𒐫𒀰𒐫🧡𒀰𒐫𒀰𒐫𒀰𒐫💛𒀰𒐫𒀰𒐫𒀰𒐫💚𒀰𒐫𒀰𒐫𒀰𒐫"
NC2_EMOJIS = [
    _b2 + "💙\n" + (_b2 + "💥\n") * 2 + (_b2 + "💙\n") * 2 + (_b2 + "💥\n") * 2 + (_b2 + "💙\n") * 2 + (_b2 + "💥\n") * 2 + _b2 + "💙",
    ("𒀰𒐫𒀰𒐫𒀰𒐫💋" * 5 + "\n") * 5,
    ("𒀰𒐫𒀰𒐫𒀰𒐫🥶" * 5 + "\n") * 6,
    ("𒀰𒐫𒀰𒐫𒀰𒐫🐞" * 7 + "\n") * 6,
]
NC2_WORDS = ["ᴛᴇʀɪ ᴍᴀᴀ ᴋɪ ᴄʜᴜᴛ","ʀɴᴅʏᴘᴜᴛʀᴀ","ᴛᴇʀɪ ᴍᴀᴀ ᴋᴀ ʙʜᴏꜱᴅᴀ","ᴍᴀᴅᴀʀᴄʜᴏᴅ","ᴍᴀᴀ ᴋᴇ ʟᴀɴᴅ","ʙʜᴇɴᴄʜᴏᴅ","ʙʜᴇɴ ᴋᴇ ʙʜᴏꜱᴅᴇ","ʙʜᴏꜱᴅɪᴋᴇ","ᴛᴇʀᴇ ʙᴀᴀᴘ ᴋɪ ᴄʜᴜᴛ","ᴄʜᴀᴍᴀʀ","ʀᴀɴᴅʏ","ʜᴀʀᴀᴍɪ","ᴛᴀᴛᴛɪ ᴋᴇ ᴋᴇᴇᴅᴇ"]
NC2_PATTERN = "{text} {word} {emoji}"

NC3_EMOJIS = [
    ("𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑𒈙👑\n") * 12,
    ("𒈙🐞𒈙🐞𒈙🐞𒈙🐞\n") * 55,
    ("𒈙🥶𒈙🥶𒈙🥶𒈙🥶\n") * 50,
    ("𒈙🍷𒈙🍷𒈙🍷𒈙🍷\n") * 80,
    ("𒈙🪽𒈙🪽𒈙🪽𒈙🪽\n") * 170,
    ("𒈙❌𒈙❌𒈙❌𒈙❌\n") * 105,
]
NC3_PATTERN = "{text} {emoji}"

NC4_EMOJIS = [
    ("𒈙" * 25 + "\n") * 16,
]
NC4_PATTERN = "{text}{emoji}ܓ"

# ═══════════════════════════════════════════════════════════
# WAR CONSTANTS
# ═══════════════════════════════════════════════════════════
RANDOM_EMOJIS = ["🎀","🌸","🔥","⚡","💀","👑","🌊","💎","🐉","🌙","☄️","🌺","💫","✨","🦋","🪷","🔱","🌟","🩸","⚔️"]
SUFFIX_EMOJIS = ["🌸","🌺","🌻","🌹","🪷","🌷","💮","🏵️","✨","💫","⭐","🌟","💥","🔥","⚡","❄️"]
_SUFFIX_TPL = " 𓂃{e}་༘"
def rnd_suffix(): return _SUFFIX_TPL.format(e=random.choice(SUFFIX_EMOJIS))
def rnd_emoji(): return random.choice(RANDOM_EMOJIS)

# ═══════════════════════════════════════════════════════════
# PERSISTENCE + STATE
# ═══════════════════════════════════════════════════════════
def _load_json(path, default):
    try:
        if os.path.exists(path):
            with open(path) as f: return json.load(f)
    except Exception: pass
    return default

def _save_json(path, data):
    try:
        with open(path, "w") as f: json.dump(data, f)
    except Exception as e: logger.error(f"_save_json: {e}")

known_chats: Set[int] = set(_load_json(GROUPS_FILE, []))
SUDO_USERS:  Set[int] = set(int(x) for x in _load_json(SUDO_FILE, []))
if OWNER_ID: SUDO_USERS.add(OWNER_ID)

all_bot_instances: List[Any] = []
all_apps: List[Any] = []
BOT_START_TIME: float = time.monotonic()
_stop_event = asyncio.Event()

ncdel_chats: Set[int] = set()
ncwar_targets: Dict[int, str] = {}
_multiwar_active: Dict[int, bool] = {}
hosted_scripts: Dict[int, Dict[str, Any]] = {}
hosted_menus:   Dict[int, Dict[str, Dict[str, Any]]] = {}

_GATE = "𝐒𝚃𝙰𝚈 𝙰𝚆𝙰𝚈 𝙺𝙸𝙳𝗭"

# Controller state
_GC_CONTROLLER: Dict[int, int] = {}
_CONTROLLER_MASSED: Set[int] = set()
_AWAIT_MASS: Dict[int, Dict[str, Any]] = {}

def is_admin(uid: int) -> bool:
    return bool(uid) and (uid == OWNER_ID or uid in SUDO_USERS)

def _host_active(chat_id: int) -> bool:
    if chat_id not in hosted_scripts: return False
    for sid in ("script1", "script2"):
        if sid in hosted_scripts[chat_id]:
            proc = hosted_scripts[chat_id][sid].get("process")
            if proc and proc.returncode is None: return True
    return False

MANAGEMENT_CMDS = {
    "menu","menuall","help","start","over","aryahost","mentalhost",
    "stoparyahost","stopmentalhost","stophost","hoststat","hostlog",
    "menufile1","menufile2","addsudo","removesudo","sudolist","bots",
    "addbot","addallbots","addbots","promotebot","botname","status",
    "uptime","ping","globalstop","stop","delay","setpfp","spfp",
    "wpfp","swpfp","lev","ncdel","ncwar","stopncwar","multiwar",
    "stopmultiwar","mute","unmute","stopall","stopnc","stopspam",
    "stopslide","nctime","stopnctime","aao","aobeta","bulao",
    "bulaosabko","resetcontroller",
}

# ═══════════════════════════════════════════════════════════
# TASK CONTROLLER
# ═══════════════════════════════════════════════════════════
class TaskController:
    def __init__(self):
        self.tasks: Dict[str, asyncio.Task] = {}
        self.events: Dict[str, asyncio.Event] = {}
    def _k(self, cid, t): return f"{cid}::{t}"
    async def start(self, cid, t, factory):
        await self.stop(cid, t)
        k = self._k(cid, t); ev = asyncio.Event(); self.events[k] = ev
        async def _wrap():
            try: await factory(ev)
            except asyncio.CancelledError: pass
            except Exception as e: logger.error(f"Task {k}: {e}")
            finally: self.tasks.pop(k, None); self.events.pop(k, None)
        self.tasks[k] = asyncio.create_task(_wrap())
    async def stop(self, cid, t):
        k = self._k(cid, t)
        ev = self.events.pop(k, None); task = self.tasks.pop(k, None)
        if ev: ev.set()
        if task and not task.done():
            try: await asyncio.wait_for(asyncio.shield(task), timeout=0.5)
            except Exception: pass
            if not task.done():
                task.cancel()
                try: await asyncio.wait_for(asyncio.shield(task), timeout=4.0)
                except Exception: pass
        return bool(ev or task)
    async def stop_all(self, cid):
        prefix = f"{cid}::"
        types = {k[len(prefix):] for k in list(self.tasks)+list(self.events) if k.startswith(prefix)}
        results = await asyncio.gather(*[self.stop(cid, t) for t in types], return_exceptions=True)
        return sum(1 for r in results if r is True)
    def running(self, cid, t):
        k = self._k(cid, t); return k in self.tasks and not self.tasks[k].done()

tc = TaskController()

async def _wait_ev(ev, secs):
    if secs <= 0: return ev.is_set()
    try: await asyncio.wait_for(ev.wait(), timeout=secs); return True
    except asyncio.TimeoutError: return False

# ═══════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════
_seen: Set[tuple] = set()

def _bots(): return [b for b in all_bot_instances if b is not None]

def _split_text(text, limit=4096):
    chunks = []; current = ""
    for line in text.split("\n"):
        seg = line + "\n"
        if len(current) + len(seg) > limit:
            if current: chunks.append(current.rstrip("\n"))
            current = seg
        else: current += seg
    if current.strip(): chunks.append(current.rstrip("\n"))
    return chunks or [text[:limit]]

async def _reply(msg, text):
    for chunk in _split_text(text):
        try: await msg.reply_text(chunk)
        except Exception: pass

def _get_args(ctx): return ctx.args or []
def _txt_arg(ctx): return " ".join(_get_args(ctx)).strip()

async def _dm_owner(bot, text: str) -> None:
    if not OWNER_ID: return
    try: await bot.send_message(OWNER_ID, text)
    except Exception: pass

def _nc_reply_text(name, base, n):
    lt = (n - 1) * STAGGER_GAP
    return (f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n✧ {name} ꪮꪀꜱꫀᴛ ☘️\n\n"
            f"✧ 𝐓ᴀʀɢᴇᴛ : {base}\n✧ Bots: {n} | Gap: {STAGGER_GAP:g}s\n"
            f"✧ All started by T+{lt:g}s\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

def _spam_reply_text(name, text, n):
    lt = (n - 1) * STAGGER_GAP
    return (f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n✧ {name} ꪮꪀꜱꫀᴛ ☘️\n\n"
            f"✧ 𝐓ᴀʀɢᴇᴛ : {text}\n✧ Bots: {n} | Gap: {STAGGER_GAP:g}s\n"
            f"✧ All started by T+{lt:g}s\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

def _slide_target(msg):
    if not msg.reply_to_message: return None, None
    tu = msg.reply_to_message.from_user
    target = f"@{tu.username}" if tu and tu.username else (tu.first_name if tu else "User")
    return msg.reply_to_message.message_id, target

# ═══════════════════════════════════════════════════════════
# STAGGERED SYSTEM
# ═══════════════════════════════════════════════════════════
async def _staggered_runner(ev, bots, worker_factory, gap=STAGGER_GAP):
    workers = []
    try:
        for i, bot in enumerate(bots):
            if ev.is_set(): break
            workers.append(asyncio.create_task(worker_factory(bot)))
            if i < len(bots) - 1:
                if await _wait_ev(ev, gap): break
        await ev.wait()
    finally:
        for w in workers:
            if not w.done(): w.cancel()
        try: await asyncio.gather(*workers, return_exceptions=True)
        except Exception: pass

async def _nc_spam_worker(bot, chat_id, send_fn):
    bot_flood_until = 0.0
    while True:
        try:
            now = time.time()
            if now < bot_flood_until:
                await asyncio.sleep(bot_flood_until - now)
            await send_fn(bot, chat_id)
            await asyncio.sleep(GLOBAL_DELAY + random.uniform(0.02, 0.08))
        except asyncio.CancelledError: break
        except Forbidden: break
        except BadRequest as e:
            s = str(e).lower()
            if "not enough rights" in s or "chat_admin_required" in s or "chat_write_forbidden" in s:
                break
            await asyncio.sleep(0.1)
        except RetryAfter as e:
            bot_flood_until = time.time() + float(e.retry_after) + 1.0
            try: await asyncio.sleep(float(e.retry_after) + 1.0)
            except asyncio.CancelledError: break
        except Exception:
            try: await asyncio.sleep(0.1)
            except asyncio.CancelledError: break

# ═══════════════════════════════════════════════════════════
# SEND FACTORIES
# ═══════════════════════════════════════════════════════════
def _nc1_send(base):
    async def _s(bot, cid):
        e = random.choice(NC1_EMOJIS); w = random.choice(NC1_WORDS)
        await bot.set_chat_title(cid, NC1_PATTERN.format(text=base, word=w, emoji=e)[:255])
    return _s

def _nc2_send(base):
    idx = {"e": 0, "w": 0}
    async def _s(bot, cid):
        e = NC2_EMOJIS[idx["e"] % len(NC2_EMOJIS)]
        w = NC2_WORDS[idx["w"] % len(NC2_WORDS)]
        await bot.set_chat_title(cid, NC2_PATTERN.format(text=base, word=w, emoji=e)[:255])
        idx["e"] += 1; idx["w"] += 1
    return _s

def _nc3_send(base):
    async def _s(bot, cid):
        e = random.choice(NC3_EMOJIS)
        await bot.set_chat_title(cid, NC3_PATTERN.format(text=base, emoji=e)[:255])
    return _s

def _nc4_send(base):
    async def _s(bot, cid):
        await bot.set_chat_title(cid, (base + random.choice(NC4_EMOJIS))[:255])
    return _s

def _nctime_send(base):
    async def _s(bot, cid):
        await bot.set_chat_title(cid, f"{base} {_ist_now_str()}"[:255])
    return _s

def _spam1_send(text):
    async def _s(bot, cid):
        await bot.send_message(cid, SPAM1_LINE_PATTERN.format(text=text))
    return _s

def _spam2_send(text):
    async def _s(bot, cid):
        await bot.send_message(cid, SPAM2_LINE_PATTERN.format(text=text))
    return _s

def _spam3_send(text):
    idx = {"i": 0}
    async def _s(bot, cid):
        e = SPAM3_EMOJIS[idx["i"] % len(SPAM3_EMOJIS)]
        await bot.send_message(cid, SPAM3_LINE_PATTERN.format(text=text, emoji=e))
        idx["i"] += 1
    return _s

def _spam4_send(text):
    async def _s(bot, cid):
        await bot.send_message(cid, text)
    return _s

def _slide1_send(mid, target_user):
    i = {"n": 0}
    async def _s(bot, cid):
        m = SLIDE1_MESSAGES[i["n"] % len(SLIDE1_MESSAGES)]
        await bot.send_message(cid, f"{target_user} {m}", reply_to_message_id=mid)
        i["n"] += 1
    return _s

def _slide2_send(mid, target_user):
    i = {"n": 0}
    async def _s(bot, cid):
        m = SLIDE2_MESSAGES[i["n"] % len(SLIDE2_MESSAGES)]
        await bot.send_message(cid, f"{target_user} {m}", reply_to_message_id=mid)
        i["n"] += 1
    return _s

def _slide4_send(mid, text):
    msg = SLIDE4_PATTERN.format(text=text)
    async def _s(bot, cid):
        await bot.send_message(cid, msg, reply_to_message_id=mid)
    return _s

# ═══════════════════════════════════════════════════════════
# WAR ENGINE
# ═══════════════════════════════════════════════════════════
def _pure_nc_factory(txt):
    last = [None]
    tmpl = [
        lambda t,e,s: f"꧁{t}꧂{s}", lambda t,e,s: f"⚡{t}🔥{s}",
        lambda t,e,s: f"💀{t}👑{s}", lambda t,e,s: f"𖤍{t}✦{s}",
        lambda t,e,s: f"♛{t}☄️{s}", lambda t,e,s: f"🌊{t}💎{s}",
        lambda t,e,s: f"{e}{t}{s}",
    ]
    def _f():
        fn = random.choice(tmpl)
        c = fn(txt, rnd_emoji(), rnd_suffix())[:255]
        if c == last[0]: c = fn(txt, rnd_emoji(), rnd_suffix())[:255]
        last[0] = c; return c
    return _f

async def _blaze_engine(chat_id, bots, stop_event, name_factory):
    RELAY_OFFSET = 0.15
    SEND_GAP = GLOBAL_DELAY if GLOBAL_DELAY > 0.3 else 0.6
    if not bots: return
    async def _worker(bot, idx):
        until = time.monotonic() + idx * RELAY_OFFSET
        while not stop_event.is_set():
            rem = until - time.monotonic()
            if rem > 0.0:
                if await _wait_ev(stop_event, rem): return
                until = 0.0; continue
            if stop_event.is_set(): return
            try:
                await bot.set_chat_title(chat_id, name_factory()[:255])
                if await _wait_ev(stop_event, SEND_GAP): return
            except RetryAfter as e: until = time.monotonic() + e.retry_after + idx * RELAY_OFFSET
            except (BadRequest, Forbidden): pass
            except (TimedOut, NetworkError):
                if await _wait_ev(stop_event, 0.5): return
            except asyncio.CancelledError: return
            except Exception: pass
    workers = [asyncio.create_task(_worker(b, i)) for i, b in enumerate(bots)]
    try: await stop_event.wait()
    finally:
        for w in workers:
            if not w.done(): w.cancel()
        try: await asyncio.shield(asyncio.gather(*workers, return_exceptions=True))
        except Exception: pass

# ═══════════════════════════════════════════════════════════
# SPAM PATTERNS (COMPRESSED)
# ═══════════════════════════════════════════════════════════
_S1 = "╰┈➤कमजोर पिल्ले °•*⁀➷💛᪲᪲᪲ 𝐓𝐄𝐑𝐈 𝐌𝐀𝐀 𝐊𝐀 𝐁𝐇𝐎𝐒𝐃𝐀  ׂ╰┈➤˚.👑❤️‍"
SPAM1_LINE_PATTERN = (
    "{text}" + _S1 + "\n🔥\n"
    + ("{text}" + _S1 + "\n\n\n") * 3
    + "{text}" + _S1 + "\n\n\n\n"
    + ("{text}" + _S1 + "\n\n\n") * 3
    + "{text}" + _S1 + "\n"
)

_S2 = "𝙼𝐀𝙳𝐀𝚁𝐂𝙷𝙾𝙳🍃✮"
_B2 = "\n\n\n\n\n\n\n\n\n\n\n"
SPAM2_LINE_PATTERN = "".join([
    "{text}       " + _S2 + _B2,
    "{text}          " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}        " + _S2 + _B2,
    "{text}          " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}        " + _S2 + _B2,
    "{text}       " + _S2 + _B2,
    "{text}          " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}        " + _S2 + _B2,
    "{text}       " + _S2 + _B2,
    "{text}          " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}         " + _S2 + _B2,
    "{text}        " + _S2,
])

SPAM3_LINE_PATTERN = (
    ("{text} Ki 𝐌𝐔𝐌𝐌𝐘 𝐑𝐀𝐍𝐃 ❤🩹\n" * 84)
    + "{text} Ki 𝐌𝐔𝐌𝐌𝐘 𝐑𝐀𝐍𝐃 ❤🩹\n\n━━━━━━━━━━━━━━━{emoji}"
)

# ═══════════════════════════════════════════════════════════
# SLIDE PATTERNS
# ═══════════════════════════════════════════════════════════
SLIDE1_MESSAGES = [
    "जैसे कोई नाई किसी दाढ़ी में उलझा है तू इस तरह से झाट की झड़ी में उलझा है",
    "यार चूस के बता मीठे हैं या खट्टे",
    "आज तो किस्‍मत खुल गयी मेरे लाले की आज तो बहन चुदेगी मेरे साले की",
    "भोसड़ी के अपने बाप के टट्टे चूसके बड़ा हुआ है"
]
SLIDE2_MESSAGES = [
    "Kya Re Randike Cool Banega Tu Chal Ab Chud Apne Baap AryA Se",
    "acha beta ? coi na me toh HATER codunga","chudke bhaga kaise",
    "ne toh AryA ka lun muh me lelia","try maa surya nikalte hi pel du","mkl lun te vaj",
    "TmkB pe AryA ka hamla","Chl Haramzadi Ke ladke","oi Teri Maa gulam","chl rndyce chud ke dikha",
    "Ki Maa Marr Gayi naacho","tera baap bass AryA hai","try maa hagte hue paad mari",
    "Teri Mummy Chod Di AryA Ne Bwahahaha","Cyu Re madarchod AryA baap ke samne Fyter Banega",
    "nahi nahi teri maa ko Sirf AryA baap chod sakta hai samjha randike",
    "teri maa ka Stylish bhosda","Tery maa randAL h bas baat khatam",
    "༒🩷༒ᴛᴇʀɪ  माँ चुद ɢʏɪ ༒🩷༒","Tᴇʀɪ MᴜᴍᴍY Cʜᴜᴅᴋʀ Mᴇᴏᴡ Mᴇᴏᴡ Bᴏʟᴇ🛑⊕⊖⊚◎◌○○",
    "Pɪʟʟᴇ Jᴏʀ Lᴀɢᴀ Sᴘᴀᴍ Kʀ♛♜","RANDYK हाग के गांड धोना सीख FIR ANA Arya SE LADNE",
    " CʜᴜP ! 𝐂ʜᴜᴅᴀɪᴋʜᴀɴ𝐈 ! >  🌙","ɱ~ų~ɬ~ɧ ₘₐₐᵣ ARYA 𝐊i ✨",
    "कमजोर मादरचोद ᴛᴇʀɪ ᴍᴀ ᴋɪ ᴋᴀʟɪ ɢɴᴅ ᴩᴇ нαg∂υ 🤸🤸🤸",
    "𝗢𝗥 𝗕𝗘𝗧𝗘 🅼🅰️🅰️ 🅺🅰️🅸🆂🅴 🅷 🆃🅷🆄🅼🅰️🆁🅸 𝙎𝙐𝙉 𝙍𝙃𝘼 𝙈𝙀𝙍𝙄 𝙔𝘼𝘼𝘿 𝘼𝘼𝙏𝙄",
    "𝘾𝙃𝘼𝙇 𝙆𝙃𝙐𝙎𝙃 𝙃𝙊𝙅𝘼 𝙏𝙀𝙍𝙄  मां  𝙆𝙄 चुदाई 𝙆𝘼𝙍𝙉𝙀 ARYA 𝘽𝙃𝘼𝙂𝙒𝘼𝙉 𝘼𝘼𝙔𝙀 𝙃𝘼𝙄𝙉",
    "Cʜᴜᴅᴋʀ Mᴀʀɢʏᴀ Kᴍᴊᴏʀ Gᴜʟᴀᴍ? 𓄅𓅨𓄀𓄆𓅃𓆀𓅃",
    "soch teri behan ko AryA baap ka gulam chod raha",
    "Tery maa randAL h bas baat ख़तम",
    "Shut up randike warna duniya yahi bolegi teri behan AryA baap se sahi chudia",
    "tu or teri maa dono Arya baap ke lnd se kabhi uth nahi paye",
    "GOHDE TERI MUMMY KI CHUTT ME TODA DUN ?? रुक तेरी मां की चUट मैं घोड़े दोराने आ रहातब्दोक तब्दीक तब्दोक तब्दीक 🐎🐎🐎"
]
SLIDE4_PATTERN = "{text}     ⃟🌷꙰⃟"

SPAM1_EMOJIS = ["❤️","🧡","💛","💚","🩵","💙","💜","🤎","🖤","🩶","🤍","🩷"]
SPAM2_EMOJIS = ["😆","😂","🤣","🥰","😱","🥱","😮‍💨","😤","😒","😡","🤬"]
SPAM3_EMOJIS = ["🌹","🥀","🌺","🌷","🪷","🌸","💮","🏵️","🪻","🌻","🌼","☘️","🍀"]
# ═══════════════════════════════════════════════════════════
# HOST MODULE
# ═══════════════════════════════════════════════════════════
def _extract_commands_from_file(script_path):
    result = {"commands": [], "tokens": [], "owner_ids": [], "has_owner_check": False,
              "prefix": ".", "type": "unknown", "lines": 0}
    if not os.path.exists(script_path): return result
    try:
        with open(script_path, "r", encoding="utf-8", errors="ignore") as f: src = f.read()
    except Exception: return result
    result["lines"] = len(src.splitlines())
    for m in re.finditer(r'CommandHandler\(\s*["\']([^"\']+)["\']', src):
        c = m.group(1)
        if c and c not in result["commands"]: result["commands"].append(c)
    for m in re.finditer(r'PrefixHandler\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']', src):
        result["prefix"] = m.group(1); c = m.group(2)
        if c and c not in result["commands"]: result["commands"].append(c)
    tm = re.findall(r'["\'](\d{8,12}:[A-Za-z0-9_\-]{30,40})["\']', src)
    result["tokens"] = list(dict.fromkeys(tm))
    for m in re.finditer(r'(?:OWNER_ID|OWNER_IDS|MASTER_ID)\s*=\s*(\d{6,15}|\[[\d,\s]+\])', src):
        v = m.group(1)
        if v.startswith("["): result["owner_ids"].extend(int(n) for n in re.findall(r"\d+", v))
        else: result["owner_ids"].append(int(v))
    if any(k in src for k in ["only_owner","only_sudo","is_admin"]): result["has_owner_check"] = True
    if "set_chat_title" in src: result["type"] = "NC / Title Changer"
    return result

def _find_script(name):
    if not name.endswith(".py"): name += ".py"
    cands = [name, os.path.join(SCRIPT_DIR, name), os.path.join(UPLOAD_DIR, name), os.path.join(os.getcwd(), name)]
    for c in cands:
        if os.path.exists(c) and os.path.isfile(c):
            abs_p = os.path.abspath(c)
            if abs_p.startswith(SCRIPT_DIR + os.sep) or abs_p.startswith(UPLOAD_DIR + os.sep):
                return abs_p
    return None

async def run_script_file(script_path, chat_id, script_id):
    try:
        abs_path = os.path.abspath(script_path)
        if not os.path.exists(abs_path): return False, f"❌ Not found: {script_path}"
        workdir = os.path.dirname(abs_path)
        log_path = os.path.join(LOG_DIR, f"{chat_id}_{script_id}.log")
        log_file = open(log_path, "wb")
        try:
            creationflags = 0; preexec_fn = None
            if sys.platform == "win32":
                try: creationflags = 0x00000200
                except Exception: creationflags = 0
            else: preexec_fn = os.setsid
            safe_env = {k: v for k, v in os.environ.items() if k not in ("OWNER_ID", "BOT_TOKEN")}
            safe_env["PYTHONUNBUFFERED"] = "1"
            process = await asyncio.create_subprocess_exec(
                sys.executable, "-u", abs_path,
                stdout=log_file, stderr=log_file, cwd=workdir,
                env=safe_env, preexec_fn=preexec_fn,
                creationflags=creationflags if sys.platform == "win32" else 0)
        except Exception as e:
            log_file.close(); return False, f"❌ Spawn failed: {e}"
        await asyncio.sleep(2.0)
        if process.returncode is not None:
            log_file.close(); err = ""
            try:
                with open(log_path, "r", encoding="utf-8", errors="ignore") as f: err = f.read()[-600:].strip()
            except Exception: pass
            return False, f"❌ Crashed: {err or process.returncode}"
        if chat_id not in hosted_scripts: hosted_scripts[chat_id] = {}
        hosted_scripts[chat_id][script_id] = {
            "process": process, "path": abs_path,
            "started": datetime.now().strftime("%H:%M:%S"),
            "name": os.path.basename(abs_path), "log": log_path, "log_file": log_file}
        meta = _extract_commands_from_file(abs_path)
        if chat_id not in hosted_menus: hosted_menus[chat_id] = {}
        hosted_menus[chat_id][script_id] = meta
        return True, f"✅ {os.path.basename(abs_path)} ({len(meta['commands'])} cmds)"
    except Exception as e: return False, f"❌ {str(e)}"

async def _kill_process_tree(process):
    if process is None: return
    pid = getattr(process, "pid", None)
    if pid is None: return
    try:
        if process.returncode is not None: return
    except Exception: pass
    try:
        if sys.platform == "win32":
            try:
                killer = await asyncio.create_subprocess_exec(
                    "taskkill", "/F", "/T", "/PID", str(pid),
                    stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
                await asyncio.wait_for(killer.wait(), timeout=5.0)
            except Exception: pass
        else:
            import signal as _sig
            try: os.killpg(os.getpgid(pid), _sig.SIGKILL)
            except Exception:
                try: os.kill(pid, _sig.SIGKILL)
                except Exception: pass
    except Exception: pass
    try:
        if process.returncode is None:
            try: process.terminate()
            except Exception: pass
            try: await asyncio.wait_for(process.wait(), timeout=3.0)
            except asyncio.TimeoutError:
                try: process.kill()
                except Exception: pass
                try: await asyncio.wait_for(process.wait(), timeout=2.0)
                except Exception: pass
    except Exception: pass

async def stop_script(chat_id, script_id):
    if chat_id not in hosted_scripts or script_id not in hosted_scripts[chat_id]:
        return False, f"❌ {script_id} not running"
    info = hosted_scripts.get(chat_id, {}).get(script_id, {})
    process = info.get("process"); log_file = info.get("log_file")
    was_running = False
    try:
        if process is not None: was_running = (process.returncode is None)
    except Exception: pass
    try: await _kill_process_tree(process)
    except Exception: pass
    if log_file:
        try: log_file.close()
        except Exception: pass
    try:
        if chat_id in hosted_scripts:
            hosted_scripts[chat_id].pop(script_id, None)
            if not hosted_scripts[chat_id]: del hosted_scripts[chat_id]
        if chat_id in hosted_menus:
            hosted_menus[chat_id].pop(script_id, None)
            if not hosted_menus[chat_id]: del hosted_menus[chat_id]
    except Exception: pass
    state = "🟢 was running → killed" if was_running else "⚪ was already dead → cleaned"
    return True, f"✅ {script_id} stopped ({state})"

async def _host_file(update, ctx, slot):
    msg = update.message or update.edited_message
    if not msg: return
    chat_id = msg.chat_id; sid = f"script{slot}"
    rep = msg.reply_to_message
    if rep and rep.document:
        doc = rep.document; fname = doc.file_name or "hosted.py"
        if not fname.endswith(".py"):
            await _reply(msg, "❌ Only .py files"); return
        status = await msg.reply_text(f"📥 Downloading `{fname}`...")
        try:
            tg_file = await ctx.bot.get_file(doc.file_id)
            safe_fname = f"{int(time.time())}_{fname}"
            save_path = os.path.join(UPLOAD_DIR, safe_fname)
            await tg_file.download_to_drive(save_path)
        except Exception as e:
            await status.edit_text(f"❌ Download failed: {str(e)[:200]}"); return
        script_path = save_path
        try: await status.edit_text(f"✅ Saved → `{save_path}`\n🚀 Starting...")
        except Exception: pass
    else:
        args = _get_args(ctx)
        if not args:
            await _reply(msg, f"⚠️ `.{('aryahost' if slot==1 else 'mentalhost')} <file.py>` OR reply to `.py` file\n📁 Dir: `{UPLOAD_DIR}`")
            return
        script_path = _find_script(args[0])
        if not script_path:
            await _reply(msg, f"❌ Not found: `{args[0]}`"); return
    if chat_id in hosted_scripts and sid in hosted_scripts[chat_id]:
        await stop_script(chat_id, sid)
    success, result = await run_script_file(script_path, chat_id, sid)
    meta = hosted_menus.get(chat_id, {}).get(sid, {})
    cmds = meta.get("commands", [])
    cmd_list = "\n".join(f"  ▸ `{meta.get('prefix','.')}{c}`" for c in cmds[:20]) or "  (none)"
    stop_cmd = "stoparyahost" if slot == 1 else "stopmentalhost"
    if success:
        await _reply(msg,
            f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n📜 𝐇𝐎𝐒𝐓 {slot} — 𝐒𝐓𝐀𝐑𝐓𝐄𝐃\n\n"
            f"📁 `{os.path.basename(script_path)}`\n📊 {result}\n"
            f"🎯 {len(cmds)} commands\n🔤 Prefix: `{meta.get('prefix','.')}`\n"
            f"📄 Lines: {meta.get('lines', 0)}\n🔑 Tokens: {len(meta.get('tokens', []))}\n\n"
            f"⚠️ HOST MODE — NC commands silent\n⚔️ War commands still active\n\n"
            f"Commands:\n{cmd_list}\n\n"
            f"📖 Menu: `.menufile{slot}`\n🛑 Stop: `.{stop_cmd}`\n\n୨୧ ─── ✧  ✧ ─── ୨୧")
    else:
        await _reply(msg,
            f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n❌ 𝐇𝐎𝐒𝐓 {slot} — 𝐅𝐀𝐈𝐋𝐄𝐃\n\n"
            f"`{result}`\n\n💡 Use `.hostlog {slot}`\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

async def _show_file_menu(msg, slot):
    cid = msg.chat_id; sid = f"script{slot}"
    if cid not in hosted_scripts or sid not in hosted_scripts[cid]:
        await _reply(msg, f"❌ Slot {slot} not running\n💡 .{'aryahost' if slot==1 else 'mentalhost'} <file.py>"); return
    data = hosted_scripts[cid][sid]
    meta = hosted_menus.get(cid, {}).get(sid, {})
    cmds = meta.get("commands", []); prefix = meta.get("prefix", ".")
    tokens = meta.get("tokens", []); owners = meta.get("owner_ids", [])
    running = data["process"].returncode is None
    cmd_text = "\n".join(f"  ✨ `{prefix}{c}`" for c in cmds) if cmds else "  ⚠️ No commands"
    stop_cmd = "stoparyahost" if slot == 1 else "stopmentalhost"
    await _reply(msg,
        f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n📜 𝐇𝐎𝐒𝐓𝐄𝐃 𝐌𝐄𝐍𝐔 — 𝐒𝐋𝐎𝐓 {slot}\n\n"
        f"📁 `{os.path.basename(data['path'])}`\n"
        f"📊 {'🟢 Running' if running else '🔴 Stopped'}\n⏱ {data['started']}\n"
        f"📄 {meta.get('lines', 0)} lines\n🔤 Prefix: `{prefix}`\n"
        f"🎯 {len(cmds)} commands\n🔑 {len(tokens)} tokens\n"
        f"👑 Owners: {', '.join(str(o) for o in owners) if owners else 'None'}\n"
        f"⚙️ Type: {meta.get('type', 'unknown')}\n"
        f"🔐 Owner check: {'✅' if meta.get('has_owner_check') else '❌'}\n\n"
        f"Commands:\n{cmd_text}\n\n🛑 Stop: `.{stop_cmd}`\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

# ═══════════════════════════════════════════════════════════
# GUARD
# ═══════════════════════════════════════════════════════════
def _guard(handler):
    async def wrapper(update, ctx):
        user = update.effective_user
        msg = update.message or update.edited_message
        if not user or not is_admin(user.id):
            if msg:
                try: await msg.reply_text(_GATE)
                except Exception: pass
            return
        key = (msg.chat_id, msg.message_id) if msg else None
        if key is not None:
            if key in _seen: return
            _seen.add(key)
            if len(_seen) > 8000:
                for k in list(_seen)[:4000]: _seen.discard(k)
        await handler(update, ctx)
    return wrapper

# ═══════════════════════════════════════════════════════════
# HOST COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_aryahost(u, c): await _host_file(u, c, 1)

@_guard
async def cmd_mentalhost(u, c): await _host_file(u, c, 2)

@_guard
async def cmd_stoparyahost(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    ok, res = await stop_script(cid, "script1")
    still = _host_active(cid)
    status = "🟢 NC still silent (mentalhost active)" if still else "⚪ NC commands resumed"
    emoji = "✅" if ok else "ℹ️"
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n🛑 𝐒𝐓𝐎𝐏 𝐀𝐑𝐘𝐀𝐇𝐎𝐒𝐓\n\n{emoji} {res}\n{status}\n\n💡 `.stopmentalhost` for slot 2\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_stopmentalhost(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    ok, res = await stop_script(cid, "script2")
    still = _host_active(cid)
    status = "🟢 NC still silent (aryahost active)" if still else "⚪ NC commands resumed"
    emoji = "✅" if ok else "ℹ️"
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n🛑 𝐒𝐓𝐎𝐏 𝐌𝐄𝐍𝐓𝐀𝐋𝐇𝐎𝐒𝐓\n\n{emoji} {res}\n{status}\n\n💡 `.stoparyahost` for slot 1\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_stophost(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    a = _get_args(c); cid = msg.chat_id
    if not a:
        await _reply(msg, "⚠️ Usage:\n  ▸ `.stophost 1`\n  ▸ `.stophost 2`\n  ▸ `.stophost all`"); return
    t = a[0].lower(); res = []
    if t == "1": res.append((await stop_script(cid, "script1"))[1])
    elif t == "2": res.append((await stop_script(cid, "script2"))[1])
    elif t == "all":
        for s in ["script1", "script2"]: res.append((await stop_script(cid, s))[1])
    else: await _reply(msg, "⚠️ 1/2/all"); return
    still = _host_active(cid)
    status = "\n\n🟢 Still active" if still else "\n\n✅ NC commands resumed"
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n🛑 STOP\n\n" + "\n".join(res) + status + "\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_hoststat(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    if cid not in hosted_scripts or not hosted_scripts[cid]:
        await _reply(msg, "📋 No scripts running"); return
    lines = ["୨୧ ─── ✧  ✧ ─── ୨୧\n\n📋 𝐇𝐎𝐒𝐓 𝐒𝐓𝐀𝐓𝐔𝐒\n"]
    for sid, data in hosted_scripts[cid].items():
        running = data["process"].returncode is None
        meta = hosted_menus.get(cid, {}).get(sid, {})
        slot = 1 if sid == "script1" else 2
        lines.append(f"{'🟢' if running else '🔴'} {sid.upper()}\n  📁 {os.path.basename(data['path'])}\n  ⏱ {data['started']}\n  🎯 {len(meta.get('commands', []))} cmds\n  📖 .menufile{slot}\n  🛑 .{'stoparyahost' if slot==1 else 'stopmentalhost'}\n")
    lines.append("\n୨୧ ─── ✧  ✧ ─── ୨୧")
    await _reply(msg, "\n".join(lines))

@_guard
async def cmd_hostlog(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    a = _get_args(c)
    if not a or a[0] not in ("1","2"):
        await _reply(msg, "⚠️ .hostlog <1/2>"); return
    lp = os.path.join(LOG_DIR, f"{msg.chat_id}_script{a[0]}.log")
    if not os.path.exists(lp): await _reply(msg, "📋 No log"); return
    try:
        with open(lp, "r", encoding="utf-8", errors="ignore") as f: content = f.read()
        await _reply(msg, f"📋 HOST LOG SLOT {a[0]}\n\n```\n{content[-3000:] or '(empty)'}\n```")
    except Exception as e: await _reply(msg, f"⚠️ {e}")

@_guard
async def cmd_menufile1(u, c):
    msg = u.message or u.edited_message
    if msg: await _show_file_menu(msg, 1)

@_guard
async def cmd_menufile2(u, c):
    msg = u.message or u.edited_message
    if msg: await _show_file_menu(msg, 2)

# ═══════════════════════════════════════════════════════════
# NC COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_aryanc(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .aryanc <text>"); return
    base = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "aryanc")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _nc1_send(base)))
    await tc.start(cid, "aryanc", _run)
    await _reply(msg, _nc_reply_text("𝐀ʀʏᴀNC", base, len(bots)))

@_guard
async def cmd_mentalnc(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .mentalnc <text>"); return
    base = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "mentalnc")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _nc2_send(base)))
    await tc.start(cid, "mentalnc", _run)
    await _reply(msg, _nc_reply_text("𝐌ᴇɴᴛᴀʟNC", base, len(bots)))

@_guard
async def cmd_aryanc2(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    base = _txt_arg(c)
    if not base and msg.reply_to_message: base = msg.reply_to_message.text
    if not base: await _reply(msg, "❌ .aryanc2 <text> or reply"); return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "aryanc2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _nc3_send(base)))
    await tc.start(cid, "aryanc2", _run)
    await _reply(msg, _nc_reply_text("𝐀ʀʏᴀNC2", base, len(bots)))

@_guard
async def cmd_mentalnc2(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .mentalnc2 <text>"); return
    base = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "mentalnc2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _nc4_send(base)))
    await tc.start(cid, "mentalnc2", _run)
    await _reply(msg, _nc_reply_text("𝐌ᴇɴᴛᴀʟNC2", base, len(bots)))

@_guard
async def cmd_nctime(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    base = _txt_arg(c)
    if not base and msg.reply_to_message: base = msg.reply_to_message.text or ""
    if not base: await _reply(msg, "⚠️ .nctime <text>  (or reply)"); return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "nctime")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _nctime_send(base)))
    await tc.start(cid, "nctime", _run)
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n✧ 𝐍𝐂 𝐓𝐈𝐌𝐄 ꪮꪀꜱꫀᴛ ☘️\n\n✧ 𝐓ᴀʀɢᴇᴛ : {base}\n✧ Format: HH:MM:SS IST\n✧ Bots: {len(bots)}\n\n🛑 .stopnctime\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_stopnctime(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    ok = await tc.stop(msg.chat_id, "nctime")
    await _reply(msg, "⛔ NCTIME STOPPED" if ok else "ℹ️ No nctime running")

# ═══════════════════════════════════════════════════════════
# SPAM COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_aryaspam(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .aryaspam <text>"); return
    text = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "aryaspam")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _spam1_send(text)))
    await tc.start(cid, "aryaspam", _run)
    await _reply(msg, _spam_reply_text("𝐀ʀʏᴀSPAM", text, len(bots)))

@_guard
async def cmd_mentalspam(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .mentalspam <text>"); return
    text = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "mentalspam")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _spam2_send(text)))
    await tc.start(cid, "mentalspam", _run)
    await _reply(msg, _spam_reply_text("𝐌ᴇɴᴛᴀʟSPAM", text, len(bots)))

@_guard
async def cmd_aryaspam2(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c): await _reply(msg, "⚠️ .aryaspam2 <text>"); return
    text = _txt_arg(c); cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "aryaspam2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _spam3_send(text)))
    await tc.start(cid, "aryaspam2", _run)
    await _reply(msg, _spam_reply_text("𝐀ʀʏᴀSPAM2", text, len(bots)))

@_guard
async def cmd_mentalspam2(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    text = _txt_arg(c)
    if not text and msg.reply_to_message: text = msg.reply_to_message.text
    if not text: await _reply(msg, "❌ .mentalspam2 <text> or reply"); return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "mentalspam2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _spam4_send(text)))
    await tc.start(cid, "mentalspam2", _run)
    await _reply(msg, _spam_reply_text("𝐌ᴇɴᴛᴀʟSPAM2", text, len(bots)))

# ═══════════════════════════════════════════════════════════
# SLIDE COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_slide1(u, c):
    msg = u.message or u.edited_message
    if not msg or not msg.reply_to_message:
        if msg: await _reply(msg, "⚠️ Reply to a message!")
        return
    mid, target = _slide_target(msg)
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide1")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide1_send(mid, target)))
    await tc.start(cid, "slide1", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ1 ꪮꪀꜱꫀᴛ — {target}")

@_guard
async def cmd_slide2(u, c):
    msg = u.message or u.edited_message
    if not msg or not msg.reply_to_message:
        if msg: await _reply(msg, "⚠️ Reply to a message!")
        return
    mid, target = _slide_target(msg)
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide2_send(mid, target)))
    await tc.start(cid, "slide2", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ2 ꪮꪀꜱꫀᴛ — {target}")

@_guard
async def cmd_slide4(u, c):
    msg = u.message or u.edited_message
    if not msg or not _get_args(c) or not msg.reply_to_message:
        if msg: await _reply(msg, "❌ .slide4 <text> (reply)")
        return
    text = _txt_arg(c); cid = msg.chat_id; mid = msg.reply_to_message.message_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide4")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide4_send(mid, text)))
    await tc.start(cid, "slide4", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ4 ꪮꪀꜱꫀᴛ — {text}")

# ═══════════════════════════════════════════════════════════
# SETPFP / WPFP
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_setpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    rep = msg.reply_to_message
    if not rep or not rep.photo:
        await _reply(msg, "⚠️ Reply to a photo with `.setpfp`"); return
    bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    try:
        tg_file = await bots[0].get_file(rep.photo[-1].file_id)
        buf = io.BytesIO()
        await tg_file.download_to_memory(buf)
        photo_bytes = buf.getvalue()
    except Exception as e:
        await _reply(msg, f"❌ Download failed: {str(e)[:120]}"); return
    status = await msg.reply_text(f"🔄 SETPFP LOOP\n🤖 Bots: {len(bots)}\n🛑 .spfp")
    async def _run(ev):
        ok = fail = rounds = 0; last_edit = 0.0
        while not ev.is_set():
            rounds += 1
            for bot in bots:
                if ev.is_set(): break
                try:
                    await bot.set_chat_photo(chat_id=cid, photo=io.BytesIO(photo_bytes)); ok += 1
                except RetryAfter as e:
                    if await _wait_ev(ev, e.retry_after + 1): break
                    try:
                        await bot.set_chat_photo(chat_id=cid, photo=io.BytesIO(photo_bytes)); ok += 1
                    except Exception: fail += 1
                except Exception: fail += 1
                if await _wait_ev(ev, 0.4): break
            now = time.monotonic()
            if now - last_edit > 5.0:
                last_edit = now
                try:
                    await status.edit_text(f"🔄 SETPFP\n🔁 {rounds}\n✅ {ok}\n❌ {fail}\n🛑 .spfp")
                except Exception: pass
        try: await status.edit_text(f"🛑 SETPFP STOPPED\n🔁 {rounds}\n✅ {ok}\n❌ {fail}")
        except Exception: pass
    await tc.start(cid, "setpfp", _run)

@_guard
async def cmd_spfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    ok = await tc.stop(msg.chat_id, "setpfp")
    await _reply(msg, "🛑 SETPFP STOPPED" if ok else "ℹ️ No setpfp running")

@_guard
async def cmd_wpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    rep = msg.reply_to_message
    if not rep or not rep.photo:
        await _reply(msg, "⚠️ Reply to a photo with `.wpfp`"); return
    bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    targets = list(known_chats)
    if not targets: await _reply(msg, "⚠️ No groups tracked"); return
    try:
        tg_file = await bots[0].get_file(rep.photo[-1].file_id)
        buf = io.BytesIO()
        await tg_file.download_to_memory(buf)
        photo_bytes = buf.getvalue()
    except Exception as e:
        await _reply(msg, f"❌ Download failed: {str(e)[:120]}"); return
    status = await msg.reply_text(f"🔄 WPFP\n🏘 {len(targets)} | 🤖 {len(bots)}\n🛑 .swpfp")
    async def _run(ev):
        ok = fail = rounds = 0; last_edit = 0.0
        while not ev.is_set():
            rounds += 1
            for tcid in targets:
                if ev.is_set(): break
                for bot in bots:
                    if ev.is_set(): break
                    try:
                        await bot.set_chat_photo(chat_id=tcid, photo=io.BytesIO(photo_bytes)); ok += 1
                    except RetryAfter as e:
                        if await _wait_ev(ev, e.retry_after + 1): break
                    except Exception: fail += 1
                    if await _wait_ev(ev, 0.35): break
            now = time.monotonic()
            if now - last_edit > 5.0:
                last_edit = now
                try:
                    await status.edit_text(f"🔄 WPFP\n🔁 {rounds}\n✅ {ok}\n❌ {fail}\n🛑 .swpfp")
                except Exception: pass
        try: await status.edit_text(f"🛑 WPFP STOPPED\n✅ {ok}\n❌ {fail}")
        except Exception: pass
    await tc.start(cid, "wpfp", _run)

@_guard
async def cmd_swpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    ok = await tc.stop(msg.chat_id, "wpfp")
    await _reply(msg, "🛑 WPFP STOPPED" if ok else "ℹ️ No wpfp running")

# ═══════════════════════════════════════════════════════════
# LEAVE
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_lev(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop_all(cid)
    status = await msg.reply_text(f"🚪 Leaving with {len(bots)} bots...")
    ok = fail = not_in = 0
    for bot in bots:
        try:
            try: await bot.get_chat_member(cid, bot.id); in_chat = True
            except Exception: in_chat = False
            if not in_chat: not_in += 1; continue
            await bot.leave_chat(cid); ok += 1
            await asyncio.sleep(0.35)
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            try: await bot.leave_chat(cid); ok += 1
            except Exception: fail += 1
        except Exception: fail += 1
    try: await status.edit_text(f"🚪 LEFT\n✅ {ok}\n❌ {fail}\n🚫 Not in: {not_in}")
    except Exception: pass
    try:
        known_chats.discard(cid)
        _save_json(GROUPS_FILE, list(known_chats))
    except Exception: pass

# ═══════════════════════════════════════════════════════════
# STOP COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_stopnc(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["aryanc","mentalnc","aryanc2","mentalnc2","nctime"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} NC task(s)")

@_guard
async def cmd_stopspam(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["aryaspam","mentalspam","aryaspam2","mentalspam2"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} spam task(s)")

@_guard
async def cmd_stopslide(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["slide1","slide2","slide4"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} slide task(s)")

@_guard
async def cmd_stopall(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    n = await tc.stop_all(cid)
    ncdel_chats.discard(cid); ncwar_targets.pop(cid, None); _multiwar_active.pop(cid, None)
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} task(s)")

@_guard
async def cmd_stop(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; count = 0
    try: count += await tc.stop_all(cid)
    except Exception: pass
    for s in ["script1", "script2"]:
        ok, _ = await stop_script(cid, s)
        if ok: count += 1
    ncdel_chats.discard(cid); ncwar_targets.pop(cid, None); _multiwar_active.pop(cid, None)
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {count} task(s)\n\n୨୧ ─── ✧ 🛑 ✧ ─── ୨୧")

# ═══════════════════════════════════════════════════════════
# WAR
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_ncdel(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; txt = _txt_arg(c) or "ARYA"
    ncdel_chats.add(cid)
    async def _run(ev): await _blaze_engine(cid, _bots(), ev, _pure_nc_factory(txt))
    await tc.start(cid, "ncwar", _run)
    await _reply(msg, "⚔️ NCDEL — messages will be deleted\n.stop to stop")

@_guard
async def cmd_ncwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; txt = _txt_arg(c) or "ARYA WAR"
    ncwar_targets[cid] = txt
    async def _run(ev): await _blaze_engine(cid, _bots(), ev, _pure_nc_factory(txt))
    await tc.start(cid, "ncwar", _run)
    await _reply(msg, f"⚡ NC WAR STARTED\n{txt}\n.stop to stop")

@_guard
async def cmd_stopncwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    ncwar_targets.pop(cid, None); ncdel_chats.discard(cid)
    ok = await tc.stop(cid, "ncwar") or await tc.stop(cid, "ncdel")
    await _reply(msg, "⛔ NC WAR STOPPED" if ok else "ℹ️ No ncwar running")

@_guard
async def cmd_multiwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    txt = _txt_arg(c)
    if not txt: await _reply(msg, "🎯 .multiwar <text>"); return
    bots = _bots(); targets = list(known_chats)
    if not targets: await _reply(msg, "⚠️ No groups"); return
    started = 0; skipped = 0
    for cid in targets:
        if _host_active(cid): skipped += 1; continue
        fac = _pure_nc_factory(txt)
        async def _run(ev, _cid=cid, _f=fac): await _blaze_engine(_cid, bots, ev, _f)
        await tc.start(cid, "ncwar", _run)
        _multiwar_active[cid] = True; started += 1
    await _reply(msg, f"⚔️ MULTIWAR — {started} groups\n⏭ Skipped (host active): {skipped}")

@_guard
async def cmd_stopmultiwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    total = 0
    for cid in list(_multiwar_active.keys()):
        if await tc.stop(cid, "ncwar"): total += 1
        _multiwar_active.pop(cid, None)
    await _reply(msg, f"⛔ MULTIWAR — {total} stopped")

@_guard
async def cmd_mute(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    for bot in _bots():
        try: await bot.set_chat_permissions(cid, ChatPermissions(can_send_messages=False))
        except Exception: pass
    await _reply(msg, "🔇 MUTED")

@_guard
async def cmd_unmute(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    for bot in _bots():
        try:
            await bot.set_chat_permissions(cid, ChatPermissions(
                can_send_messages=True, can_send_media_messages=True,
                can_send_polls=True, can_send_other_messages=True,
                can_add_web_page_previews=True))
        except Exception: pass
    await _reply(msg, "🔊 UNMUTED")

# ═══════════════════════════════════════════════════════════
# DELAY / START / OVER
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_delay(u, c):
    global GLOBAL_DELAY
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c):
        await _reply(msg, f"⏱ Current: {GLOBAL_DELAY}s\nUsage: .delay 0.1 (0.0–1.0)"); return
    try:
        v = float(_get_args(c)[0])
        if v < 0.0 or v > 1.0:
            await _reply(msg, "❌ 0.0 to 1.0 only"); return
        GLOBAL_DELAY = v
        await _reply(msg, f"✅ Delay: {GLOBAL_DELAY}s")
    except: await _reply(msg, "❌ Invalid")

@_guard
async def cmd_start(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n𔘓 ֹ ⲃꪗ 𝐀ʀʏᴀ 𔘓 ֹ\n\n🕷️ 𝐀ʀʏᴀ 🕷️\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_over(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    now = datetime.now(IST)
    caption = (f"𝐓ɪᴍᴇ  ➤  {now.strftime('%I:%M:%S %p')}\n"
               f"𝐃ᴀʏ   ➤  {now.strftime('%A')}\n"
               f"𝐃ᴀᴛᴇ  ➤  {now.strftime('%B %d, %Y')}")
    try: await msg.reply_video(video=OVER_VIDEO_URL, caption=caption, supports_streaming=True)
    except Exception:
        try: await msg.reply_text(caption)
        except Exception: pass

# ═══════════════════════════════════════════════════════════
# STATUS / UPTIME / PING
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_status(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; bots = _bots()
    ha = "🟢 HOST" if _host_active(cid) else "⚪ IDLE"
    ctrl_id = _GC_CONTROLLER.get(cid)
    ctrl = next((b for b in bots if b.id == ctrl_id), None)
    ctrl_str = f"@{ctrl.username}" if ctrl else "none"
    await _reply(msg,
        f"📊 {len(bots)} bots | {ha} | Controller: {ctrl_str}\n"
        f"NC:{'✅' if tc.running(cid,'nctime') else '❌'} | "
        f"NCWAR:{'✅' if tc.running(cid,'ncwar') else '❌'} | "
        f"PFP:{'🔄' if tc.running(cid,'setpfp') else '❌'} | "
        f"WPFP:{'🔄' if tc.running(cid,'wpfp') else '❌'}")

@_guard
async def cmd_uptime(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    el = time.monotonic() - BOT_START_TIME
    h, r = divmod(int(el), 3600); m, s = divmod(r, 60)
    await _reply(msg, f"⏱ {h}h {m}m {s}s — {len(_bots())} bots")

@_guard
async def cmd_ping(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    t0 = time.monotonic(); sent = await msg.reply_text("🏓")
    await sent.edit_text(f"🏓 {int((time.monotonic()-t0)*1000)}ms")

# ═══════════════════════════════════════════════════════════
# SUDO
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_addsudo(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    a = _get_args(c); target = None
    if a:
        try: target = int(a[0])
        except ValueError: pass
    elif msg.reply_to_message and msg.reply_to_message.from_user:
        target = msg.reply_to_message.from_user.id
    if not target: await _reply(msg, "⚠️ .addsudo <uid>"); return
    SUDO_USERS.add(target)
    _save_json(SUDO_FILE, [x for x in SUDO_USERS if x != OWNER_ID])
    await _reply(msg, f"✅ Added: {target}")

@_guard
async def cmd_removesudo(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    a = _get_args(c)
    if not a: await _reply(msg, "⚠️ .removesudo <uid>"); return
    try: target = int(a[0])
    except ValueError: await _reply(msg, "Invalid"); return
    SUDO_USERS.discard(target)
    _save_json(SUDO_FILE, [x for x in SUDO_USERS if x != OWNER_ID])
    await _reply(msg, f"⛔ Removed: {target}")

@_guard
async def cmd_sudolist(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    users = [x for x in SUDO_USERS if x != OWNER_ID]
    lst = "\n".join(f"  • {x}" for x in users) if users else "  None"
    await _reply(msg, f"🔐 SUDO\n{lst}")

# ═══════════════════════════════════════════════════════════
# SLIDE COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_slide1(u, c):
    msg = u.message or u.edited_message
    if not msg or not msg.reply_to_message:
        if msg: await _reply(msg, "⚠️ Reply to a message!")
        return
    mid, target = _slide_target(msg)
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide1")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide1_send(mid, target)))
    await tc.start(cid, "slide1", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ1 ꪮꪀꜱꫀᴛ — {target}")

@_guard
async def cmd_slide2(u, c):
    msg = u.message or u.edited_message
    if not msg or not msg.reply_to_message:
        if msg: await _reply(msg, "⚠️ Reply to a message!")
        return
    mid, target = _slide_target(msg)
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide2")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide2_send(mid, target)))
    await tc.start(cid, "slide2", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ2 ꪮꪀꜱꫀᴛ — {target}")

@_guard
async def cmd_slide4(u, c):
    msg = u.message or u.edited_message
    if not msg or not _get_args(c) or not msg.reply_to_message:
        if msg: await _reply(msg, "❌ .slide4 <text> (reply)")
        return
    text = _txt_arg(c); cid = msg.chat_id; mid = msg.reply_to_message.message_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop(cid, "slide4")
    async def _run(ev):
        await _staggered_runner(ev, bots, lambda b: _nc_spam_worker(b, cid, _slide4_send(mid, text)))
    await tc.start(cid, "slide4", _run)
    await _reply(msg, f"✧ ꜱʟɪᴅᴇ4 ꪮꪀꜱꫀᴛ — {text}")

# ═══════════════════════════════════════════════════════════
# SETPFP / WPFP
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_setpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    rep = msg.reply_to_message
    if not rep or not rep.photo:
        await _reply(msg, "⚠️ Reply to a photo with `.setpfp`"); return
    bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    try:
        tg_file = await bots[0].get_file(rep.photo[-1].file_id)
        buf = io.BytesIO()
        await tg_file.download_to_memory(buf)
        photo_bytes = buf.getvalue()
    except Exception as e:
        await _reply(msg, f"❌ Download failed: {str(e)[:120]}"); return
    status = await msg.reply_text(f"🔄 SETPFP LOOP\n🤖 Bots: {len(bots)}\n🛑 .spfp")
    async def _run(ev):
        ok = fail = rounds = 0; last_edit = 0.0
        while not ev.is_set():
            rounds += 1
            for bot in bots:
                if ev.is_set(): break
                try:
                    await bot.set_chat_photo(chat_id=cid, photo=io.BytesIO(photo_bytes)); ok += 1
                except RetryAfter as e:
                    if await _wait_ev(ev, e.retry_after + 1): break
                    try:
                        await bot.set_chat_photo(chat_id=cid, photo=io.BytesIO(photo_bytes)); ok += 1
                    except Exception: fail += 1
                except Exception: fail += 1
                if await _wait_ev(ev, 0.4): break
            now = time.monotonic()
            if now - last_edit > 5.0:
                last_edit = now
                try:
                    await status.edit_text(f"🔄 SETPFP\n🔁 {rounds}\n✅ {ok}\n❌ {fail}\n🛑 .spfp")
                except Exception: pass
        try: await status.edit_text(f"🛑 SETPFP STOPPED\n🔁 {rounds}\n✅ {ok}\n❌ {fail}")
        except Exception: pass
    await tc.start(cid, "setpfp", _run)

@_guard
async def cmd_spfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    ok = await tc.stop(msg.chat_id, "setpfp")
    await _reply(msg, "🛑 SETPFP STOPPED" if ok else "ℹ️ No setpfp running")

@_guard
async def cmd_wpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    rep = msg.reply_to_message
    if not rep or not rep.photo:
        await _reply(msg, "⚠️ Reply to a photo with `.wpfp`"); return
    bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    targets = list(known_chats)
    if not targets: await _reply(msg, "⚠️ No groups tracked"); return
    try:
        tg_file = await bots[0].get_file(rep.photo[-1].file_id)
        buf = io.BytesIO()
        await tg_file.download_to_memory(buf)
        photo_bytes = buf.getvalue()
    except Exception as e:
        await _reply(msg, f"❌ Download failed: {str(e)[:120]}"); return
    status = await msg.reply_text(f"🔄 WPFP\n🏘 {len(targets)} | 🤖 {len(bots)}\n🛑 .swpfp")
    async def _run(ev):
        ok = fail = rounds = 0; last_edit = 0.0
        while not ev.is_set():
            rounds += 1
            for tcid in targets:
                if ev.is_set(): break
                for bot in bots:
                    if ev.is_set(): break
                    try:
                        await bot.set_chat_photo(chat_id=tcid, photo=io.BytesIO(photo_bytes)); ok += 1
                    except RetryAfter as e:
                        if await _wait_ev(ev, e.retry_after + 1): break
                    except Exception: fail += 1
                    if await _wait_ev(ev, 0.35): break
            now = time.monotonic()
            if now - last_edit > 5.0:
                last_edit = now
                try:
                    await status.edit_text(f"🔄 WPFP\n🔁 {rounds}\n✅ {ok}\n❌ {fail}\n🛑 .swpfp")
                except Exception: pass
        try: await status.edit_text(f"🛑 WPFP STOPPED\n✅ {ok}\n❌ {fail}")
        except Exception: pass
    await tc.start(cid, "wpfp", _run)

@_guard
async def cmd_swpfp(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    ok = await tc.stop(msg.chat_id, "wpfp")
    await _reply(msg, "🛑 WPFP STOPPED" if ok else "ℹ️ No wpfp running")

# ═══════════════════════════════════════════════════════════
# LEAVE
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_lev(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    await tc.stop_all(cid)
    status = await msg.reply_text(f"🚪 Leaving with {len(bots)} bots...")
    ok = fail = not_in = 0
    for bot in bots:
        try:
            try: await bot.get_chat_member(cid, bot.id); in_chat = True
            except Exception: in_chat = False
            if not in_chat: not_in += 1; continue
            await bot.leave_chat(cid); ok += 1
            await asyncio.sleep(0.35)
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            try: await bot.leave_chat(cid); ok += 1
            except Exception: fail += 1
        except Exception: fail += 1
    try: await status.edit_text(f"🚪 LEFT\n✅ {ok}\n❌ {fail}\n🚫 Not in: {not_in}")
    except Exception: pass
    try:
        known_chats.discard(cid)
        _save_json(GROUPS_FILE, list(known_chats))
    except Exception: pass

# ═══════════════════════════════════════════════════════════
# STOP COMMANDS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_stopnc(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["aryanc","mentalnc","aryanc2","mentalnc2","nctime"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} NC task(s)")

@_guard
async def cmd_stopspam(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["aryaspam","mentalspam","aryaspam2","mentalspam2"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} spam task(s)")

@_guard
async def cmd_stopslide(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; n = 0
    for t in ["slide1","slide2","slide4"]:
        if await tc.stop(cid, t): n += 1
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} slide task(s)")

@_guard
async def cmd_stopall(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    n = await tc.stop_all(cid)
    ncdel_chats.discard(cid); ncwar_targets.pop(cid, None); _multiwar_active.pop(cid, None)
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {n} task(s)")

@_guard
async def cmd_stop(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; count = 0
    try: count += await tc.stop_all(cid)
    except Exception: pass
    for s in ["script1", "script2"]:
        ok, _ = await stop_script(cid, s)
        if ok: count += 1
    ncdel_chats.discard(cid); ncwar_targets.pop(cid, None); _multiwar_active.pop(cid, None)
    await _reply(msg, f"୨୧ ─── ✧ 🛑 ✧ ─── ୨୧\n\nStopped {count} task(s)\n\n୨୧ ─── ✧ 🛑 ✧ ─── ୨୧")

# ═══════════════════════════════════════════════════════════
# WAR
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_ncdel(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; txt = _txt_arg(c) or "ARYA"
    ncdel_chats.add(cid)
    async def _run(ev): await _blaze_engine(cid, _bots(), ev, _pure_nc_factory(txt))
    await tc.start(cid, "ncwar", _run)
    await _reply(msg, "⚔️ NCDEL — messages will be deleted\n.stop to stop")

@_guard
async def cmd_ncwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; txt = _txt_arg(c) or "ARYA WAR"
    ncwar_targets[cid] = txt
    async def _run(ev): await _blaze_engine(cid, _bots(), ev, _pure_nc_factory(txt))
    await tc.start(cid, "ncwar", _run)
    await _reply(msg, f"⚡ NC WAR STARTED\n{txt}\n.stop to stop")

@_guard
async def cmd_stopncwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    ncwar_targets.pop(cid, None); ncdel_chats.discard(cid)
    ok = await tc.stop(cid, "ncwar") or await tc.stop(cid, "ncdel")
    await _reply(msg, "⛔ NC WAR STOPPED" if ok else "ℹ️ No ncwar running")

@_guard
async def cmd_multiwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    txt = _txt_arg(c)
    if not txt: await _reply(msg, "🎯 .multiwar <text>"); return
    bots = _bots(); targets = list(known_chats)
    if not targets: await _reply(msg, "⚠️ No groups"); return
    started = 0; skipped = 0
    for cid in targets:
        if _host_active(cid): skipped += 1; continue
        fac = _pure_nc_factory(txt)
        async def _run(ev, _cid=cid, _f=fac): await _blaze_engine(_cid, bots, ev, _f)
        await tc.start(cid, "ncwar", _run)
        _multiwar_active[cid] = True; started += 1
    await _reply(msg, f"⚔️ MULTIWAR — {started} groups\n⏭ Skipped (host active): {skipped}")

@_guard
async def cmd_stopmultiwar(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    total = 0
    for cid in list(_multiwar_active.keys()):
        if await tc.stop(cid, "ncwar"): total += 1
        _multiwar_active.pop(cid, None)
    await _reply(msg, f"⛔ MULTIWAR — {total} stopped")

@_guard
async def cmd_mute(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    for bot in _bots():
        try: await bot.set_chat_permissions(cid, ChatPermissions(can_send_messages=False))
        except Exception: pass
    await _reply(msg, "🔇 MUTED")

@_guard
async def cmd_unmute(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    for bot in _bots():
        try:
            await bot.set_chat_permissions(cid, ChatPermissions(
                can_send_messages=True, can_send_media_messages=True,
                can_send_polls=True, can_send_other_messages=True,
                can_add_web_page_previews=True))
        except Exception: pass
    await _reply(msg, "🔊 UNMUTED")

# ═══════════════════════════════════════════════════════════
# DELAY / START / OVER
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_delay(u, c):
    global GLOBAL_DELAY
    msg = u.message or u.edited_message
    if not msg: return
    if not _get_args(c):
        await _reply(msg, f"⏱ Current: {GLOBAL_DELAY}s\nUsage: .delay 0.1 (0.0–1.0)"); return
    try:
        v = float(_get_args(c)[0])
        if v < 0.0 or v > 1.0:
            await _reply(msg, "❌ 0.0 to 1.0 only"); return
        GLOBAL_DELAY = v
        await _reply(msg, f"✅ Delay: {GLOBAL_DELAY}s")
    except: await _reply(msg, "❌ Invalid")

@_guard
async def cmd_start(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    await _reply(msg, f"୨୧ ─── ✧  ✧ ─── ୨୧\n\n𔘓 ֹ ⲃꪗ 𝐀ʀʏᴀ 𔘓 ֹ\n\n🕷️ 𝐀ʀʏᴀ 🕷️\n\n୨୧ ─── ✧  ✧ ─── ୨୧")

@_guard
async def cmd_over(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    now = datetime.now(IST)
    caption = (f"𝐓ɪᴍᴇ  ➤  {now.strftime('%I:%M:%S %p')}\n"
               f"𝐃ᴀʏ   ➤  {now.strftime('%A')}\n"
               f"𝐃ᴀᴛᴇ  ➤  {now.strftime('%B %d, %Y')}")
    try: await msg.reply_video(video=OVER_VIDEO_URL, caption=caption, supports_streaming=True)
    except Exception:
        try: await msg.reply_text(caption)
        except Exception: pass

# ═══════════════════════════════════════════════════════════
# STATUS / UPTIME / PING
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_status(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id; bots = _bots()
    ha = "🟢 HOST" if _host_active(cid) else "⚪ IDLE"
    ctrl_id = _GC_CONTROLLER.get(cid)
    ctrl = next((b for b in bots if b.id == ctrl_id), None)
    ctrl_str = f"@{ctrl.username}" if ctrl else "none"
    await _reply(msg,
        f"📊 {len(bots)} bots | {ha} | Controller: {ctrl_str}\n"
        f"NC:{'✅' if tc.running(cid,'nctime') else '❌'} | "
        f"NCWAR:{'✅' if tc.running(cid,'ncwar') else '❌'} | "
        f"PFP:{'🔄' if tc.running(cid,'setpfp') else '❌'} | "
        f"WPFP:{'🔄' if tc.running(cid,'wpfp') else '❌'}")

@_guard
async def cmd_uptime(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    el = time.monotonic() - BOT_START_TIME
    h, r = divmod(int(el), 3600); m, s = divmod(r, 60)
    await _reply(msg, f"⏱ {h}h {m}m {s}s — {len(_bots())} bots")

@_guard
async def cmd_ping(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    t0 = time.monotonic(); sent = await msg.reply_text("🏓")
    await sent.edit_text(f"🏓 {int((time.monotonic()-t0)*1000)}ms")

# ═══════════════════════════════════════════════════════════
# SUDO
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_addsudo(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    a = _get_args(c); target = None
    if a:
        try: target = int(a[0])
        except ValueError: pass
    elif msg.reply_to_message and msg.reply_to_message.from_user:
        target = msg.reply_to_message.from_user.id
    if not target: await _reply(msg, "⚠️ .addsudo <uid>"); return
    SUDO_USERS.add(target)
    _save_json(SUDO_FILE, [x for x in SUDO_USERS if x != OWNER_ID])
    await _reply(msg, f"✅ Added: {target}")

@_guard
async def cmd_removesudo(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    a = _get_args(c)
    if not a: await _reply(msg, "⚠️ .removesudo <uid>"); return
    try: target = int(a[0])
    except ValueError: await _reply(msg, "Invalid"); return
    SUDO_USERS.discard(target)
    _save_json(SUDO_FILE, [x for x in SUDO_USERS if x != OWNER_ID])
    await _reply(msg, f"⛔ Removed: {target}")

@_guard
async def cmd_sudolist(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    users = [x for x in SUDO_USERS if x != OWNER_ID]
    lst = "\n".join(f"  • {x}" for x in users) if users else "  None"
    await _reply(msg, f"🔐 SUDO\n{lst}")

# ═══════════════════════════════════════════════════════════
# BOTS
# ═══════════════════════════════════════════════════════════
@_guard
async def cmd_bots(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    bots = _bots()
    lines = [f"🤖 {len(bots)} bots"]
    for i, b in enumerate(bots, 1):
        lines.append(f"  {i}. @{getattr(b, 'username', 'unknown')}")
    await _reply(msg, "\n".join(lines))

async def _promote_all_bots(msg, ctx):
    cid = msg.chat_id
    promoter = ctx.bot
    try:
        me = await promoter.get_chat_member(cid, promoter.id)
        if me.status not in ('administrator', 'creator'):
            await _reply(msg, "❌ Main bot NOT admin here\n💡 Add as admin first"); return
        if me.status == 'administrator' and not getattr(me, 'can_promote_members', False):
            await _reply(msg, "❌ Bot lacks 'Add New Admins' permission"); return
    except Exception as e:
        await _reply(msg, f"❌ Cannot check: {str(e)[:120]}"); return
    all_other = [b for b in _bots() if b.id != promoter.id]
    if not all_other: await _reply(msg, "⚠️ No other bots"); return
    in_chat, not_in_chat = [], []
    for bot in all_other:
        try: await promoter.get_chat_member(cid, bot.id); in_chat.append(bot)
        except Exception: not_in_chat.append(bot)
    if not in_chat:
        sample = ", ".join(f"@{getattr(b,'username','?')}" for b in not_in_chat[:6])
        await _reply(msg, f"⚠️ No bots in this group.\nMissing: {sample}"); return
    ok = fail = 0; errs = []
    for bot in in_chat:
        try:
            await promoter.promote_chat_member(cid, bot.id, **PROMOTE_PERMS)
            ok += 1; await asyncio.sleep(0.4)
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            try: await promoter.promote_chat_member(cid, bot.id, **PROMOTE_PERMS); ok += 1
            except Exception as ex: fail += 1; errs.append(f"@{bot.username}: {str(ex)[:60]}")
        except Exception as ex:
            fail += 1; errs.append(f"@{bot.username}: {str(ex)[:60]}")
    text = f"✅ Promoted: {ok}\n❌ Failed: {fail}\n⏭ Skipped: {len(not_in_chat)}"
    if errs: text += "\n⚠️ Errors:\n" + "\n".join(errs[:3])
    await _reply(msg, text)

@_guard
async def cmd_addbot(u, c):
    msg = u.message or u.edited_message
    if msg: await _promote_all_bots(msg, c)

@_guard
async def cmd_addbots(u, c):
    msg = u.message or u.edited_message
    if msg: await _promote_all_bots(msg, c)

@_guard
async def cmd_addallbots(u, c):
    msg = u.message or u.edited_message
    if msg: await _promote_all_bots(msg, c)

@_guard
async def cmd_promotebot(u, c):
    msg = u.message or u.edited_message
    if msg: await _promote_all_bots(msg, c)

@_guard
async def cmd_botname(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    name = _txt_arg(c)
    if not name: await _reply(msg, "⚠️ .botname <name>"); return
    if len(name) > 64: await _reply(msg, "❌ Max 64 chars"); return
    ok = 0
    for app in all_apps:
        try: await app.bot.set_my_name(name); ok += 1
        except Exception: pass
    await _reply(msg, f"✅ {name} ({ok})")

@_guard
async def cmd_globalstop(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    cids = list(known_chats)
    results = await asyncio.gather(*[tc.stop_all(cid) for cid in cids], return_exceptions=True)
    total = sum(r for r in results if isinstance(r, int))
    for cid in list(hosted_scripts.keys()):
        for s in ["script1", "script2"]:
            ok, _ = await stop_script(cid, s)
            if ok: total += 1
    ncdel_chats.clear(); ncwar_targets.clear(); _multiwar_active.clear()
    _GC_CONTROLLER.clear(); _CONTROLLER_MASSED.clear(); _AWAIT_MASS.clear()
    await _reply(msg, f"🌐 GLOBAL STOP — {total} task(s)")

# ═══════════════════════════════════════════════════════════
# MENU
# ═══════════════════════════════════════════════════════════
def _menu_header():
    return ("♡─❥─────────────❥♡\n\n𓆩\\ 𝐀ʀʏᴀ𓆪𓆩\\ 𝐌ᴇɴᴛᴀʟ𓆪 🇦🇱\n\n"
            "♡─❥─────────────❥♡\n\n👑 𝐌𝐀𝐒𝐓𝐄𝐑\n"
            f"└─ {OWNER_USERNAME}\n\n"
            "⚡ 𝐒ᴛᴀᴛᴜs › 𝐎ɴʟɪɴᴇ\n📌 𝐒ᴇʟᴇᴄᴛ ᴀ ᴄᴀᴛᴇɢᴏʀʏ 👇")

def _short_header():
    return f"🕷️ 𝐀ʀʏᴀ 🕷️  |  👑 {OWNER_USERNAME}\n♡─❥─────────────❥♡\n\n"

def _cat_content(cat):
    s = _short_header()
    if cat == "attack":
        return s + ("❌ ATTACKS\n\n▸ .aryanc | .mentalnc\n▸ .aryanc2 | .mentalnc2\n"
                    "▸ .nctime <text>\n▸ .aryaspam | .mentalspam\n▸ .aryaspam2 | .mentalspam2\n"
                    "▸ .slide1 | .slide2 | .slide4\n\n🛑 .stopnc | .stopspam | .stopslide | .stopall")
    if cat == "admin":
        return s + ("👑 ADMIN\n\n▸ .addsudo | .removesudo | .sudolist\n"
                    "▸ .bots | .addbot | .botname\n▸ .aao beta | .bulao sabko\n"
                    "▸ .resetcontroller\n▸ .mute | .unmute | .lev")
    if cat == "utility":
        return s + ("🛠️ UTILITY\n\n▸ .menu | .menuall | .start | .over\n"
                    "▸ .ping | .uptime | .status | .delay\n▸ .setpfp | .spfp\n"
                    "▸ .stopnc | .stopspam | .stopslide | .stopall\n▸ .stop | .globalstop")
    if cat == "host":
        return s + ("📦 HOST\n\n▸ .aryahost | .mentalhost\n▸ .stoparyahost | .stopmentalhost\n"
                    "▸ .hoststat | .hostlog | .menufile1-2")
    if cat == "war":
        return s + ("⚔️ WAR\n\n▸ .ncwar | .ncdel | .stopncwar\n▸ .multiwar | .stopmultiwar\n"
                    "▸ .wpfp | .swpfp | .mute | .unmute")
    if cat == "all":
        return s + ("📊 ALL COMMANDS\n\n"
                    "❌ NC: .aryanc .mentalnc .aryanc2 .mentalnc2 .nctime\n"
                    "💥 SPAM: .aryaspam .mentalspam .aryaspam2 .mentalspam2\n"
                    "🛝 SLIDE: .slide1 .slide2 .slide4\n"
                    "📦 HOST: .aryahost .mentalhost .stoparyahost .stopmentalhost\n"
                    "  .hoststat .hostlog .menufile1 .menufile2\n"
                    "⚔️ WAR: .ncwar .ncdel .stopncwar .multiwar .stopmultiwar\n"
                    "  .wpfp .swpfp .mute .unmute\n"
                    "🛑 STOP: .stopnc .stopspam .stopslide .stopall .stop .globalstop\n"
                    "🔐 SUDO: .addsudo .removesudo .sudolist\n"
                    "🤖 BOTS: .bots .addbot .addallbots .promotebot .botname\n"
                    "🎯 CONTROLLER: .aao beta .bulao sabko .resetcontroller\n"
                    "🚪 LEAVE: .lev\n"
                    "⚙️ TOOLS: .status .uptime .ping .delay .setpfp .spfp")
    return ""

def _menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌ ATTACKS", callback_data="m:attack"),
         InlineKeyboardButton("👑 ADMIN", callback_data="m:admin")],
        [InlineKeyboardButton("🛠️ UTILITY", callback_data="m:utility"),
         InlineKeyboardButton("📊 ALL", callback_data="m:all")],
        [InlineKeyboardButton("📦 HOST", callback_data="m:host"),
         InlineKeyboardButton("⚔️ WAR", callback_data="m:war")],
        [InlineKeyboardButton("❌ CLOSE", callback_data="m:close")],
    ])

def _menu_back_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("◀️ BACK", callback_data="m:back"),
         InlineKeyboardButton("❌ CLOSE", callback_data="m:close")],
    ])

async def _menu_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query: return
    try: await query.answer()
    except Exception: pass
    user = query.from_user
    if not user or not is_admin(user.id):
        try: await query.answer("⛔ Access Denied", show_alert=True)
        except Exception: pass
        return
    data = (query.data or "").strip()
    if data == "m:close":
        try: await query.message.delete()
        except Exception: pass
        return
    if data == "m:back":
        try:
            await query.edit_message_caption(caption=_menu_header(), reply_markup=_menu_kb())
        except Exception:
            try:
                await query.edit_message_text(_menu_header(), reply_markup=_menu_kb())
            except Exception: pass
        return
    if data.startswith("m:"):
        cat = data.split(":", 1)[1]
        content = _cat_content(cat)
        if not content: return
        try:
            await query.edit_message_caption(caption=content, reply_markup=_menu_back_kb())
        except Exception:
            try:
                await query.edit_message_text(content, reply_markup=_menu_back_kb())
            except Exception: pass

@_guard
async def cmd_menu(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    cid = msg.chat_id
    known_chats.add(cid); _save_json(GROUPS_FILE, list(known_chats))
    try:
        await msg.reply_video(video=MENU_VIDEO_URL, caption=_menu_header(),
                              reply_markup=_menu_kb(), supports_streaming=True)
    except Exception:
        try: await msg.reply_text(_menu_header(), reply_markup=_menu_kb())
        except Exception: pass

@_guard
async def cmd_menuall(u, c):
    msg = u.message or u.edited_message
    if not msg: return
    text = ("╔══════════════════════════════════════╗\n"
            "║ 𓆩\\ 𝐀ʀʏᴀ𓆪 𓆩\\ 𝐌ᴇɴᴛᴀʟ𓆪🇦🇱      ║\n"
            "╚══════════════════════════════════════╝\n\n"
            "⚔️ NC: .aryanc .mentalnc .aryanc2 .mentalnc2 .nctime\n"
            "💥 SPAM: .aryaspam .mentalspam .aryaspam2 .mentalspam2\n"
            "🛝 SLIDE: .slide1 .slide2 .slide4\n"
            "📦 HOST: .aryahost .mentalhost .stoparyahost .stopmentalhost\n"
            "  .hoststat .hostlog .menufile1 .menufile2\n"
            "⚔️ WAR: .ncwar .ncdel .stopncwar .multiwar .stopmultiwar\n"
            "  .wpfp .swpfp .mute .unmute\n"
            "🛑 STOP: .stopnc .stopspam .stopslide .stopall .stop .globalstop\n"
            "🔐 SUDO: .addsudo .removesudo .sudolist\n"
            "🤖 BOTS: .bots .addbot .addallbots .promotebot .botname\n"
            "🎯 CONTROLLER: .aao beta .bulao sabko .resetcontroller\n"
            "🚪 LEAVE: .lev\n"
            "⚙️ TOOLS: .status .uptime .ping .delay .setpfp .spfp")
    await _reply(msg, text)

# ═══════════════════════════════════════════════════════════
# CONTROLLER SYSTEM
# ═══════════════════════════════════════════════════════════
async def _bot_in_chat(bot, chat_id: int) -> bool:
    try: await bot.get_chat_member(chat_id, bot.id); return True
    except Exception: return False

async def _is_owner_admin(bot, chat_id: int) -> bool:
    if not OWNER_ID: return False
    try:
        m = await bot.get_chat_member(chat_id, OWNER_ID)
        return m.status in ('administrator', 'creator')
    except Exception: return False

async def _is_bot_admin(bot, chat_id: int) -> bool:
    try:
        m = await bot.get_chat_member(chat_id, bot.id)
        return m.status in ('administrator', 'creator')
    except Exception: return False

async def _try_promote(bot, chat_id: int, target_bot) -> tuple:
    try:
        await bot.promote_chat_member(chat_id, target_bot.id, **PROMOTE_PERMS)
        return True, ""
    except RetryAfter as e:
        try:
            await asyncio.sleep(e.retry_after + 1)
            await bot.promote_chat_member(chat_id, target_bot.id, **PROMOTE_PERMS)
            return True, ""
        except Exception as ex: return False, str(ex)[:120]
    except Exception as e: return False, str(e)[:120]

async def _send_mass(bot, chat_id: int, text: str) -> bool:
    try: await bot.send_message(chat_id, text); return True
    except Exception: return False

async def _pick_or_get_controller(cid: int) -> tuple:
    bots = _bots()
    ctrl_id = _GC_CONTROLLER.get(cid)
    if ctrl_id:
        ctrl = next((b for b in bots if b.id == ctrl_id), None)
        if ctrl and await _bot_in_chat(ctrl, cid):
            if await _is_bot_admin(ctrl, cid): return ctrl, "existing_admin"
            return ctrl, "existing_member"
        _GC_CONTROLLER.pop(cid, None); _CONTROLLER_MASSED.discard(cid)
    in_chat = [b for b in bots if await _bot_in_chat(b, cid)]
    if in_chat:
        admins = [b for b in in_chat if await _is_bot_admin(b, cid)]
        if admins: _GC_CONTROLLER[cid] = admins[0].id; return admins[0], "existing_admin"
        _GC_CONTROLLER[cid] = in_chat[0].id; return in_chat[0], "existing_member"
    new_ctrl = random.choice(bots)
    _GC_CONTROLLER[cid] = new_ctrl.id
    return new_ctrl, "new"

async def _gc_title_of(bot, cid: int) -> str:
    try:
        g = await bot.get_chat(cid); return g.title or "unknown"
    except Exception: return "unknown"

async def _send_startgroup_link(sender_bot, target_bot, cid: int, gc_title: str, action: str):
    un = getattr(target_bot, "username", None)
    if not un: return False
    link = f"https://t.me/{un}?startgroup={cid}"
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(f"➕ ADD @{un}", url=link)]])
    try:
        await sender_bot.send_message(OWNER_ID,
            f"🔗 {action}\nGC: {gc_title}\nGC ID: {cid}\nBot: @{un}\n"
            f"Time: {_ist_full_str()}\n\n"
            f"👇 Click → select \"{gc_title}\" → add",
            reply_markup=kb)
        return True
    except Exception: return False

@_guard
async def cmd_ao_beta(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    ctrl, reason = await _pick_or_get_controller(cid)
    gc_title = await _gc_title_of(ctrl, cid)
    un = getattr(ctrl, "username", "?")
    if reason == "existing_admin":
        if cid not in _CONTROLLER_MASSED:
            sent = await _send_mass(ctrl, cid, MASS_AO_BETA)
            _CONTROLLER_MASSED.add(cid)
            await _reply(msg, f"✅ AO BETA\nController: @{un} (admin)\nMass: {'✅' if sent else '❌'}")
        else:
            await _reply(msg, f"ℹ️ @{un} already massed. Use .bulao sabko")
        return
    if reason == "existing_member":
        await _dm_owner(ctrl,
            f"⚠️ Controller ready but NOT admin\nBot: @{un}\nGC: {gc_title} ({cid})\n\n"
            f"👉 Promote @{un} to admin → mass will auto-send")
        await _reply(msg, f"⚠️ Controller: @{un}\nBot in GC but not admin\n👉 Promote to admin → auto-mass")
        return
    ok = await _send_startgroup_link(ctrl, ctrl, cid, gc_title, "ADD CONTROLLER BOT")
    if not ok: await _reply(msg, "❌ DM failed — check bot can message you"); return
    _AWAIT_MASS[cid] = {"mode": "ao_beta", "expected": [ctrl.id], "mass": MASS_AO_BETA,
                        "gc_title": gc_title, "controller_id": ctrl.id}
    await _reply(msg, f"🎲 Controller: @{un}\n📬 DM check → link click → bot add\n⚡ Admin dete hi mass auto-send")

@_guard
async def cmd_bulao_sabko(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    cid = msg.chat_id; bots = _bots()
    if not bots: await _reply(msg, "⚠️ No bots"); return
    ctrl_id = _GC_CONTROLLER.get(cid)
    ctrl = next((b for b in bots if b.id == ctrl_id), None) if ctrl_id else None
    if not ctrl or not await _bot_in_chat(ctrl, cid):
        await _reply(msg, "⚠️ No controller in GC. Run .aao beta first"); return
    if not await _is_bot_admin(ctrl, cid):
        await _reply(msg, f"⚠️ Controller @{ctrl.username} NOT admin. Promote first"); return
    in_chat_ids = set()
    for b in bots:
        if await _bot_in_chat(b, cid): in_chat_ids.add(b.id)
    candidates = [b for b in bots if b.id not in in_chat_ids and getattr(b, "username", None)]
    random.shuffle(candidates)
    target = candidates[:10]
    if not target: await _reply(msg, "⚠️ No bots left to add"); return
    gc_title = await _gc_title_of(ctrl, cid)
    buttons, row = [], []
    for b in target:
        un = getattr(b, "username", None)
        if not un: continue
        row.append(InlineKeyboardButton(f"➕ @{un}", url=f"https://t.me/{un}?startgroup={cid}"))
        if len(row) == 2: buttons.append(row); row = []
    if row: buttons.append(row)
    try:
        await ctrl.send_message(OWNER_ID,
            f"🔗 ADD {len(target)} BOTS\nGC: {gc_title}\n"
            f"Controller: @{ctrl.username}\nTime: {_ist_full_str()}\n\n"
            f"👇 Click each → pick \"{gc_title}\"\n⚡ Controller auto-promotes on join",
            reply_markup=InlineKeyboardMarkup(buttons))
    except Exception as e:
        await _reply(msg, f"❌ DM failed: {str(e)[:120]}"); return
    _AWAIT_MASS[cid] = {"mode": "bulao_sabko", "expected": [b.id for b in target],
                        "all_expected": [b.id for b in target], "mass": MASS_BULAO_SABKO,
                        "gc_title": gc_title, "controller_id": ctrl.id}
    await _reply(msg, f"⚔️ BULAO SABKO\nController: @{ctrl.username}\n"
                       f"Target: {len(target)} bots\n📬 DM check karo → click each")

@_guard
async def cmd_resetcontroller(u, c):
    msg = u.message or u.edited_message
    user = u.effective_user
    if not msg or not user: return
    if user.id != OWNER_ID: await _reply(msg, "⚡ OWNER ONLY"); return
    cid = msg.chat_id
    _GC_CONTROLLER.pop(cid, None); _CONTROLLER_MASSED.discard(cid); _AWAIT_MASS.pop(cid, None)
    await _reply(msg, "🔄 Controller reset. Run .aao beta again")

# ═══════════════════════════════════════════════════════════
# CHAT MEMBER TRACKING
# ═══════════════════════════════════════════════════════════
async def _on_my_member(update, ctx):
    cmu: Optional[ChatMemberUpdated] = update.my_chat_member
    if not cmu: return
    chat = cmu.chat
    old = cmu.old_chat_member
    new = cmu.new_chat_member
    actor = cmu.from_user
    bot_user = new.user
    if bot_user.id not in [b.id for b in _bots()]: return
    actor_un = f"@{actor.username}" if actor and actor.username else "unknown"
    actor_id = actor.id if actor else 0

    # JOINED
    if old.status in ('left', 'kicked') and new.status in ('member', 'administrator'):
        pending = _AWAIT_MASS.get(chat.id)
        if pending and bot_user.id in pending.get("expected", []):
            pending["expected"].remove(bot_user.id)
            if pending["mode"] == "ao_beta":
                _GC_CONTROLLER[chat.id] = bot_user.id
                if new.status == 'administrator':
                    if chat.id not in _CONTROLLER_MASSED:
                        await _send_mass(ctx.bot, chat.id, pending["mass"])
                        _CONTROLLER_MASSED.add(chat.id)
                    await _dm_owner(ctx.bot,
                        f"✅ CONTROLLER JOINED + ADMIN\nBot: @{bot_user.username}\n"
                        f"Mass: ✅\nGC: {chat.title}")
                else:
                    await _dm_owner(ctx.bot,
                        f"📥 CONTROLLER JOINED (not admin)\nBot: @{bot_user.username}\n"
                        f"👉 Promote to admin → auto-mass")
                _AWAIT_MASS.pop(chat.id, None)
            elif pending["mode"] == "bulao_sabko":
                ctrl_id = pending.get("controller_id")
                ctrl = next((b for b in _bots() if b.id == ctrl_id), None)
                promote_ok, err = False, ""
                if ctrl: promote_ok, err = await _try_promote(ctrl, chat.id, bot_user)
                left = len(pending["expected"]); total = len(pending["all_expected"])
                await _dm_owner(ctx.bot,
                    f"📥 BOT JOINED ({total-left}/{total})\nBot: @{bot_user.username}\n"
                    f"Promote: {'✅' if promote_ok else '❌ ' + err}\nLeft: {left}")
                if left == 0 and ctrl:
                    await _send_mass(ctrl, chat.id, pending["mass"])
                    await _dm_owner(ctrl,
                        f"✅ ALL JOINED\nGC: {chat.title}\nMass sent from @{ctrl.username}")
                    _AWAIT_MASS.pop(chat.id, None)
            return
        # Regular bot join
        try:
            owner_link = ""
            for a in await ctx.bot.get_chat_administrators(chat.id):
                if a.status == 'creator':
                    ou = a.user
                    owner_link = f"@{ou.username} ({ou.id})" if ou.username else f"{ou.id}"
                    break
            await _dm_owner(ctx.bot,
                f"➕ BOT ADDED\nBot: @{bot_user.username} ({bot_user.id})\n"
                f"GC: {chat.title} ({chat.id})\nGC Owner: {owner_link or 'unknown'}\n"
                f"Added by: {actor_un} ({actor_id})\nTime: {_ist_full_str()}")
        except Exception: pass
        return

    # LEFT / KICKED
    if old.status in ('member', 'administrator') and new.status in ('left', 'kicked'):
        if _GC_CONTROLLER.get(chat.id) == bot_user.id:
            _GC_CONTROLLER.pop(chat.id, None); _CONTROLLER_MASSED.discard(chat.id)
            await _dm_owner(ctx.bot,
                f"⚠️ CONTROLLER LEFT\nBot: @{bot_user.username}\n"
                f"GC: {chat.title}\nController reset — run .aao beta again")
        try:
            owner_link = ""
            for a in await ctx.bot.get_chat_administrators(chat.id):
                if a.status == 'creator':
                    ou = a.user
                    owner_link = f"@{ou.username} ({ou.id})" if ou.username else f"{ou.id}"
                    break
            kicked = (new.status == 'kicked')
            await _dm_owner(ctx.bot,
                f"{'🚫 BOT KICKED' if kicked else '🚪 BOT LEFT'}\n"
                f"Bot: @{bot_user.username} ({bot_user.id})\n"
                f"GC: {chat.title} ({chat.id})\nGC Owner: {owner_link or 'unknown'}\n"
                f"By: {actor_un} ({actor_id})\nTime: {_ist_full_str()}")
        except Exception: pass
        return

    # PROMOTED (member → admin)
    if old.status == 'member' and new.status == 'administrator':
        if _GC_CONTROLLER.get(chat.id) == bot_user.id and chat.id not in _CONTROLLER_MASSED:
            await _send_mass(ctx.bot, chat.id, MASS_AO_BETA)
            _CONTROLLER_MASSED.add(chat.id)
            await _dm_owner(ctx.bot,
                f"✅ CONTROLLER PROMOTED TO ADMIN\nBot: @{bot_user.username}\n"
                f"GC: {chat.title}\nMass: ✅ (ao_beta)")
        return

    # RIGHTS REVOKED
    if old.status == 'administrator' and new.status == 'administrator':
        revoked = []
        for r in _ADMIN_RIGHTS_KEYS:
            if getattr(old, r, False) and not getattr(new, r, False):
                revoked.append(r.replace("can_", ""))
        if revoked:
            try:
                await _dm_owner(ctx.bot,
                    f"⚠️ BOT ADMIN RIGHTS REVOKED\nBot: @{bot_user.username}\n"
                    f"GC: {chat.title}\nBy: {actor_un} ({actor_id})\n"
                    f"Rights: {', '.join(revoked)}\nTime: {_ist_full_str()}")
            except Exception: pass
        return

    # DEMOTED
    if old.status == 'administrator' and new.status == 'member':
        if _GC_CONTROLLER.get(chat.id) == bot_user.id:
            _CONTROLLER_MASSED.discard(chat.id)
        await _dm_owner(ctx.bot,
            f"⚠️ BOT DEMOTED\nBot: @{bot_user.username}\nGC: {chat.title}\n"
            f"By: {actor_un} ({actor_id})\nTime: {_ist_full_str()}")
        return

async def _on_user_left(update, ctx):
    msg = update.message
    if not msg or not msg.left_chat_member: return
    left = msg.left_chat_member
    actor = msg.from_user
    chat = msg.chat
    try:
        chat_full = await ctx.bot.get_chat(chat.id)
        owner_link = ""
        try:
            for a in await ctx.bot.get_chat_administrators(chat.id):
                if a.status == 'creator':
                    ou = a.user
                    owner_link = f"@{ou.username} ({ou.id})" if ou.username else f"{ou.id}"
                    break
        except Exception: pass
        left_un = f"@{left.username}" if left.username else left.first_name or "user"
        actor_un = f"@{actor.username}" if actor and actor.username else "unknown"
        self_left = (actor and actor.id == left.id)
        await _dm_owner(ctx.bot,
            f"{'🚪 USER LEFT' if self_left else '👢 USER KICKED'}\n"
            f"User: {left_un} ({left.id})\nGC: {chat_full.title} ({chat.id})\n"
            f"GC Owner: {owner_link or 'unknown'}\n"
            f"{'Left' if self_left else f'Kicked by: {actor_un} ({actor.id})'}\n"
            f"Time: {_ist_full_str()}")
    except Exception: pass

# ═══════════════════════════════════════════════════════════
# MESSAGE HANDLER (ncdel)
# ═══════════════════════════════════════════════════════════
async def _on_message(update, ctx):
    msg = update.message or update.edited_message
    if not msg or not msg.chat_id: return
    known_chats.add(msg.chat_id)
    if msg.chat_id in ncdel_chats:
        if not (msg.from_user and is_admin(msg.from_user.id)):
            try: await msg.delete()
            except Exception: pass

# ═══════════════════════════════════════════════════════════
# PREFIX HANDLER + CMD_MAP
# ═══════════════════════════════════════════════════════════
_UNI_NORM = str.maketrans(
    "𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳"
    "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙"
    "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗",
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789")

def _normalize_cmd(s): return s.translate(_UNI_NORM)

CMD_MAP = {
    "aryahost": cmd_aryahost, "mentalhost": cmd_mentalhost,
    "stoparyahost": cmd_stoparyahost, "stopmentalhost": cmd_stopmentalhost,
    "stophost": cmd_stophost, "hoststat": cmd_hoststat, "hostlog": cmd_hostlog,
    "menufile1": cmd_menufile1, "menufile2": cmd_menufile2,
    "menu": cmd_menu, "menuall": cmd_menuall, "help": cmd_menuall,
    "stop": cmd_stop, "status": cmd_status, "uptime": cmd_uptime, "ping": cmd_ping,
    "globalstop": cmd_globalstop, "delay": cmd_delay,
    "start": cmd_start, "over": cmd_over,
    "setpfp": cmd_setpfp, "spfp": cmd_spfp,
    "wpfp": cmd_wpfp, "swpfp": cmd_swpfp, "lev": cmd_lev,
    "addsudo": cmd_addsudo, "removesudo": cmd_removesudo, "sudolist": cmd_sudolist,
    "bots": cmd_bots, "addbot": cmd_addbot, "addallbots": cmd_addallbots,
    "addbots": cmd_addbots, "promotebot": cmd_promotebot, "botname": cmd_botname,
    "ncdel": cmd_ncdel, "ncwar": cmd_ncwar, "stopncwar": cmd_stopncwar,
    "multiwar": cmd_multiwar, "stopmultiwar": cmd_stopmultiwar,
    "mute": cmd_mute, "unmute": cmd_unmute,
    "aryanc": cmd_aryanc, "mentalnc": cmd_mentalnc,
    "aryanc2": cmd_aryanc2, "mentalnc2": cmd_mentalnc2,
    "nctime": cmd_nctime, "stopnctime": cmd_stopnctime,
    "aryaspam": cmd_aryaspam, "mentalspam": cmd_mentalspam,
    "aryaspam2": cmd_aryaspam2, "mentalspam2": cmd_mentalspam2,
    "slide1": cmd_slide1, "slide2": cmd_slide2, "slide4": cmd_slide4,
    "stopnc": cmd_stopnc, "stopspam": cmd_stopspam, "stopslide": cmd_stopslide,
    "stopall": cmd_stopall,
    "aao": cmd_ao_beta, "aobeta": cmd_ao_beta,
    "bulao": cmd_bulao_sabko, "bulaosabko": cmd_bulao_sabko,
    "resetcontroller": cmd_resetcontroller,
}

async def _prefix_handler(update, ctx):
    msg = update.message or update.edited_message
    if not msg or not msg.text: return
    raw = msg.text.strip()
    if not raw.startswith("."):
        await _on_message(update, ctx); return
    user = update.effective_user
    if not user or not is_admin(user.id):
        try: await msg.reply_text(_GATE)
        except Exception: pass
        return
    body = _normalize_cmd(raw[1:].strip())
    parts = body.split()
    if not parts: return
    cmd = parts[0].lower()
    ctx.args = parts[1:] if len(parts) > 1 else []
    if _host_active(msg.chat_id) and cmd not in MANAGEMENT_CMDS:
        return
    if cmd in CMD_MAP:
        await CMD_MAP[cmd](update, ctx)

# ═══════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════
async def _startup_msg(app):
    if OWNER_ID <= 0: return
    try: await app.bot.send_message(OWNER_ID, "⚡ ARYA & MENTAL — STARTED\n")
    except Exception: pass

async def _run_one_app(app):
    try:
        await app.initialize()
        all_bot_instances.append(app.bot)
        await app.start()
        await _startup_msg(app)
        await app.updater.start_polling(drop_pending_updates=True)
        print(f"[✓] @{app.bot.username} polling")
    except Exception as e:
        print(f"[!] Bot startup failed: {e}")
        try:
            if app.bot in all_bot_instances: all_bot_instances.remove(app.bot)
        except Exception: pass
        try: await app.shutdown()
        except Exception: pass
        return
    await _stop_event.wait()
    try: await app.updater.stop()
    except Exception: pass
    try: await app.stop()
    except Exception: pass
    try: await app.shutdown()
    except Exception: pass

async def main():
    global _stop_event
    _stop_event = asyncio.Event()
    tokens = list(dict.fromkeys(BASE_TOKENS + _load_json(TOKENS_FILE, [])))
    for tok in tokens:
        tok = tok.strip()
        if not tok: continue
        try:
            app = Application.builder().token(tok)\
                .connect_timeout(10).read_timeout(30).write_timeout(10).pool_timeout(10).build()
            app.add_handler(MessageHandler(filters.ALL, _prefix_handler), group=0)
            app.add_handler(CallbackQueryHandler(_menu_callback), group=0)
            app.add_handler(ChatMemberHandler(_on_my_member,
                chat_member_types=ChatMemberHandler.MY_CHAT_MEMBER), group=1)
            app.add_handler(MessageHandler(
                filters.StatusUpdate.LEFT_CHAT_MEMBER, _on_user_left), group=1)
            all_apps.append(app)
        except Exception as e:
            print(f"[!] Build failed {tok[:20]}: {e}")
    if not all_apps:
        print("[!] No bots built — check tokens file")
        _stop_event.set()
        return
    print(f"[*] Starting {len(all_apps)} bots — ARYA&Mental")
    print(f"[*] OWNER_ID: {OWNER_ID}")
    runners = [asyncio.create_task(_run_one_app(app)) for app in all_apps]
    try:
        import signal
        loop = asyncio.get_running_loop()
        loop.add_signal_handler(signal.SIGINT, _stop_event.set)
        loop.add_signal_handler(signal.SIGTERM, _stop_event.set)
    except Exception: pass
    await _stop_event.wait()
    for r in runners:
        if not r.done(): r.cancel()
    await asyncio.gather(*runners, return_exceptions=True)
    print("[✓] Stopped.")

def _self_restart():
    import subprocess
    _me = os.path.abspath(__file__)
    print("━" * 30 + "\n  ARYA & MENTAL\n" + "━" * 30)
    attempts = 0; max_attempts = 5; backoff = 3
    while attempts < max_attempts:
        try:
            result = subprocess.run([sys.executable, _me, "--child"])
            if result.returncode == 0:
                print("[✓] Clean exit"); break
            attempts += 1
            print(f"[!] Child exit code {result.returncode} — retry {attempts}/{max_attempts}")
        except KeyboardInterrupt:
            print("\n[✓] Stopped (Ctrl+C)"); break
        except Exception as e:
            attempts += 1
            print(f"[!] {e} — retry {attempts}/{max_attempts}")
        if attempts >= max_attempts: break
        time.sleep(backoff)
        backoff = min(backoff * 2, 30)
    if attempts >= max_attempts:
        print(f"[!] Max restarts ({max_attempts}) reached — exiting")

if __name__ == "__main__":
    if "--child" in sys.argv:
        asyncio.run(main())
    else:
        _self_restart()

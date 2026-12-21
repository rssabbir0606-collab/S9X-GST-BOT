#!/usr/bin/env python3
# BCF Telegram Bot — Fixed for Render (Web Service port + live error + diag)

import os
import sys
import json
import asyncio
import logging
import random
import time
from datetime import datetime, timezone
from io import BytesIO
from dataclasses import asdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main as engine

from aiohttp import web
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes,
)

# ── Name formatting ─────────────────────────────────────────────────────
SMALL_CAPS = {
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ꜰ',
    'g': 'ɢ', 'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ',
    'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ',
    's': 's', 't': 'ᴛ', 'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x',
    'y': 'ʏ', 'z': 'ᴢ',
}
SUPERSCRIPT = {
    '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
    '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
}

def make_ff_name(base: str) -> str:
    parts = []
    for c in base:
        if c.islower() and c in SMALL_CAPS:
            parts.append(SMALL_CAPS[c])
        elif c.isalnum():
            parts.append(c)
    small = "".join(parts) or "BCF"
    if len(small) > 8:
        small = small[:8]
    n = random.randint(2, 6)
    n = min(n, 12 - len(small))
    if n < 2:
        n = 2
    digits = "".join(random.choice("0123456789") for _ in range(n))
    sup = "".join(SUPERSCRIPT[d] for d in digits)
    return (small + sup)[:12]

engine.generate_random_name = lambda prefix: make_ff_name(prefix)

# ── Config ──────────────────────────────────────────────────────────────
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_IDS = set()
for _p in os.environ.get("ADMIN_IDS", "").split(","):
    _p = _p.strip()
    if _p.lstrip("-").isdigit():
        ADMIN_IDS.add(int(_p))

DEFAULT_NAME = os.environ.get("DEFAULT_NAME", "Sabbir")
DEFAULT_REGION = os.environ.get("DEFAULT_REGION", "BD").upper()
MAX_COUNT = int(os.environ.get("MAX_COUNT", "20"))

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("bcf-bot")

# ── State ───────────────────────────────────────────────────────────────
active = {}
settings_map = {}
_current_state = None

def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS

def user_cfg(uid: int) -> dict:
    return settings_map.setdefault(uid, {"name": DEFAULT_NAME, "region": DEFAULT_REGION})

# ── Wrap engine.create_real_garena_account for live errors ──────────────
_orig_create = engine.create_real_garena_account

async def _wrapped_create(region, name_prefix, password_prefix, natural_delay=True):
    st = _current_state
    if st is not None:
        st["attempts"] += 1
        st["status"] = f"Registering attempt #{st['attempts']} ({region})"
    try:
        acc, err = await _orig_create(region, name_prefix, password_prefix, natural_delay)
    except Exception as e:
        acc, err = None, str(e)
    if st is not None and err:
        st["last_error"] = err
        st["errors"].append(err)
        log.warning("Garena attempt failed: %s", err)
    return acc, err

engine.create_real_garena_account = _wrapped_create

# ── Export format ───────────────────────────────────────────────────────
def export_acc(acc: dict) -> dict:
    created_raw = acc.get("created_at", "")
    try:
        dt = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
        created = dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        created = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    return {
        "uid": acc.get("uid", ""),
        "password": acc.get("password", ""),
        "account_id": acc.get("account_id", ""),
        "Account_name": acc.get("name", ""),
        "created": created,
        "region": acc.get("region", DEFAULT_REGION),
        "access_token": acc.get("access_token", ""),
        "status": "ACTIVE",
        "jwt_token": acc.get("jwt_token", ""),
    }

def export_json(accounts: list) -> bytes:
    return json.dumps([export_acc(a) for a in accounts],
                      indent=2, ensure_ascii=False).encode("utf-8")

# ── Handlers ────────────────────────────────────────────────────────────
async def h_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not is_admin(u.id):
        await update.message.reply_text("⛔ Admin only.")
        return
    if active:
        await update.message.reply_text("⚠️ একটি জেনারেশন চলছে। আগে /cancel দিন।")
        return
    cfg = user_cfg(u.id)
    context.user_data["awaiting_count"] = True
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("⚙️ Settings", callback_data="settings")]])
    await update.message.reply_text(
        f"🔥 <b>BCF Guest Account Generator</b>\n\n"
        f"👤 Name: <code>{cfg['name']}</code>\n"
        f"🌍 Region: <code>{cfg['region']}</code>\n\n"
        f"📝 কয়টা অ্যাকাউন্ট বানাতে চান? (1–{MAX_COUNT})\n"
        f"একটা নাম্বার পাঠান:",
        reply_markup=kb, parse_mode="HTML",
    )

async def h_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_count"):
        return
    u = update.effective_user
    if not is_admin(u.id):
        return
    txt = update.message.text.strip()
    if not txt.isdigit():
        await update.message.reply_text("❌ শুধু নাম্বার পাঠান।")
        return
    n = int(txt)
    if n < 1 or n > MAX_COUNT:
        await update.message.reply_text(f"❌ 1 থেকে {MAX_COUNT} এর মধ্যে হতে হবে।")
        return
    context.user_data["awaiting_count"] = False
    if active:
        await update.message.reply_text("⚠️ আগের জেনারেশন শেষ হয়নি। /cancel দিন।")
        return
    cfg = user_cfg(u.id)
    chat_id = update.effective_chat.id
    msg = await update.message.reply_text(
        f"🚀 <b>{n}</b> টা অ্যাকাউন্ট বানানো শুরু হচ্ছে...\n"
        f"👤 <code>{cfg['name']}</code>  🌍 <code>{cfg['region']}</code>",
        parse_mode="HTML",
    )
    state = {
        "task": None, "progress_task": None,
        "accounts": [], "cancelled": False,
        "target": n, "message_id": msg.message_id,
        "started_at": time.time(), "region": cfg["region"],
        "attempts": 0, "last_error": "", "errors": [], "status": "Starting...",
    }
    active[chat_id] = state
    cancel_kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="cancel")]])
    try:
        await context.bot.edit_message_reply_markup(
            chat_id=chat_id, message_id=msg.message_id, reply_markup=cancel_kb)
    except Exception:
        pass
    state["task"] = asyncio.create_task(
        _run_gen(context.bot, chat_id, n, cfg["name"], cfg["region"], state)
    )
    state["progress_task"] = asyncio.create_task(
        _progress_loop(context.bot, chat_id, msg.message_id, state)
    )

async def _run_gen(bot, chat_id, count, base_name, region, state):
    global _current_state
    _current_state = state

    def on_prog(done, total, acc):
        state["accounts"].append(asdict(acc))
        state["status"] = f"Minted #{done}: {acc.account_id}"

    try:
        result = await engine.generate_batch(
            count=count, name_prefix=base_name, password_prefix="BCF",
            region=region, on_progress=on_prog, natural_delay=True,
        )
        if not state["cancelled"] and chat_id in active:
            if state["accounts"]:
                await _finalize(bot, chat_id, cancelled=False)
            else:
                err = (result or {}).get("error") or state.get("last_error") or "Unknown error"
                await _finalize(bot, chat_id, cancelled=False, error_msg=err)
    except asyncio.CancelledError:
        if chat_id in active:
            try:
                await _finalize(bot, chat_id, cancelled=True)
            except Exception:
                pass
        raise
    except Exception as e:
        log.exception("Generation error")
        if chat_id in active:
            try:
                await _finalize(bot, chat_id, cancelled=True, error_msg=str(e))
            except Exception:
                pass
    finally:
        if _current_state is state:
            _current_state = None

async def _progress_loop(bot, chat_id, msg_id, state):
    cancel_kb = InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="cancel")]])
    while active.get(chat_id) is state:
        await asyncio.sleep(2.5)
        if active.get(chat_id) is not state:
            break
        done = len(state["accounts"])
        target = state["target"]
        elapsed = int(time.time() - state["started_at"])
        latest = state["accounts"][-3:]
        lines = [f"  • <code>{a['account_id']}</code>" for a in latest] or ["  (এখনো হয়নি)"]
        err_line = ""
        if state.get("last_error"):
            err_line = f"\n⚠️ Last error: <code>{state['last_error'][:120]}</code>"
        text = (
            f"🚀 <b>{state.get('status', 'Generating...')}</b>\n\n"
            f"📊 <b>{done}</b> / <b>{target}</b>   ⏱️ <b>{elapsed}s</b>   "
            f"🔁 Attempts: <b>{state.get('attempts', 0)}</b>\n"
            f"{err_line}\n\n"
            f"🆕 Latest:\n" + "\n".join(lines) + "\n\n"
            f"Cancel চাপলে যতটা হয়েছে ততটা JSON এ সেভ হবে।"
        )
        try:
            await bot.edit_message_text(
                text, chat_id=chat_id, message_id=msg_id,
                reply_markup=cancel_kb, parse_mode="HTML")
        except Exception:
            pass

async def _finalize(bot, chat_id, cancelled=False, error_msg=None):
    state = active.pop(chat_id, None)
    if not state:
        return
    pt = state.get("progress_task")
    if pt and not pt.done():
        pt.cancel()
    accounts = state["accounts"]
    msg_id = state.get("message_id")
    if not accounts:
        text = f"❌ কোনো অ্যাকাউন্ট হয়নি।\n\nকারণ: <code>{error_msg or 'Cancelled'}</code>"
        if msg_id:
            try:
                await bot.edit_message_text(text, chat_id=chat_id, message_id=msg_id,
                                            reply_markup=InlineKeyboardMarkup([]), parse_mode="HTML")
            except Exception:
                await bot.send_message(chat_id, text, parse_mode="HTML")
        return
    data = export_json(accounts)
    fname = f"bcf_accounts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    tag = "CANCELLED" if cancelled else "COMPLETE"
    summary = (
        f"✅ <b>Generation {tag}</b>\n\n"
        f"📦 Total: <b>{len(accounts)}</b>\n"
        f"📄 <code>{fname}</code>"
    )
    if msg_id:
        try:
            await bot.edit_message_text(summary, chat_id=chat_id, message_id=msg_id,
                                        reply_markup=InlineKeyboardMarkup([]), parse_mode="HTML")
        except Exception:
            await bot.send_message(chat_id, summary, parse_mode="HTML")
    else:
        await bot.send_message(chat_id, summary, parse_mode="HTML")
    await bot.send_document(chat_id=chat_id, document=BytesIO(data), filename=fname,
                            caption=f"📥 {len(accounts)} accounts ({tag})")

async def h_cancel_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer("Cancelling...")
    if not is_admin(update.effective_user.id):
        return
    chat_id = update.effective_chat.id
    state = active.get(chat_id)
    if state:
        state["cancelled"] = True
        t = state.get("task")
        if t and not t.done():
            t.cancel()

async def h_settings_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    u = update.effective_user
    if not is_admin(u.id):
        return
    cfg = user_cfg(u.id)
    regions = ", ".join(engine.REGION_LANG.keys())
    await q.edit_message_text(
        f"⚙️ <b>Settings</b>\n\n"
        f"👤 Name: <code>{cfg['name']}</code>\n"
        f"🌍 Region: <code>{cfg['region']}</code>\n\n"
        f"Commands:\n"
        f"• /setname &lt;name&gt;\n"
        f"• /setregion &lt;region&gt;\n"
        f"• /diag — Garena connectivity test\n\n"
        f"Regions: {regions}",
        parse_mode="HTML",
    )

async def h_setname(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("Usage: /setname <base_name>")
        return
    name = " ".join(context.args)[:10]
    user_cfg(update.effective_user.id)["name"] = name
    await update.message.reply_text(f"✅ Name set: <code>{name}</code>", parse_mode="HTML")

async def h_setregion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text(
            f"Usage: /setregion <region>\nAvailable: {', '.join(engine.REGION_LANG.keys())}")
        return
    reg = context.args[0].upper()
    if reg not in engine.REGION_LANG:
        await update.message.reply_text(
            f"❌ Invalid. Available: {', '.join(engine.REGION_LANG.keys())}")
        return
    user_cfg(update.effective_user.id)["region"] = reg
    await update.message.reply_text(f"✅ Region set: <code>{reg}</code>", parse_mode="HTML")

async def h_cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    context.user_data["awaiting_count"] = False
    chat_id = update.effective_chat.id
    state = active.get(chat_id)
    if state:
        state["cancelled"] = True
        t = state.get("task")
        if t and not t.done():
            t.cancel()
        await update.message.reply_text("🛑 Cancelling...")
    else:
        await update.message.reply_text("কোনো জেনারেশন চলছে না।")

async def h_diag(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    msg = await update.message.reply_text("🔎 Testing Garena connectivity from Render...")
    lines = []
    try:
        ver = await engine.get_version_config("BD")
        lines.append(f"VersionCfg: OK → {ver.server_url} (v{ver.client_version})")
    except Exception as e:
        lines.append(f"VersionCfg: FAIL → {e}")
    try:
        t0 = time.time()
        r = await engine.fetch_with_timeout("https://100067.connect.garena.com/", timeout_ms=6000)
        if r:
            lines.append(f"Garena connect: HTTP {r.status} in {int((time.time()-t0)*1000)}ms")
        else:
            lines.append("Garena connect: FAIL / timeout")
    except Exception as e:
        lines.append(f"Garena connect: FAIL → {e}")
    lines.append(f"Pool: {len(engine.DEVICE_POOL)} devices, regions={list(engine.REGION_LANG.keys())}")
    await msg.edit_text("🔎 <b>Diagnostics</b>\n\n" + "\n".join(lines), parse_mode="HTML")

# ── Render health server ────────────────────────────────────────────────
async def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    app = web.Application()
    app.router.add_get("/", lambda r: web.Response(text="BCF Bot OK"))
    app.router.add_get("/health", lambda r: web.Response(text="OK"))
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    log.info("Health server listening on 0.0.0.0:%s", port)
    return runner

async def post_init(app):
    app.bot_data["health_runner"] = await start_health_server()

def main():
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN env var missing!")
        sys.exit(1)
    if not ADMIN_IDS:
        print("⚠️ ADMIN_IDS empty — nobody can use the bot!")
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    app.add_handler(CommandHandler("start", h_start))
    app.add_handler(CommandHandler("setname", h_setname))
    app.add_handler(CommandHandler("setregion", h_setregion))
    app.add_handler(CommandHandler("cancel", h_cancel_cmd))
    app.add_handler(CommandHandler("diag", h_diag))
    app.add_handler(CallbackQueryHandler(h_settings_btn, pattern="^settings$"))
    app.add_handler(CallbackQueryHandler(h_cancel_btn, pattern="^cancel$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, h_count))
    log.info("BCF Bot started. Admins: %s", ADMIN_IDS)
    app.run_polling()

if __name__ == "__main__":
    main()

"""
PC Control Bot — kompyuterni Telegram orqali telefondan boshqarish.

Faqat OWNER_ID dagi Telegram foydalanuvchi buyruq bera oladi.
Sozlash: pcbot/README.md
"""
import asyncio
import io
import json
import logging
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_FILE = HERE / "config.json"
LOG_FILE = HERE / "pcbot.log"
PID_FILE = HERE / "pcbot.pid"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8")]
    + ([logging.StreamHandler()] if sys.stdout else []),
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("pcbot")

import mss
import mss.tools
import psutil
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters,
)

def load_config():
    cfg = {}
    if CONFIG_FILE.exists():
        try:
            cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            log.error("config.json o'qilmadi: %r", e)
    token = (os.environ.get("PC_BOT_TOKEN") or cfg.get("token") or "").strip()
    owner = str(os.environ.get("PC_BOT_OWNER_ID") or cfg.get("owner_id") or "").strip()
    return token, owner


def setup():
    """install.bat chaqiradi: token va ID so'raydi, tekshiradi, config.json ga yozadi."""
    import urllib.request
    import urllib.parse

    def api(token, method, **params):
        url = f"https://api.telegram.org/bot{token}/{method}"
        data = urllib.parse.urlencode(params).encode() if params else None
        with urllib.request.urlopen(url, data=data, timeout=20) as r:
            return json.loads(r.read())

    token, owner = load_config()
    while True:
        if not token:
            token = input("BotFather bergan token: ").strip()
        try:
            me = api(token, "getMe")["result"]
            print(f"OK: bot @{me['username']}")
            break
        except Exception as e:
            print(f"Token ishlamadi ({e}). Qaytadan kiriting.")
            token = ""
    while True:
        if not owner.isdigit():
            owner = input("Telegram ID (@userinfobot beradi, faqat raqam): ").strip()
            continue
        try:
            api(token, "sendMessage", chat_id=owner, text="✅ PC bot sozlandi.")
            print("OK: Telegramga test xabar yuborildi.")
            break
        except Exception as e:
            print(f"Bu ID ga xabar yuborib bo'lmadi ({e}).")
            print("Avval telefonda botga /start yozing, keyin ID ni qayta kiriting.")
            owner = ""
    CONFIG_FILE.write_text(json.dumps({"token": token, "owner_id": owner}), encoding="utf-8")
    print(f"Saqlandi: {CONFIG_FILE}")
    if platform.system() != "Windows":
        print("Ishga tushirish: python3 pc_bot.py")
        return
    pyw = Path(sys.executable).with_name("pythonw.exe")
    if not pyw.exists():
        pyw = Path(sys.executable)
    script = Path(__file__).resolve()
    startup = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"
    startup.mkdir(parents=True, exist_ok=True)
    (startup / "pcbot.bat").write_text(
        f'@echo off\r\nstart "" "{pyw}" "{script}"\r\n', encoding="utf-8"
    )
    print(f"OK: kompyuter yonganda avtomatik ishga tushadi ({startup / 'pcbot.bat'})")
    subprocess.Popen(
        [str(pyw), str(script)], cwd=str(HERE),
        creationflags=0x00000008 | 0x00000200,  # DETACHED_PROCESS | NEW_PROCESS_GROUP
        close_fds=True,
    )
    print("OK: bot fonda ishga tushdi. Telefonga '🟢 ... yoqildi' xabari keladi.")


if "--setup" in sys.argv:
    setup()
    sys.exit(0)

TOKEN, OWNER_ID = load_config()
if not TOKEN or not OWNER_ID.isdigit():
    log.error("Token yoki ID yo'q. install.bat ni ishga tushiring.")
    sys.exit(1)
OWNER_ID = int(OWNER_ID)

OS = platform.system()  # "Windows", "Linux", "Darwin"
CMD_TIMEOUT = 60
MAX_TEXT = 3900

KEYBOARD = ReplyKeyboardMarkup(
    [
        ["📸 Skrinshot", "📊 Holat"],
        ["🔒 Bloklash", "😴 Uyqu"],
        ["🔄 Qayta yoqish", "⛔ O'chirish"],
        ["❌ Bekor qilish"],
    ],
    resize_keyboard=True,
)


def owner_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if not user or user.id != OWNER_ID:
            if update.message:
                await update.message.reply_text(f"⛔ Ruxsat yo'q. Sizning ID: {user.id if user else '?'}")
            return
        return await func(update, context)
    return wrapper


async def send_long(update: Update, text: str):
    text = text.strip() or "(bo'sh natija)"
    if len(text) <= MAX_TEXT:
        await update.message.reply_text(f"```\n{text}\n```", parse_mode="Markdown")
    else:
        await update.message.reply_document(io.BytesIO(text.encode()), filename="natija.txt")


def run_shell(cmd: str) -> str:
    try:
        res = subprocess.run(
            cmd, shell=True, capture_output=True, timeout=CMD_TIMEOUT,
        )
        enc = "cp866" if OS == "Windows" else "utf-8"
        out = res.stdout.decode(enc, errors="replace") + res.stderr.decode(enc, errors="replace")
        return f"{out}\n[kod: {res.returncode}]"
    except subprocess.TimeoutExpired:
        return f"⏱ {CMD_TIMEOUT} soniyada tugamadi."


def power_cmd(action: str) -> str:
    cmds = {
        "Windows": {
            "shutdown": "shutdown /s /t 30",
            "restart": "shutdown /r /t 30",
            "cancel": "shutdown /a",
            "lock": "rundll32.exe user32.dll,LockWorkStation",
            "sleep": "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        },
        "Linux": {
            "shutdown": "shutdown -h +1",
            "restart": "shutdown -r +1",
            "cancel": "shutdown -c",
            "lock": "loginctl lock-session",
            "sleep": "systemctl suspend",
        },
        "Darwin": {
            "shutdown": "sudo shutdown -h +1",
            "restart": "sudo shutdown -r +1",
            "cancel": "sudo killall shutdown",
            "lock": "pmset displaysleepnow",
            "sleep": "pmset sleepnow",
        },
    }
    return cmds.get(OS, cmds["Linux"])[action]


# ============ HANDLERS ============

@owner_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🖥 {platform.node()} ({OS}) ulangan.\n\n"
        "Buyruqlar:\n"
        "/screenshot — ekran rasmi\n"
        "/status — CPU, RAM, disk, batareya\n"
        "/cmd <buyruq> — terminal buyrug'i\n"
        "/ls [papka] — fayllar ro'yxati\n"
        "/get <fayl> — faylni telefonga yuborish\n"
        "Fayl yuborsangiz — Downloads papkasiga saqlanadi\n"
        "/open <url yoki fayl> — ochish\n"
        "/lock, /sleep, /restart, /shutdown, /cancel",
        reply_markup=KEYBOARD,
    )


@owner_only
async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    def grab():
        with mss.mss() as sct:
            shot = sct.grab(sct.monitors[0])  # barcha monitorlar
            return mss.tools.to_png(shot.rgb, shot.size)
    png = await asyncio.to_thread(grab)
    await update.message.reply_document(io.BytesIO(png), filename="screen.png")


@owner_only
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home().anchor or "/")
    lines = [
        f"🖥 {platform.node()} — {platform.platform()}",
        f"⚙️ CPU: {psutil.cpu_percent(interval=1)}%",
        f"🧠 RAM: {mem.percent}% ({mem.used // 2**20} / {mem.total // 2**20} MB)",
        f"💾 Disk: {disk.percent}% ({disk.free // 2**30} GB bo'sh)",
    ]
    bat = psutil.sensors_battery() if hasattr(psutil, "sensors_battery") else None
    if bat:
        lines.append(f"🔋 Batareya: {bat.percent:.0f}% {'(zaryadlanmoqda)' if bat.power_plugged else ''}")
    await update.message.reply_text("\n".join(lines))


@owner_only
async def cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    command = " ".join(context.args)
    if not command:
        await update.message.reply_text("Misol: /cmd ipconfig")
        return
    out = await asyncio.to_thread(run_shell, command)
    await send_long(update, out)


@owner_only
async def ls(update: Update, context: ContextTypes.DEFAULT_TYPE):
    path = Path(" ".join(context.args) or Path.home()).expanduser()
    if not path.is_dir():
        await update.message.reply_text("❌ Papka topilmadi.")
        return
    items = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    text = f"📁 {path}\n" + "\n".join(
        ("📁 " if p.is_dir() else "📄 ") + p.name for p in items[:200]
    )
    await send_long(update, text)


@owner_only
async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    path = Path(" ".join(context.args)).expanduser()
    if not path.is_file():
        await update.message.reply_text("❌ Fayl topilmadi. Misol: /get C:\\Users\\Ism\\file.txt")
        return
    if path.stat().st_size > 50 * 2**20:
        await update.message.reply_text("❌ Telegram limiti: 50 MB.")
        return
    with open(path, "rb") as f:
        await update.message.reply_document(f, filename=path.name)


@owner_only
async def receive_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    dest_dir = Path.home() / "Downloads"
    dest_dir.mkdir(exist_ok=True)
    dest = dest_dir / doc.file_name
    tg_file = await doc.get_file()
    await tg_file.download_to_drive(dest)
    await update.message.reply_text(f"✅ Saqlandi: {dest}")


@owner_only
async def open_target(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target = " ".join(context.args)
    if not target:
        await update.message.reply_text("Misol: /open https://youtube.com")
        return
    if OS == "Windows":
        os.startfile(target)  # noqa
    elif OS == "Darwin":
        subprocess.Popen(["open", target])
    else:
        subprocess.Popen(["xdg-open", target])
    await update.message.reply_text(f"✅ Ochildi: {target}")


def power_handler(action: str, msg: str):
    @owner_only
    async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(msg)
        out = await asyncio.to_thread(run_shell, power_cmd(action))
        if "[kod: 0]" not in out:
            await send_long(update, out)
    return handler


BUTTONS = {
    "📸 Skrinshot": screenshot,
    "📊 Holat": status,
    "🔒 Bloklash": power_handler("lock", "🔒 Bloklanmoqda..."),
    "😴 Uyqu": power_handler("sleep", "😴 Uyqu rejimi..."),
    "🔄 Qayta yoqish": power_handler("restart", "🔄 Qayta yoqiladi (bekor qilish: /cancel)"),
    "⛔ O'chirish": power_handler("shutdown", "⛔ O'chiriladi (bekor qilish: /cancel)"),
    "❌ Bekor qilish": power_handler("cancel", "❌ O'chirish/qayta yoqish bekor qilindi."),
}


async def button_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    handler = BUTTONS.get(update.message.text)
    if handler:
        await handler(update, context)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Xatoni jim yutib yubormasdan, egasiga yuboradi."""
    log.error("Xato: %r", context.error)
    if isinstance(update, Update) and update.effective_chat:
        try:
            await context.bot.send_message(
                update.effective_chat.id, f"⚠️ Xato: {type(context.error).__name__}: {context.error}"
            )
        except Exception:
            pass


async def on_startup(app):
    try:
        await app.bot.send_message(
            OWNER_ID, f"🟢 {platform.node()} yoqildi, PC bot ishlayapti.", reply_markup=KEYBOARD
        )
    except Exception as e:
        log.error("Egaga xabar yuborib bo'lmadi: %r", e)


def kill_old_copy():
    """Eski nusxa ishlab qolgan bo'lsa (Conflict xatosi), uni to'xtatadi."""
    try:
        old = int(PID_FILE.read_text())
        if old != os.getpid() and psutil.pid_exists(old):
            p = psutil.Process(old)
            if "pc_bot" in " ".join(p.cmdline()):
                p.kill()
                log.info("Eski nusxa to'xtatildi (PID %s)", old)
    except Exception:
        pass
    PID_FILE.write_text(str(os.getpid()))


def build_app():
    app = ApplicationBuilder().token(TOKEN).post_init(on_startup).build()
    app.add_error_handler(on_error)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("screenshot", screenshot))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("cmd", cmd))
    app.add_handler(CommandHandler("ls", ls))
    app.add_handler(CommandHandler("get", get_file))
    app.add_handler(CommandHandler("open", open_target))
    for name, (action, msg) in {
        "lock": ("lock", "🔒 Bloklanmoqda..."),
        "sleep": ("sleep", "😴 Uyqu rejimi..."),
        "restart": ("restart", "🔄 Qayta yoqiladi (bekor qilish: /cancel)"),
        "shutdown": ("shutdown", "⛔ O'chiriladi (bekor qilish: /cancel)"),
        "cancel": ("cancel", "❌ Bekor qilindi."),
    }.items():
        app.add_handler(CommandHandler(name, power_handler(action, msg)))
    app.add_handler(MessageHandler(filters.Document.ALL, receive_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, button_text))
    return app


def main():
    kill_old_copy()
    while True:
        log.info("PC bot ishga tushdi (%s, %s). To'xtatish: Ctrl+C", platform.node(), OS)
        try:
            # internet hali yo'q bo'lsa ham to'xtamasdan qayta urinadi
            build_app().run_polling(bootstrap_retries=-1, close_loop=False)
            break  # Ctrl+C bilan to'xtatildi
        except KeyboardInterrupt:
            break
        except Exception as e:
            from telegram.error import InvalidToken
            log.exception("Bot to'xtab qoldi: %r", e)
            if isinstance(e, InvalidToken):
                log.error("Token noto'g'ri. install.bat ni qayta ishga tushiring.")
                break
        time.sleep(15)
        asyncio.set_event_loop(asyncio.new_event_loop())


if __name__ == "__main__":
    main()

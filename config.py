import os
from datetime import datetime
import pytz
from dotenv import load_dotenv

load_dotenv()

# Telegram Settings
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
    print("⚠️ WARNING: BOT_TOKEN not found in .env! Using default.")
else:
    print(f"✅ BOT_TOKEN loaded successfully (ends with {BOT_TOKEN[-4:]})")

# Target Time (WIB: UTC+7)
TIMEZONE = pytz.timezone("Asia/Jakarta")
RELEASE_TIME = TIMEZONE.localize(datetime(2026, 3, 31, 15, 0, 0))
print(f"🕒 Current WIB Time: {datetime.now(TIMEZONE).strftime('%Y-%m-%d %H:%M:%S')}")
print(f"🎯 Target Release: {RELEASE_TIME.strftime('%Y-%m-%d %H:%M:%S')}")

# Concurrency & Cooldowns
MAX_CONCURRENT_CHECKS = 3
CHECK_COOLDOWN = 3  # seconds

# Database
DB_NAME = "bot_users.db"

# SNBP Mirrors
MIRRORS = [
    "https://pengumuman-snbp.snpmb.id/",
    "https://snbp.unair.ac.id",
    "https://snbp.unesa.ac.id",
    "https://snbp.unri.ac.id",
    "https://snbp.ui.ac.id",
    "https://snbp.its.ac.id",
    "https://snbp.untan.ac.id",
    "https://snbp.um.ac.id",
    "https://snbp.ung.ac.id",
    "https://snbp.unsoed.ac.id",
    "https://snbp.itb.ac.id",
    "https://snbp.undip.ac.id",
    "https://snbp.unpad.ac.id",
    "https://snbp.unhas.ac.id",
    "https://snbp.ipb.ac.id",
    "https://snbp.uns.ac.id",
    "https://snbp.unm.ac.id",
    "https://snbp.ugm.ac.id",
]

# Browser Settings
BROWSER_TIMEOUT = 15000  # 15 seconds
HEADLESS = True

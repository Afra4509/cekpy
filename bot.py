import asyncio
import logging
import sys
from datetime import datetime, timedelta
from typing import Dict, Any

from aiogram import Bot, Dispatcher, types, F
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram.utils.markdown import hbold, hcode

import config
import database
import countdown
import mirror_checker
import snbp_checker

# Logging
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

# Bot initialization
bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()

# Concurrency & Cooldowns
playwright_semaphore = asyncio.Semaphore(config.MAX_CONCURRENT_CHECKS)
user_cooldowns: Dict[int, datetime] = {}

# --- Middlewares (Simple check before each handler if needed) ---
def is_user_on_cooldown(user_id: int) -> bool:
    if user_id in user_cooldowns:
        delta = datetime.now() - user_cooldowns[user_id]
        if delta < timedelta(seconds=config.CHECK_COOLDOWN):
            return True
    return False

def update_cooldown(user_id: int):
    user_cooldowns[user_id] = datetime.now()

# --- Command Handlers ---

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Introduction message."""
    print(f"📥 Received /start from {message.from_user.id}")
    await database.add_user(message.from_user.id)
    welcome_text = (
        f"👋 Welcome to the <b>SNBP 2026 Result Bot</b>!\n\n"
        "I will help you check your SNBP results and monitor official mirrors.\n\n"
        "<b>Available Commands:</b>\n"
        "/countdown - Show remaining time\n"
        "/status - Show current bot lock state\n"
        "/mirrors - Check status of SNBP mirrors\n"
        "/check - Start result checking flow\n\n"
        "<i>Note: Result checking is locked until 31 March 2026, 15:00 WIB.</i>"
    )
    await message.answer(welcome_text)

@dp.message(Command("countdown"))
async def cmd_countdown(message: Message):
    """Displays countdown to official release."""
    await message.answer(countdown.format_countdown())

@dp.message(Command("status"))
async def cmd_status(message: Message):
    """Displays current lock state."""
    locked = countdown.is_locked()
    status_icon = "🔒 LOCKED" if locked else "🔓 UNLOCKED"
    status_text = (
        f"🤖 Bot Status: {status_icon}\n\n"
        f"Target Release: <b>31 March 2026, 15:00 WIB</b>"
    )
    if locked:
        status_text += "\n\nYou can use /countdown to see the remaining time."
    else:
        status_text += "\n\nYou can now use /check [reg_number] [dob] to see results."
    
    await message.answer(status_text)

@dp.message(Command("mirrors"))
async def cmd_mirrors(message: Message):
    """Displays ranking of SNBP mirrors."""
    await message.answer("🔍 Checking mirrors... Please wait.")
    rankings = await mirror_checker.get_mirror_rankings()
    await message.answer(mirror_checker.format_mirror_response(rankings))

@dp.message(Command("check"))
async def cmd_check(message: Message, command: CommandObject):
    """Result checking handler with lock, validation, and concurrency."""
    user_id = message.from_user.id

    # 1. Check Lock
    if countdown.is_locked():
        await message.answer(
            "🔒 <b>SNBP results are not available yet.</b>\n\n"
            f"⏳ Please wait until:\n31 March 2026 — 15:00 WIB\n\n"
            "Use /countdown to see the remaining time."
        )
        return

    # 2. Check Input
    if not command.args:
        await message.answer(
            "To check your results, please use the following format:\n\n"
            "<code>/check [REGISTRATION_NUMBER] [DATE_OF_BIRTH]</code>\n\n"
            "Example: <code>/check 1234567890 14-05-2007</code>"
        )
        return

    args = command.args.split()
    if len(args) != 2:
        await message.answer("❌ Invalid format. Use: <code>/check 1234567890 14-05-2007</code>")
        return

    reg_number, dob = args

    # 3. Validation
    if len(reg_number) != 10 or not reg_number.isdigit():
        await message.answer("❌ Registration number must be exactly 10 digits.")
        return
    
    # Simple DOB format check (DD-MM-YYYY)
    try:
        datetime.strptime(dob, "%d-%m-%Y")
    except ValueError:
        await message.answer("❌ Invalid Date of Birth format. Please use DD-MM-YYYY (e.g., 14-05-2007).")
        return

    # 4. Cooldown Check
    if is_user_on_cooldown(user_id):
        await message.answer(f"⏳ Please wait a few seconds before checking again.")
        return

    update_cooldown(user_id)

    # 5. Limit Concurrent Playwright Sessions
    await message.answer("🔄 Connecting to fastest SNBP mirror... This may take up to 20 seconds.")
    
    try:
        async with playwright_semaphore:
            # Get mirrors for retry logic
            rankings = await mirror_checker.get_mirror_rankings()
            working_mirrors = [r["url"] for r in rankings if r["status"] != "DOWN"]
            
            if not working_mirrors:
                await message.answer("⚠️ All mirrors seem to be down or unreachable. Please try again later.")
                return

            result = await snbp_checker.check_snbp_result(reg_number, dob, working_mirrors)
            response_msg = snbp_checker.format_result_message(reg_number, result)
            await message.answer(response_msg)
            
    except Exception as e:
        logger.error(f"Error checking result: {e}")
        await message.answer("❌ An unexpected error occurred while checking results. Please try again later.")

# --- Background Task: Release Broadcast ---

async def release_broadcast_task():
    """Monitors time and broadcasts message when results are open."""
    broadcast_done = False
    
    while True:
        try:
            now = countdown.get_now()
            if not broadcast_done and now >= config.RELEASE_TIME:
                logger.info("SNBP Results are OPEN! Starting broadcast...")
                users = await database.get_all_users()
                
                broadcast_msg = (
                    "🔔 <b>SNBP 2026 RESULTS ARE NOW OPEN</b>\n\n"
                    "You can now check your results using:\n"
                    "/check [reg_number] [dob]\n\n"
                    "Example: <code>/check 1234567890 14-05-2007</code>\n\n"
                    "Good luck! 🍀"
                )
                
                for user_id in users:
                    try:
                        await bot.send_message(user_id, broadcast_msg)
                        await asyncio.sleep(0.05) # Rate limiting Telegram API
                    except Exception as e:
                        logger.warning(f"Failed to send broadcast to {user_id}: {e}")
                
                broadcast_done = True
                logger.info("Broadcast complete.")
            
            # Sleep until next check (check every 10 seconds)
            await asyncio.sleep(10)
        except Exception as e:
            logger.error(f"Broadcast task error: {e}")
            await asyncio.sleep(60)

async def main():
    logger.info("Initializing database...")
    await database.init_db()
    
    logger.info("Starting release monitor...")
    asyncio.create_task(release_broadcast_task())
    
    logger.info("Bot is starting to poll...")
    print("🚀 Bot is ONLINE and listening for messages...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")

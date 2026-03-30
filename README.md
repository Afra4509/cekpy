# SNBP 2026 Result Checking Bot

A production-ready Telegram bot that simulates the official SNBP 2026 result checking flow with a strict time-lock system, mirror detection, and Playwright automation.

## Features

- 🔒 **Strict Time Lock**: Result checking is blocked until 31 March 2026, 15:00 WIB.
- ⏳ **Countdown**: Synchronized countdown to the exact release time.
- 🌐 **Mirror Status**: Ranks 18+ official mirrors by latency and status (ACTIVE/SLOW/DOWN).
- 🤖 **Playwright Automation**: Automatically fills forms and extracts results from the fastest mirrors.
- 🔄 **Mirror Failover**: Automatically retries with the next best mirror if the first one fails.
- 📣 **Release Broadcast**: Automatically notifies all registered users when results open.
- 🛡️ **Concurrency & Cooldown**: limits simultaneous browser sessions and prevents spam.

## Project Structure

```text
project_root/
├── bot.py             # Main entry point (aiogram bot)
├── config.py          # Configuration and constants
├── countdown.py       # Time synchronization logic
├── database.py        # User ID persistence (for broadcast)
├── mirror_checker.py  # Mirror latency and status checker
├── snbp_checker.py    # Playwright result checking automation
├── requirements.txt   # Dependencies
└── README.md          # This file
```

## Setup Instructions

### 1. Requirements
- Python 3.10 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))

### 2. Installation
Clone the repository and install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browsers
```bash
playwright install chromium
```

### 4. Configuration
Create a `.env` file in the project root or edit `config.py`:
```env
BOT_TOKEN=your_telegram_bot_token_here
```

### 5. Running the Bot
```bash
python bot.py
```

## Telegram Commands

- `/start` - Get welcome message and register for notifications.
- `/countdown` - View remaining time until result release.
- `/status` - Check if the system is currently locked or unlocked.
- `/mirrors` - See the current status of all SNBP portals.
- `/check [reg_number] [dob]` - Check your SNBP result (Unlocked after 15:00 WIB).
  - *Example: `/check 1234567890 14-05-2007`*

## Privacy Policy
This bot **does not store** registration numbers or dates of birth. These are used on-demand during the Playwright session and discarded immediately after. Only Telegram User IDs are stored to enable the release day notification.

## Troubleshooting
- **Playwright Errors**: Ensure chromium is installed (`playwright install chromium`).
- **Timezone Issues**: The bot uses `Asia/Jakarta` (UTC+7). Ensure your system clock is synchronized.
- **Mirror Down**: If all mirrors are down, the bot will report failure. Use `/mirrors` to check if the portals are active.

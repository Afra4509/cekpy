from datetime import datetime
import pytz
from config import RELEASE_TIME, TIMEZONE

def get_now():
    """Returns current time in Asia/Jakarta timezone."""
    return datetime.now(TIMEZONE)

def is_locked():
    """Checks if current time is before the release time."""
    return get_now() < RELEASE_TIME

def get_countdown():
    """Calculates remaining time until official release."""
    now = get_now()
    if now >= RELEASE_TIME:
        return None
    
    delta = RELEASE_TIME - now
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    return {
        "days": days,
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds
    }

def format_countdown():
    """Formats countdown into required Telegram response example."""
    cd = get_countdown()
    if not cd:
        return "READY"

    return (
        "⏳ SNBP 2026 Countdown\n\n"
        f"Target: {RELEASE_TIME.strftime('%d %B %Y — %H:%M')} WIB\n\n"
        f"Days : {cd['days']}\n"
        f"Hours : {cd['hours']:02d}\n"
        f"Minutes : {cd['minutes']:02d}\n"
        f"Seconds : {cd['seconds']:02d}"
    )

"""Daily Rahu Kaal scheduler — runs in the foreground as a daemon."""

import logging
import time
import threading
from datetime import datetime, timedelta

import pytz
import schedule

from .calculator import get_rahu_kaal, get_today_info, IST
from .notifier import send

logger = logging.getLogger(__name__)

# How many minutes before Rahu Kaal to send the advance warning
ADVANCE_MINUTES = 10


def _seconds_until(dt: datetime) -> float:
    now = datetime.now(IST)
    delta = (dt - now).total_seconds()
    return delta


def _schedule_todays_reminders() -> None:
    """Calculate today's Rahu Kaal and queue timed notifications."""
    info = get_today_info()
    start_dt: datetime = info["rahu_start_dt"]
    end_dt: datetime = info["rahu_end_dt"]
    now = datetime.now(IST)

    logger.info(
        "Today (%s) Rahu Kaal: %s – %s",
        info["day"],
        info["rahu_start"],
        info["rahu_end"],
    )

    def _fire_at(dt: datetime, title: str, message: str, urgent: bool = False) -> None:
        delay = _seconds_until(dt)
        if delay < 0:
            logger.info("Skipping past event: %s", title)
            return

        def _run():
            time.sleep(delay)
            send(title, message, urgent=urgent)

        t = threading.Thread(target=_run, daemon=True)
        t.start()

    # Advance warning
    advance_dt = start_dt - timedelta(minutes=ADVANCE_MINUTES)
    _fire_at(
        advance_dt,
        title=f"Rahu Kaal in {ADVANCE_MINUTES} minutes",
        message=(
            f"Rahu Kaal starts at {info['rahu_start']} and ends at {info['rahu_end']}.\n"
            "Avoid starting new work or important tasks."
        ),
    )

    # Rahu Kaal starts
    _fire_at(
        start_dt,
        title="Rahu Kaal has started",
        message=(
            f"Rahu Kaal is now active until {info['rahu_end']}.\n"
            "Avoid auspicious activities, travel, and new ventures."
        ),
        urgent=True,
    )

    # Rahu Kaal ends
    _fire_at(
        end_dt,
        title="Rahu Kaal has ended",
        message=f"Rahu Kaal is over. Auspicious time resumes.",
    )


def run_daemon() -> None:
    """Block forever, scheduling Rahu Kaal reminders each day at midnight."""
    logger.info("Rahu Kaal reminder daemon started (Jhansi, UP, India)")

    # Schedule for today immediately on startup
    _schedule_todays_reminders()

    # Re-schedule every day at 00:01 IST
    schedule.every().day.at("00:01").do(_schedule_todays_reminders)

    while True:
        schedule.run_pending()
        time.sleep(30)

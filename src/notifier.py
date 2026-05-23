"""Cross-platform desktop notification sender."""

import subprocess
import sys
import logging

logger = logging.getLogger(__name__)


def _notify_linux(title: str, message: str, urgency: str = "normal") -> bool:
    try:
        subprocess.run(
            ["notify-send", "--urgency", urgency, "--app-name", "Rahu Kaal", title, message],
            check=True,
            capture_output=True,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False


def _notify_macos(title: str, message: str) -> bool:
    script = f'display notification "{message}" with title "{title}" sound name "default"'
    try:
        subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False


def _notify_plyer(title: str, message: str) -> bool:
    try:
        from plyer import notification
        notification.notify(
            title=title,
            message=message,
            app_name="Rahu Kaal Reminder",
            timeout=15,
        )
        return True
    except Exception:
        return False


def send(title: str, message: str, urgent: bool = False) -> None:
    """Send a desktop notification using the best available method."""
    logger.info("Notification: %s — %s", title, message)

    if sys.platform.startswith("linux"):
        urgency = "critical" if urgent else "normal"
        if _notify_linux(title, message, urgency):
            return

    if sys.platform == "darwin":
        if _notify_macos(title, message):
            return

    # Fallback: plyer (works on Windows too)
    if _notify_plyer(title, message):
        return

    # Last resort: print to terminal
    print(f"\n[REMINDER] {title}\n{message}\n")

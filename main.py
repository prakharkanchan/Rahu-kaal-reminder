#!/usr/bin/env python3
"""Rahu Kaal Reminder — Jhansi, Uttar Pradesh, India.

Usage:
  python main.py             # show today's Rahu Kaal
  python main.py daemon      # run background reminder daemon
  python main.py next 7      # show Rahu Kaal for the next N days
  python main.py test        # send a test notification immediately
"""

import sys
import logging


def _setup_logging(level=logging.INFO) -> None:
    logging.basicConfig(
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        level=level,
    )


def cmd_today() -> None:
    from src.calculator import get_today_info
    info = get_today_info()
    print(f"\n{'─' * 44}")
    print(f"  Rahu Kaal Reminder  |  Jhansi, UP, India")
    print(f"{'─' * 44}")
    print(f"  Date    : {info['date']}")
    print(f"  Sunrise : {info['sunrise']}")
    print(f"  Sunset  : {info['sunset']}")
    print(f"  {'─' * 40}")
    print(f"  Rahu Kaal  :  {info['rahu_start']}  →  {info['rahu_end']}")
    print(f"{'─' * 44}\n")


def cmd_next(days: int) -> None:
    from datetime import date, timedelta
    from src.calculator import get_rahu_kaal, DAY_NAMES, format_time, IST
    import pytz
    from datetime import datetime

    today = datetime.now(IST).date()
    print(f"\n{'─' * 50}")
    print(f"  Rahu Kaal for next {days} day(s)  |  Jhansi, UP")
    print(f"{'─' * 50}")
    for i in range(days):
        d = today + timedelta(days=i)
        start, end = get_rahu_kaal(d)
        label = "Today    " if i == 0 else "Tomorrow " if i == 1 else f"{DAY_NAMES[d.weekday()][:9]:<9}"
        print(f"  {label}  {d.strftime('%d %b')}  |  {format_time(start)}  →  {format_time(end)}")
    print(f"{'─' * 50}\n")


def cmd_test() -> None:
    from src.notifier import send
    from src.calculator import get_today_info
    info = get_today_info()
    send(
        title="Rahu Kaal Reminder — Test",
        message=(
            f"Today's Rahu Kaal: {info['rahu_start']} – {info['rahu_end']}\n"
            f"Location: Jhansi, UP, India"
        ),
    )
    print("Test notification sent.")


def cmd_daemon() -> None:
    from src.scheduler import run_daemon
    _setup_logging()
    run_daemon()


def main() -> None:
    args = sys.argv[1:]

    if not args or args[0] == "today":
        cmd_today()
    elif args[0] == "daemon":
        cmd_daemon()
    elif args[0] == "next":
        days = int(args[1]) if len(args) > 1 else 7
        cmd_next(days)
    elif args[0] == "test":
        cmd_test()
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()

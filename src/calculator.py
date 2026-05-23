"""Rahu Kaal calculator for Jhansi, Uttar Pradesh, India."""

from datetime import date as date_type
from astral import LocationInfo
from astral.sun import sun
import pytz

# Jhansi, Uttar Pradesh, India
JHANSI = LocationInfo(
    name="Jhansi",
    region="Uttar Pradesh, India",
    timezone="Asia/Kolkata",
    latitude=25.4484,
    longitude=78.5685,
)

IST = pytz.timezone("Asia/Kolkata")

# Which 1/8th daytime segment is Rahu Kaal for each day.
# Key: Python weekday (Monday=0 … Sunday=6)
# Value: segment number (1-indexed, counted from sunrise)
_RAHU_KAAL_SEGMENT = {
    6: 8,  # Sunday
    0: 2,  # Monday
    1: 7,  # Tuesday
    2: 5,  # Wednesday
    3: 6,  # Thursday
    4: 4,  # Friday
    5: 3,  # Saturday
}

DAY_NAMES = {
    0: "Monday",
    1: "Tuesday",
    2: "Wednesday",
    3: "Thursday",
    4: "Friday",
    5: "Saturday",
    6: "Sunday",
}


def get_rahu_kaal(for_date: date_type | None = None):
    """Return (start, end) as timezone-aware datetimes in IST.

    Rahu Kaal = the N-th eighth of the daytime arc (sunrise → sunset).
    """
    if for_date is None:
        from datetime import datetime
        for_date = datetime.now(IST).date()

    s = sun(JHANSI.observer, date=for_date, tzinfo=IST)
    sunrise = s["sunrise"]
    sunset = s["sunset"]

    segment_len = (sunset - sunrise) / 8
    n = _RAHU_KAAL_SEGMENT[for_date.weekday()]

    start = sunrise + segment_len * (n - 1)
    end = sunrise + segment_len * n

    return start, end


def format_time(dt) -> str:
    return dt.strftime("%I:%M %p")


def get_today_info() -> dict:
    """Return a dict with all human-readable info for today."""
    from datetime import datetime
    today = datetime.now(IST).date()
    start, end = get_rahu_kaal(today)
    s = sun(JHANSI.observer, date=today, tzinfo=IST)

    return {
        "date": today.strftime("%A, %d %B %Y"),
        "day": DAY_NAMES[today.weekday()],
        "sunrise": format_time(s["sunrise"]),
        "sunset": format_time(s["sunset"]),
        "rahu_start": format_time(start),
        "rahu_end": format_time(end),
        "rahu_start_dt": start,
        "rahu_end_dt": end,
    }

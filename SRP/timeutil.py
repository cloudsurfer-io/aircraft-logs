"""Convert form values to types expected by SQLAlchemy Date / DateTime / Interval columns."""
from datetime import date, datetime, time, timedelta

from SRP.models import airport
from SRP import db


def parse_date(value) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()[:10]
    return datetime.strptime(text, "%Y-%m-%d").date()


def hours_minutes_to_timedelta(hours, minutes) -> timedelta:
    return timedelta(hours=int(hours or 0), minutes=int(minutes or 0))


def parse_clock_time(value: str | time | None) -> time | None:
    if value is None or value == "":
        return None
    if isinstance(value, time):
        return value
    text = str(value).strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(text, fmt).time()
        except ValueError:
            continue
    return None


def clock_time_to_timedelta(value: str | None) -> timedelta | None:
    """Treat HH:MM from a time input as a duration (e.g. 01:30 → 1h 30m)."""
    t = parse_clock_time(value)
    if t is None:
        return None
    return timedelta(hours=t.hour, minutes=t.minute, seconds=t.second)


def datetime_on_date(day, clock: str | time | None) -> datetime | None:
    """Combine a sector date with a clock time for DateTime columns."""
    d = parse_date(day)
    if d is None:
        return None
    t = parse_clock_time(clock)
    if t is None:
        return None
    return datetime.combine(d, t)


def ensure_airport(icao: str | None) -> str | None:
    """Insert missing ICAO codes so flight FK inserts succeed."""
    if not icao:
        return None
    code = icao.strip().upper()
    if db.session.get(airport, code) is None:
        db.session.add(airport(icao=code))
    return code

"""Lossless explicit-offset RFC3339 validation for Python 3.9+."""
import re
from datetime import datetime, timezone

def parse_rfc3339(value):
    """Validate an explicit-offset instant on Python 3.9, including long fractions.

    Fractional precision in the original string is retained by the caller. The
    returned datetime is a microsecond projection for calendar/offset checks;
    use rfc3339_instant for lossless temporal comparisons.
    """
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    match = re.fullmatch(
        r"(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?([Zz]|[+-]\d{2}:\d{2})", value)
    if not match:
        raise ValueError("timestamp must be RFC3339 with an explicit offset")
    year, month, day, hour, minute, second = map(int, match.group(1, 2, 3, 4, 5, 6))
    fraction = match.group(7) or ""
    offset = match.group(8)
    from datetime import timedelta
    if offset.upper() == "Z":
        zone = timezone.utc
    else:
        offset_hour, offset_minute = map(int, offset[1:].split(":"))
        if offset_hour > 23 or offset_minute > 59:
            raise ValueError("invalid timestamp offset")
        direction = 1 if offset[0] == "+" else -1
        zone = timezone(direction * timedelta(hours=offset_hour, minutes=offset_minute))
    return datetime(year, month, day, hour, minute, second,
                    int((fraction + "000000")[:6]), tzinfo=zone)


def rfc3339_instant(value):
    """Return exact rational seconds since epoch, retaining submicrosecond digits."""
    from fractions import Fraction
    parsed = parse_rfc3339(value).replace(microsecond=0).astimezone(timezone.utc)
    delta = parsed - datetime(1970, 1, 1, tzinfo=timezone.utc)
    fraction = re.search(r"\.(\d+)", value)
    subsecond = Fraction(int(fraction.group(1)), 10 ** len(fraction.group(1))) if fraction else Fraction(0)
    return Fraction(delta.days * 86400 + delta.seconds) + subsecond


def calendar_years_instant(value, years):
    """Shift calendar years, using February 28 for a leap-day closure.

    Preserve the original fractional instant even below a microsecond.
    """
    parsed = parse_rfc3339(value).replace(microsecond=0)
    try:
        shifted = parsed.replace(year=parsed.year + years)
    except ValueError:
        shifted = parsed.replace(year=parsed.year + years, day=28)
    return (rfc3339_instant(shifted.isoformat())
            + rfc3339_instant(value) - rfc3339_instant(parsed.isoformat()))

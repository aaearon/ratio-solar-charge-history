"""Text parsing functions for extracting charging session data from OCR output."""

import re
from typing import Optional, Tuple

from ratio_extractor.models import ChargingSession


# Month name to number mapping
MONTHS = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4,
    "MAY": 5, "JUN": 6, "JUL": 7, "AUG": 8,
    "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}

# Regex patterns
DATE_PATTERN = re.compile(r"([A-Z]{3})\s+(\d{1,2}),?\s+(\d{4})", re.IGNORECASE)
TIME_PATTERN = re.compile(r"(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})")
DURATION_PATTERN = re.compile(r"(\d+)h\s*(\d+)m")
KWH_PATTERN = re.compile(r"(\d+)[,.](\d+)\s*kWh", re.IGNORECASE)
# License plate appears after the date on the same line, e.g., "OCT 08, 2024 -" or "SEP 30, 2024 Z337HG"
LICENSE_PATTERN = re.compile(
    r"([A-Z]{3})\s+\d{1,2},?\s+\d{4}\s+([A-Z0-9]{4,}|-)",
    re.IGNORECASE
)


def parse_date(text: str) -> Optional[str]:
    """Parse date from text and return ISO format (YYYY-MM-DD).

    Args:
        text: Text containing a date like "JAN 14, 2025"

    Returns:
        ISO format date string or None if not found
    """
    match = DATE_PATTERN.search(text)
    if not match:
        return None

    month_str, day_str, year_str = match.groups()
    month = MONTHS.get(month_str.upper())
    if not month:
        return None

    day = int(day_str)
    year = int(year_str)
    return f"{year:04d}-{month:02d}-{day:02d}"


def parse_time_range(text: str) -> Optional[Tuple[str, str]]:
    """Parse time range from text.

    Args:
        text: Text containing a time range like "23:00-07:40"

    Returns:
        Tuple of (start_time, end_time) or None if not found
    """
    match = TIME_PATTERN.search(text)
    if not match:
        return None

    return (match.group(1), match.group(2))


def parse_duration(text: str) -> Optional[Tuple[int, int]]:
    """Parse duration from text.

    Args:
        text: Text containing a duration like "8h 40m"

    Returns:
        Tuple of (hours, minutes) or None if not found
    """
    match = DURATION_PATTERN.search(text)
    if not match:
        return None

    return (int(match.group(1)), int(match.group(2)))


def parse_kwh(text: str) -> Optional[float]:
    """Parse kWh value from text.

    Args:
        text: Text containing kWh value like "8,4 kWh" or "8.4 kWh"

    Returns:
        Float kWh value or None if not found
    """
    match = KWH_PATTERN.search(text)
    if not match:
        return None

    whole = int(match.group(1))
    decimal = int(match.group(2))
    return float(f"{whole}.{decimal}")


def parse_license(text: str) -> str:
    """Parse license plate from text.

    License plate appears after the date on the same line,
    e.g., "OCT 08, 2024 Z337HG" or "OCT 08, 2024 -"

    Args:
        text: Text containing date and license plate

    Returns:
        License plate string or empty string if not found or "-"
    """
    match = LICENSE_PATTERN.search(text)
    if not match:
        return ""

    license_value = match.group(2).strip()
    if license_value == "-":
        return ""

    # License plates should be uppercase - reject lowercase matches
    if license_value != license_value.upper():
        return ""

    return license_value


def parse_card_text(text: str, source_file: str) -> Optional[ChargingSession]:
    """Parse complete card text into a ChargingSession.

    Args:
        text: Full OCR text from a card
        source_file: Source screenshot filename

    Returns:
        ChargingSession object or None if required fields are missing
    """
    date = parse_date(text)
    time_range = parse_time_range(text)
    duration = parse_duration(text)
    kwh = parse_kwh(text)

    # All required fields must be present
    if date is None or time_range is None or duration is None or kwh is None:
        return None

    start_time, end_time = time_range
    duration_hours, duration_minutes = duration
    license_plate = parse_license(text)

    return ChargingSession(
        date=date,
        license_plate=license_plate,
        start_time=start_time,
        end_time=end_time,
        duration_hours=duration_hours,
        duration_minutes=duration_minutes,
        kwh=kwh,
        source_file=source_file,
    )

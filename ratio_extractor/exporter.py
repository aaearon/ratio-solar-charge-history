"""Export functions for charging session data."""

import csv
from typing import List

from ratio_extractor.models import ChargingSession


def deduplicate(sessions: List[ChargingSession]) -> List[ChargingSession]:
    """Remove duplicate sessions.

    Uses the ChargingSession hash (date + start_time + kwh) for deduplication.

    Args:
        sessions: List of charging sessions

    Returns:
        List of unique sessions
    """
    seen = set()
    unique = []

    for session in sessions:
        session_hash = hash(session)
        if session_hash not in seen:
            seen.add(session_hash)
            unique.append(session)

    return unique


def to_csv(sessions: List[ChargingSession], output_path: str) -> None:
    """Write charging sessions to a CSV file.

    Sessions are sorted by date in descending order (newest first).

    Args:
        sessions: List of charging sessions
        output_path: Path to output CSV file
    """
    # Sort by date descending
    sorted_sessions = sorted(sessions, key=lambda s: s.date, reverse=True)

    fieldnames = [
        "date", "license_plate", "start_time", "end_time",
        "duration_hours", "duration_minutes", "kwh", "source_file"
    ]

    with open(output_path, "w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for session in sorted_sessions:
            writer.writerow({
                "date": session.date,
                "license_plate": session.license_plate,
                "start_time": session.start_time,
                "end_time": session.end_time,
                "duration_hours": session.duration_hours,
                "duration_minutes": session.duration_minutes,
                "kwh": session.kwh,
                "source_file": session.source_file,
            })

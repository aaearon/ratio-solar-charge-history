"""Export functions for charging session data."""

import csv
import json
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


def _sort_sessions(sessions: List[ChargingSession]) -> List[ChargingSession]:
    """Sort sessions by date descending (newest first)."""
    return sorted(sessions, key=lambda s: s.date, reverse=True)


def _compute_summary(sessions: List[ChargingSession]) -> dict:
    """Compute summary statistics for sessions."""
    if not sessions:
        return {
            "count": 0,
            "date_start": None,
            "date_end": None,
            "total_kwh": 0.0,
            "avg_kwh": 0.0,
        }

    sorted_by_date = sorted(sessions, key=lambda s: s.date)
    total_kwh = sum(s.kwh for s in sessions)

    return {
        "count": len(sessions),
        "date_start": sorted_by_date[0].date,
        "date_end": sorted_by_date[-1].date,
        "total_kwh": round(total_kwh, 1),
        "avg_kwh": round(total_kwh / len(sessions), 1),
    }


def to_csv(sessions: List[ChargingSession], output_path: str) -> None:
    """Write charging sessions to a CSV file.

    Args:
        sessions: List of charging sessions
        output_path: Path to output CSV file
    """
    sorted_sessions = _sort_sessions(sessions)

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


def to_markdown(sessions: List[ChargingSession], output_path: str) -> None:
    """Write charging sessions to a Markdown file with summary.

    Args:
        sessions: List of charging sessions
        output_path: Path to output Markdown file
    """
    sorted_sessions = _sort_sessions(sessions)
    summary = _compute_summary(sessions)

    lines = []

    # Summary section
    lines.append("## Charging Summary\n")
    if summary["count"] > 0:
        lines.append(f"- Period: {summary['date_start']} to {summary['date_end']}")
        lines.append(f"- Sessions: {summary['count']}")
        lines.append(f"- Total: {summary['total_kwh']} kWh")
        lines.append(f"- Average: {summary['avg_kwh']} kWh/session")
    else:
        lines.append("- No sessions recorded")
    lines.append("")

    # Sessions table
    lines.append("## Sessions\n")
    lines.append("| Date | Start | End | Duration | kWh |")
    lines.append("|------|-------|-----|----------|-----|")

    for session in sorted_sessions:
        lines.append(
            f"| {session.date} | {session.start_time} | {session.end_time} | "
            f"{session.duration_formatted} | {session.kwh} |"
        )

    with open(output_path, "w") as f:
        f.write("\n".join(lines) + "\n")


def to_json(sessions: List[ChargingSession], output_path: str) -> None:
    """Write charging sessions to a JSON file with summary.

    Args:
        sessions: List of charging sessions
        output_path: Path to output JSON file
    """
    sorted_sessions = _sort_sessions(sessions)
    summary = _compute_summary(sessions)

    data = {
        "summary": summary,
        "sessions": [
            {
                "date": s.date,
                "start_time": s.start_time,
                "end_time": s.end_time,
                "duration_minutes": s.total_minutes,
                "kwh": s.kwh,
            }
            for s in sorted_sessions
        ],
    }

    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def export(
    sessions: List[ChargingSession],
    output_path: str,
    fmt: str = "csv",
) -> None:
    """Export sessions to file in specified format.

    Args:
        sessions: List of charging sessions
        output_path: Path to output file
        fmt: Output format ('csv', 'markdown', 'json')

    Raises:
        ValueError: If format is not supported
    """
    exporters = {
        "csv": to_csv,
        "markdown": to_markdown,
        "md": to_markdown,
        "json": to_json,
    }

    if fmt not in exporters:
        raise ValueError(f"Unsupported format: {fmt}. Use: csv, markdown, json")

    exporters[fmt](sessions, output_path)

"""Data models for charging sessions."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ChargingSession:
    """Represents a single EV charging session extracted from a screenshot.

    Attributes:
        date: ISO format date (YYYY-MM-DD)
        license_plate: Vehicle license plate or empty string if not available
        start_time: Session start time (HH:MM)
        end_time: Session end time (HH:MM)
        duration_hours: Duration hours component
        duration_minutes: Duration minutes component
        kwh: Energy consumed in kWh
        source_file: Source screenshot filename
    """
    date: str
    license_plate: str
    start_time: str
    end_time: str
    duration_hours: int
    duration_minutes: int
    kwh: float
    source_file: str

    def __hash__(self) -> int:
        """Hash based on date, start_time, and kwh for deduplication."""
        return hash((self.date, self.start_time, self.kwh))

    def __eq__(self, other: object) -> bool:
        """Equality based on date, start_time, and kwh for deduplication."""
        if not isinstance(other, ChargingSession):
            return NotImplemented
        return (
            self.date == other.date
            and self.start_time == other.start_time
            and self.kwh == other.kwh
        )

    @property
    def total_minutes(self) -> int:
        """Total duration in minutes."""
        return self.duration_hours * 60 + self.duration_minutes

    @property
    def duration_formatted(self) -> str:
        """Human-readable duration string."""
        return f"{self.duration_hours}h {self.duration_minutes}m"

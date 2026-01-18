"""Tests for models module."""

import pytest
from ratio_extractor.models import ChargingSession


class TestChargingSession:
    """Tests for ChargingSession dataclass."""

    def test_create_session(self):
        """Test creating a charging session with all fields."""
        session = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        assert session.date == "2025-01-14"
        assert session.license_plate == "ABC123"
        assert session.start_time == "23:00"
        assert session.end_time == "07:40"
        assert session.duration_hours == 8
        assert session.duration_minutes == 40
        assert session.kwh == 8.4
        assert session.source_file == "screenshot1.png"

    def test_create_session_no_license(self):
        """Test creating a session without license plate."""
        session = ChargingSession(
            date="2025-01-14",
            license_plate="",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        assert session.license_plate == ""

    def test_hash_same_session(self):
        """Test that identical sessions have the same hash."""
        session1 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        session2 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot2.png",  # Different source file
        )
        assert hash(session1) == hash(session2)

    def test_hash_different_session(self):
        """Test that different sessions have different hashes."""
        session1 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        session2 = ChargingSession(
            date="2025-01-15",  # Different date
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        assert hash(session1) != hash(session2)

    def test_equality_same_session(self):
        """Test that identical sessions are equal."""
        session1 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        session2 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot2.png",  # Different source file
        )
        assert session1 == session2

    def test_deduplication_with_set(self):
        """Test that sessions can be deduplicated using a set."""
        session1 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        session2 = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot2.png",
        )
        session3 = ChargingSession(
            date="2025-01-15",
            license_plate="ABC123",
            start_time="22:00",
            end_time="06:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=9.0,
            source_file="screenshot2.png",
        )
        sessions = {session1, session2, session3}
        assert len(sessions) == 2

    def test_total_minutes(self):
        """Test total_minutes property."""
        session = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        assert session.total_minutes == 520  # 8*60 + 40

    def test_duration_formatted(self):
        """Test duration_formatted property."""
        session = ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        )
        assert session.duration_formatted == "8h 40m"

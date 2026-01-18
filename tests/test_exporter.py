"""Tests for exporter module."""

import pytest
import tempfile
import os
import csv

from ratio_extractor.exporter import deduplicate, to_csv
from ratio_extractor.models import ChargingSession


@pytest.fixture
def sample_sessions():
    """Create sample charging sessions for testing."""
    return [
        ChargingSession(
            date="2025-01-14",
            license_plate="ABC123",
            start_time="23:00",
            end_time="07:40",
            duration_hours=8,
            duration_minutes=40,
            kwh=8.4,
            source_file="screenshot1.png",
        ),
        ChargingSession(
            date="2025-01-13",
            license_plate="ABC123",
            start_time="22:00",
            end_time="06:30",
            duration_hours=8,
            duration_minutes=30,
            kwh=7.5,
            source_file="screenshot1.png",
        ),
        ChargingSession(
            date="2025-01-12",
            license_plate="",
            start_time="21:00",
            end_time="05:00",
            duration_hours=8,
            duration_minutes=0,
            kwh=6.0,
            source_file="screenshot2.png",
        ),
    ]


@pytest.fixture
def sessions_with_duplicates(sample_sessions):
    """Create sessions including duplicates."""
    duplicate = ChargingSession(
        date="2025-01-14",
        license_plate="ABC123",
        start_time="23:00",
        end_time="07:40",
        duration_hours=8,
        duration_minutes=40,
        kwh=8.4,
        source_file="screenshot2.png",  # Different source file
    )
    return sample_sessions + [duplicate]


class TestDeduplicate:
    """Tests for deduplicate function."""

    def test_removes_duplicates(self, sessions_with_duplicates):
        """Test that duplicate sessions are removed."""
        result = deduplicate(sessions_with_duplicates)
        assert len(result) == 3

    def test_preserves_unique_sessions(self, sample_sessions):
        """Test that unique sessions are preserved."""
        result = deduplicate(sample_sessions)
        assert len(result) == 3

    def test_empty_input(self):
        """Test with empty input."""
        result = deduplicate([])
        assert result == []

    def test_returns_list(self, sample_sessions):
        """Test that result is a list."""
        result = deduplicate(sample_sessions)
        assert isinstance(result, list)


class TestToCsv:
    """Tests for to_csv function."""

    def test_creates_file(self, sample_sessions):
        """Test that CSV file is created."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            to_csv(sample_sessions, output_path)
            assert os.path.exists(output_path)
        finally:
            os.unlink(output_path)

    def test_correct_row_count(self, sample_sessions):
        """Test that CSV has correct number of rows."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            to_csv(sample_sessions, output_path)
            with open(output_path, newline="") as csvfile:
                reader = csv.reader(csvfile)
                rows = list(reader)
                # Header + 3 data rows
                assert len(rows) == 4
        finally:
            os.unlink(output_path)

    def test_correct_headers(self, sample_sessions):
        """Test that CSV has correct headers."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            to_csv(sample_sessions, output_path)
            with open(output_path, newline="") as csvfile:
                reader = csv.reader(csvfile)
                headers = next(reader)
                expected = [
                    "date", "license_plate", "start_time", "end_time",
                    "duration_hours", "duration_minutes", "kwh", "source_file"
                ]
                assert headers == expected
        finally:
            os.unlink(output_path)

    def test_sorted_by_date_descending(self, sample_sessions):
        """Test that rows are sorted by date descending."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            to_csv(sample_sessions, output_path)
            with open(output_path, newline="") as csvfile:
                reader = csv.DictReader(csvfile)
                dates = [row["date"] for row in reader]
                assert dates == ["2025-01-14", "2025-01-13", "2025-01-12"]
        finally:
            os.unlink(output_path)

    def test_empty_sessions(self):
        """Test with empty sessions list."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            to_csv([], output_path)
            with open(output_path, newline="") as csvfile:
                reader = csv.reader(csvfile)
                rows = list(reader)
                # Only header row
                assert len(rows) == 1
        finally:
            os.unlink(output_path)

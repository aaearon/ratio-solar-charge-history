"""Tests for exporter module."""

import pytest
import tempfile
import os
import csv
import json

from ratio_extractor.exporter import (
    deduplicate, to_csv, to_markdown, to_json, export, _compute_summary
)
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


class TestComputeSummary:
    """Tests for _compute_summary function."""

    def test_computes_correct_stats(self, sample_sessions):
        """Test summary statistics are correct."""
        summary = _compute_summary(sample_sessions)
        assert summary["count"] == 3
        assert summary["date_start"] == "2025-01-12"
        assert summary["date_end"] == "2025-01-14"
        assert summary["total_kwh"] == 21.9
        assert summary["avg_kwh"] == 7.3

    def test_empty_sessions(self):
        """Test summary with empty sessions."""
        summary = _compute_summary([])
        assert summary["count"] == 0
        assert summary["date_start"] is None
        assert summary["total_kwh"] == 0.0


class TestToMarkdown:
    """Tests for to_markdown function."""

    def test_creates_file(self, sample_sessions):
        """Test that Markdown file is created."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            output_path = f.name

        try:
            to_markdown(sample_sessions, output_path)
            assert os.path.exists(output_path)
        finally:
            os.unlink(output_path)

    def test_contains_summary_section(self, sample_sessions):
        """Test that Markdown contains summary section."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            output_path = f.name

        try:
            to_markdown(sample_sessions, output_path)
            with open(output_path) as f:
                content = f.read()
            assert "## Charging Summary" in content
            assert "Sessions: 3" in content
            assert "Total: 21.9 kWh" in content
        finally:
            os.unlink(output_path)

    def test_contains_table(self, sample_sessions):
        """Test that Markdown contains sessions table."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            output_path = f.name

        try:
            to_markdown(sample_sessions, output_path)
            with open(output_path) as f:
                content = f.read()
            assert "## Sessions" in content
            assert "| Date | Start | End | Duration | kWh |" in content
            assert "| 2025-01-14 |" in content
        finally:
            os.unlink(output_path)

    def test_duration_formatted(self, sample_sessions):
        """Test that duration is human-readable."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            output_path = f.name

        try:
            to_markdown(sample_sessions, output_path)
            with open(output_path) as f:
                content = f.read()
            assert "8h 40m" in content
        finally:
            os.unlink(output_path)


class TestToJson:
    """Tests for to_json function."""

    def test_creates_file(self, sample_sessions):
        """Test that JSON file is created."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_path = f.name

        try:
            to_json(sample_sessions, output_path)
            assert os.path.exists(output_path)
        finally:
            os.unlink(output_path)

    def test_valid_json(self, sample_sessions):
        """Test that output is valid JSON."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_path = f.name

        try:
            to_json(sample_sessions, output_path)
            with open(output_path) as f:
                data = json.load(f)
            assert "summary" in data
            assert "sessions" in data
        finally:
            os.unlink(output_path)

    def test_summary_included(self, sample_sessions):
        """Test that summary is included in JSON."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_path = f.name

        try:
            to_json(sample_sessions, output_path)
            with open(output_path) as f:
                data = json.load(f)
            assert data["summary"]["count"] == 3
            assert data["summary"]["total_kwh"] == 21.9
        finally:
            os.unlink(output_path)

    def test_sessions_have_duration_minutes(self, sample_sessions):
        """Test that sessions use duration_minutes instead of hours/minutes."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_path = f.name

        try:
            to_json(sample_sessions, output_path)
            with open(output_path) as f:
                data = json.load(f)
            # 8h 40m = 520 minutes
            assert data["sessions"][0]["duration_minutes"] == 520
        finally:
            os.unlink(output_path)


class TestExport:
    """Tests for export function."""

    def test_export_csv(self, sample_sessions):
        """Test export to CSV format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            output_path = f.name

        try:
            export(sample_sessions, output_path, "csv")
            with open(output_path) as f:
                content = f.read()
            assert "date,license_plate" in content
        finally:
            os.unlink(output_path)

    def test_export_markdown(self, sample_sessions):
        """Test export to Markdown format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            output_path = f.name

        try:
            export(sample_sessions, output_path, "markdown")
            with open(output_path) as f:
                content = f.read()
            assert "## Charging Summary" in content
        finally:
            os.unlink(output_path)

    def test_export_json(self, sample_sessions):
        """Test export to JSON format."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_path = f.name

        try:
            export(sample_sessions, output_path, "json")
            with open(output_path) as f:
                data = json.load(f)
            assert "summary" in data
        finally:
            os.unlink(output_path)

    def test_invalid_format_raises(self, sample_sessions):
        """Test that invalid format raises ValueError."""
        with pytest.raises(ValueError):
            export(sample_sessions, "output.txt", "invalid")

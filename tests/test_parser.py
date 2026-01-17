"""Tests for parser module."""

import pytest
from ratio_extractor.parser import (
    parse_date,
    parse_time_range,
    parse_duration,
    parse_kwh,
    parse_license,
    parse_card_text,
)
from ratio_extractor.models import ChargingSession


class TestParseDate:
    """Tests for parse_date function."""

    def test_parse_date_standard(self):
        """Test parsing standard date format."""
        assert parse_date("JAN 14, 2025") == "2025-01-14"

    def test_parse_date_without_comma(self):
        """Test parsing date without comma."""
        assert parse_date("JAN 14 2025") == "2025-01-14"

    def test_parse_date_various_months(self):
        """Test parsing various months."""
        assert parse_date("FEB 5, 2025") == "2025-02-05"
        assert parse_date("MAR 15, 2024") == "2024-03-15"
        assert parse_date("SEP 1, 2024") == "2024-09-01"
        assert parse_date("DEC 31, 2024") == "2024-12-31"

    def test_parse_date_single_digit_day(self):
        """Test parsing single digit day."""
        assert parse_date("OCT 5, 2024") == "2024-10-05"

    def test_parse_date_not_found(self):
        """Test when no date is found."""
        assert parse_date("No date here") is None

    def test_parse_date_in_longer_text(self):
        """Test parsing date embedded in longer text."""
        text = "Some text JAN 14, 2025 more text"
        assert parse_date(text) == "2025-01-14"


class TestParseTimeRange:
    """Tests for parse_time_range function."""

    def test_parse_time_range_standard(self):
        """Test parsing standard time range."""
        assert parse_time_range("23:00-07:40") == ("23:00", "07:40")

    def test_parse_time_range_with_spaces(self):
        """Test parsing time range with spaces."""
        assert parse_time_range("23:00 - 07:40") == ("23:00", "07:40")

    def test_parse_time_range_in_text(self):
        """Test parsing time range in longer text."""
        text = "Session 23:00-07:40 completed"
        assert parse_time_range(text) == ("23:00", "07:40")

    def test_parse_time_range_not_found(self):
        """Test when no time range is found."""
        assert parse_time_range("No time here") is None


class TestParseDuration:
    """Tests for parse_duration function."""

    def test_parse_duration_standard(self):
        """Test parsing standard duration."""
        assert parse_duration("8h 40m") == (8, 40)

    def test_parse_duration_no_space(self):
        """Test parsing duration without space."""
        assert parse_duration("8h40m") == (8, 40)

    def test_parse_duration_single_digits(self):
        """Test parsing single digit duration."""
        assert parse_duration("1h 5m") == (1, 5)

    def test_parse_duration_in_text(self):
        """Test parsing duration in longer text."""
        text = "Duration: 8h 40m total"
        assert parse_duration(text) == (8, 40)

    def test_parse_duration_not_found(self):
        """Test when no duration is found."""
        assert parse_duration("No duration here") is None


class TestParseKwh:
    """Tests for parse_kwh function."""

    def test_parse_kwh_with_comma(self):
        """Test parsing kWh with comma decimal separator."""
        assert parse_kwh("8,4 kWh") == 8.4

    def test_parse_kwh_with_period(self):
        """Test parsing kWh with period decimal separator."""
        assert parse_kwh("8.4 kWh") == 8.4

    def test_parse_kwh_no_space(self):
        """Test parsing kWh without space."""
        assert parse_kwh("8,4kWh") == 8.4

    def test_parse_kwh_lowercase(self):
        """Test parsing lowercase kwh."""
        assert parse_kwh("8,4 kwh") == 8.4

    def test_parse_kwh_double_digits(self):
        """Test parsing double digit kWh."""
        assert parse_kwh("12,5 kWh") == 12.5

    def test_parse_kwh_in_text(self):
        """Test parsing kWh in longer text."""
        text = "Energy used: 8,4 kWh today"
        assert parse_kwh(text) == 8.4

    def test_parse_kwh_not_found(self):
        """Test when no kWh is found."""
        assert parse_kwh("No energy here") is None


class TestParseLicense:
    """Tests for parse_license function."""

    def test_parse_license_after_date(self):
        """Test parsing license plate after date."""
        text = "SEP 30, 2024 Z337HG"
        assert parse_license(text) == "Z337HG"

    def test_parse_license_dash(self):
        """Test parsing license placeholder dash."""
        text = "OCT 08, 2024 -"
        assert parse_license(text) == ""

    def test_parse_license_not_found(self):
        """Test when no license is found."""
        assert parse_license("No license here") == ""

    def test_parse_license_in_card_text(self):
        """Test parsing license from card OCR text."""
        text = "DATE LICENSE\nOCT 08, 2024 -\n12,1 kWh"
        assert parse_license(text) == ""

    def test_parse_license_with_value_in_card(self):
        """Test parsing license with value from card OCR text."""
        text = "DATE LICENSE\nSEP 30, 2024 Z337HG\n9,6 kWh"
        assert parse_license(text) == "Z337HG"


class TestParseCardText:
    """Tests for parse_card_text function."""

    def test_parse_card_text_complete(self):
        """Test parsing complete card text from actual OCR."""
        text = """DATE LICENSE
SEP 30, 2024 Z337HG
9,6 kWh
TIME DURATION
18:53-13:42 18h 49m"""
        session = parse_card_text(text, "test.png")
        assert session is not None
        assert session.date == "2024-09-30"
        assert session.start_time == "18:53"
        assert session.end_time == "13:42"
        assert session.duration_hours == 18
        assert session.duration_minutes == 49
        assert session.kwh == 9.6
        assert session.license_plate == "Z337HG"
        assert session.source_file == "test.png"

    def test_parse_card_text_no_license(self):
        """Test parsing card without license."""
        text = """DATE LICENSE
OCT 08, 2024 -
12,1 kWh
TIME DURATION
19:08-13:15 90h 7m"""
        session = parse_card_text(text, "test.png")
        assert session is not None
        assert session.license_plate == ""

    def test_parse_card_text_missing_required_field(self):
        """Test parsing card with missing required field returns None."""
        text = """DATE LICENSE
JAN 14, 2025 -
8,4 kWh"""
        # Missing time range - should return None
        session = parse_card_text(text, "test.png")
        assert session is None

    def test_parse_card_text_ocr_noise(self):
        """Test parsing card with OCR noise."""
        text = """DATE LICENSE
JAN 14, 2025 Z337HG
8,4 kWh
TIME DURATION
23:00-07:40 8h 40m
Some random noise"""
        session = parse_card_text(text, "test.png")
        assert session is not None
        assert session.date == "2025-01-14"

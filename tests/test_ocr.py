"""Tests for ocr module."""

import pytest
import numpy as np
import cv2
import shutil

from ratio_extractor.ocr import ocr_card, TESSERACT_CONFIG


# Skip all tests if tesseract is not installed
pytestmark = pytest.mark.skipif(
    shutil.which("tesseract") is None,
    reason="Tesseract not installed"
)


@pytest.fixture
def image_with_text():
    """Create a test image with visible text."""
    # Create white background
    img = np.full((100, 300, 3), 255, dtype=np.uint8)

    # Add black text
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(img, "JAN 14 2025", (10, 40), font, 0.8, (0, 0, 0), 2)
    cv2.putText(img, "23:00-07:40", (10, 70), font, 0.7, (0, 0, 0), 2)

    return img


@pytest.fixture
def blank_image():
    """Create a blank white image."""
    return np.full((100, 200, 3), 255, dtype=np.uint8)


class TestOcrCard:
    """Tests for ocr_card function."""

    def test_returns_string(self, image_with_text):
        """Test that ocr_card returns a string."""
        result = ocr_card(image_with_text)
        assert isinstance(result, str)

    def test_extracts_some_text(self, image_with_text):
        """Test that some text is extracted."""
        result = ocr_card(image_with_text)
        # Should extract at least some characters
        assert len(result.strip()) > 0

    def test_blank_image_returns_empty_or_whitespace(self, blank_image):
        """Test that blank image returns empty or whitespace string."""
        result = ocr_card(blank_image)
        # Blank image should return mostly empty text
        assert len(result.strip()) < 5


class TestTesseractConfig:
    """Tests for Tesseract configuration."""

    def test_config_contains_psm(self):
        """Test that config contains page segmentation mode."""
        assert "--psm" in TESSERACT_CONFIG

    def test_config_contains_oem(self):
        """Test that config contains OCR engine mode."""
        assert "--oem" in TESSERACT_CONFIG

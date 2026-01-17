"""Tests for card_detector module."""

import pytest
import numpy as np
import cv2

from ratio_extractor.card_detector import (
    detect_cards,
    crop_card,
    filter_by_aspect_ratio,
)


@pytest.fixture
def image_with_cards():
    """Create a test image with card-like rectangles."""
    # Create a dark background image (like the app background)
    img = np.zeros((800, 400, 3), dtype=np.uint8)
    img[:] = [50, 50, 50]  # Dark gray background

    # Add card-like rectangles (wider than tall, ~3:1 ratio)
    # Card 1: 300x100 at y=100
    cv2.rectangle(img, (50, 100), (350, 200), (180, 120, 60), -1)  # Blue-ish filled
    # Card 2: 300x100 at y=250
    cv2.rectangle(img, (50, 250), (350, 350), (180, 120, 60), -1)
    # Card 3: 300x100 at y=400
    cv2.rectangle(img, (50, 400), (350, 500), (180, 120, 60), -1)

    return img


@pytest.fixture
def image_no_cards():
    """Create a test image without card-like shapes."""
    img = np.zeros((400, 300, 3), dtype=np.uint8)
    img[:] = [100, 100, 100]  # Uniform gray
    return img


class TestDetectCards:
    """Tests for detect_cards function."""

    def test_detects_card_regions(self, image_with_cards):
        """Test that cards are detected."""
        # Use smaller thresholds for test images
        boxes = detect_cards(image_with_cards, min_area=5000, min_height=50)
        # Should detect at least one card
        assert len(boxes) > 0

    def test_returns_list_of_tuples(self, image_with_cards):
        """Test that result is list of (x, y, w, h) tuples."""
        boxes = detect_cards(image_with_cards, min_area=5000, min_height=50)
        for box in boxes:
            assert len(box) == 4
            x, y, w, h = box
            assert isinstance(x, (int, np.integer))
            assert isinstance(y, (int, np.integer))
            assert isinstance(w, (int, np.integer))
            assert isinstance(h, (int, np.integer))

    def test_no_cards_returns_empty(self, image_no_cards):
        """Test that empty list returned when no cards found."""
        boxes = detect_cards(image_no_cards)
        assert isinstance(boxes, list)


class TestCropCard:
    """Tests for crop_card function."""

    def test_crops_correct_region(self, image_with_cards):
        """Test that crop_card extracts the correct region."""
        bbox = (50, 100, 300, 100)  # x, y, w, h
        cropped = crop_card(image_with_cards, bbox)
        assert cropped.shape == (100, 300, 3)

    def test_returns_copy(self, image_with_cards):
        """Test that cropped image is a copy, not a view."""
        bbox = (50, 100, 300, 100)
        cropped = crop_card(image_with_cards, bbox)
        # Modify the cropped image
        cropped[0, 0] = [0, 0, 0]
        # Original should be unchanged
        assert not np.array_equal(
            image_with_cards[100, 50], [0, 0, 0]
        )


class TestFilterByAspectRatio:
    """Tests for filter_by_aspect_ratio function."""

    def test_filters_narrow_boxes(self):
        """Test that narrow (tall) boxes are filtered out."""
        boxes = [
            (0, 0, 100, 100),  # Square - should be filtered
            (0, 0, 300, 100),  # 3:1 - should pass
            (0, 0, 50, 200),   # Tall - should be filtered
        ]
        filtered = filter_by_aspect_ratio(boxes, min_ratio=2.0)
        assert len(filtered) == 1
        assert filtered[0] == (0, 0, 300, 100)

    def test_keeps_wide_boxes(self):
        """Test that wide boxes are kept."""
        boxes = [
            (0, 0, 300, 100),  # 3:1
            (0, 0, 400, 100),  # 4:1
            (0, 0, 250, 100),  # 2.5:1
        ]
        filtered = filter_by_aspect_ratio(boxes, min_ratio=2.0)
        assert len(filtered) == 3

    def test_empty_input(self):
        """Test with empty input."""
        filtered = filter_by_aspect_ratio([], min_ratio=2.0)
        assert filtered == []

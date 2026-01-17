"""Tests for preprocessor module."""

import pytest
import numpy as np
import cv2
import tempfile
import os

from ratio_extractor.preprocessor import (
    load_image,
    preprocess_for_detection,
    preprocess_for_ocr,
)


@pytest.fixture
def sample_image():
    """Create a sample test image."""
    # Create a simple 100x100 BGR image with some content
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    # Add a blue rectangle (simulating a card)
    img[20:80, 10:90] = [200, 100, 50]  # BGR blue-ish
    # Add white text area
    img[30:70, 20:80] = [255, 255, 255]
    return img


@pytest.fixture
def sample_image_path(sample_image):
    """Create a sample test image file."""
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        cv2.imwrite(f.name, sample_image)
        yield f.name
        os.unlink(f.name)


class TestLoadImage:
    """Tests for load_image function."""

    def test_load_image_returns_array(self, sample_image_path):
        """Test that load_image returns a numpy array."""
        img = load_image(sample_image_path)
        assert isinstance(img, np.ndarray)

    def test_load_image_correct_shape(self, sample_image_path):
        """Test that loaded image has correct shape."""
        img = load_image(sample_image_path)
        assert img.shape == (100, 100, 3)

    def test_load_image_nonexistent(self):
        """Test that load_image raises for nonexistent file."""
        with pytest.raises(FileNotFoundError):
            load_image("/nonexistent/path/image.png")


class TestPreprocessForDetection:
    """Tests for preprocess_for_detection function."""

    def test_returns_binary_image(self, sample_image):
        """Test that preprocess_for_detection returns binary image."""
        result = preprocess_for_detection(sample_image)
        # Should be grayscale/binary
        assert len(result.shape) == 2  # No color channels
        # All values should be 0 or 255
        unique_values = np.unique(result)
        assert all(v in [0, 255] for v in unique_values)

    def test_output_same_size(self, sample_image):
        """Test that output has same dimensions as input."""
        result = preprocess_for_detection(sample_image)
        assert result.shape[:2] == sample_image.shape[:2]


class TestPreprocessForOcr:
    """Tests for preprocess_for_ocr function."""

    def test_returns_grayscale(self, sample_image):
        """Test that preprocess_for_ocr returns grayscale image."""
        result = preprocess_for_ocr(sample_image)
        # Should be grayscale
        assert len(result.shape) == 2

    def test_inverts_colors(self, sample_image):
        """Test that colors are inverted (white becomes black)."""
        # Create a white image
        white_img = np.full((50, 50, 3), 255, dtype=np.uint8)
        result = preprocess_for_ocr(white_img)
        # After inversion, white should become dark
        # The mean should be lower than 128
        assert np.mean(result) < 128

    def test_output_same_size(self, sample_image):
        """Test that output has same dimensions as input."""
        result = preprocess_for_ocr(sample_image)
        assert result.shape[:2] == sample_image.shape[:2]

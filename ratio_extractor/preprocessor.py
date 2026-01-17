"""Image preprocessing functions for card detection and OCR."""

import cv2
import numpy as np


def load_image(path: str) -> np.ndarray:
    """Load an image from disk.

    Args:
        path: Path to the image file

    Returns:
        BGR image as numpy array

    Raises:
        FileNotFoundError: If image file does not exist
    """
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"Could not load image: {path}")
    return img


def preprocess_for_detection(img: np.ndarray) -> np.ndarray:
    """Preprocess image for card boundary detection.

    Converts to grayscale and applies threshold to create binary image
    suitable for contour detection.

    Args:
        img: BGR image array

    Returns:
        Binary image (0 or 255 values)
    """
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Apply adaptive threshold for better edge detection
    binary = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        11,
        2
    )

    return binary


def preprocess_for_ocr(img: np.ndarray) -> np.ndarray:
    """Preprocess image for OCR.

    Converts to grayscale and inverts colors for better Tesseract recognition
    (Tesseract works best with black text on white background).

    Args:
        img: BGR image array

    Returns:
        Grayscale inverted image optimized for OCR
    """
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Invert colors (white text on dark background -> black text on white)
    inverted = cv2.bitwise_not(gray)

    # Apply slight blur to reduce noise
    blurred = cv2.GaussianBlur(inverted, (1, 1), 0)

    # Apply threshold to sharpen text
    _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return binary

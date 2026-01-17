"""Card boundary detection using OpenCV contour detection."""

from typing import List, Tuple

import cv2
import numpy as np

from ratio_extractor.preprocessor import preprocess_for_detection


# Type alias for bounding box (x, y, width, height)
BoundingBox = Tuple[int, int, int, int]


def detect_cards(
    img: np.ndarray,
    min_area: int = 50000,
    min_aspect_ratio: float = 1.5,
    min_height: int = 100,
) -> List[BoundingBox]:
    """Detect card boundaries in an image.

    Uses contour detection to find rectangular regions that match
    the expected card shape (wide rectangles).

    Args:
        img: BGR image array
        min_area: Minimum area in pixels for a valid card
        min_aspect_ratio: Minimum width/height ratio
        min_height: Minimum height in pixels

    Returns:
        List of bounding boxes (x, y, width, height) for detected cards,
        sorted by y-coordinate (top to bottom)
    """
    # Preprocess for contour detection
    binary = preprocess_for_detection(img)

    # Find contours
    contours, _ = cv2.findContours(
        binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    boxes = []
    for contour in contours:
        # Get bounding rectangle
        x, y, w, h = cv2.boundingRect(contour)

        # Filter by minimum area and height
        if w * h < min_area or h < min_height:
            continue

        boxes.append((x, y, w, h))

    # Filter by aspect ratio
    boxes = filter_by_aspect_ratio(boxes, min_aspect_ratio)

    # Sort by y-coordinate (top to bottom)
    boxes.sort(key=lambda b: b[1])

    return boxes


def crop_card(img: np.ndarray, bbox: BoundingBox) -> np.ndarray:
    """Crop a card region from an image.

    Args:
        img: BGR image array
        bbox: Bounding box (x, y, width, height)

    Returns:
        Cropped image region as a copy
    """
    x, y, w, h = bbox
    return img[y:y+h, x:x+w].copy()


def filter_by_aspect_ratio(
    boxes: List[BoundingBox],
    min_ratio: float = 2.0,
) -> List[BoundingBox]:
    """Filter bounding boxes by aspect ratio.

    Args:
        boxes: List of bounding boxes
        min_ratio: Minimum width/height ratio to keep

    Returns:
        Filtered list of bounding boxes
    """
    return [
        (x, y, w, h)
        for x, y, w, h in boxes
        if h > 0 and w / h >= min_ratio
    ]

"""OCR functions using Tesseract."""

import numpy as np
import pytesseract

from ratio_extractor.preprocessor import preprocess_for_ocr


# Tesseract configuration
# --oem 3: Use default OCR engine (LSTM + legacy)
# --psm 6: Assume uniform block of text
TESSERACT_CONFIG = r"--oem 3 --psm 6"


def ocr_card(card_img: np.ndarray) -> str:
    """Perform OCR on a card image.

    Preprocesses the image (grayscale, invert) and runs Tesseract.

    Args:
        card_img: BGR image of a single card

    Returns:
        Extracted text from the card
    """
    # Preprocess for OCR (grayscale, invert, threshold)
    preprocessed = preprocess_for_ocr(card_img)

    # Run Tesseract OCR
    text = pytesseract.image_to_string(
        preprocessed,
        config=TESSERACT_CONFIG,
    )

    return text

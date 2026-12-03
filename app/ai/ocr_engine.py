import io
import re
import logging
from typing import Dict, Any
from PIL import Image

logger = logging.getLogger(__name__)

# Basic regex entity extractors from OCR text
TRAIN_REGEX = re.compile(r"\b\d{5}\b")
COACH_REGEX = re.compile(r"\b[A-Z]{1,2}\d{1,2}\b")
SEAT_REGEX = re.compile(r"\b(seat|berth|no)\s*[:.-]?\s*(\d{1,3})\b", re.IGNORECASE)


def extract_ocr_from_image(file_bytes: bytes) -> Dict[str, Any]:
    """
    Perform local OCR text & entity extraction from ticket or coach label images.
    Returns explicit unavailable state when Tesseract OCR is missing; never fabricates text.
    """
    try:
        import pytesseract
        img = Image.open(io.BytesIO(file_bytes))
        raw_text = pytesseract.image_to_string(img)
    except Exception as e:
        logger.warning(f"OCR unavailable or failed: {e}")
        return {
            "ocr_text": "",
            "ocr_confidence": 0.0,
            "ocr_available": False,
            "error": "Tesseract OCR binary or pytesseract is unavailable in this environment.",
            "entities": {
                "train_number": None,
                "coach": None,
                "seat": None,
            },
            "human_review_required": True,
            "engine_name": "local_ocr_parser",
            "engine_version": "v1.0",
        }

    train_match = TRAIN_REGEX.search(raw_text)
    coach_match = COACH_REGEX.search(raw_text)
    seat_match = SEAT_REGEX.search(raw_text)

    return {
        "ocr_text": raw_text.strip(),
        "ocr_confidence": 0.85 if raw_text.strip() else 0.0,
        "ocr_available": True,
        "error": None,
        "entities": {
            "train_number": train_match.group(0) if train_match else None,
            "coach": coach_match.group(0) if coach_match else None,
            "seat": seat_match.group(2) if seat_match else None,
        },
        "human_review_required": True,
        "engine_name": "local_ocr_parser",
        "engine_version": "v1.0",
    }

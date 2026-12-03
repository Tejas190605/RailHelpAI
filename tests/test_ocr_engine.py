import io
import sys
import types
from PIL import Image
from app.ai.ocr_engine import extract_ocr_from_image


def _png_bytes() -> bytes:
    img = Image.new("RGB", (100, 100), color=(200, 200, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_extract_ocr_from_image_honest_unavailable(monkeypatch):
    def _raise(_img):
        raise RuntimeError("tesseract not installed")

    fake_pytesseract = types.SimpleNamespace(image_to_string=_raise)
    monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)

    res = extract_ocr_from_image(_png_bytes())
    assert res["ocr_available"] is False
    assert res["ocr_text"] == ""
    assert res["ocr_confidence"] == 0.0
    assert res["entities"] == {"train_number": None, "coach": None, "seat": None}
    assert res["human_review_required"] is True


def test_extract_ocr_from_image_parses_real_text(monkeypatch):
    fake_pytesseract = types.SimpleNamespace(
        image_to_string=lambda _img: "TRAIN 12951 COACH B4 SEAT 21"
    )
    monkeypatch.setitem(sys.modules, "pytesseract", fake_pytesseract)

    res = extract_ocr_from_image(_png_bytes())
    assert res["ocr_available"] is True
    assert res["entities"]["train_number"] == "12951"
    assert res["entities"]["coach"] == "B4"
    assert res["entities"]["seat"] == "21"

"""OCR engine using Tesseract for word-level extraction with confidence scores."""

import pytesseract
from PIL import Image


def ocr_page(image_path: str) -> list[dict]:
    """
    Run Tesseract on a page image, returning word-level data.

    Returns list of dicts with keys:
        text, confidence, left, top, width, height, block_num, par_num, line_num, word_num
    """
    img = Image.open(image_path)
    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

    words = []
    n = len(data["text"])
    for i in range(n):
        text = data["text"][i].strip()
        if not text:
            continue
        words.append({
            "text": text,
            "confidence": float(data["conf"][i]),
            "left": data["left"][i],
            "top": data["top"][i],
            "width": data["width"][i],
            "height": data["height"][i],
            "block_num": data["block_num"][i],
            "par_num": data["par_num"][i],
            "line_num": data["line_num"][i],
            "word_num": data["word_num"][i],
        })

    return words


def ocr_page_full_text(image_path: str) -> str:
    """Get full-page text from Tesseract."""
    img = Image.open(image_path)
    return pytesseract.image_to_string(img).strip()

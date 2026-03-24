"""Detect handwritten vs typed text using OpenCV contour analysis and Tesseract confidence."""

import cv2
import numpy as np
from PIL import Image


def analyze_page(image_path: str, words: list[dict]) -> list[dict]:
    """
    Classify each word as 'typed' or 'handwritten' based on multiple signals:
    1. Tesseract confidence (typed text yields higher confidence)
    2. Stroke width variance (handwriting has more variable strokes)
    3. Baseline deviation (handwriting is less regular)
    4. Character height variance

    Returns the same word list with added 'classification' field.
    """
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        # Fallback: classify purely by confidence
        for w in words:
            w["classification"] = "typed" if w["confidence"] > 60 else "handwritten"
        return words

    # Binarize
    _, binary = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Group words into lines by (block_num, par_num, line_num)
    lines: dict[tuple, list[dict]] = {}
    for w in words:
        key = (w["block_num"], w["par_num"], w["line_num"])
        lines.setdefault(key, []).append(w)

    # Compute per-line metrics
    for line_key, line_words in lines.items():
        line_metrics = _compute_line_metrics(binary, line_words)

        for w in line_words:
            word_metrics = _compute_word_metrics(binary, w)
            score = _classification_score(w["confidence"], word_metrics, line_metrics)
            w["classification"] = "typed" if score > 0.5 else "handwritten"
            w["typed_score"] = score

    return words


def _compute_line_metrics(binary: np.ndarray, line_words: list[dict]) -> dict:
    """Compute regularity metrics for a line of text."""
    if not line_words:
        return {"height_variance": 0, "baseline_deviation": 0, "spacing_variance": 0}

    heights = [w["height"] for w in line_words]
    bottoms = [w["top"] + w["height"] for w in line_words]

    # Inter-word spacing
    sorted_words = sorted(line_words, key=lambda w: w["left"])
    spacings = []
    for i in range(1, len(sorted_words)):
        gap = sorted_words[i]["left"] - (sorted_words[i - 1]["left"] + sorted_words[i - 1]["width"])
        spacings.append(gap)

    height_var = float(np.std(heights)) / (np.mean(heights) + 1e-6) if heights else 0
    baseline_dev = float(np.std(bottoms)) / (np.mean(heights) + 1e-6) if bottoms else 0
    spacing_var = float(np.std(spacings)) / (np.mean(spacings) + 1e-6) if len(spacings) > 1 else 0

    return {
        "height_variance": height_var,
        "baseline_deviation": baseline_dev,
        "spacing_variance": spacing_var,
    }


def _compute_word_metrics(binary: np.ndarray, word: dict) -> dict:
    """Compute stroke and shape metrics for a single word region."""
    x, y, w, h = word["left"], word["top"], word["width"], word["height"]
    h_img, w_img = binary.shape

    # Clamp to image bounds
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(w_img, x + w), min(h_img, y + h)

    if x2 <= x1 or y2 <= y1:
        return {"stroke_width_variance": 0, "density": 0}

    roi = binary[y1:y2, x1:x2]
    if roi.size == 0:
        return {"stroke_width_variance": 0, "density": 0}

    # Stroke width via distance transform
    dist = cv2.distanceTransform(roi, cv2.DIST_L2, 5)
    stroke_pixels = dist[roi > 0]

    stroke_var = 0.0
    if len(stroke_pixels) > 0:
        stroke_var = float(np.std(stroke_pixels)) / (np.mean(stroke_pixels) + 1e-6)

    density = float(np.sum(roi > 0)) / (roi.size + 1e-6)

    return {"stroke_width_variance": stroke_var, "density": density}


def _classification_score(confidence: float, word_metrics: dict, line_metrics: dict) -> float:
    """
    Compute a 0-1 score where higher = more likely typed.

    Weights:
    - Tesseract confidence is the strongest signal
    - Stroke regularity and line regularity are secondary
    """
    # Normalize confidence to 0-1 (Tesseract returns -1 to 100)
    conf_score = max(0, min(confidence, 100)) / 100.0

    # Stroke width variance: lower = more typed
    swv = word_metrics.get("stroke_width_variance", 0)
    stroke_score = max(0, 1.0 - swv)

    # Line regularity: lower variance = more typed
    height_score = max(0, 1.0 - line_metrics.get("height_variance", 0) * 2)
    baseline_score = max(0, 1.0 - line_metrics.get("baseline_deviation", 0) * 2)

    # Weighted combination
    score = (
        0.55 * conf_score
        + 0.20 * stroke_score
        + 0.13 * height_score
        + 0.12 * baseline_score
    )

    return min(1.0, max(0.0, score))

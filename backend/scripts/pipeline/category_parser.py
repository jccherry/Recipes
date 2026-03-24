"""Extract category/section structure from the cookbook."""

import re


# Category patterns must match the ENTIRE line (not substrings in sentences)
# These match typical section headers in family cookbooks
CATEGORY_PATTERNS = [
    r"^appetizers?$",
    r"^hors d'oeuvres$",
    r"^soups?$",
    r"^soups?\s*(?:&|and)\s*stews?$",
    r"^salads?$",
    r"^breads?$",
    r"^pastas?\s*(?:&|and|,)\s*soups?$",
    r"^pastas?$",
    r"^main\s*(?:dishes?|courses?)$",
    r"^entrees?$",
    r"^meats?$",
    r"^casseroles?$",
    r"^vegetables?$",
    r"^sides?\s*dishes?$",
    r"^fish$",
    r"^seafood$",
    r"^poultry$",
    r"^sauces?\s*(?:&|and)\s*gravies?$",
    r"^desserts?$",
    r"^cakes?\s*(?:&|and)\s*cookies?$",
    r"^cookies?$",
    r"^pies?$",
    r"^beverages?$",
    r"^candy$",
    r"^candies$",
    r"^miscellaneous$",
    r"^this\s*(?:&|and)\s*that$",
    r"^breakfast$",
    r"^sandwiches?$",
]


def detect_categories(page_texts: list[dict]) -> list[dict]:
    """
    Detect category boundaries from page OCR text.

    Only matches short, standalone lines that look like section headers.
    """
    categories = []

    for page_info in page_texts:
        text = page_info["text"]
        page_num = page_info["page_number"]

        lines = text.split("\n")
        for line in lines:
            cleaned = line.strip()
            # Category headers are short standalone lines (typically 1-3 words)
            if not cleaned or len(cleaned) > 35 or len(cleaned) < 3:
                continue
            # Skip lines with digits (likely recipe text, not headers)
            if re.search(r"\d", cleaned):
                continue

            for pattern in CATEGORY_PATTERNS:
                if re.match(pattern, cleaned, re.IGNORECASE):
                    categories.append({
                        "name": _normalize_category_name(cleaned),
                        "start_page": page_num,
                    })
                    break

    # Deduplicate and set end pages
    categories = _deduplicate_categories(categories)
    total_pages = max((p["page_number"] for p in page_texts), default=0)

    for i, cat in enumerate(categories):
        if i + 1 < len(categories):
            cat["end_page"] = categories[i + 1]["start_page"] - 1
        else:
            cat["end_page"] = total_pages

    # If no categories detected, create a single "Recipes" category
    if not categories:
        categories = [{
            "name": "Recipes",
            "start_page": 0,
            "end_page": total_pages,
        }]

    return categories


def _normalize_category_name(text: str) -> str:
    """Clean up a category name."""
    text = re.sub(r"^\d+[\.\)\-\s]+", "", text)
    text = re.sub(r"[:\-]+$", "", text)
    text = text.strip()
    return text.title()


def _deduplicate_categories(categories: list[dict]) -> list[dict]:
    """Remove duplicate category names, keeping first occurrence."""
    seen = set()
    result = []
    for cat in categories:
        key = cat["name"].lower()
        if key not in seen:
            seen.add(key)
            result.append(cat)
    return result

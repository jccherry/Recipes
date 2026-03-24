"""Detect recipe boundaries within pages."""

import re


# Patterns that suggest a recipe title
TITLE_PATTERNS = [
    r"^[A-Z][A-Za-z\s&\'-]{3,50}$",  # Title-cased line
    r"^[A-Z\s&\'-]{4,50}$",  # ALL CAPS line
]

# Patterns that suggest start of ingredients
INGREDIENT_PATTERNS = [
    r"^\d+[\s/½¼¾⅓⅔]+(?:cup|tsp|tbsp|tablespoon|teaspoon|oz|pound|lb|pkg|can|stick|qt|pt|gal)",
    r"^\d+\s+(?:egg|large|small|medium)",
    r"^(?:salt|pepper|sugar|flour|butter|oil|milk|water|cream)\b",
]


def split_recipes(page_texts: list[dict], categories: list[dict]) -> list[dict]:
    """
    Detect recipe boundaries from OCR text.

    Args:
        page_texts: [{"page_number": int, "text": str, "words": list}]
        categories: [{"name": str, "start_page": int, "end_page": int}]

    Returns:
        List of recipe dicts with title, category, page range, and raw content.
    """
    recipes = []

    for cat in categories:
        cat_pages = [
            p for p in page_texts
            if cat["start_page"] <= p["page_number"] <= cat["end_page"]
        ]

        cat_recipes = _find_recipes_in_pages(cat_pages)

        for recipe in cat_recipes:
            recipe["category"] = cat["name"]
            recipes.append(recipe)

    # If no recipes found at all, treat each page as a recipe
    if not recipes:
        for p in page_texts:
            text = p["text"].strip()
            if not text:
                continue
            title = _extract_title(text) or f"Page {p['page_number'] + 1}"
            recipes.append({
                "title": title,
                "category": categories[0]["name"] if categories else "Recipes",
                "pages": [p["page_number"]],
                "raw_text": text,
                "words": p.get("words", []),
            })

    return recipes


def _find_recipes_in_pages(pages: list[dict]) -> list[dict]:
    """Find recipe boundaries within a set of pages."""
    recipes = []
    current_recipe = None

    for page in pages:
        text = page["text"].strip()
        if not text:
            continue

        lines = text.split("\n")
        page_num = page["page_number"]

        # Check if this page starts a new recipe
        potential_titles = _find_potential_titles(lines)

        if potential_titles:
            for title_info in potential_titles:
                # Save previous recipe
                if current_recipe:
                    recipes.append(current_recipe)

                # Start new recipe
                current_recipe = {
                    "title": title_info["title"],
                    "pages": [page_num],
                    "raw_text": text,
                    "words": page.get("words", []),
                }
        elif current_recipe:
            # Continue current recipe onto this page
            current_recipe["pages"].append(page_num)
            current_recipe["raw_text"] += "\n" + text
            current_recipe["words"].extend(page.get("words", []))
        else:
            # First page with no clear title
            title = _extract_title(text) or f"Page {page_num + 1}"
            current_recipe = {
                "title": title,
                "pages": [page_num],
                "raw_text": text,
                "words": page.get("words", []),
            }

    if current_recipe:
        recipes.append(current_recipe)

    return recipes


def _find_potential_titles(lines: list[str]) -> list[dict]:
    """Find lines that look like recipe titles."""
    titles = []

    for i, line in enumerate(lines[:10]):  # Only check first 10 lines
        cleaned = line.strip()
        if not cleaned or len(cleaned) < 3:
            continue

        for pattern in TITLE_PATTERNS:
            if re.match(pattern, cleaned):
                # Additional check: titles are usually followed by ingredients or blank lines
                if _looks_like_title_context(lines, i):
                    titles.append({"title": _clean_title(cleaned), "line_index": i})
                    break

    return titles


def _looks_like_title_context(lines: list[str], title_idx: int) -> bool:
    """Check if surrounding lines support this being a recipe title."""
    # Look at next few non-empty lines for ingredient patterns
    for j in range(title_idx + 1, min(title_idx + 8, len(lines))):
        line = lines[j].strip()
        if not line:
            continue
        for pattern in INGREDIENT_PATTERNS:
            if re.search(pattern, line, re.IGNORECASE):
                return True

    return True  # Be permissive - better to have too many recipes than too few


def _extract_title(text: str) -> str | None:
    """Try to extract a title from the first few lines of text."""
    lines = text.split("\n")
    for line in lines[:5]:
        cleaned = line.strip()
        if cleaned and 3 < len(cleaned) < 60:
            return _clean_title(cleaned)
    return None


def _clean_title(title: str) -> str:
    """Normalize a recipe title."""
    # Remove leading numbers/bullets
    title = re.sub(r"^[\d\.\)\-\*]+\s*", "", title)
    # Remove trailing punctuation
    title = re.sub(r"[:\-,]+$", "", title)
    title = title.strip()
    # Title case if all caps
    if title == title.upper() and len(title) > 3:
        title = title.title()
    return title

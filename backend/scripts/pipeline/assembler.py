"""Assemble extracted data into SQLite database."""

import json
import os
import sqlite3
from slugify import slugify


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    sort_order INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    sort_order INTEGER NOT NULL DEFAULT 0,
    content_json TEXT NOT NULL,
    plain_text_all TEXT NOT NULL,
    plain_text_typed TEXT NOT NULL,
    plain_text_handwritten TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recipe_pages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id INTEGER NOT NULL REFERENCES recipes(id),
    pdf_page_number INTEGER NOT NULL,
    page_image_path TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    UNIQUE(recipe_id, pdf_page_number)
);

CREATE VIRTUAL TABLE IF NOT EXISTS recipes_fts USING fts5(
    title, plain_text_all,
    content='recipes', content_rowid='id',
    tokenize='porter unicode61'
);

CREATE TRIGGER IF NOT EXISTS recipes_ai AFTER INSERT ON recipes BEGIN
    INSERT INTO recipes_fts(rowid, title, plain_text_all)
    VALUES (new.id, new.title, new.plain_text_all);
END;

CREATE TRIGGER IF NOT EXISTS recipes_ad AFTER DELETE ON recipes BEGIN
    INSERT INTO recipes_fts(recipes_fts, rowid, title, plain_text_all)
    VALUES ('delete', old.id, old.title, old.plain_text_all);
END;

CREATE TRIGGER IF NOT EXISTS recipes_au AFTER UPDATE ON recipes BEGIN
    INSERT INTO recipes_fts(recipes_fts, rowid, title, plain_text_all)
    VALUES ('delete', old.id, old.title, old.plain_text_all);
    INSERT INTO recipes_fts(rowid, title, plain_text_all)
    VALUES (new.id, new.title, new.plain_text_all);
END;
"""


def assemble(
    categories: list[dict],
    recipes: list[dict],
    db_path: str,
    static_dir: str,
) -> None:
    """
    Build the SQLite database from parsed data.

    Args:
        categories: [{"name": str, "start_page": int, "end_page": int}]
        recipes: [{"title": str, "category": str, "pages": [int], "words": [...], "raw_text": str}]
        db_path: path to write recipes.db
        static_dir: path to static/pdf_pages
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    # Remove existing DB
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)

    # Insert categories
    cat_id_map = {}
    cat_slug_set = set()
    for i, cat in enumerate(categories):
        slug = _unique_slug(cat["name"], cat_slug_set)
        cat_slug_set.add(slug)
        cursor = conn.execute(
            "INSERT INTO categories (name, slug, sort_order) VALUES (?, ?, ?)",
            (cat["name"], slug, i),
        )
        cat_id_map[cat["name"]] = {"id": cursor.lastrowid, "slug": slug}

    # Insert recipes
    slug_set = set()
    for i, recipe in enumerate(recipes):
        cat_name = recipe["category"]
        cat_info = cat_id_map.get(cat_name)
        if not cat_info:
            # Fallback to first category
            cat_info = next(iter(cat_id_map.values()))

        slug = _unique_slug(recipe["title"], slug_set)
        slug_set.add(slug)

        # Build content_json from words
        content_json = _build_content_json(recipe)
        plain_typed, plain_handwritten = _extract_plain_texts(recipe)
        plain_all = recipe.get("raw_text", "")

        cursor = conn.execute(
            """INSERT INTO recipes
               (title, slug, category_id, sort_order, content_json,
                plain_text_all, plain_text_typed, plain_text_handwritten)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                recipe["title"],
                slug,
                cat_info["id"],
                i,
                json.dumps(content_json),
                plain_all,
                plain_typed,
                plain_handwritten,
            ),
        )
        recipe_id = cursor.lastrowid

        # Insert pages
        for j, page_num in enumerate(recipe.get("pages", [])):
            image_path = f"page_{page_num:03d}.png"
            conn.execute(
                """INSERT OR IGNORE INTO recipe_pages
                   (recipe_id, pdf_page_number, page_image_path, sort_order)
                   VALUES (?, ?, ?, ?)""",
                (recipe_id, page_num, image_path, j),
            )

    conn.commit()
    conn.close()
    print(f"Database created: {db_path}")
    print(f"  {len(categories)} categories, {len(recipes)} recipes")


def _build_content_json(recipe: dict) -> dict:
    """Build structured content JSON from recipe words."""
    words = recipe.get("words", [])
    if not words:
        # Fallback: treat raw text as a single typed section
        return {
            "sections": [{
                "type": "body",
                "segments": [{"type": "typed", "text": recipe.get("raw_text", "")}],
            }]
        }

    # Group words into lines, preserving classification
    lines = _group_words_into_lines(words)

    # Build segments from lines
    segments = []
    for line in lines:
        line_segments = _build_line_segments(line)
        segments.extend(line_segments)
        segments.append({"type": "typed", "text": "\n"})

    # Wrap in a single body section (recipe splitting into
    # ingredients/directions requires more sophisticated parsing)
    return {"sections": [{"type": "body", "segments": segments}]}


def _group_words_into_lines(words: list[dict]) -> list[list[dict]]:
    """Group words into lines by their line_num."""
    lines: dict[tuple, list[dict]] = {}
    for w in words:
        key = (w.get("block_num", 0), w.get("par_num", 0), w.get("line_num", 0))
        lines.setdefault(key, []).append(w)

    # Sort lines by position
    sorted_keys = sorted(lines.keys())
    return [sorted(lines[k], key=lambda w: w.get("left", 0)) for k in sorted_keys]


def _build_line_segments(line_words: list[dict]) -> list[dict]:
    """Build text segments from a line of words, grouping consecutive same-type words."""
    if not line_words:
        return []

    segments = []
    current_type = line_words[0].get("classification", "typed")
    current_text_parts = [line_words[0]["text"]]

    for w in line_words[1:]:
        w_type = w.get("classification", "typed")
        if w_type == current_type:
            current_text_parts.append(w["text"])
        else:
            segments.append({
                "type": current_type,
                "text": " ".join(current_text_parts),
            })
            current_type = w_type
            current_text_parts = [w["text"]]

    segments.append({
        "type": current_type,
        "text": " ".join(current_text_parts),
    })

    return segments


def _extract_plain_texts(recipe: dict) -> tuple[str, str]:
    """Extract plain typed and handwritten text from words."""
    words = recipe.get("words", [])
    typed_parts = []
    handwritten_parts = []

    for w in words:
        if w.get("classification") == "handwritten":
            handwritten_parts.append(w["text"])
        else:
            typed_parts.append(w["text"])

    return " ".join(typed_parts), " ".join(handwritten_parts)


def _unique_slug(name: str, existing) -> str:
    """Generate a unique slug."""
    base = slugify(name) or "item"
    slug = base
    counter = 1
    existing_set = set(existing) if not isinstance(existing, set) else existing
    while slug in existing_set:
        slug = f"{base}-{counter}"
        counter += 1
    return slug

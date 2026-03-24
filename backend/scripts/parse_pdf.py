#!/usr/bin/env python3
"""CLI entry point for the PDF processing pipeline."""

import argparse
import os
import sys

# Add parent dir to path so we can import pipeline modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.pipeline.page_extractor import extract_pages
from scripts.pipeline.ocr_engine import ocr_page, ocr_page_full_text
from scripts.pipeline.handwriting_detector import analyze_page
from scripts.pipeline.category_parser import detect_categories
from scripts.pipeline.recipe_splitter import split_recipes
from scripts.pipeline.assembler import assemble


def main():
    parser = argparse.ArgumentParser(description="Parse cookbook PDF into recipe database")
    parser.add_argument("pdf_path", help="Path to the cookbook PDF")
    parser.add_argument("--output-dir", default="data", help="Output directory for database")
    parser.add_argument(
        "--static-dir",
        default="app/static/pdf_pages",
        help="Output directory for page images and PDFs",
    )
    parser.add_argument("--dpi", type=int, default=300, help="DPI for page rendering")
    args = parser.parse_args()

    pdf_path = args.pdf_path
    if not os.path.isfile(pdf_path):
        print(f"Error: PDF not found: {pdf_path}")
        sys.exit(1)

    db_path = os.path.join(args.output_dir, "recipes.db")

    # Stage 1: Extract pages
    print("Stage 1: Extracting pages...")
    pages = extract_pages(pdf_path, args.static_dir, dpi=args.dpi)
    print(f"  Extracted {len(pages)} pages")

    # Stage 2: OCR all pages
    print("Stage 2: Running OCR...")
    page_texts = []
    for page in pages:
        print(f"  OCR page {page['page_number'] + 1}/{len(pages)}...")
        words = ocr_page(page["image_path"])
        full_text = ocr_page_full_text(page["image_path"])
        page_texts.append({
            "page_number": page["page_number"],
            "text": full_text,
            "words": words,
            "image_path": page["image_path"],
        })

    # Stage 3: Detect handwriting
    print("Stage 3: Detecting handwritten annotations...")
    for pt in page_texts:
        if pt["words"]:
            pt["words"] = analyze_page(pt["image_path"], pt["words"])

    # Stage 4: Detect categories
    print("Stage 4: Parsing categories...")
    categories = detect_categories(page_texts)
    print(f"  Found {len(categories)} categories: {[c['name'] for c in categories]}")

    # Stage 5: Split recipes
    print("Stage 5: Splitting recipes...")
    recipes = split_recipes(page_texts, categories)
    print(f"  Found {len(recipes)} recipes")

    # Stage 6: Assemble database
    print("Stage 6: Assembling database...")
    assemble(categories, recipes, db_path, args.static_dir)

    print("\nPipeline complete!")
    print(f"  Database: {db_path}")
    print(f"  Static files: {args.static_dir}")


if __name__ == "__main__":
    main()

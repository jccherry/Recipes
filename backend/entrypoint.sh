#!/bin/bash
set -e

if [ ! -f "/app/data/recipes.db" ]; then
    echo "No database found. Running PDF pipeline..."
    python scripts/parse_pdf.py "/app/cookbook.pdf" --output-dir /app/data --static-dir /app/app/static/pdf_pages
fi

exec flask --app app run --host 0.0.0.0 --port 5000 --debug

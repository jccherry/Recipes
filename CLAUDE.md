# Grandma Elda's Recipe Book Website

## Project Overview
A website that parses a scanned family cookbook PDF, extracts recipes via OCR, detects handwritten annotations, and serves them through a searchable web interface.

## Architecture
- **Frontend**: React + TypeScript + Vite + TanStack Router + TanStack Query + Fluent UI v9
- **Backend**: Flask (Python) REST API
- **Database**: SQLite with FTS5 full-text search
- **PDF Pipeline**: PyMuPDF + Tesseract + OpenCV

## Development
```bash
docker compose -f docker-compose.dev.yml up --build
```
- Frontend: http://localhost:5173
- Backend API: http://localhost:5000/api

## Re-run PDF pipeline
```bash
docker compose -f docker-compose.dev.yml exec backend python scripts/parse_pdf.py /app/cookbook.pdf
```

## Key Conventions
- Backend uses raw sqlite3 (no ORM), read-only mode for API queries
- Handwritten notes styled via CSS custom properties (--handwritten-*)
- Fluent UI v9 components with custom warm/nostalgic theme tokens
- All API routes prefixed with /api

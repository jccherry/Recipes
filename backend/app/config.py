import os


class Config:
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "data/recipes.db")
    ORIGINAL_PDF_PATH = os.environ.get("ORIGINAL_PDF_PATH", "cookbook.pdf")
    STATIC_PDF_PAGES_DIR = os.environ.get("STATIC_PDF_PAGES_DIR", "app/static/pdf_pages")
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173")

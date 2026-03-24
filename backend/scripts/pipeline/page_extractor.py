"""Extract individual pages from PDF as images and single-page PDFs."""

import os
import fitz  # PyMuPDF


def extract_pages(pdf_path: str, static_dir: str, dpi: int = 300) -> list[dict]:
    """
    Split PDF into per-page PNGs and per-page PDFs.

    Returns list of dicts: [{"page_number": 0, "image_path": "...", "pdf_path": "..."}]
    """
    os.makedirs(static_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    pages = []

    for page_num in range(len(doc)):
        page = doc[page_num]

        # Render page as PNG
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        image_path = os.path.join(static_dir, f"page_{page_num:03d}.png")
        pix.save(image_path)

        # Extract single-page PDF
        single_pdf = fitz.open()
        single_pdf.insert_pdf(doc, from_page=page_num, to_page=page_num)
        pdf_page_path = os.path.join(static_dir, f"page_{page_num:03d}.pdf")
        single_pdf.save(pdf_page_path)
        single_pdf.close()

        pages.append({
            "page_number": page_num,
            "image_path": image_path,
            "pdf_path": pdf_page_path,
        })
        print(f"  Extracted page {page_num + 1}/{len(doc)}")

    doc.close()
    return pages

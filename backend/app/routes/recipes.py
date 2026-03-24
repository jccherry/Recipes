import json
import io
import os

import fitz
from flask import Blueprint, jsonify, abort, request, current_app, send_file
from ..database import get_db

bp = Blueprint("recipes", __name__, url_prefix="/api")


@bp.route("/recipes")
def list_recipes():
    db = get_db()
    category = request.args.get("category")
    if category:
        rows = db.execute(
            """SELECT r.id, r.title, r.slug, r.sort_order, c.name as category_name, c.slug as category_slug
               FROM recipes r JOIN categories c ON r.category_id = c.id
               WHERE c.slug = ? ORDER BY r.sort_order""",
            (category,),
        ).fetchall()
    else:
        rows = db.execute(
            """SELECT r.id, r.title, r.slug, r.sort_order, c.name as category_name, c.slug as category_slug
               FROM recipes r JOIN categories c ON r.category_id = c.id
               ORDER BY c.sort_order, r.sort_order"""
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route("/recipes/<slug>")
def get_recipe(slug):
    db = get_db()
    row = db.execute(
        """SELECT r.*, c.name as category_name, c.slug as category_slug
           FROM recipes r JOIN categories c ON r.category_id = c.id
           WHERE r.slug = ?""",
        (slug,),
    ).fetchone()
    if not row:
        abort(404)
    recipe = dict(row)
    recipe["content_json"] = json.loads(recipe["content_json"])

    pages = db.execute(
        "SELECT * FROM recipe_pages WHERE recipe_id = ? ORDER BY sort_order",
        (recipe["id"],),
    ).fetchall()
    recipe["pages"] = [dict(p) for p in pages]

    # prev/next
    siblings = db.execute(
        """SELECT slug, title FROM recipes WHERE category_id = ?
           ORDER BY sort_order""",
        (recipe["category_id"],),
    ).fetchall()
    siblings = [dict(s) for s in siblings]
    idx = next((i for i, s in enumerate(siblings) if s["slug"] == slug), -1)
    recipe["prev"] = siblings[idx - 1] if idx > 0 else None
    recipe["next"] = siblings[idx + 1] if idx < len(siblings) - 1 else None

    return jsonify(recipe)


@bp.route("/recipes/<slug>/pdf")
def recipe_pdf(slug):
    db = get_db()
    row = db.execute("SELECT id FROM recipes WHERE slug = ?", (slug,)).fetchone()
    if not row:
        abort(404)
    pages = db.execute(
        "SELECT pdf_page_number FROM recipe_pages WHERE recipe_id = ? ORDER BY sort_order",
        (row["id"],),
    ).fetchall()
    if not pages:
        abort(404)

    src_pdf = current_app.config["ORIGINAL_PDF_PATH"]
    doc = fitz.open(src_pdf)
    out = fitz.open()
    for p in pages:
        out.insert_pdf(doc, from_page=p["pdf_page_number"], to_page=p["pdf_page_number"])

    buf = io.BytesIO()
    out.save(buf)
    buf.seek(0)
    out.close()
    doc.close()
    return send_file(buf, as_attachment=True, download_name=f"{slug}.pdf", mimetype="application/pdf")

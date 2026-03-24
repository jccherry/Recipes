from flask import Blueprint, jsonify, abort
from ..database import get_db

bp = Blueprint("categories", __name__, url_prefix="/api")


@bp.route("/categories")
def list_categories():
    db = get_db()
    rows = db.execute(
        """SELECT c.*, COUNT(r.id) as recipe_count
           FROM categories c LEFT JOIN recipes r ON r.category_id = c.id
           GROUP BY c.id ORDER BY c.sort_order"""
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route("/categories/<slug>")
def get_category(slug):
    db = get_db()
    cat = db.execute("SELECT * FROM categories WHERE slug = ?", (slug,)).fetchone()
    if not cat:
        abort(404)
    cat = dict(cat)
    recipes = db.execute(
        """SELECT id, title, slug, sort_order FROM recipes
           WHERE category_id = ? ORDER BY sort_order""",
        (cat["id"],),
    ).fetchall()
    cat["recipes"] = [dict(r) for r in recipes]
    return jsonify(cat)

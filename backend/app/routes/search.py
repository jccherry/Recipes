from flask import Blueprint, jsonify, request
from ..database import get_db

bp = Blueprint("search", __name__, url_prefix="/api")


@bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])
    db = get_db()
    rows = db.execute(
        """SELECT r.id, r.title, r.slug, c.name as category_name, c.slug as category_slug,
                  snippet(recipes_fts, 1, '<mark>', '</mark>', '...', 40) as snippet
           FROM recipes_fts
           JOIN recipes r ON r.id = recipes_fts.rowid
           JOIN categories c ON r.category_id = c.id
           WHERE recipes_fts MATCH ?
           ORDER BY rank LIMIT 50""",
        (q,),
    ).fetchall()
    return jsonify([dict(r) for r in rows])

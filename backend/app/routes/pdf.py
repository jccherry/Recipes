import os
from flask import Blueprint, send_file, current_app, abort

bp = Blueprint("pdf", __name__, url_prefix="/api/pdf")


@bp.route("/page/<int:page_num>/image")
def page_image(page_num):
    path = os.path.join(
        current_app.config["STATIC_PDF_PAGES_DIR"], f"page_{page_num:03d}.png"
    )
    if not os.path.isfile(path):
        abort(404)
    return send_file(path, mimetype="image/png")


@bp.route("/page/<int:page_num>/download")
def page_download(page_num):
    path = os.path.join(
        current_app.config["STATIC_PDF_PAGES_DIR"], f"page_{page_num:03d}.pdf"
    )
    if not os.path.isfile(path):
        abort(404)
    return send_file(path, as_attachment=True, download_name=f"page_{page_num}.pdf")


@bp.route("/full/download")
def full_download():
    path = current_app.config["ORIGINAL_PDF_PATH"]
    if not os.path.isfile(path):
        abort(404)
    return send_file(
        path, as_attachment=True, download_name="Grandma Eldas Recipes.pdf"
    )

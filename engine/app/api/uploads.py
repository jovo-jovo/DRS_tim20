from flask import Blueprint, current_app, send_from_directory

uploads_bp = Blueprint("uploads", __name__)


@uploads_bp.get("/uploads/<path:filename>")
def get_upload(filename):
    """Servira sačuvane slike. send_from_directory ne pušta putanje van foldera
    (npr. ../config.py), za njih vraća 404."""
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)

from flask import jsonify

from app.extensions import db
from app.models import User


def register_jwt_callbacks(jwt):
    """Povezuje Flask-JWT-Extended sa našom bazom i formatom grešaka."""

    @jwt.user_lookup_loader
    def load_user(jwt_header, jwt_data):
        # Za svaki zaštićeni zahtjev učitava korisnika iz tokena ("sub" = id).
        # Dostupan je kao `current_user` iz flask_jwt_extended.
        return db.session.get(User, int(jwt_data["sub"]))

    @jwt.user_lookup_error_loader
    def user_not_found(jwt_header, jwt_data):
        # Token je ispravan, ali nalog je u međuvremenu obrisan.
        return jsonify({"error": "Korisnik više ne postoji"}), 401

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"error": "Potrebna je prijava"}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"error": "Neispravan token"}), 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_data):
        return jsonify({"error": "Sesija je istekla, prijavite se ponovo"}), 401

    @jwt.revoked_token_loader
    def revoked_token(jwt_header, jwt_data):
        return jsonify({"error": "Token više ne važi, prijavite se ponovo"}), 401

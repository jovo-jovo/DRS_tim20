from flask import jsonify

from app.extensions import db, redis_client
from app.models import User


def is_token_revoked(jti):
    """Da li je token odjavljen (jti je jedinstveni id tokena, upisan pri odjavi)."""
    return redis_client.exists(f"jwt_block:{jti}") > 0


def register_jwt_callbacks(jwt):
    """Povezuje Flask-JWT-Extended sa našom bazom, crnom listom i formatom grešaka."""

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_data):
        # Za svaki zaštićeni zahtjev: odjavljen token se odbija sa 401 (revoked_token ispod)
        return is_token_revoked(jwt_data["jti"])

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

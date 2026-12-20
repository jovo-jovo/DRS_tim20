from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User
from app.models.user import ROLE_FISHER
from app.utils.validators import validate_registration

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/register")
def register():
    # Ako tijelo nije JSON, Flask sam vraća 415 (vidi utils/errors.py)
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Neispravan zahtjev"}), 400

    clean, errors = validate_registration(data)
    if errors:
        return jsonify({"error": "Neispravni podaci", "fields": errors}), 400

    if User.query.filter_by(email=clean["email"]).first() is not None:
        return jsonify({"error": "Nalog sa ovim mejlom već postoji"}), 409

    password = clean.pop("password")
    # Uloga se uvijek postavlja ovdje; ako klijent pošalje "role", ignoriše se
    user = User(**clean, role=ROLE_FISHER)
    user.set_password(password)  # u bazu ide samo heš
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        # Dva istovremena zahtjeva sa istim mejlom: unique indeks u bazi pusti samo jedan
        db.session.rollback()
        return jsonify({"error": "Nalog sa ovim mejlom već postoji"}), 409

    # Registracija ne prijavljuje korisnika; klijent ga vodi na login
    return jsonify(user.to_dict()), 201

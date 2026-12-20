import math
import time

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, current_user, get_jwt, jwt_required
from sqlalchemy.exc import IntegrityError

from app.extensions import db, redis_client
from app.models import User
from app.models.user import ROLE_FISHER
from app.utils.validators import validate_registration

auth_bp = Blueprint("auth", __name__)

# Blokada prijave: posle 3 neuspjeha u 15 minuta, mejl je blokiran 15 minuta
MAX_LOGIN_ATTEMPTS = 3
LOGIN_BLOCK_SECONDS = 15 * 60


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


@auth_bp.post("/auth/login")
def login():
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Neispravan zahtjev"}), 400

    email = data.get("email")
    password = data.get("password")
    # Nedostaje mejl ili lozinka: greška forme, ne broji se kao pokušaj prijave
    if not isinstance(email, str) or not email.strip() or not isinstance(password, str) or not password:
        return jsonify({"error": "Unesite mejl i lozinku"}), 400
    email = email.strip().lower()  # isti oblik kao pri registraciji

    fail_key = f"login_fail:{email}"
    block_key = f"login_block:{email}"

    # 1. Ako je mejl blokiran, ne provjeravamo ni lozinku
    block_seconds_left = redis_client.ttl(block_key)  # -2 ako ključ ne postoji
    if block_seconds_left > 0:
        return blocked_response(block_seconds_left)

    # 2. Pogrešan mejl ili lozinka: isti odgovor za oba, da se ne otkrije koji mejl postoji
    user = User.query.filter_by(email=email).first()
    if user is None or not user.check_password(password):
        # Brojač se pravi sa TTL-om samo ako ne postoji (nx=True), pa ga incr uveća.
        # Tako brojač uvijek ima rok i sam nestane 15 min posle prvog neuspjeha.
        redis_client.set(fail_key, 0, ex=LOGIN_BLOCK_SECONDS, nx=True)
        attempts = redis_client.incr(fail_key)

        if attempts >= MAX_LOGIN_ATTEMPTS:
            redis_client.set(block_key, "1", ex=LOGIN_BLOCK_SECONDS)
            redis_client.delete(fail_key)
            return blocked_response(LOGIN_BLOCK_SECONDS)

        return jsonify({
            "error": "Pogrešan mejl ili lozinka",
            "attempts_left": MAX_LOGIN_ATTEMPTS - attempts,
        }), 401

    # 3. Uspješna prijava: brojač neuspjeha se briše
    redis_client.delete(fail_key)
    # identity mora biti string; uloga u tokenu služi samo klijentu za prikaz
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": user.to_dict()}), 200


@auth_bp.post("/auth/logout")
@jwt_required()
def logout():
    # JWT se ne može "poništiti" na serveru, pa ga stavljamo na crnu listu u Redisu.
    # Ključ traje tačno koliko i token: posle toga token je ionako istekao.
    jwt_data = get_jwt()
    seconds_left = jwt_data["exp"] - int(time.time())
    if seconds_left > 0:
        redis_client.set(f"jwt_block:{jwt_data['jti']}", "1", ex=seconds_left)
    return jsonify({"message": "Odjavljeni ste"}), 200


@auth_bp.get("/auth/me")
@jwt_required()
def me():
    # current_user je učitan iz baze na osnovu tokena (vidi utils/jwt_callbacks.py)
    return jsonify(current_user.to_dict()), 200


def blocked_response(seconds_left):
    """423 Locked sa preostalim vremenom blokade (retry_after u sekundama)."""
    minutes = math.ceil(seconds_left / 60)
    return jsonify({
        "error": f"Previše neuspješnih pokušaja. Pokušajte ponovo za {minutes} min.",
        "retry_after": seconds_left,
    }), 423

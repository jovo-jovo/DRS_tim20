from functools import wraps

from flask import jsonify
from flask_jwt_extended import current_user, verify_jwt_in_request


def role_required(*roles):
    """Pušta samo prijavljenog korisnika koji ima jednu od navedenih uloga.

    Primjer:
        @bp.post("/locations")
        @role_required(ROLE_AUTHOR)
        def create_location(): ...

    Bez tokena ili sa neispravnim tokenom: 401 (vidi jwt_callbacks.py).
    Pogrešna uloga: 403.
    """

    def decorator(fn):
        @wraps(fn)  # čuva ime funkcije, Flask ga koristi kao ime rute
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            # Uloga se čita iz baze (current_user), ne iz tokena: ako admin
            # promijeni ulogu dok token još važi, važi nova uloga.
            if current_user.role not in roles:
                return jsonify({"error": "Nemate dozvolu za ovu akciju"}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator

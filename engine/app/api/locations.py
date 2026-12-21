from flask import Blueprint, jsonify, request
from flask_jwt_extended import current_user, get_current_user, jwt_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Favorite, Follow, Location, Rating
from app.models.user import ROLE_AUTHOR
from app.services.cache import cache_delete
from app.services.storage import ImageError, save_image
from app.utils.decorators import role_required
from app.utils.location_validators import validate_location

locations_bp = Blueprint("locations", __name__)

# Keševi u koje ulaze podaci o lokacijama; brišu se pri svakoj promeni lokacije
AFFECTED_CACHES = ("cache:locations:popular", "cache:authors:top")


@locations_bp.get("/locations")
def list_locations():
    """Sve lokacije, najnovije prve, sa prosečnom ocenom i brojem ocena."""
    stats = rating_stats_subquery()
    rows = (
        db.session.query(Location, stats.c.average, stats.c.count)
        .outerjoin(stats, stats.c.location_id == Location.id)
        # Autor se učitava u istom upitu, a ne posebnim upitom za svaku lokaciju
        .options(joinedload(Location.author))
        .order_by(Location.created_at.desc(), Location.id.desc())
        .all()
    )
    return jsonify([
        location.to_dict(round_rating(average), count or 0)
        for location, average, count in rows
    ]), 200


@locations_bp.get("/locations/<int:location_id>")
@jwt_required(optional=True)
def get_location(location_id):
    """Detalj lokacije. Prijavljenom korisniku još i njegova ocena, omiljena i praćenje."""
    location = db.get_or_404(Location, location_id)
    result = location_response(location)

    # current_user je proxy (nikad None), pa se za opcioni token koristi get_current_user()
    user = get_current_user()
    if user is not None:
        result["my_rating"] = db.session.scalar(
            db.select(Rating.value).filter_by(user_id=user.id, location_id=location.id)
        )
        result["is_favorite"] = db.session.get(Favorite, (user.id, location.id)) is not None
        result["is_following"] = db.session.get(Follow, (user.id, location.id)) is not None

    return jsonify(result), 200


@locations_bp.post("/locations")
@role_required(ROLE_AUTHOR)
def create_location():
    """Novu lokaciju objavljuje samo korisnik sa ulogom autor; slika ide posebnim zahtjevom."""
    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Neispravan zahtjev"}), 400

    clean, errors = validate_location(data)
    if errors:
        return jsonify({"error": "Neispravni podaci", "fields": errors}), 400

    # Autor je uvek prijavljeni korisnik; author_id iz tela se ignoriše
    location = Location(**clean, author_id=current_user.id)
    db.session.add(location)
    db.session.commit()
    cache_delete(*AFFECTED_CACHES)

    return jsonify(location_response(location)), 201


@locations_bp.put("/locations/<int:location_id>")
@jwt_required()
def update_location(location_id):
    """Izmena: šalju se sva polja, kao pri kreiranju. Sme samo autor te lokacije."""
    location = db.get_or_404(Location, location_id)
    if location.author_id != current_user.id:
        return forbidden()

    data = request.get_json()
    if not isinstance(data, dict):
        return jsonify({"error": "Neispravan zahtjev"}), 400

    clean, errors = validate_location(data)
    if errors:
        return jsonify({"error": "Neispravni podaci", "fields": errors}), 400

    for field, value in clean.items():
        setattr(location, field, value)
    db.session.commit()
    cache_delete(*AFFECTED_CACHES)

    return jsonify(location_response(location)), 200


@locations_bp.delete("/locations/<int:location_id>")
@jwt_required()
def delete_location(location_id):
    """Brisanje: sme samo autor. Ocene, komentari, ulovi... se brišu kaskadno u bazi."""
    location = db.get_or_404(Location, location_id)
    if location.author_id != current_user.id:
        return forbidden()

    db.session.delete(location)
    db.session.commit()
    cache_delete(*AFFECTED_CACHES)

    return jsonify({"message": "Lokacija je obrisana"}), 200


@locations_bp.post("/locations/<int:location_id>/image")
@jwt_required()
def upload_location_image(location_id):
    """Slika lokacije (multipart, polje "image"). Nova slika zamenjuje staru."""
    location = db.get_or_404(Location, location_id)
    if location.author_id != current_user.id:
        return forbidden()

    try:
        location.image_url = save_image(request.files.get("image"))
    except ImageError as e:
        return jsonify({"error": str(e)}), 400
    db.session.commit()
    cache_delete(*AFFECTED_CACHES)

    return jsonify(location_response(location)), 200


def rating_stats_subquery():
    """Prosek i broj ocena po lokaciji, kao podupit za spajanje sa lokacijama."""
    return (
        db.session.query(
            Rating.location_id.label("location_id"),
            func.avg(Rating.value).label("average"),
            func.count(Rating.id).label("count"),
        )
        .group_by(Rating.location_id)
        .subquery()
    )


def location_response(location):
    """Location za odgovor, sa ocenama jedne lokacije."""
    average, count = db.session.execute(
        db.select(func.avg(Rating.value), func.count(Rating.id)).filter_by(location_id=location.id)
    ).one()
    return location.to_dict(round_rating(average), count)


def round_rating(average):
    """Prosek na jednu decimalu (npr. 4.3), ili None ako lokacija nema ocena."""
    return round(float(average), 1) if average is not None else None


def forbidden():
    return jsonify({"error": "Samo autor lokacije može da je menja ili briše"}), 403

from flask import Blueprint, jsonify
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db, redis_client

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    """Provjerava da li engine vidi bazu i Redis."""
    result = {"status": "ok", "db": "ok", "redis": "ok"}

    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        result["db"] = "error"

    try:
        redis_client.ping()
    except RedisError:
        result["redis"] = "error"

    if result["db"] == "error" or result["redis"] == "error":
        result["status"] = "error"
        result["error"] = "Baza ili Redis nije dostupan"
        return jsonify(result), 503

    return jsonify(result), 200

import json
import logging

from redis.exceptions import RedisError

from app.extensions import redis_client

logger = logging.getLogger(__name__)

# Keš samo ubrzava odgovor. Ako Redis ne radi, funkcije se ponašaju kao da
# keša nema, pa zahtjev svejedno uspije (podaci se čitaju iz baze).
# Ključevi i TTL-ovi se uzimaju iz docs/API.md.


def cache_get(key):
    """Vraća sačuvanu vrijednost (dict, list...) ili None ako je nema ili je istekla."""
    try:
        value = redis_client.get(key)
    except RedisError:
        logger.warning("Redis nije dostupan, čitam bez keša: %s", key)
        return None
    return json.loads(value) if value is not None else None


def cache_set(key, value, ttl_seconds):
    """Čuva vrijednost kao JSON. TTL je obavezan, da keš sam istekne.

    value mora moći u JSON (npr. lista to_dict() rezultata).
    """
    try:
        redis_client.set(key, json.dumps(value), ex=ttl_seconds)
    except RedisError:
        logger.warning("Redis nije dostupan, ne keširam: %s", key)


def cache_delete(*keys):
    """Invalidacija: briše jedan ili više ključeva kad se podaci promijene."""
    try:
        redis_client.delete(*keys)
    except RedisError:
        logger.warning("Redis nije dostupan, ne mogu da obrišem: %s", keys)

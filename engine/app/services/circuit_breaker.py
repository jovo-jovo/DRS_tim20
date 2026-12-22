import logging
import time

from redis.exceptions import RedisError

logger = logging.getLogger(__name__)

# Circuit breaker ("osigurač") za spoljni API.
# Stanje je u Redisu, da ga dele svi procesi servera.
#
# Stanja:
# - zatvoren (closed): pozivi idu normalno, brojimo uzastopne greške;
# - otvoren (open): posle N uzastopnih grešaka API se ne zove X sekundi;
# - polu-otvoren (half_open): X sekundi je prošlo, puštamo JEDAN probni poziv.
#   Uspeh zatvara osigurač, a greška ga ponovo otvara na X sekundi.
#
# U Redisu je hash sa poljima:
# - failures: broj uzastopnih grešaka,
# - opened_until: Unix vreme do kog je osigurač otvoren.

# Ključ sam istekne ako dugo nema poziva, da stare greške ne ostanu zauvek.
STATE_TTL_SECONDS = 60 * 60


class CircuitBreaker:
    def __init__(self, redis, key, failure_threshold, open_seconds, clock=time.time):
        self.redis = redis
        self.key = key
        self.failure_threshold = failure_threshold
        self.open_seconds = open_seconds
        self.clock = clock  # u testovima se zamenjuje lažnim satom

    def _read(self):
        """Vraća (failures, opened_until) iz Redisa."""
        data = self.redis.hgetall(self.key)
        failures = int(data.get("failures", 0))
        opened_until = float(data.get("opened_until", 0))
        return failures, opened_until

    def state(self):
        """Trenutno stanje: "closed", "open" ili "half_open"."""
        failures, opened_until = self._read()
        if opened_until == 0:
            return "closed"
        if self.clock() < opened_until:
            return "open"
        return "half_open"

    def allow_request(self):
        """Da li sme da se pozove API."""
        try:
            current = self.state()
            if current == "closed":
                return True
            if current == "open":
                return False
            # half_open: pomeramo rok unapred, da probu napravi samo jedan
            # zahtev, a ostali čekaju njen ishod
            self.redis.hset(self.key, "opened_until", self.clock() + self.open_seconds)
            return True
        except RedisError:
            # Bez Redisa ne znamo stanje, pa pokušavamo normalno
            logger.warning("Redis nije dostupan, circuit breaker propušta poziv")
            return True

    def record_success(self):
        """Uspešan poziv: brišemo greške i zatvaramo osigurač."""
        try:
            self.redis.delete(self.key)
        except RedisError:
            logger.warning("Redis nije dostupan, ne mogu da upišem uspeh")

    def record_failure(self):
        """Neuspešan poziv: brojimo grešku i otvaramo osigurač ako ih je dosta."""
        try:
            failures = self.redis.hincrby(self.key, "failures", 1)
            if failures >= self.failure_threshold:
                self.redis.hset(self.key, "opened_until", self.clock() + self.open_seconds)
                logger.warning("Circuit breaker %s otvoren na %s s", self.key, self.open_seconds)
            self.redis.expire(self.key, STATE_TTL_SECONDS)
        except RedisError:
            logger.warning("Redis nije dostupan, ne mogu da upišem grešku")

from redis.exceptions import RedisError

from app.services.circuit_breaker import CircuitBreaker


class FakeRedis:
    """Lažni Redis: čuva hash-eve u običnom rečniku (samo komande koje koristimo)."""

    def __init__(self):
        self.data = {}

    def hgetall(self, key):
        return {field: str(value) for field, value in self.data.get(key, {}).items()}

    def hset(self, key, field, value):
        self.data.setdefault(key, {})[field] = value

    def hincrby(self, key, field, amount):
        fields = self.data.setdefault(key, {})
        fields[field] = int(fields.get(field, 0)) + amount
        return fields[field]

    def expire(self, key, seconds):
        pass

    def delete(self, key):
        self.data.pop(key, None)


class BrokenRedis:
    """Redis koji ne radi: svaka komanda baca grešku."""

    def __getattr__(self, name):
        def fail(*args, **kwargs):
            raise RedisError("nema konekcije")
        return fail


class FakeClock:
    """Lažni sat, da testovi ne moraju stvarno da čekaju 60 sekundi."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def make_breaker(redis=None, clock=None):
    return CircuitBreaker(
        redis or FakeRedis(), "cb:test", failure_threshold=3, open_seconds=60,
        clock=clock or FakeClock(),
    )


def test_starts_closed():
    breaker = make_breaker()
    assert breaker.state() == "closed"
    assert breaker.allow_request() is True


def test_two_failures_keep_it_closed():
    breaker = make_breaker()
    breaker.record_failure()
    breaker.record_failure()
    assert breaker.state() == "closed"


def test_opens_after_three_failures():
    breaker = make_breaker()
    for _ in range(3):
        breaker.record_failure()
    assert breaker.state() == "open"
    assert breaker.allow_request() is False


def test_success_resets_failures():
    breaker = make_breaker()
    breaker.record_failure()
    breaker.record_failure()
    breaker.record_success()
    breaker.record_failure()
    assert breaker.state() == "closed"


def test_half_open_after_timeout_allows_one_probe():
    clock = FakeClock()
    breaker = make_breaker(clock=clock)
    for _ in range(3):
        breaker.record_failure()

    clock.now += 61
    assert breaker.state() == "half_open"
    assert breaker.allow_request() is True   # probni poziv
    assert breaker.allow_request() is False  # ostali čekaju ishod probe


def test_successful_probe_closes():
    clock = FakeClock()
    breaker = make_breaker(clock=clock)
    for _ in range(3):
        breaker.record_failure()
    clock.now += 61
    breaker.allow_request()
    breaker.record_success()
    assert breaker.state() == "closed"


def test_failed_probe_opens_again():
    clock = FakeClock()
    breaker = make_breaker(clock=clock)
    for _ in range(3):
        breaker.record_failure()
    clock.now += 61
    breaker.allow_request()
    breaker.record_failure()
    assert breaker.state() == "open"


def test_without_redis_requests_are_allowed():
    breaker = make_breaker(redis=BrokenRedis())
    assert breaker.allow_request() is True
    breaker.record_failure()  # ne sme da baci grešku
    breaker.record_success()

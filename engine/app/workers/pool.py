import logging
from concurrent.futures import ProcessPoolExecutor

from app.config import Config

logger = logging.getLogger(__name__)

# Jedan zajednički pool procesa za cijelu aplikaciju (mejl, PDF, ocjena prognoze).
# Pravi se tek pri prvom zadatku, ne pri pokretanju servera.
_executor = None


def get_executor():
    global _executor
    if _executor is None:
        _executor = ProcessPoolExecutor(max_workers=Config.WORKER_PROCESSES)
    return _executor


def submit_task(fn, *args):
    """Pokreće fn(*args) u zasebnom procesu i odmah vraća Future.

    - Ko ne čeka rezultat (npr. mejl), samo pozove submit_task(...).
    - Ko čeka rezultat: submit_task(fn, x).result(timeout=5).

    fn mora biti funkcija definisana na vrhu modula (ne lambda ni ugniježđena
    funkcija), a argumenti obični podaci (str, broj, dict, list), jer se šalju
    drugom procesu. Ne slati model iz baze, nego npr. njegov to_dict().
    """
    future = get_executor().submit(fn, *args)
    future.add_done_callback(_log_error)
    return future


def _log_error(future):
    """Greška u procesu se inače ne vidi dok neko ne pozove .result(), pa je logujemo."""
    error = future.exception()
    if error is not None:
        logger.error("Zadatak u worker procesu nije uspio: %r", error)

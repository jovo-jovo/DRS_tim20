"""Serverska validacija lokacije (pravila iz docs/API.md, poglavlje 4.4).

Isti princip kao validators.py: svaka funkcija vraća očišćenu vrednost, a
grešku upisuje u errors[polje], pa klijent dobije sve greške odjednom.
"""
import math

from app.models.location import DIFFICULTIES
from app.utils.validators import choice_field, text_field

WATER_TYPES = ("reka", "jezero", "kanal", "more", "sljunkara", "ostalo")
FLAGS = ("night_fishing", "free", "kid_friendly", "permit_required")
MAX_FISH_NAME = 60


def coordinate_field(data, field, errors, limit):
    """Obavezan broj od -limit do limit (geografska širina 90, dužina 180)."""
    value = data.get(field)
    # bool je u Pythonu podtip int-a, pa ga posebno odbijamo (true nije koordinata)
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        errors[field] = "Obavezno polje, mora biti broj"
        return None
    # JSON parser u Pythonu prihvata NaN i Infinity, a to nisu koordinate
    if not math.isfinite(value) or not -limit <= value <= limit:
        errors[field] = f"Mora biti broj od -{limit} do {limit}"
        return None
    return float(value)


def fish_list_field(data, field, errors):
    """Neprazna lista naziva riba; prazni nazivi i duplikati se odbacuju."""
    value = data.get(field)
    if not isinstance(value, list):
        errors[field] = "Obavezno polje, lista vrsta riba"
        return None
    fish = []
    for item in value:
        if not isinstance(item, str):
            errors[field] = "Svaka vrsta ribe mora biti tekst"
            return None
        name = item.strip()
        if len(name) > MAX_FISH_NAME:
            errors[field] = f"Naziv vrste može imati najviše {MAX_FISH_NAME} znakova"
            return None
        if name and name not in fish:
            fish.append(name)
    if not fish:
        errors[field] = "Unesite bar jednu vrstu ribe"
        return None
    return fish


def optional_text_field(data, field, errors, max_len=None):
    """Opcioni tekst: prazno ili izostavljeno postaje None."""
    value = data.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not isinstance(value, str):
        errors[field] = "Mora biti tekst"
        return None
    value = value.strip()
    if max_len is not None and len(value) > max_len:
        errors[field] = f"Najviše {max_len} znakova"
        return None
    return value


def optional_int_field(data, field, errors, min_value, max_value):
    """Opcioni ceo broj u opsegu (npr. preporučeni broj ribolovaca)."""
    value = data.get(field)
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        errors[field] = "Mora biti ceo broj"
        return None
    if not min_value <= value <= max_value:
        errors[field] = f"Mora biti od {min_value} do {max_value}"
        return None
    return value


def flag_field(data, field, errors):
    """Opciona oznaka true/false; izostavljena je false."""
    value = data.get(field, False)
    if value is None:
        return False
    if not isinstance(value, bool):
        errors[field] = "Mora biti true ili false"
        return None
    return value


def validate_location(data):
    """Vraća (očišćeni podaci, greške) za kreiranje i izmenu lokacije.

    Izmena (PUT) šalje sva polja, kao i kreiranje, pa važe ista pravila.
    """
    errors = {}
    clean = {
        "name": text_field(data, "name", errors, 3, 120),
        "latitude": coordinate_field(data, "latitude", errors, 90),
        "longitude": coordinate_field(data, "longitude", errors, 180),
        "water_type": choice_field(data, "water_type", errors, WATER_TYPES),
        "target_fish": fish_list_field(data, "target_fish", errors),
        "season": optional_text_field(data, "season", errors, 50),
        "time_of_day": optional_text_field(data, "time_of_day", errors, 50),
        "trip_duration": optional_text_field(data, "trip_duration", errors, 50),
        "difficulty": choice_field(data, "difficulty", errors, DIFFICULTIES),
        "recommended_anglers": optional_int_field(data, "recommended_anglers", errors, 1, 50),
        "equipment": optional_text_field(data, "equipment", errors),
        "technique": optional_text_field(data, "technique", errors),
    }
    for flag in FLAGS:
        clean[flag] = flag_field(data, flag, errors)
    return clean, errors

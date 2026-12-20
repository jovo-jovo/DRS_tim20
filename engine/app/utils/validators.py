"""Serverska validacija. Svaka funkcija provjerava jedno polje iz data (dict iz JSON-a):
vraća očišćenu vrijednost, a grešku upisuje u errors[polje] i tada vraća None.

Tako se skupe sve greške odjednom, pa klijent može da ih prikaže pored polja:
    {"error": "Neispravni podaci", "fields": {"email": "...", "password": "..."}}
"""
from datetime import date, datetime

from email_validator import EmailNotValidError, validate_email

GENDERS = ("muski", "zenski")


def text_field(data, field, errors, min_len, max_len):
    """Obavezan tekst; razmaci na početku i kraju se uklanjaju."""
    value = data.get(field)
    if value is None or (isinstance(value, str) and not value.strip()):
        errors[field] = "Obavezno polje"
        return None
    if not isinstance(value, str):
        errors[field] = "Mora biti tekst"
        return None
    value = value.strip()
    if not min_len <= len(value) <= max_len:
        errors[field] = f"Dužina mora biti od {min_len} do {max_len} znakova"
        return None
    return value


def choice_field(data, field, errors, choices):
    """Vrijednost mora biti jedna od dozvoljenih (npr. pol)."""
    value = data.get(field)
    if value not in choices:
        errors[field] = "Dozvoljene vrijednosti: " + ", ".join(choices)
        return None
    return value


def email_field(data, field, errors):
    """Ispravan format mejla; vraća ga malim slovima, da Pera@X.com i pera@x.com budu isti nalog."""
    value = text_field(data, field, errors, 3, 120)
    if value is None:
        return None
    try:
        # check_deliverability=False: ne pita DNS da li domen postoji, samo provjerava format
        result = validate_email(value, check_deliverability=False)
    except EmailNotValidError:
        errors[field] = "Neispravan format mejla"
        return None
    return result.normalized.lower()


def password_field(data, field, errors):
    """8–128 znakova, bar jedno slovo i jedna cifra. Razmaci se ne uklanjaju."""
    value = data.get(field)
    if not isinstance(value, str) or value == "":
        errors[field] = "Obavezno polje"
        return None
    if not 8 <= len(value) <= 128:
        errors[field] = "Lozinka mora imati od 8 do 128 znakova"
        return None
    if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        errors[field] = "Lozinka mora imati bar jedno slovo i jednu cifru"
        return None
    return value


def birth_date_field(data, field, errors):
    """Datum u formatu YYYY-MM-DD, u prošlosti i ne prije 1900. godine."""
    value = data.get(field)
    if not isinstance(value, str) or not value:
        errors[field] = "Obavezno polje"
        return None
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        errors[field] = "Datum mora biti u formatu YYYY-MM-DD"
        return None
    if not date(1900, 1, 1) <= parsed < date.today():
        errors[field] = "Datum mora biti u prošlosti, ne prije 1900. godine"
        return None
    return parsed


def validate_registration(data):
    """Vraća (očišćeni podaci, greške). Ako je errors prazan, podaci su ispravni."""
    errors = {}
    clean = {
        "first_name": text_field(data, "first_name", errors, 2, 50),
        "last_name": text_field(data, "last_name", errors, 2, 50),
        "email": email_field(data, "email", errors),
        "password": password_field(data, "password", errors),
        "birth_date": birth_date_field(data, "birth_date", errors),
        "gender": choice_field(data, "gender", errors, GENDERS),
        "country": text_field(data, "country", errors, 2, 60),
        "street": text_field(data, "street", errors, 2, 100),
        "street_number": text_field(data, "street_number", errors, 1, 10),
    }
    return clean, errors

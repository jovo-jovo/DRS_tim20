from flask import jsonify
from werkzeug.exceptions import HTTPException

# Poruke na našem jeziku za najčešće HTTP greške
MESSAGES = {
    400: "Neispravan zahtjev",
    404: "Resurs nije pronađen",
    405: "Metoda nije dozvoljena",
    413: "Fajl je prevelik",
    415: "Zahtjev mora biti u JSON formatu",
}


def register_error_handlers(app):
    """Sve greške idu klijentu kao {"error": "poruka"} umjesto HTML stranice."""

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        # Greške koje Flask sam baca (nepostojeća ruta, pogrešna metoda...)
        message = MESSAGES.get(e.code, e.description)
        return jsonify({"error": message}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        # Neočekivana greška u kodu: detalji u log servera, klijentu kratka poruka
        app.logger.exception(e)
        return jsonify({"error": "Greška na serveru"}), 500

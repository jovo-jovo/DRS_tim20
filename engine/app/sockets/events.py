from flask_jwt_extended import decode_token
from flask_jwt_extended.exceptions import JWTExtendedException
from flask_socketio import ConnectionRefusedError, join_room, leave_room
from jwt.exceptions import PyJWTError

from app.extensions import db
from app.models import User
from app.models.user import ROLE_ADMIN
from app.utils.jwt_callbacks import is_token_revoked

ADMINS_ROOM = "admins"


def location_room(location_id):
    """Ime sobe za lokaciju, npr. "location_5". Server šalje catch:new u ovu sobu."""
    return f"location_{location_id}"


def register_socket_events(socketio):
    """Klijent se konektuje sa tokenom: io(URL, { auth: { token } }).

    Slanje iz REST rute (bilo gdje u engine-u):
        socketio.emit("role_request:new", podaci, to=ADMINS_ROOM)
        socketio.emit("catch:new", podaci, to=location_room(location_id))
    """

    @socketio.on("connect")
    def on_connect(auth):
        # Bez ispravnog tokena konekcija se odbija (klijent dobija connect_error).
        token = auth.get("token") if isinstance(auth, dict) else None
        if not token:
            raise ConnectionRefusedError("Potrebna je prijava")

        try:
            jwt_data = decode_token(token)  # provjerava potpis i rok važenja
        except (PyJWTError, JWTExtendedException):
            raise ConnectionRefusedError("Neispravan ili istekao token")

        # decode_token ne gleda crnu listu (to rade samo dekoratori ruta), pa provjeravamo sami
        if is_token_revoked(jwt_data["jti"]):
            raise ConnectionRefusedError("Token više ne važi, prijavite se ponovo")

        user = db.session.get(User, int(jwt_data["sub"]))
        if user is None:
            raise ConnectionRefusedError("Korisnik više ne postoji")

        # Admin odmah ulazi u sobu admins, da vidi nove zahtjeve za ulogu autora.
        # Uloga se čita iz baze, kao i u role_required.
        if user.role == ROLE_ADMIN:
            join_room(ADMINS_ROOM)

    @socketio.on("join_location")
    def on_join_location(data):
        # Klijent šalje {"location_id": 5} kad otvori stranicu lokacije.
        location_id = _get_location_id(data)
        if location_id is None:
            return {"error": "Neispravan location_id"}
        join_room(location_room(location_id))
        return {"ok": True}  # potvrda (ack) koju klijent dobija u callback-u

    @socketio.on("leave_location")
    def on_leave_location(data):
        # Klijent šalje {"location_id": 5} kad napusti stranicu lokacije.
        location_id = _get_location_id(data)
        if location_id is None:
            return {"error": "Neispravan location_id"}
        leave_room(location_room(location_id))
        return {"ok": True}


def _get_location_id(data):
    """Vraća location_id kao pozitivan cijeli broj, ili None ako nije ispravan."""
    if not isinstance(data, dict):
        return None
    location_id = data.get("location_id")
    # bool je podklasa od int u Pythonu, pa ga posebno isključujemo
    if isinstance(location_id, bool) or not isinstance(location_id, int) or location_id < 1:
        return None
    return location_id

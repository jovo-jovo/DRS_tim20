from app.extensions import db


class Favorite(db.Model):
    """Lokacija u listi omiljenih. Par (user_id, location_id) je primarni ključ,
    pa ista lokacija ne može dva puta u listu istog korisnika."""

    __tablename__ = "favorites"

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    location_id = db.Column(
        db.Integer,
        db.ForeignKey("locations.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )

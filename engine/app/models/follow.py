from app.extensions import db


class Follow(db.Model):
    """Korisnik prati lokaciju (obavještenje o novom ulovu). Par je primarni ključ."""

    __tablename__ = "follows"

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    location_id = db.Column(
        db.Integer,
        db.ForeignKey("locations.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )

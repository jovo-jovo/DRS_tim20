from app.extensions import db


class Rating(db.Model):
    __tablename__ = "ratings"
    __table_args__ = (
        # Jedan korisnik ima najviše jednu ocjenu po lokaciji (izmjena = nova vrijednost)
        db.UniqueConstraint("user_id", "location_id"),
        db.CheckConstraint("value BETWEEN 1 AND 5", name="value_range"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    location_id = db.Column(
        db.Integer,
        db.ForeignKey("locations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    value = db.Column(db.SmallInteger, nullable=False)

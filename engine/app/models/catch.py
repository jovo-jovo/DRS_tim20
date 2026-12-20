from app.extensions import db


class Catch(db.Model):
    """Zapis u dnevniku ulova."""

    __tablename__ = "catches"
    __table_args__ = (
        db.CheckConstraint("weight_kg > 0", name="weight_positive"),
        db.CheckConstraint("length_cm > 0", name="length_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    location_id = db.Column(
        db.Integer,
        db.ForeignKey("locations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    fish_species = db.Column(db.String(60), nullable=False)
    weight_kg = db.Column(db.Float, nullable=False)
    length_cm = db.Column(db.Float, nullable=False)
    caught_at = db.Column(db.Date, nullable=False)  # datum ulova
    image_url = db.Column(db.String(255))  # opciono
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )

    user = db.relationship("User")

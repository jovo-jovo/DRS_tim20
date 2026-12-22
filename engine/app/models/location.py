from app.extensions import db

DIFFICULTIES = ("pocetnik", "srednji", "napredni")


class Location(db.Model):
    __tablename__ = "locations"
    __table_args__ = (
        db.CheckConstraint("latitude BETWEEN -90 AND 90", name="latitude_range"),
        db.CheckConstraint("longitude BETWEEN -180 AND 180", name="longitude_range"),
        db.CheckConstraint(f"difficulty IN {DIFFICULTIES}", name="difficulty_valid"),
    )

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = db.Column(db.String(120), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    water_type = db.Column(db.String(30), nullable=False)  # reka, jezero, kanal...
    target_fish = db.Column(db.JSON, nullable=False)  # lista vrsta, npr. ["šaran", "som"]
    season = db.Column(db.String(50))
    time_of_day = db.Column(db.String(50))
    trip_duration = db.Column(db.String(50))
    difficulty = db.Column(db.String(20), nullable=False)
    recommended_anglers = db.Column(db.Integer)
    equipment = db.Column(db.Text)  # oprema i mamci
    technique = db.Column(db.Text)  # koraci / tehnika ribolova
    image_url = db.Column(db.String(255))
    # Dodatne oznake
    night_fishing = db.Column(db.Boolean, nullable=False, default=False)
    free = db.Column(db.Boolean, nullable=False, default=False)
    kid_friendly = db.Column(db.Boolean, nullable=False, default=False)
    permit_required = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        server_default=db.func.now(),
        onupdate=db.func.now(),  # osvježava se pri svakoj izmjeni
    )

    author = db.relationship("User")

    def to_dict(self, average_rating=None, ratings_count=0):
        """Podaci za API odgovor (objekat Location iz docs/API.md).

        Prosek i broj ocena se računaju upitom nad tabelom ratings (vidi
        api/locations.py), pa se ovde samo prosleđuju.
        """
        return {
            "id": self.id,
            "name": self.name,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "water_type": self.water_type,
            "target_fish": self.target_fish,
            "season": self.season,
            "time_of_day": self.time_of_day,
            "trip_duration": self.trip_duration,
            "difficulty": self.difficulty,
            "recommended_anglers": self.recommended_anglers,
            "equipment": self.equipment,
            "technique": self.technique,
            "image_url": self.image_url,
            "night_fishing": self.night_fishing,
            "free": self.free,
            "kid_friendly": self.kid_friendly,
            "permit_required": self.permit_required,
            "author": self.author.to_short_dict(),
            "average_rating": average_rating,
            "ratings_count": ratings_count,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

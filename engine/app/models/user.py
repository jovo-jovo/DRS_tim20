from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db

ROLE_FISHER = "ribolovac"
ROLE_AUTHOR = "autor"
ROLE_ADMIN = "admin"
ROLES = (ROLE_FISHER, ROLE_AUTHOR, ROLE_ADMIN)


class User(db.Model):
    __tablename__ = "users"  # "user" je rezervisana riječ u PostgreSQL-u
    __table_args__ = (
        db.CheckConstraint(f"role IN {ROLES}", name="role_valid"),
    )

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    country = db.Column(db.String(60), nullable=False)
    street = db.Column(db.String(100), nullable=False)
    street_number = db.Column(db.String(10), nullable=False)  # tekst, jer može biti "12a"
    role = db.Column(db.String(20), nullable=False, default=ROLE_FISHER)
    profile_image_url = db.Column(db.String(255))
    # Vrijeme upisuje baza (server_default), u UTC-u sa vremenskom zonom
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )

    def set_password(self, password):
        """U bazu ide samo heš lozinke, nikad sama lozinka."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Podaci za API odgovor, bez heša lozinke."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "birth_date": self.birth_date.isoformat(),
            "gender": self.gender,
            "country": self.country,
            "street": self.street,
            "street_number": self.street_number,
            "role": self.role,
            "profile_image_url": self.profile_image_url,
            "created_at": self.created_at.isoformat(),
        }

    def to_short_dict(self):
        """Javni prikaz korisnika (UserShort) uz lokaciju, komentar ili ulov."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "profile_image_url": self.profile_image_url,
        }

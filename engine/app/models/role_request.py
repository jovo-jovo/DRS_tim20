from app.extensions import db

STATUS_PENDING = "pending"
STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUSES = (STATUS_PENDING, STATUS_APPROVED, STATUS_REJECTED)


class RoleRequest(db.Model):
    """Zahtjev ribolovca da postane autor."""

    __tablename__ = "role_requests"
    __table_args__ = (
        db.CheckConstraint(f"status IN {STATUSES}", name="status_valid"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = db.Column(db.String(20), nullable=False, default=STATUS_PENDING)
    rejection_reason = db.Column(db.Text)  # obavezan samo kad je zahtjev odbijen
    created_at = db.Column(
        db.DateTime(timezone=True), nullable=False, server_default=db.func.now()
    )
    decided_at = db.Column(db.DateTime(timezone=True))

    user = db.relationship("User")

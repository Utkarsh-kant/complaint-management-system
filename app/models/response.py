from app.extensions import db
from datetime import datetime, timezone

class AdminResponse(db.Model):
    """AdminResponse table model for managing admin feedback."""
    __tablename__ = 'admin_responses'

    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), unique=True, nullable=False)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    response_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<AdminResponse to Complaint {self.complaint_id}>'

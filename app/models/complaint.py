from app.extensions import db
from datetime import datetime, timezone

class Complaint(db.Model):
    """Complaint table model for logging user issues."""
    __tablename__ = 'complaints'

    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(36), unique=True, nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False) # e.g. Technical, Billing, Service, Other
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='Medium') # Low, Medium, High
    status = db.Column(db.String(25), nullable=False, default='Pending') # Pending, In Progress, Resolved, Closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)

    # Relationships
    # uselist=False guarantees a one-to-one relationship
    response = db.relationship('AdminResponse', backref='complaint', uselist=False, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Complaint {self.tracking_id} - {self.title[:20]}>'

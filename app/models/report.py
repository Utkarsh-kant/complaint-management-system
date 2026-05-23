from app.extensions import db
from datetime import datetime, timezone

class Report(db.Model):
    """Report table model tracking system analytics reports."""
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    generated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    report_type = db.Column(db.String(50), nullable=False) # e.g. Monthly Summary, Category Stats
    format = db.Column(db.String(10), nullable=False) # PDF, CSV
    file_path = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    creator = db.relationship('User', backref=db.backref('reports', lazy='dynamic'))

    def __repr__(self):
        return f'<Report {self.report_type} ({self.format})>'

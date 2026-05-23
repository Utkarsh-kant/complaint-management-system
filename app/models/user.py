from app.extensions import db
from flask_login import UserMixin
from datetime import datetime, timezone

class User(db.Model, UserMixin):
    """User table model for authentication and profiles."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user') # 'user' or 'admin'
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    # Backref 'author' allows complaint.author to refer to the user who submitted it
    complaints = db.relationship('Complaint', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    
    # Backref 'admin' allows admin_response.admin to refer to the admin who responded
    responses = db.relationship('AdminResponse', backref='admin', lazy='dynamic')

    def is_admin(self):
        """Checks if the user has an admin role."""
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username} ({self.role})>'

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional
from app.models.user import User

class LoginForm(FlaskForm):
    """WTForm structure for user session login."""
    username_or_email = StringField('Username or Email', validators=[
        DataRequired(message="Username or Email is required.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    """WTForm structure for self-service user signup."""
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=4, max=25, message="Username must be between 4 and 25 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required."),
        Email(message="Please enter a valid email address.")
    ])
    full_name = StringField('Full Name', validators=[
        DataRequired(message="Full Name is required."),
        Length(max=100, message="Full Name cannot exceed 100 characters.")
    ])
    phone = StringField('Phone Number (Optional)', validators=[
        Optional(),
        Length(max=20, message="Phone number cannot exceed 20 characters.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required."),
        Length(min=6, message="Password must be at least 6 characters.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Create Account')

    def validate_username(self, username):
        """Validates uniqueness of username."""
        user = User.query.filter_by(username=username.data.lower().strip()).first()
        if user:
            raise ValidationError('That username is already taken. Please choose a different one.')

    def validate_email(self, email):
        """Validates uniqueness of email."""
        user = User.query.filter_by(email=email.data.lower().strip()).first()
        if user:
            raise ValidationError('An account with this email address already exists.')

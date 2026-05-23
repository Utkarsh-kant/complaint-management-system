from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.models.user import User
from app.forms.auth_forms import LoginForm, RegistrationForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handles user session logging."""
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('user.dashboard'))
        
    form = LoginForm()
    if form.validate_on_submit():
        identifier = form.username_or_email.data.strip().lower()
        password = form.password.data
        
        # Check database by username or email
        user = User.query.filter(
            (User.username == identifier) | (User.email == identifier)
        ).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=form.remember.data)
            flash(f"Welcome back, {user.full_name}!", "success")
            
            # Support redirect to next page if login was intercepted
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
                
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('user.dashboard'))
        else:
            flash("Invalid username/email or password.", "danger")
            
    return render_template('auth/login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handles new user self-service signup."""
    if current_user.is_authenticated:
        return redirect(url_for('user.dashboard'))
        
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        new_user = User(
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
            full_name=form.full_name.data.strip(),
            phone=form.phone.data.strip() if form.phone.data else None,
            password_hash=hashed_password,
            role='user' # Self-registered accounts are always users
        )
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash("Your account has been created successfully! You can now log in.", "success")
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f"An unexpected error occurred during database commit: {str(e)}", "danger")
            
    return render_template('auth/register.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Ends user session and redirects to login page."""
    logout_user()
    flash("You have been signed out successfully.", "info")
    return redirect(url_for('auth.login'))

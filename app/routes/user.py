from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models.complaint import Complaint
from app.models.user import User
from app.services.stats import get_user_stats
from app.utils.helpers import generate_tracking_id
from app.utils.email import send_new_complaint_email

user_bp = Blueprint('user', __name__)

VALID_CATEGORIES = ['Technical', 'Billing', 'Service', 'General', 'Other']
VALID_PRIORITIES  = ['Low', 'Medium', 'High']

def user_only(f):
    """Decorator: blocks admin accounts from user-portal routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.role == 'admin':
            flash("Admin accounts use the Admin Portal.", "warning")
            return redirect(url_for('admin.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ── Dashboard ──────────────────────────────────────────────────────────────────
@user_bp.route('/dashboard')
@login_required
@user_only
def dashboard():
    """User home dashboard with stats and recent tickets."""
    stats = get_user_stats(current_user.id)
    recent_complaints = (
        Complaint.query
        .filter_by(user_id=current_user.id)
        .order_by(Complaint.created_at.desc())
        .limit(5)
        .all()
    )
    return render_template('user/dashboard.html',
                           stats=stats,
                           recent_complaints=recent_complaints)

# ── Submit Complaint ───────────────────────────────────────────────────────────
@user_bp.route('/submit', methods=['GET', 'POST'])
@login_required
@user_only
def submit_complaint():
    """Renders and processes the new-complaint form."""
    if request.method == 'POST':
        title       = request.form.get('title', '').strip()
        category    = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        priority    = request.form.get('priority', 'Medium').strip()

        # Server-side validation
        errors = []
        if not title:
            errors.append("Complaint title is required.")
        if len(title) > 150:
            errors.append("Title cannot exceed 150 characters.")
        if category not in VALID_CATEGORIES:
            errors.append("Please select a valid category.")
        if not description or len(description) < 20:
            errors.append("Description must be at least 20 characters.")
        if priority not in VALID_PRIORITIES:
            errors.append("Please select a valid priority level.")

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('user/submit_complaint.html',
                                   categories=VALID_CATEGORIES,
                                   priorities=VALID_PRIORITIES,
                                   form_data=request.form)

        tracking_id = generate_tracking_id()
        complaint = Complaint(
            tracking_id=tracking_id,
            title=title,
            category=category,
            description=description,
            priority=priority,
            status='Pending',
            user_id=current_user.id
        )
        try:
            db.session.add(complaint)
            db.session.commit()
            # Fire off mock email notification
            send_new_complaint_email(
                current_user.email, tracking_id, title, current_user.full_name
            )
            flash(f"Complaint submitted successfully! Your Tracking ID is {tracking_id}.", 'success')
            return redirect(url_for('user.history'))
        except Exception as e:
            db.session.rollback()
            flash(f"Database error: {str(e)}", 'danger')

    return render_template('user/submit_complaint.html',
                           categories=VALID_CATEGORIES,
                           priorities=VALID_PRIORITIES,
                           form_data={})

# ── Complaint History ──────────────────────────────────────────────────────────
@user_bp.route('/history')
@login_required
@user_only
def history():
    """Paginated list of all complaints filed by the current user."""
    page = request.args.get('page', 1, type=int)
    per_page = 8

    query = Complaint.query.filter_by(user_id=current_user.id).order_by(
        Complaint.created_at.desc()
    )
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return render_template('user/history.html',
                           complaints=pagination.items,
                           pagination=pagination,
                           categories=VALID_CATEGORIES)

# ── Track by Tracking ID ───────────────────────────────────────────────────────
@user_bp.route('/track', methods=['GET', 'POST'])
@login_required
@user_only
def track_page():
    """Allows users to look up a complaint by its tracking ID."""
    complaint = None
    if request.method == 'POST':
        tracking_id = request.form.get('tracking_id', '').strip().upper()
        if not tracking_id:
            flash("Please enter a tracking ID.", 'warning')
        else:
            complaint = Complaint.query.filter_by(
                tracking_id=tracking_id,
                user_id=current_user.id   # enforce ownership
            ).first()
            if not complaint:
                flash(f"No complaint found with Tracking ID '{tracking_id}' under your account.", 'danger')

    return render_template('user/track.html', complaint=complaint)

# ── Profile Management ─────────────────────────────────────────────────────────
@user_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@user_only
def profile():
    """Allows users to update their profile details and password."""
    if request.method == 'POST':
        full_name   = request.form.get('full_name', '').strip()
        phone       = request.form.get('phone', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_pw  = request.form.get('confirm_password', '').strip()

        if not full_name:
            flash("Full name cannot be empty.", 'danger')
            return redirect(url_for('user.profile'))

        current_user.full_name = full_name
        current_user.phone = phone or None

        if new_password:
            if len(new_password) < 6:
                flash("New password must be at least 6 characters.", 'danger')
                return redirect(url_for('user.profile'))
            if new_password != confirm_pw:
                flash("Passwords do not match.", 'danger')
                return redirect(url_for('user.profile'))
            current_user.password_hash = generate_password_hash(new_password)

        try:
            db.session.commit()
            flash("Profile updated successfully.", 'success')
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating profile: {str(e)}", 'danger')

    return render_template('user/profile.html')

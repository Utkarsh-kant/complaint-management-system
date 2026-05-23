from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from functools import wraps
from app.extensions import db
from app.models.complaint import Complaint
from app.models.response import AdminResponse
from app.models.user import User
from app.services.stats import get_admin_stats
from app.utils.email import send_status_update_email

admin_bp = Blueprint('admin', __name__)

VALID_STATUSES   = ['Pending', 'In Progress', 'Resolved', 'Closed']
VALID_PRIORITIES = ['Low', 'Medium', 'High']

def admin_required(f):
    """Decorator: restricts route to admin-role users only."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# ── Admin Dashboard ────────────────────────────────────────────────────────────
@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin home: full-system statistics and Chart.js analytics data."""
    stats = get_admin_stats()
    recent = (
        Complaint.query
        .order_by(Complaint.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template('admin/dashboard.html', stats=stats, recent=recent)

# ── All Complaints ─────────────────────────────────────────────────────────────
@admin_bp.route('/complaints')
@login_required
@admin_required
def complaints():
    """Paginated, filterable view of every complaint in the system."""
    page        = request.args.get('page', 1, type=int)
    per_page    = 10
    status_f    = request.args.get('status', 'all')
    category_f  = request.args.get('category', 'all')
    priority_f  = request.args.get('priority', 'all')
    search_q    = request.args.get('q', '').strip()

    query = Complaint.query

    if status_f != 'all':
        query = query.filter(Complaint.status == status_f)
    if category_f != 'all':
        query = query.filter(Complaint.category == category_f)
    if priority_f != 'all':
        query = query.filter(Complaint.priority == priority_f)
    if search_q:
        like = f"%{search_q}%"
        query = query.filter(
            Complaint.title.ilike(like) |
            Complaint.tracking_id.ilike(like)
        )

    pagination = query.order_by(Complaint.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    categories = ['Technical', 'Billing', 'Service', 'General', 'Other']
    return render_template('admin/complaints.html',
                           complaints=pagination.items,
                           pagination=pagination,
                           statuses=VALID_STATUSES,
                           categories=categories,
                           priorities=VALID_PRIORITIES,
                           current_status=status_f,
                           current_category=category_f,
                           current_priority=priority_f,
                           search_q=search_q)

# ── Complaint Detail & Admin Actions ──────────────────────────────────────────
@admin_bp.route('/complaints/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def complaint_detail(complaint_id):
    """Admin detail view — change status/priority, write or update response."""
    complaint = Complaint.query.get_or_404(complaint_id)

    if request.method == 'POST':
        action = request.form.get('action', '')

        if action == 'update_status':
            new_status   = request.form.get('status', complaint.status)
            new_priority = request.form.get('priority', complaint.priority)

            if new_status not in VALID_STATUSES:
                flash("Invalid status value.", 'danger')
                return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))
            if new_priority not in VALID_PRIORITIES:
                flash("Invalid priority value.", 'danger')
                return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

            old_status = complaint.status
            complaint.status   = new_status
            complaint.priority = new_priority
            db.session.commit()

            # Notify user via mock email
            send_status_update_email(
                complaint.author.email,
                complaint.tracking_id,
                old_status,
                new_status,
                complaint.author.full_name
            )
            flash(f"Complaint updated: Status → {new_status}, Priority → {new_priority}.", 'success')

        elif action == 'save_response':
            response_text = request.form.get('response_text', '').strip()
            if not response_text:
                flash("Response text cannot be empty.", 'danger')
                return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

            if complaint.response:
                # Update existing response
                complaint.response.response_text = response_text
                complaint.response.admin_id      = current_user.id
            else:
                # Create new response
                new_resp = AdminResponse(
                    complaint_id  = complaint.id,
                    admin_id      = current_user.id,
                    response_text = response_text
                )
                db.session.add(new_resp)

            db.session.commit()
            flash("Admin response saved successfully.", 'success')

        return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

    return render_template('admin/complaint_detail.html',
                           complaint=complaint,
                           statuses=VALID_STATUSES,
                           priorities=VALID_PRIORITIES)

# ── Delete Complaint ───────────────────────────────────────────────────────────
@admin_bp.route('/complaints/<int:complaint_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_complaint(complaint_id):
    """Permanently removes a complaint record (cascade deletes response)."""
    complaint = Complaint.query.get_or_404(complaint_id)
    try:
        db.session.delete(complaint)
        db.session.commit()
        flash("Complaint deleted permanently.", 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting complaint: {str(e)}", 'danger')
    return redirect(url_for('admin.complaints'))

# ── User Management ────────────────────────────────────────────────────────────
@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """Lists all registered user accounts with complaint count summaries."""
    all_users = User.query.order_by(User.created_at.desc()).all()
    user_data = []
    for u in all_users:
        total    = Complaint.query.filter_by(user_id=u.id).count()
        resolved = Complaint.query.filter_by(user_id=u.id, status='Resolved').count()
        user_data.append({'user': u, 'total': total, 'resolved': resolved})
    return render_template('admin/users.html', user_data=user_data)

# ── Toggle User Role ───────────────────────────────────────────────────────────
@admin_bp.route('/users/<int:user_id>/toggle-role', methods=['POST'])
@login_required
@admin_required
def toggle_user_role(user_id):
    """Promotes a user to admin or demotes an admin to user."""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot change your own role.", 'warning')
        return redirect(url_for('admin.users'))
    user.role = 'admin' if user.role == 'user' else 'user'
    db.session.commit()
    flash(f"Role for {user.username} changed to '{user.role}'.", 'success')
    return redirect(url_for('admin.users'))

# ── Delete User ────────────────────────────────────────────────────────────────
@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Removes a user and all their associated complaints."""
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("You cannot delete your own account.", 'warning')
        return redirect(url_for('admin.users'))
    try:
        db.session.delete(user)
        db.session.commit()
        flash(f"User '{user.username}' and all their data deleted.", 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting user: {str(e)}", 'danger')
    return redirect(url_for('admin.users'))

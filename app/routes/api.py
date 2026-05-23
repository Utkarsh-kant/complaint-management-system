import os
from flask import Blueprint, jsonify, request, send_file, abort, current_app
from flask_login import login_required, current_user
from app.models.complaint import Complaint
from app.models.user import User
from app.services.stats import get_admin_stats, get_user_stats
from app.services.pdf_generator import generate_complaints_pdf_report
from app.models.report import Report
from app.extensions import db
from datetime import datetime

api_bp = Blueprint('api', __name__)

def admin_api_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated

# ── Dashboard Stats ────────────────────────────────────────────────────────────
@api_bp.route('/stats/admin')
@login_required
@admin_api_required
def admin_stats():
    """Returns admin-level complaint statistics as JSON (used by Chart.js)."""
    stats = get_admin_stats()
    return jsonify(stats)

@api_bp.route('/stats/user')
@login_required
def user_stats():
    """Returns current user's complaint statistics as JSON."""
    stats = get_user_stats(current_user.id)
    return jsonify(stats)

# ── Complaint Status Update (AJAX) ────────────────────────────────────────────
@api_bp.route('/complaints/<int:complaint_id>/status', methods=['PATCH'])
@login_required
@admin_api_required
def update_complaint_status(complaint_id):
    """AJAX endpoint to quickly update complaint status from a table row."""
    complaint = Complaint.query.get_or_404(complaint_id)
    data = request.get_json(silent=True) or {}
    new_status = data.get('status', '').strip()

    valid = ['Pending', 'In Progress', 'Resolved', 'Closed']
    if new_status not in valid:
        return jsonify({'error': f'Invalid status. Must be one of: {valid}'}), 400

    complaint.status = new_status
    db.session.commit()
    return jsonify({'message': 'Status updated', 'status': complaint.status})

# ── Generate PDF Report ────────────────────────────────────────────────────────
@api_bp.route('/reports/generate', methods=['POST'])
@login_required
@admin_api_required
def generate_report():
    """Generates a professional PDF report of all complaints and returns it as download."""
    complaints = Complaint.query.order_by(Complaint.created_at.desc()).all()

    timestamp  = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename   = f"complaints_report_{timestamp}.pdf"
    folder     = current_app.config['UPLOAD_FOLDER']
    filepath   = os.path.join(folder, filename)

    try:
        generate_complaints_pdf_report(
            complaints=complaints,
            filename=filepath,
            generated_by_name=current_user.full_name
        )

        # Log the report in the database
        report_record = Report(
            generated_by_id=current_user.id,
            report_type='Complaints Summary',
            format='PDF',
            file_path=filepath
        )
        db.session.add(report_record)
        db.session.commit()

        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

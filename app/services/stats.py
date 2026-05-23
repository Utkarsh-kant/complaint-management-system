from app.models.complaint import Complaint
from app.models.user import User
from app.extensions import db
from collections import Counter
import datetime

def get_user_stats(user_id):
    """Aggregates metrics for a specific user's complaints."""
    complaints = Complaint.query.filter_by(user_id=user_id).all()
    
    total = len(complaints)
    pending = sum(1 for c in complaints if c.status == 'Pending')
    in_progress = sum(1 for c in complaints if c.status == 'In Progress')
    resolved = sum(1 for c in complaints if c.status == 'Resolved')
    closed = sum(1 for c in complaints if c.status == 'Closed')
    
    # Category statistics
    categories = [c.category for c in complaints]
    category_counts = dict(Counter(categories))
    
    return {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'resolved': resolved,
        'closed': closed,
        'categories': category_counts
    }

def get_admin_stats():
    """Aggregates system-wide metrics for the main admin dashboard panel."""
    complaints = Complaint.query.all()
    users_count = User.query.filter_by(role='user').count()
    
    total = len(complaints)
    pending = sum(1 for c in complaints if c.status == 'Pending')
    in_progress = sum(1 for c in complaints if c.status == 'In Progress')
    resolved = sum(1 for c in complaints if c.status == 'Resolved')
    closed = sum(1 for c in complaints if c.status == 'Closed')
    
    # Category counts
    categories = [c.category for c in complaints]
    category_counts = dict(Counter(categories))
    
    # Priority counts
    priorities = [c.priority for c in complaints]
    priority_counts = dict(Counter(priorities))
    
    # Monthly statistics for the last 6 months (database-agnostic aggregation)
    monthly_data = {}
    today = datetime.date.today()
    
    # Pre-populate last 6 months with 0
    for i in range(5, -1, -1):
        month_date = today - datetime.timedelta(days=i*30)
        month_key = month_date.strftime("%B") # e.g. "May"
        monthly_data[month_key] = 0
        
    for comp in complaints:
        # Get creation month name
        month_name = comp.created_at.strftime("%B")
        if month_name in monthly_data:
            monthly_data[month_name] += 1
            
    return {
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'resolved': resolved,
        'closed': closed,
        'users_count': users_count,
        'categories': category_counts,
        'priorities': priority_counts,
        'monthly': monthly_data
    }

import sys
import datetime

def send_status_update_email(user_email, tracking_id, old_status, new_status, full_name):
    """Simulates sending an email notification to user when a complaint status changes."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subject = f"[Smart Support] Update on Ticket {tracking_id}"
    
    body = f"""
    ======================================================================
    MOCK EMAIL SERVICE TICKET NOTIFICATION
    ======================================================================
    Timestamp: {timestamp}
    To: {user_email} ({full_name})
    Subject: {subject}
    ----------------------------------------------------------------------
    Dear {full_name},

    The status of your ticket {tracking_id} has been updated.
    
    Old Status: {old_status}
    New Status: {new_status}

    You can track the progress of this complaint inside your user portal.
    Thank you for using our Smart Complaint Management System.

    Best regards,
    Support Operations Team
    ======================================================================
    """
    # Write to stderr/stdout for demonstration purposes in logs
    print(body, file=sys.stderr)
    return True

def send_new_complaint_email(user_email, tracking_id, title, full_name):
    """Simulates sending confirmation email after a new complaint submission."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subject = f"[Smart Support] Ticket Registered: {tracking_id}"
    
    body = f"""
    ======================================================================
    MOCK EMAIL SERVICE TICKET NOTIFICATION
    ======================================================================
    Timestamp: {timestamp}
    To: {user_email} ({full_name})
    Subject: {subject}
    ----------------------------------------------------------------------
    Dear {full_name},

    Your complaint has been successfully registered in our system.
    
    Ticket ID: {tracking_id}
    Title: {title}
    Status: Pending Review

    Our support admins will review your request and assign appropriate priorities shortly.
    Thank you for patience.

    Best regards,
    Support Operations Team
    ======================================================================
    """
    print(body, file=sys.stderr)
    return True

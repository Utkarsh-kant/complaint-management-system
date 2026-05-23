import os
import sys
from app import create_app, db
from app.models.user import User
from app.models.complaint import Complaint
from app.models.response import AdminResponse
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone

UTC = timezone.utc

app = create_app()


def seed_database():
    """Initializes tables and populates the DB with demo data on first run."""
    with app.app_context():
        db.create_all()

        if User.query.filter_by(username='admin').first():
            print("[seed] Database already seeded — skipping.")
            return

        print("[seed] Empty database detected. Seeding demo data...")

        # ── Users ──────────────────────────────────────────────────
        admin = User(
            username='admin',
            email='admin@smartcomplaint.com',
            password_hash=generate_password_hash('Admin@123'),
            role='admin',
            full_name='System Administrator',
            phone='+1 (555) 019-2834'
        )
        user1 = User(
            username='nithya',
            email='nithya@gmail.com',
            password_hash=generate_password_hash('User@123'),
            role='user',
            full_name='Nithya',
            phone='+1 (555) 234-5678'
        )
        user2 = User(
            username='mister',
            email='mister@gmail.com',
            password_hash=generate_password_hash('User@123'),
            role='user',
            full_name='Mister',
            phone='+1 (555) 876-5432'
        )
        db.session.add_all([admin, user1, user2])
        db.session.commit()

        # ── Complaints ─────────────────────────────────────────────
        comp1 = Complaint(
            tracking_id='COMP-20260520-X82A',
            title='Billing discrepancy on April Invoice',
            category='Billing',
            description=(
                'I was charged twice for my monthly premium tier subscription. '
                'The first charge occurred on April 1st and the second on April 3rd. '
                'Please refund the secondary charge of $29.99.'
            ),
            priority='High',
            status='Resolved',
            user_id=user1.id,
            created_at=datetime.now(UTC) - timedelta(days=5),
            updated_at=datetime.now(UTC) - timedelta(days=2)
        )
        comp2 = Complaint(
            tracking_id='COMP-20260520-Y19B',
            title='Network disconnection during peak hours',
            category='Technical',
            description=(
                'Every day between 2 PM and 4 PM, my home connection drops frequently. '
                'I have rebooted the modem multiple times, but the problem persists. '
                'Working from home is heavily impacted.'
            ),
            priority='Medium',
            status='In Progress',
            user_id=user1.id,
            created_at=datetime.now(UTC) - timedelta(days=3),
            updated_at=datetime.now(UTC) - timedelta(days=1)
        )
        comp3 = Complaint(
            tracking_id='COMP-20260520-Z74C',
            title='Account upgrade request stuck',
            category='Service',
            description=(
                'I submitted a request to upgrade my plan to Enterprise tier, '
                'but the checkout portal loaded infinitely and now my account is in '
                'an undefined state. I cannot access standard features either.'
            ),
            priority='High',
            status='Pending',
            user_id=user2.id,
            created_at=datetime.now(UTC) - timedelta(hours=6)
        )
        comp4 = Complaint(
            tracking_id='COMP-20260520-W33D',
            title='Incorrect documentation link in support page',
            category='Other',
            description=(
                'The hyperlink pointing to the API integration guide under the Developers '
                'section yields a 404 Page Not Found error. It should point to the new '
                'developer portal v2 documentation.'
            ),
            priority='Low',
            status='Closed',
            user_id=user2.id,
            created_at=datetime.now(UTC) - timedelta(days=10),
            updated_at=datetime.now(UTC) - timedelta(days=8)
        )
        comp5 = Complaint(
            tracking_id='COMP-20260520-V91E',
            title='Login page broken on Safari mobile browser',
            category='Technical',
            description=(
                'The login page on Safari iOS 17 does not render correctly. '
                'The password field overlaps the submit button making it impossible '
                'to log in from an iPhone 14. This affects all mobile Safari users.'
            ),
            priority='High',
            status='Pending',
            user_id=user1.id,
            created_at=datetime.now(UTC) - timedelta(hours=2)
        )
        comp6 = Complaint(
            tracking_id='COMP-20260519-K55F',
            title='Monthly invoice PDF not downloading',
            category='Billing',
            description=(
                'When I click the Download Invoice button from the Billing portal, '
                'nothing happens. I have tried Chrome and Firefox on Windows 11. '
                'I need the invoice for my company expense report urgently.'
            ),
            priority='Medium',
            status='In Progress',
            user_id=user2.id,
            created_at=datetime.now(UTC) - timedelta(days=1)
        )
        db.session.add_all([comp1, comp2, comp3, comp4, comp5, comp6])
        db.session.commit()

        # ── Admin Responses ────────────────────────────────────────
        resp1 = AdminResponse(
            complaint_id=comp1.id,
            admin_id=admin.id,
            response_text=(
                'Thank you for reporting this issue. We verified that our payment gateway '
                'suffered a temporary synchronization delay on April 1st. The secondary '
                'transaction of $29.99 has been fully refunded to your bank account. '
                'It should reflect within 3–5 business days.'
            ),
            created_at=datetime.now(UTC) - timedelta(days=2)
        )
        resp2 = AdminResponse(
            complaint_id=comp2.id,
            admin_id=admin.id,
            response_text=(
                'Hello Nithya, we have scheduled a technician to inspect the local terminal '
                'hub servicing your neighborhood. We suspect noise interference during high '
                'peak loads. The inspection will occur tomorrow. We will keep you updated.'
            ),
            created_at=datetime.now(UTC) - timedelta(days=1)
        )
        db.session.add_all([resp1, resp2])
        db.session.commit()
        print("[seed] Demo data seeded successfully!")


if __name__ == '__main__':
    # Allow the Docker CMD to call `python run.py` for seeding only
    setup_only = '--setup-only' in sys.argv

    seed_database()

    if not setup_only:
        app.run(host='0.0.0.0', port=8080, debug=True)

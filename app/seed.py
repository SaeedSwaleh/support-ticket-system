"""
Run once to seed the database with demo data.
Usage: flask seed
"""
from app import db
from app.models import User, Ticket, Comment, UserRole, TicketStatus, TicketPriority, TicketCategory
from datetime import datetime, timedelta
import random


def seed_database():
    print("Seeding database...")

    # Create admin
    admin = User(name='Admin User', email='admin@demo.com', role=UserRole.ADMIN)
    admin.set_password('admin123')

    # Create agents
    agent1 = User(name='Sarah Chen', email='sarah@demo.com', role=UserRole.AGENT)
    agent1.set_password('agent123')
    agent2 = User(name='Marcus Johnson', email='marcus@demo.com', role=UserRole.AGENT)
    agent2.set_password('agent123')

    # Create customers
    customers = []
    customer_data = [
        ('Alice Wanjiru', 'alice@demo.com'),
        ('Bob Kamau',     'bob@demo.com'),
        ('Carol Odhiambo','carol@demo.com'),
        ('David Mwangi',  'david@demo.com'),
        ('Eve Njeri',     'eve@demo.com'),
    ]
    for name, email in customer_data:
        c = User(name=name, email=email, role=UserRole.CUSTOMER)
        c.set_password('customer123')
        customers.append(c)

    all_users = [admin, agent1, agent2] + customers
    for u in all_users:
        db.session.add(u)
    db.session.flush()

    # Create tickets
    sample_tickets = [
        ("Cannot login to my account", "I've been locked out since yesterday. Password reset email not arriving.", TicketPriority.HIGH, TicketCategory.ACCOUNT),
        ("Payment not processed", "My credit card was charged but my subscription wasn't activated.", TicketPriority.URGENT, TicketCategory.BILLING),
        ("App crashes on startup", "After the latest update, the mobile app crashes immediately.", TicketPriority.HIGH, TicketCategory.BUG),
        ("Feature request: dark mode", "Please add dark mode to the dashboard.", TicketPriority.LOW, TicketCategory.FEATURE),
        ("Slow loading times", "Dashboard takes 30+ seconds to load.", TicketPriority.MEDIUM, TicketCategory.TECHNICAL),
        ("Wrong invoice amount", "Invoice #4521 shows $199 but I'm on the $99 plan.", TicketPriority.HIGH, TicketCategory.BILLING),
        ("How to export data?", "I need to export my data to CSV. Is this possible?", TicketPriority.LOW, TicketCategory.GENERAL),
        ("Integration with Slack", "Can you add Slack notifications for ticket updates?", TicketPriority.MEDIUM, TicketCategory.FEATURE),
        ("Two-factor auth not working", "The 2FA codes aren't being accepted.", TicketPriority.URGENT, TicketCategory.ACCOUNT),
        ("Refund request", "Requesting refund for double charge on March invoice.", TicketPriority.HIGH, TicketCategory.BILLING),
        ("API rate limit too low", "Our integration is hitting the rate limit constantly.", TicketPriority.MEDIUM, TicketCategory.TECHNICAL),
        ("Email notifications not arriving", "Not receiving ticket update emails.", TicketPriority.MEDIUM, TicketCategory.TECHNICAL),
    ]

    statuses = [TicketStatus.OPEN, TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, TicketStatus.CLOSED]
    weights   = [0.35, 0.30, 0.25, 0.10]

    for i, (title, desc, priority, category) in enumerate(sample_tickets):
        status   = random.choices(statuses, weights=weights)[0]
        customer = random.choice(customers)
        assigned = random.choice([agent1, agent2, None])
        days_ago = random.randint(0, 30)

        ticket = Ticket(
            title=title,
            description=desc,
            priority=priority,
            category=category,
            status=status,
            created_by_id=customer.id,
            assigned_to_id=assigned.id if assigned else None,
            created_at=datetime.utcnow() - timedelta(days=days_ago),
        )
        if status == TicketStatus.RESOLVED:
            ticket.resolved_at = datetime.utcnow() - timedelta(days=random.randint(0, days_ago))

        db.session.add(ticket)
        db.session.flush()

        # Add 1–3 comments per ticket
        for _ in range(random.randint(1, 3)):
            author = random.choice([customer, agent1, agent2])
            comment = Comment(
                content=random.choice([
                    "I can look into this right away.",
                    "Can you provide more details about your setup?",
                    "This has been escalated to our technical team.",
                    "We've identified the issue and a fix is in progress.",
                    "Thank you for the update. We'll follow up shortly.",
                    "I'm experiencing this on both mobile and desktop.",
                    "This started after the update last Tuesday.",
                ]),
                ticket_id=ticket.id,
                author_id=author.id,
                is_internal=random.choice([False, False, False, True])
            )
            db.session.add(comment)

    db.session.commit()
    print("✅ Seed complete!")
    print("\nDemo accounts:")
    print("  Admin:    admin@demo.com   / admin123")
    print("  Agent:    sarah@demo.com   / agent123")
    print("  Agent:    marcus@demo.com  / agent123")
    print("  Customer: alice@demo.com   / customer123")

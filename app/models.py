from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import enum


# ── Enums ────────────────────────────────────────────────────────────────────

class UserRole(enum.Enum):
    CUSTOMER = 'customer'
    AGENT    = 'agent'
    ADMIN    = 'admin'


class TicketStatus(enum.Enum):
    OPEN        = 'open'
    IN_PROGRESS = 'in_progress'
    RESOLVED    = 'resolved'
    CLOSED      = 'closed'


class TicketPriority(enum.Enum):
    LOW    = 'low'
    MEDIUM = 'medium'
    HIGH   = 'high'
    URGENT = 'urgent'


class TicketCategory(enum.Enum):
    BILLING     = 'billing'
    TECHNICAL   = 'technical'
    ACCOUNT     = 'account'
    GENERAL     = 'general'
    FEATURE     = 'feature_request'
    BUG         = 'bug_report'


# ── Models ───────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id         = db.Column(db.Integer, primary_key=True)
    email      = db.Column(db.String(150), unique=True, nullable=False, index=True)
    name       = db.Column(db.String(100), nullable=False)
    role       = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.CUSTOMER)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active  = db.Column(db.Boolean, default=True)

    # Relationships
    submitted_tickets = db.relationship(
        'Ticket', foreign_keys='Ticket.created_by_id',
        backref='creator', lazy='dynamic'
    )
    assigned_tickets = db.relationship(
        'Ticket', foreign_keys='Ticket.assigned_to_id',
        backref='assignee', lazy='dynamic'
    )
    comments = db.relationship('Comment', backref='author', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_customer(self):
        return self.role == UserRole.CUSTOMER

    @property
    def is_agent(self):
        return self.role == UserRole.AGENT

    @property
    def is_admin(self):
        return self.role == UserRole.ADMIN

    def __repr__(self):
        return f'<User {self.email} [{self.role.value}]>'


class Ticket(db.Model):
    __tablename__ = 'tickets'

    id             = db.Column(db.Integer, primary_key=True)
    title          = db.Column(db.String(200), nullable=False)
    description    = db.Column(db.Text, nullable=False)
    status         = db.Column(db.Enum(TicketStatus), nullable=False, default=TicketStatus.OPEN)
    priority       = db.Column(db.Enum(TicketPriority), nullable=False, default=TicketPriority.MEDIUM)
    category       = db.Column(db.Enum(TicketCategory), nullable=False, default=TicketCategory.GENERAL)
    created_by_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at     = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at    = db.Column(db.DateTime, nullable=True)

    # Relationships
    comments = db.relationship('Comment', backref='ticket', lazy='dynamic',
                               cascade='all, delete-orphan', order_by='Comment.created_at')

    @property
    def status_badge(self):
        """Returns Bootstrap badge color for each status."""
        colors = {
            TicketStatus.OPEN:        'primary',
            TicketStatus.IN_PROGRESS: 'warning',
            TicketStatus.RESOLVED:    'success',
            TicketStatus.CLOSED:      'secondary',
        }
        return colors.get(self.status, 'secondary')

    @property
    def priority_badge(self):
        colors = {
            TicketPriority.LOW:    'success',
            TicketPriority.MEDIUM: 'info',
            TicketPriority.HIGH:   'warning',
            TicketPriority.URGENT: 'danger',
        }
        return colors.get(self.priority, 'secondary')

    @property
    def comment_count(self):
        return self.comments.count()

    def __repr__(self):
        return f'<Ticket #{self.id} "{self.title}" [{self.status.value}]>'


class Comment(db.Model):
    __tablename__ = 'comments'

    id         = db.Column(db.Integer, primary_key=True)
    content    = db.Column(db.Text, nullable=False)
    ticket_id  = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False)
    author_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_internal = db.Column(db.Boolean, default=False)  # Agent-only notes

    def __repr__(self):
        return f'<Comment by User#{self.author_id} on Ticket#{self.ticket_id}>'


# ── Login manager loader ──────────────────────────────────────────────────────

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

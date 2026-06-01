from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import Ticket, TicketStatus, TicketPriority, TicketCategory, Comment
from app.forms import TicketForm, CommentForm

customer_bp = Blueprint('customer', __name__)


def customer_required(f):
    """Decorator: only customers (and admins viewing) can access."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if current_user.is_agent:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@customer_bp.route('/dashboard')
@login_required
@customer_required
def dashboard():
    tickets = Ticket.query.filter_by(created_by_id=current_user.id)\
                          .order_by(Ticket.created_at.desc()).all()
    stats = {
        'total':       len(tickets),
        'open':        sum(1 for t in tickets if t.status == TicketStatus.OPEN),
        'in_progress': sum(1 for t in tickets if t.status == TicketStatus.IN_PROGRESS),
        'resolved':    sum(1 for t in tickets if t.status == TicketStatus.RESOLVED),
    }
    return render_template('customer/dashboard.html', tickets=tickets, stats=stats)


@customer_bp.route('/tickets/new', methods=['GET', 'POST'])
@login_required
@customer_required
def new_ticket():
    form = TicketForm()
    if form.validate_on_submit():
        ticket = Ticket(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            priority=TicketPriority(form.priority.data),
            category=TicketCategory(form.category.data),
            created_by_id=current_user.id,
        )
        db.session.add(ticket)
        db.session.commit()
        flash(f'Ticket #{ticket.id} submitted successfully!', 'success')
        return redirect(url_for('customer.view_ticket', ticket_id=ticket.id))

    return render_template('customer/new_ticket.html', form=form)


@customer_bp.route('/tickets/<int:ticket_id>')
@login_required
@customer_required
def view_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    # Customers can only view their own tickets
    if ticket.created_by_id != current_user.id and not current_user.is_admin:
        abort(403)

    comments = ticket.comments.filter_by(is_internal=False).all()
    form = CommentForm()
    return render_template('customer/view_ticket.html', ticket=ticket,
                           comments=comments, form=form)


@customer_bp.route('/tickets/<int:ticket_id>/comment', methods=['POST'])
@login_required
@customer_required
def add_comment(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    if ticket.created_by_id != current_user.id and not current_user.is_admin:
        abort(403)

    form = CommentForm()
    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data.strip(),
            ticket_id=ticket.id,
            author_id=current_user.id,
            is_internal=False
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment posted.', 'success')

    return redirect(url_for('customer.view_ticket', ticket_id=ticket_id))

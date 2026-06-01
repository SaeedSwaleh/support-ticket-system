from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models import Ticket, TicketStatus, TicketPriority, TicketCategory, Comment, User, UserRole
from app.forms import UpdateTicketStatusForm, CommentForm

agent_bp = Blueprint('agent', __name__)


def agent_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not (current_user.is_agent or current_user.is_admin):
            abort(403)
        return f(*args, **kwargs)
    return decorated


@agent_bp.route('/dashboard')
@login_required
@agent_required
def dashboard():
    # Filters from query params
    status_filter   = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    assigned_filter = request.args.get('assigned', '')

    query = Ticket.query

    if status_filter:
        try:
            query = query.filter_by(status=TicketStatus(status_filter))
        except ValueError:
            pass

    if priority_filter:
        try:
            query = query.filter_by(priority=TicketPriority(priority_filter))
        except ValueError:
            pass

    if assigned_filter == 'me':
        query = query.filter_by(assigned_to_id=current_user.id)
    elif assigned_filter == 'unassigned':
        query = query.filter_by(assigned_to_id=None)

    tickets = query.order_by(Ticket.created_at.desc()).all()

    stats = {
        'total':       Ticket.query.count(),
        'open':        Ticket.query.filter_by(status=TicketStatus.OPEN).count(),
        'in_progress': Ticket.query.filter_by(status=TicketStatus.IN_PROGRESS).count(),
        'resolved':    Ticket.query.filter_by(status=TicketStatus.RESOLVED).count(),
        'mine':        Ticket.query.filter_by(assigned_to_id=current_user.id).count(),
    }

    return render_template('agent/dashboard.html', tickets=tickets, stats=stats,
                           status_filter=status_filter, priority_filter=priority_filter,
                           assigned_filter=assigned_filter,
                           TicketStatus=TicketStatus, TicketPriority=TicketPriority)


@agent_bp.route('/tickets/<int:ticket_id>', methods=['GET', 'POST'])
@login_required
@agent_required
def view_ticket(ticket_id):
    ticket      = Ticket.query.get_or_404(ticket_id)
    status_form = UpdateTicketStatusForm(obj=ticket)
    comment_form = CommentForm()

    # Set current status in form
    status_form.status.data = ticket.status.value

    all_comments = ticket.comments.all()

    return render_template('agent/view_ticket.html', ticket=ticket,
                           status_form=status_form, comment_form=comment_form,
                           comments=all_comments)


@agent_bp.route('/tickets/<int:ticket_id>/status', methods=['POST'])
@login_required
@agent_required
def update_status(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    form   = UpdateTicketStatusForm()

    if form.validate_on_submit():
        new_status = TicketStatus(form.status.data)
        ticket.status = new_status

        # Track resolution time
        if new_status == TicketStatus.RESOLVED and not ticket.resolved_at:
            from datetime import datetime
            ticket.resolved_at = datetime.utcnow()

        db.session.commit()
        flash(f'Status updated to {new_status.value.replace("_", " ").title()}.', 'success')

    return redirect(url_for('agent.view_ticket', ticket_id=ticket_id))


@agent_bp.route('/tickets/<int:ticket_id>/assign', methods=['POST'])
@login_required
@agent_required
def assign_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    ticket.assigned_to_id = current_user.id
    if ticket.status == TicketStatus.OPEN:
        ticket.status = TicketStatus.IN_PROGRESS
    db.session.commit()
    flash('Ticket assigned to you.', 'success')
    return redirect(url_for('agent.view_ticket', ticket_id=ticket_id))


@agent_bp.route('/tickets/<int:ticket_id>/comment', methods=['POST'])
@login_required
@agent_required
def add_comment(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    form   = CommentForm()

    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data.strip(),
            ticket_id=ticket.id,
            author_id=current_user.id,
            is_internal=form.is_internal.data
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment posted.', 'success')

    return redirect(url_for('agent.view_ticket', ticket_id=ticket_id))

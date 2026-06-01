from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app import db
from app.models import User, Ticket, UserRole, TicketStatus, TicketCategory, TicketPriority
from app.forms import CreateAgentForm
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    # Summary counts
    stats = {
        'total_tickets':    Ticket.query.count(),
        'open':             Ticket.query.filter_by(status=TicketStatus.OPEN).count(),
        'in_progress':      Ticket.query.filter_by(status=TicketStatus.IN_PROGRESS).count(),
        'resolved':         Ticket.query.filter_by(status=TicketStatus.RESOLVED).count(),
        'closed':           Ticket.query.filter_by(status=TicketStatus.CLOSED).count(),
        'total_customers':  User.query.filter_by(role=UserRole.CUSTOMER).count(),
        'total_agents':     User.query.filter_by(role=UserRole.AGENT).count(),
        'unassigned':       Ticket.query.filter_by(assigned_to_id=None).count(),
    }

    # Tickets by category (for Chart.js)
    by_category = db.session.query(
        Ticket.category, func.count(Ticket.id)
    ).group_by(Ticket.category).all()

    # Tickets by status (for Chart.js)
    by_status = db.session.query(
        Ticket.status, func.count(Ticket.id)
    ).group_by(Ticket.status).all()

    # Tickets by priority
    by_priority = db.session.query(
        Ticket.priority, func.count(Ticket.id)
    ).group_by(Ticket.priority).all()

    # Tickets created last 7 days (trend)
    daily_counts = []
    labels = []
    for i in range(6, -1, -1):
        day = datetime.utcnow().date() - timedelta(days=i)
        count = Ticket.query.filter(
            func.date(Ticket.created_at) == day
        ).count()
        daily_counts.append(count)
        labels.append(day.strftime('%b %d'))

    # Top agents by resolved tickets
    agents = User.query.filter_by(role=UserRole.AGENT).all()
    agent_stats = []
    for agent in agents:
        agent_stats.append({
            'name':     agent.name,
            'assigned': agent.assigned_tickets.count(),
            'resolved': agent.assigned_tickets.filter_by(status=TicketStatus.RESOLVED).count(),
        })
    agent_stats.sort(key=lambda x: x['resolved'], reverse=True)

    # Recent tickets
    recent_tickets = Ticket.query.order_by(Ticket.created_at.desc()).limit(10).all()

    return render_template('admin/dashboard.html',
        stats=stats,
        by_category=[(c.value, cnt) for c, cnt in by_category],
        by_status=[(s.value, cnt) for s, cnt in by_status],
        by_priority=[(p.value, cnt) for p, cnt in by_priority],
        daily_counts=daily_counts,
        labels=labels,
        agent_stats=agent_stats,
        recent_tickets=recent_tickets
    )


@admin_bp.route('/agents')
@login_required
@admin_required
def agents():
    agents = User.query.filter_by(role=UserRole.AGENT).order_by(User.created_at.desc()).all()
    return render_template('admin/agents.html', agents=agents)


@admin_bp.route('/agents/new', methods=['GET', 'POST'])
@login_required
@admin_required
def create_agent():
    form = CreateAgentForm()
    if form.validate_on_submit():
        agent = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            role=UserRole.AGENT
        )
        agent.set_password(form.password.data)
        db.session.add(agent)
        db.session.commit()
        flash(f'Agent {agent.name} created successfully.', 'success')
        return redirect(url_for('admin.agents'))
    return render_template('admin/create_agent.html', form=form)


@admin_bp.route('/agents/<int:agent_id>/deactivate', methods=['POST'])
@login_required
@admin_required
def deactivate_agent(agent_id):
    agent = User.query.get_or_404(agent_id)
    if not agent.is_agent:
        abort(400)
    agent.is_active = False
    db.session.commit()
    flash(f'{agent.name} has been deactivated.', 'warning')
    return redirect(url_for('admin.agents'))


@admin_bp.route('/tickets')
@login_required
@admin_required
def all_tickets():
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    return render_template('admin/all_tickets.html', tickets=tickets)

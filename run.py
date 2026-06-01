from app import create_app, db
from app.models import User, Ticket, Comment
import click

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Ticket': Ticket, 'Comment': Comment}


@app.cli.command('seed')
def seed():
    """Seed the database with demo data."""
    from app.seed import seed_database
    with app.app_context():
        seed_database()


@app.cli.command('create-admin')
@click.argument('email')
@click.argument('name')
@click.argument('password')
def create_admin(email, name, password):
    """Create an admin user. Usage: flask create-admin email name password"""
    from app.models import UserRole
    user = User(email=email.lower(), name=name, role=UserRole.ADMIN)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    print(f'Admin {email} created.')


if __name__ == '__main__':
    app.run(debug=True)

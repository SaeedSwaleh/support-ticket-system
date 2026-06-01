from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models import User, TicketStatus, TicketPriority, TicketCategory, UserRole


class LoginForm(FlaskForm):
    email    = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit   = SubmitField('Sign In')


class RegisterForm(FlaskForm):
    name     = StringField('Full Name', validators=[DataRequired(), Length(2, 100)])
    email    = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(8, 128)])
    confirm  = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit   = SubmitField('Create Account')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError('Email already registered.')


class TicketForm(FlaskForm):
    title       = StringField('Title', validators=[DataRequired(), Length(5, 200)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(10)])
    priority    = SelectField('Priority', choices=[
        (TicketPriority.LOW.value,    'Low'),
        (TicketPriority.MEDIUM.value, 'Medium'),
        (TicketPriority.HIGH.value,   'High'),
        (TicketPriority.URGENT.value, 'Urgent'),
    ])
    category    = SelectField('Category', choices=[
        (TicketCategory.GENERAL.value,  'General'),
        (TicketCategory.BILLING.value,  'Billing'),
        (TicketCategory.TECHNICAL.value,'Technical'),
        (TicketCategory.ACCOUNT.value,  'Account'),
        (TicketCategory.FEATURE.value,  'Feature Request'),
        (TicketCategory.BUG.value,      'Bug Report'),
    ])
    submit = SubmitField('Submit Ticket')


class UpdateTicketStatusForm(FlaskForm):
    status = SelectField('Status', choices=[
        (TicketStatus.OPEN.value,        'Open'),
        (TicketStatus.IN_PROGRESS.value, 'In Progress'),
        (TicketStatus.RESOLVED.value,    'Resolved'),
        (TicketStatus.CLOSED.value,      'Closed'),
    ])
    submit = SubmitField('Update Status')


class CommentForm(FlaskForm):
    content     = TextAreaField('Comment', validators=[DataRequired(), Length(1, 2000)])
    is_internal = BooleanField('Internal note (agents only)')
    submit      = SubmitField('Post Comment')


class CreateAgentForm(FlaskForm):
    name     = StringField('Full Name', validators=[DataRequired(), Length(2, 100)])
    email    = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(8, 128)])
    submit   = SubmitField('Create Agent')

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError('Email already registered.')

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, DecimalField, DateField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, NumberRange, Optional
from models.user import User

class RegistrationForm(FlaskForm):
    """Form for registering new users."""
    username = StringField('Username', 
                           validators=[DataRequired(), Length(min=2, max=30)])
    email = StringField('Email', 
                        validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', 
                             validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', 
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        """Custom validator to check if username is unique."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose a different one.')

    def validate_email(self, email):
        """Custom validator to check if email is unique."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already registered. Please login instead.')

class LoginForm(FlaskForm):
    """Form for logging in existing users."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class IncomeForm(FlaskForm):
    """Form for adding or editing income records."""
    amount = DecimalField('Amount (₹)', validators=[DataRequired(), NumberRange(min=0.01, message="Amount must be positive.")])
    source = StringField('Source', validators=[DataRequired(), Length(max=100)])
    category = SelectField('Category', choices=[
        ('Salary', 'Salary'),
        ('Freelance', 'Freelance/Contract'),
        ('Investments', 'Investments'),
        ('Gifts', 'Gifts'),
        ('Refunds', 'Refunds'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[Length(max=255)])
    submit = SubmitField('Save Income')

class ExpenseForm(FlaskForm):
    """Form for adding or editing expense records."""
    amount = DecimalField('Amount (₹)', validators=[DataRequired(), NumberRange(min=0.01, message="Amount must be positive.")])
    category = SelectField('Category', choices=[
        ('Food', 'Food'),
        ('Rent', 'Rent/Mortgage'),
        ('Utilities', 'Utilities'),
        ('Entertainment', 'Entertainment'),
        ('Transport', 'Transport'),
        ('Healthcare', 'Healthcare'),
        ('Education', 'Education'),
        ('Shopping', 'Shopping'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[Length(max=255)])
    submit = SubmitField('Save Expense')

class BudgetForm(FlaskForm):
    """Form for defining or modifying category budgets."""
    category = SelectField('Category', choices=[
        ('Food', 'Food'),
        ('Rent', 'Rent/Mortgage'),
        ('Utilities', 'Utilities'),
        ('Entertainment', 'Entertainment'),
        ('Transport', 'Transport'),
        ('Healthcare', 'Healthcare'),
        ('Education', 'Education'),
        ('Shopping', 'Shopping'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    amount = DecimalField('Budget Limit (₹)', validators=[DataRequired(), NumberRange(min=0.01, message="Budget limit must be positive.")])
    month = SelectField('Month', coerce=int, choices=[
        (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
        (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
        (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December')
    ], validators=[DataRequired()])
    year = SelectField('Year', coerce=int, choices=[
        (2026, '2026'), (2027, '2027'), (2028, '2028'), (2029, '2029'), (2030, '2030')
    ], validators=[DataRequired()])
    submit = SubmitField('Save Budget')

class SavingsGoalForm(FlaskForm):
    """Form for creating or editing savings goals."""
    goal_name = StringField('Goal Name', validators=[DataRequired(), Length(max=100)])
    target_amount = DecimalField('Target Amount (₹)', validators=[DataRequired(), NumberRange(min=0.01, message="Target must be positive.")])
    current_amount = DecimalField('Current Amount Saved (₹)', validators=[DataRequired(), NumberRange(min=0.00, message="Saved amount cannot be negative.")], default=0.00)
    target_date = DateField('Target Date (Optional)', validators=[Optional()])
    submit = SubmitField('Save Goal')

class SavingsContributionForm(FlaskForm):
    """Form to add money to an existing savings goal."""
    amount = DecimalField('Contribution Amount (₹)', validators=[DataRequired(), NumberRange(min=0.01, message="Contribution must be positive.")])
    submit = SubmitField('Add to Savings')

class ProfileForm(FlaskForm):
    """Form for updating user profile settings."""
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=30)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('New Password (leave blank to keep current)', validators=[Optional(), Length(min=6)])
    confirm_password = PasswordField('Confirm New Password', validators=[EqualTo('password')])
    submit = SubmitField('Update Profile')

    def validate_username(self, username):
        from flask_login import current_user
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('That username is taken. Please choose a different one.')

    def validate_email(self, email):
        from flask_login import current_user
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('That email is already registered to another account.')

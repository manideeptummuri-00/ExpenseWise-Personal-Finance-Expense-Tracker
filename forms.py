from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, SelectField, DateField, IntegerField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange


class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        'Confirm Password', validators=[DataRequired(), EqualTo('password')]
    )


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])


class CategoryForm(FlaskForm):
    name = StringField('Category Name', validators=[DataRequired(), Length(max=50)])
    icon = SelectField(
        'Icon',
        choices=[
            ('tag', 'Tag'), ('utensils', 'Food'), ('car', 'Transport'),
            ('home', 'Housing'), ('film', 'Entertainment'), ('heart', 'Health'),
            ('book', 'Education'), ('shopping-bag', 'Shopping'), ('zap', 'Utilities'),
        ],
    )


class ExpenseForm(FlaskForm):
    amount = FloatField('Amount', validators=[DataRequired(), NumberRange(min=0.01)])
    description = StringField('Description', validators=[Length(max=200)])
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])


class BudgetForm(FlaskForm):
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    amount = FloatField('Monthly Budget Amount', validators=[DataRequired(), NumberRange(min=0.01)])
    month = SelectField('Month', coerce=int, choices=[(i, i) for i in range(1, 13)])
    year = IntegerField('Year', validators=[DataRequired()])

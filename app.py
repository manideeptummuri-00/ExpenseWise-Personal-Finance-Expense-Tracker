from datetime import datetime, date
from calendar import month_name

from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)
from sqlalchemy import extract, func

from config import Config
from models import db, User, Category, Expense, Budget
from forms import RegisterForm, LoginForm, CategoryForm, ExpenseForm, BudgetForm

DEFAULT_CATEGORIES = [
    ('Food', 'utensils'), ('Transport', 'car'), ('Housing', 'home'),
    ('Entertainment', 'film'), ('Health', 'heart'), ('Shopping', 'shopping-bag'),
    ('Utilities', 'zap'), ('Education', 'book'),
]

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------------------------------------------------- AUTH -----

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return render_template('register.html', form=form)
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken.', 'danger')
            return render_template('register.html', form=form)

        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()  # get user.id before commit

        for name, icon in DEFAULT_CATEGORIES:
            db.session.add(Category(name=name, icon=icon, user_id=user.id))

        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


# ----------------------------------------------------------- DASHBOARD -----

@app.route('/dashboard')
@login_required
def dashboard():
    today = date.today()
    month, year = today.month, today.year

    expenses_this_month = Expense.query.filter(
        Expense.user_id == current_user.id,
        extract('month', Expense.date) == month,
        extract('year', Expense.date) == year,
    ).all()

    total_spent = sum(e.amount for e in expenses_this_month)

    by_category = (
        db.session.query(Category.name, func.sum(Expense.amount))
        .join(Expense, Expense.category_id == Category.id)
        .filter(
            Expense.user_id == current_user.id,
            extract('month', Expense.date) == month,
            extract('year', Expense.date) == year,
        )
        .group_by(Category.name)
        .all()
    )

    budgets = Budget.query.filter_by(user_id=current_user.id, month=month, year=year).all()
    total_budget = sum(b.amount for b in budgets)

    budget_progress = []
    for b in budgets:
        spent = sum(e.amount for e in expenses_this_month if e.category_id == b.category_id)
        pct = round((spent / b.amount) * 100, 1) if b.amount else 0
        budget_progress.append({
            'category': b.category.name,
            'budget': b.amount,
            'spent': spent,
            'pct': min(pct, 100),
            'over': spent > b.amount,
        })

    last_6_months = []
    for i in range(5, -1, -1):
        m = month - i
        y = year
        while m <= 0:
            m += 12
            y -= 1
        total = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == current_user.id,
            extract('month', Expense.date) == m,
            extract('year', Expense.date) == y,
        ).scalar() or 0
        last_6_months.append({'label': f'{month_name[m][:3]} {y}', 'total': round(total, 2)})

    recent_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(
        Expense.date.desc(), Expense.created_at.desc()
    ).limit(8).all()

    return render_template(
        'dashboard.html',
        total_spent=round(total_spent, 2),
        total_budget=round(total_budget, 2),
        by_category=by_category,
        budget_progress=budget_progress,
        trend=last_6_months,
        recent_expenses=recent_expenses,
        current_month_label=f'{month_name[month]} {year}',
    )


# -------------------------------------------------------------- EXPENSES ---

@app.route('/expenses')
@login_required
def expenses():
    category_id = request.args.get('category_id', type=int)
    query = Expense.query.filter_by(user_id=current_user.id)
    if category_id:
        query = query.filter_by(category_id=category_id)
    expense_list = query.order_by(Expense.date.desc()).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()
    return render_template(
        'expenses.html', expenses=expense_list, categories=categories,
        selected_category=category_id,
    )


@app.route('/expenses/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    form = ExpenseForm()
    form.category_id.choices = [
        (c.id, c.name) for c in Category.query.filter_by(user_id=current_user.id).all()
    ]
    if request.method == 'GET':
        form.date.data = date.today()

    if form.validate_on_submit():
        expense = Expense(
            amount=form.amount.data,
            description=form.description.data,
            date=form.date.data,
            category_id=form.category_id.data,
            user_id=current_user.id,
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added.', 'success')
        return redirect(url_for('expenses'))
    return render_template('expense_form.html', form=form, title='Add Expense')


@app.route('/expenses/<int:expense_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    form = ExpenseForm(obj=expense)
    form.category_id.choices = [
        (c.id, c.name) for c in Category.query.filter_by(user_id=current_user.id).all()
    ]
    if form.validate_on_submit():
        expense.amount = form.amount.data
        expense.description = form.description.data
        expense.date = form.date.data
        expense.category_id = form.category_id.data
        db.session.commit()
        flash('Expense updated.', 'success')
        return redirect(url_for('expenses'))
    return render_template('expense_form.html', form=form, title='Edit Expense')


@app.route('/expenses/<int:expense_id>/delete', methods=['POST'])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted.', 'info')
    return redirect(url_for('expenses'))


# ------------------------------------------------------------ CATEGORIES ---

@app.route('/categories', methods=['GET', 'POST'])
@login_required
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        if Category.query.filter_by(name=form.name.data, user_id=current_user.id).first():
            flash('Category already exists.', 'danger')
        else:
            db.session.add(Category(name=form.name.data, icon=form.icon.data, user_id=current_user.id))
            db.session.commit()
            flash('Category added.', 'success')
        return redirect(url_for('categories'))
    category_list = Category.query.filter_by(user_id=current_user.id).all()
    return render_template('categories.html', form=form, categories=category_list)


@app.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
def delete_category(category_id):
    category = Category.query.filter_by(id=category_id, user_id=current_user.id).first_or_404()
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted.', 'info')
    return redirect(url_for('categories'))


# --------------------------------------------------------------- BUDGETS ---

@app.route('/budgets', methods=['GET', 'POST'])
@login_required
def budgets():
    form = BudgetForm()
    form.category_id.choices = [
        (c.id, c.name) for c in Category.query.filter_by(user_id=current_user.id).all()
    ]
    if request.method == 'GET':
        today = date.today()
        form.month.data = today.month
        form.year.data = today.year

    if form.validate_on_submit():
        existing = Budget.query.filter_by(
            user_id=current_user.id, category_id=form.category_id.data,
            month=form.month.data, year=form.year.data,
        ).first()
        if existing:
            existing.amount = form.amount.data
            flash('Budget updated.', 'success')
        else:
            db.session.add(Budget(
                amount=form.amount.data, month=form.month.data, year=form.year.data,
                category_id=form.category_id.data, user_id=current_user.id,
            ))
            flash('Budget set.', 'success')
        db.session.commit()
        return redirect(url_for('budgets'))

    budget_list = Budget.query.filter_by(user_id=current_user.id).order_by(
        Budget.year.desc(), Budget.month.desc()
    ).all()
    return render_template('budgets.html', form=form, budgets=budget_list)


@app.route('/budgets/<int:budget_id>/delete', methods=['POST'])
@login_required
def delete_budget(budget_id):
    budget = Budget.query.filter_by(id=budget_id, user_id=current_user.id).first_or_404()
    db.session.delete(budget)
    db.session.commit()
    flash('Budget deleted.', 'info')
    return redirect(url_for('budgets'))


# ------------------------------------------------------------- JSON API ----

@app.route('/api/chart-data')
@login_required
def chart_data():
    """Small JSON API endpoint - handy to demonstrate API design skills."""
    today = date.today()
    by_category = (
        db.session.query(Category.name, func.sum(Expense.amount))
        .join(Expense, Expense.category_id == Category.id)
        .filter(
            Expense.user_id == current_user.id,
            extract('month', Expense.date) == today.month,
            extract('year', Expense.date) == today.year,
        )
        .group_by(Category.name)
        .all()
    )
    return jsonify({
        'labels': [c[0] for c in by_category],
        'values': [round(c[1], 2) for c in by_category],
    })


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)

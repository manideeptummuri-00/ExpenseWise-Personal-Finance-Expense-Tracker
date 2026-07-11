# ExpenseWise — Personal Finance & Expense Tracker

A full-stack web application for tracking personal expenses, managing category-wise
monthly budgets, and visualizing spending trends — built with **Flask** and **SQL**
(SQLAlchemy ORM).

## Features

- **User authentication** — secure registration/login with hashed passwords (Flask-Login + Werkzeug)
- **Expense management** — add, edit, delete, and filter expenses by category
- **Custom categories** — each user gets default categories and can add their own
- **Monthly budgets** — set a budget per category per month, with live progress bars
  and over-budget warnings
- **Dashboard analytics**
  - Doughnut chart of spending by category (current month)
  - 6-month spending trend line chart
  - Total spent / total budget / remaining at a glance
  - Recent transactions table
- **JSON API endpoint** (`/api/chart-data`) demonstrating REST-style API design
- **Relational database** — normalized schema (Users → Categories → Expenses/Budgets)
  using SQLAlchemy ORM, works with SQLite out of the box or Postgres/MySQL via `DATABASE_URL`

## Tech Stack

| Layer      | Technology                         |
|------------|-------------------------------------|
| Backend    | Python, Flask                      |
| Database   | SQLAlchemy ORM + SQLite (swappable for PostgreSQL/MySQL) |
| Auth       | Flask-Login, Werkzeug password hashing |
| Forms      | Flask-WTF / WTForms (CSRF protected) |
| Frontend   | Jinja2, Bootstrap 5, Chart.js       |

## Project Structure

```
expense_tracker/
├── app.py              # Routes & application logic
├── models.py            # SQLAlchemy models (User, Category, Expense, Budget)
├── forms.py              # WTForms form classes
├── config.py             # App configuration
├── requirements.txt
├── templates/            # Jinja2 HTML templates
└── static/
    └── css/style.css
```

## Setup & Run Locally

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app (creates the SQLite DB automatically on first run)
python app.py
```

Then open **http://127.0.0.1:5000** in your browser, sign up, and start tracking.

## Database Schema (simplified)

```
User (1) ──< Category (1) ──< Expense
  │                │
  │                └──< Budget
  └──< Expense
  └──< Budget
```

- `Expense` belongs to a `User` and a `Category`
- `Budget` is scoped per `User`, `Category`, `month`, `year`

## Possible Extensions (good talking points in an interview)

- Export expenses to CSV/PDF
- Recurring expenses / subscriptions tracking
- Multi-currency support
- Email/notification alerts when nearing budget limit
- Deploy to Render/Railway/Heroku with PostgreSQL

## Resume Bullet Points

You can adapt these for your resume:

- Built a full-stack expense tracking web app using **Flask** and **SQLAlchemy**,
  implementing user authentication, RESTful routes, and a normalized relational
  schema across 4 related tables.
- Designed budget-tracking logic with real-time progress indicators and
  over-budget alerts, using SQL aggregate queries (`GROUP BY`, `SUM`) to compute
  category-wise and month-over-month spending trends.
- Implemented interactive data visualizations (Chart.js) fed by a custom
  JSON API endpoint, and secured all forms with CSRF protection (Flask-WTF).

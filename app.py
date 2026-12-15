import os

from decimal import Decimal, InvalidOperation
from datetime import datetime
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, check_email, check_phone, zar

# Configure application
app = Flask(__name__)

# Filter
app.jinja_env.filters["zar"] = zar

# Configure session to use filesystem
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 library to use SQLite database
db = SQL("sqlite:///randscope.db")

@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/logout")
def logout():
    session.clear()

    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    # Forget any user id
    session.clear()

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email:
            return apology("Please enter an email address", 403)
        elif not password:
            return apology("Please enter a password", 403)

        email = check_email(email)

        if not email:
            return apology("Please enter a valid email address", 400)

        rows = db.execute(
            "SELECT id, password_hash FROM users WHERE email = ?", email
        )

        if len(rows) != 1 or not check_password_hash(
            rows[0]["password_hash"], password
        ):
            return apology("Invalid email address and/or password", 403)

        session["user_id"] = rows[0]["id"]

        return redirect("/")
    else:
        return render_template("login.html")

    
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        first_name = request.form.get("firstname", "").strip()
        last_name = request.form.get("lastname", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not first_name or not last_name or not email or not password or not confirmation:
            return apology("Please ensure all required fields are filled in", 400)

        email = check_email(email)

        if not email:
            return apology("Please enter a valid email address", 400)

        if phone and not check_phone(phone):
            return apology("Please enter a valid phone number", 400)

        if password != confirmation:
            return apology("Password do not match", 400)

        try:
            user_id = db.execute("INSERT INTO users (first_name, last_name, email, phone, password_hash) VALUES (?, ?, ?, ?, ?)",
                             first_name, last_name, email, phone, generate_password_hash(password))
        except ValueError:
            return apology("User already exists", 400)

        session["user_id"] = user_id
        return redirect("/")
    else:
        return render_template("signup.html")


@app.route("/")
@login_required
def index():
    current_month = datetime.now().strftime("%Y-%m")

    income = db.execute("SELECT COALESCE(SUM(amount_cents), 0) AS total FROM transactions WHERE type = 'income' AND user_id = ? AND strftime('%Y-%m', date) = ?", 
                        session["user_id"], current_month)
    
    expenses = db.execute("SELECT COALESCE(SUM(amount_cents), 0) AS total FROM transactions WHERE type = 'expense' AND user_id = ? AND strftime('%Y-%m', date) = ?", 
                          session["user_id"], current_month)

    income_cents = income[0]["total"]
    expenses_cents = expenses[0]["total"]

    balance_cents = income_cents - expenses_cents

    budget_limit_cents = db.execute("SELECT budget_limit_cents FROM users WHERE id = ?", session["user_id"])[0]["budget_limit_cents"]

    if budget_limit_cents is None:
        budget_remaining_cents = None
    else:
        budget_remaining_cents = budget_limit_cents - expenses_cents

    if budget_limit_cents is not None:
        budget_percentage = (expenses_cents / budget_limit_cents) * 100
        budget_progress_width = min(budget_percentage, 100)

        if budget_percentage >= 90:
            budget_status = "danger"
        elif budget_percentage >= 70:
            budget_status = "warning"
        else:
            budget_status = "safe"
    else:
        budget_percentage = None
        budget_progress_width = 0
        budget_status = "safe"
    
    recent_transactions = db.execute("SELECT description, category, type, amount_cents, date FROM transactions where user_id = ? ORDER BY date DESC, id DESC", 
                                     session["user_id"])
    
    return render_template("index.html", income_cents=income_cents, expenses_cents=expenses_cents, balance_cents=balance_cents, 
                           budget_limit_cents=budget_limit_cents, budget_remaining_cents=budget_remaining_cents, recent_transactions = recent_transactions, 
                           budget_percentage=budget_percentage, budget_progress_width = budget_progress_width, budget_status=budget_status)

INCOME_CATEGORIES = ["salary", "freelance", "business", "other"]

EXPENSE_CATEGORIES = [
    "groceries",
    "transport",
    "entertainment",
    "utilities",
    "shopping",
    "healthcare",
    "business",
    "other"
]

MAX_AMOUNT_CENTS = 9_223_372_036_854_775_807


@app.route("/transactions", methods=["GET", "POST"])
@login_required
def transactions():
    if request.method == "POST":
        description = request.form.get("description", "").strip()
        transaction_type = request.form.get("type", "").strip()
        amount = request.form.get("amount", "").strip()
        category = request.form.get("category", "").strip()
        date = request.form.get("date", "").strip()

        if not description or not transaction_type or not amount or not category or not date:
            return apology("Please ensure all fields are filled in", 400)

        if transaction_type not in ["income", "expense"]:
            return apology("Please select a valid transaction type", 400)

        if transaction_type == "income" and category not in INCOME_CATEGORIES:
            return apology("Please select a valid income category", 400)

        if transaction_type == "expense" and category not in EXPENSE_CATEGORIES:
            return apology("Please select a valid expense category", 400)

        try:
            amount_decimal = Decimal(amount)
        except InvalidOperation:
            return apology("Please enter a valid amount", 400)


        if not amount_decimal.is_finite() or amount_decimal <= 0:
            return apology("Please input a valid amount", 400)

        if amount_decimal > Decimal(MAX_AMOUNT_CENTS) / 100:
            return apology("Amount is too large", 400)

        amount_cents = amount_decimal * 100

        if amount_cents != amount_cents.to_integral_value():
            return apology("Amount cannot have more than two decimal places", 400)
        
        amount_cents = int(amount_cents)

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return apology("Please enter a valid date", 400)
        
        db.execute("INSERT INTO transactions (user_id, description, type, amount_cents, category, date) VALUES (?, ?, ?, ?, ?, ?)",
                   session["user_id"], description, transaction_type, amount_cents, category, date)
        
        return redirect("/transactions")
    else:
        rows = db.execute("SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC, id DESC", session["user_id"])

        return render_template("transactions.html", rows=rows)


@app.route("/budget", methods=["GET", "POST"])
@login_required
def budget():
    if request.method == "POST":
        budget = request.form.get("budget", "").strip()

        if not budget:
            return apology("Please enter a budget amount", 400)

        try:
            budget_decimal = Decimal(budget)
        except InvalidOperation:
            return apology("Please enter a valid budget", 400)

        if not budget_decimal.is_finite() or budget_decimal <= 0:
            return apology("Please enter a valid budget", 400)

        if budget_decimal > Decimal(MAX_AMOUNT_CENTS) / 100:
            return apology("Budget is too large", 400)
        
        budget_cents = budget_decimal * 100
        
        if budget_cents != budget_cents.to_integral_value():
            return apology("Budget cannot have more than two decimal places", 400)
        
        budget_cents = int(budget_cents)

        db.execute("UPDATE users SET budget_limit_cents = ? WHERE id = ?", budget_cents, session["user_id"])

        return redirect("/budget")
    else:
        current_month = datetime.now().strftime("%Y-%m")
        
        budget_limit_cents = db.execute("SELECT budget_limit_cents FROM users WHERE id = ?", session["user_id"])[0]["budget_limit_cents"]
        total_spent_cents = db.execute("SELECT COALESCE(SUM(amount_cents), 0) AS total FROM transactions WHERE type = 'expense' AND user_id = ? AND strftime('%Y-%m', date) = ?", 
                                  session["user_id"], current_month)[0]["total"]            

        if budget_limit_cents is None:
            budget_remaining_cents = None
            budget_percentage = None
            budget_progress_width = 0
            budget_status = "safe"
        else:
            budget_remaining_cents = budget_limit_cents - total_spent_cents
            budget_percentage = (total_spent_cents / budget_limit_cents) * 100
            budget_progress_width = min(budget_percentage, 100)

            if budget_percentage >= 90:
                budget_status = "danger"
            elif budget_percentage >= 70:
                budget_status = "warning"
            else:
                budget_status = "safe"
        
        return render_template("budget.html", budget_limit_cents=budget_limit_cents, total_spent_cents=total_spent_cents, 
                               budget_remaining_cents=budget_remaining_cents, budget_percentage=budget_percentage,
                               budget_progress_width=budget_progress_width, budget_status=budget_status)


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        form_type = request.form.get("form_type")

        if form_type == "profile":
        # Personal Details
            first_name = request.form.get("first-name", "").strip()
            last_name = request.form.get("last-name", "").strip()
            email = request.form.get("email", "").strip()
            phone = request.form.get("phone", "").strip()

            if not first_name or not last_name or not email:
                return apology("Please ensure all required fields are filled in", 400)

            email = check_email(email)

            if not email:
                return apology("Please enter a valid email address", 400)

            existing_email = db.execute("SELECT id FROM users WHERE email = ? AND id != ?", email, session["user_id"])

            if existing_email:
                return apology("Email address is already in use", 400)

            if phone and not check_phone(phone):
                return apology("Please enter a valid phone number", 400)

            db.execute("UPDATE users SET first_name = ?, last_name = ?, email = ?, phone = ? WHERE id = ?", 
                       first_name, last_name, email, phone, session["user_id"])
        elif form_type == "password":
            # Security
            current_password = request.form.get("current-password", "")
            new_password = request.form.get("new-password", "")
            new_confirmation = request.form.get("confirm-password", "")

            if not current_password or not new_password or not new_confirmation:
                return apology("Please ensure all fields are filled in", 400)

            password = db.execute("SELECT password_hash FROM users WHERE id = ?", session["user_id"])[0]["password_hash"]

            if not check_password_hash(password, current_password):
                return apology("Current password is incorrect", 400)

            if new_password != new_confirmation:
                return apology("Passwords do not match", 400)

            db.execute("UPDATE users SET password_hash = ? WHERE id = ?", generate_password_hash(new_password), session["user_id"])
        else:
            return apology("Invalid settings request", 400)

        return redirect("/settings")
    else:
        user = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])[0]
        
        return render_template("settings.html", user=user)
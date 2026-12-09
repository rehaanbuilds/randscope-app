import os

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
        firstname = request.form.get("firstname", "").strip()
        lastname = request.form.get("lastname", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not firstname or not lastname or not email or not password or not confirmation:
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
                             firstname, lastname, email, phone, generate_password_hash(password))
        except ValueError:
            return apology("User already exists", 400)

        session["user_id"] = user_id
        return redirect("/")
    else:
        return render_template("signup.html")


@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/transactions", methods=["GET", "POST"])
@login_required
def transactions():
    return render_template("transactions.html")


@app.route("/budget")
@login_required
def budget():
    return render_template("budget.html")
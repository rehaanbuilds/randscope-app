import requests
import re

from flask import redirect, render_template, session
from functools import wraps
from email_validator import validate_email, EmailNotValidError


def apology(message, code=400):
    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [
            ("-", "--"),
            (" ", "-"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html", top=code, bottom=escape(message)), code


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

def check_email(email):
    try:
        return validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError:
        return None


def check_phone(phone):
    pattern = r"^(?:(?:0|\+27 )[6-8][0-9] [0-9]{3} [0-9]{4}|(?:0|\+27)[6-8][0-9]{8})$"
    return bool(re.fullmatch(pattern, phone.strip()))

def zar(value):
    return f"R{value:,.2f}"
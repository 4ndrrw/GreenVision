from flask import Blueprint, request, redirect, render_template, session, flash, url_for
from werkzeug.security import check_password_hash
from app.models.user import User
from app.utils.database import db

auth_bp = Blueprint("auth", __name__)

# -----------------------
# USER REGISTRATION
# -----------------------
@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Handles new user account creation.
    Validates input and persists credentials to the database.
    """
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    # Basic server-side validation
    if not username or not password:
        flash("Please fill out all fields.", "register_general_error")
        return redirect(url_for("main.register"))

    # Check for duplicate identity
    if User.find_by_username(username):
        flash("Username already exists.", "register_username_error")
        return redirect(url_for("main.register"))

    # Persist the new user
    User.create(username, password)
    flash("Account created! Please log in to continue.", "register_success")
    return redirect(url_for("main.login"))


# ---------------------------
# USERNAME AVAILABILITY API
# ---------------------------
@auth_bp.route("/api/check_username")
def api_check_username():
    """
    An asynchronous endpoint for the registration form.
    Returns JSON indicating if a username is already taken.
    """
    username = request.args.get("username", "").strip()

    if not username:
        return {"exists": False}

    user = User.find_by_username(username)
    return {"exists": user is not None}


# -----------------------
# USER LOGIN
# -----------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticates returning users.
    Establishes a secure session upon successful verification.
    """
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    # Field validation
    if not username:
        flash("Please enter your username.", "login_username_error")
        return redirect(url_for("main.login"))

    if not password:
        flash("Please enter your password.", "login_password_error")
        return redirect(url_for("main.login"))

    # Verify credentials
    user = User.find_by_username(username)

    if user is None:
        flash("Username does not exist.", "login_username_error")
        return redirect(url_for("main.login"))

    # Verify hashed password
    if not check_password_hash(user.password, password):
        flash("Incorrect password.", "login_password_error")
        return redirect(url_for("main.login"))

    # Success: Establish session
    session["user_id"] = user.id
    session["username"] = user.username
    flash(f"Welcome back, {username}!", "login_success")
    
    return redirect(url_for("main.home"))


# -----------------------
# USER LOGOUT
# -----------------------
@auth_bp.route("/logout")
def logout():
    """
    Terminates the current user session.
    """
    session.clear()
    flash("You have been logged out safely.", "logout_success")
    return redirect(url_for("main.login"))
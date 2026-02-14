from flask import Blueprint, request, redirect, render_template, session, flash, url_for
from werkzeug.security import check_password_hash
from app.models.user import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please fill out all fields.", "error")
            return redirect(url_for("auth.register"))

        if User.find_by_username(username):
            flash("Username already exists.", "error")
            return redirect(url_for("auth.register"))

        User.create(username, password)
        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth.html", mode="register", title="Join | GreenVision AI")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username:
            flash("Please enter your username.", "error")
            return redirect(url_for("auth.login"))
        if not password:
            flash("Please enter your password.", "error")
            return redirect(url_for("auth.login"))

        user = User.find_by_username(username)
        if user is None:
            flash("Username does not exist.", "error")
            return redirect(url_for("auth.login"))

        if not check_password_hash(user.password, password):
            flash("Incorrect password.", "error")
            return redirect(url_for("auth.login"))

        session["user_id"] = user.id
        session["username"] = user.username
        flash(f"Welcome back, {username}!", "success")
        return redirect(url_for("main.home"))

    return render_template("auth.html", mode="login", title="Login | GreenVision AI")

@auth_bp.route("/api/check_username")
def api_check_username():
    username = request.args.get("username", "").strip()
    if not username:
        return {"exists": False}
    user = User.find_by_username(username)
    return {"exists": user is not None}

@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out safely.", "success")
    return redirect(url_for("auth.login"))
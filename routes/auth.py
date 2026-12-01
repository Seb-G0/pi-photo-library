from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_user, logout_user

from models.user import User
from utils.access import limiter

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per 15 minutes", methods=["POST"], deduct_when=lambda response: response.status_code == 401)
def login():
    if request.method == "GET":
        return render_template("login.html")
    user = User.find(request.form["username"])
    if user and user.is_active and user.check_password(request.form["password"]):
        login_user(user, remember=True)
        return redirect(url_for("photos.stream"))
    return render_template("login.html", failed=True), 401


@bp.post("/logout")
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

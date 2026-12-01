from flask import abort, redirect, request, url_for
from flask_limiter import Limiter
from flask_login import LoginManager, current_user

from models.user import User

PUBLIC_ENDPOINTS = {"auth.login", "static"}

login_manager = LoginManager()
limiter = Limiter(lambda: request.headers.get("CF-Connecting-IP", request.remote_addr), storage_uri="memory://")


@login_manager.user_loader
def load_user(user_id):
    user = User.get(int(user_id))
    return user if user and user.is_active else None


def require_login():
    if request.endpoint not in PUBLIC_ENDPOINTS and not current_user.is_authenticated:
        return redirect(url_for("auth.login"))


def allowed(model, id, rule):
    item = model.get_or_404(id)
    if not rule(item, current_user):
        abort(403)
    return item

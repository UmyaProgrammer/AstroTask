"""Main blueprint — pages that render HTML, not JSON.

The routes here are pure render_template() calls. Auth/API logic lives
in blueprints/auth.py. Authenticated pages pass `user=g.user.to_dict()`
to the template; base.html picks it up and injects window.AT_USER.

If the user is already logged in and hits /login or /register, we
redirect them to /dashboard. That's a UX nicety, not a security
control — the auth checks happen in the API routes.
"""

from flask import Blueprint  # , render_template, g, redirect, url_for, session
# from utils.decorators import login_required
# from models.user import User

main_bp = Blueprint("main", __name__)


# ==========================================================
# Public pages — no login required
# ==========================================================

@main_bp.route("/")
def index():
    """Landing page.

    TODO:
      1. return render_template("index.html").

    NOTE: even unauthenticated users see this page. Don't pass any
    sensitive data into the template context.
    """
    raise NotImplementedError("STEP 3: render index.html")


@main_bp.route("/login")
def login():
    """Show the login form.

    The actual login POST is /api/login (in blueprints/auth.py).
    This route only renders the page.

    TODO:
      1. If session.get('user_id') is set, redirect to main.dashboard
         (already logged in — don't show them the login form).
      2. Otherwise, render_template("login.html").
    """
    raise NotImplementedError("STEP 3: render login.html")


@main_bp.route("/register")
def register():
    """Show the register form. (POST goes to /api/register.)

    TODO: same shape as login() — redirect if already logged in,
    otherwise render the template.
    """
    raise NotImplementedError("STEP 3: render register.html")


# ==========================================================
# Authenticated pages — wrapped with @login_required
# ==========================================================

@main_bp.route("/dashboard")
# @login_required
def dashboard():
    """Mission log.

    TODO:
      1. Apply @login_required (uncomment the decorator above).
      2. Build the user dict: user = g.user.to_dict()
      3. return render_template("dashboard.html", user=user)

    The `user` kwarg is what base.html's {% if user %} block reads to
    inject window.AT_USER. Without it, the frontend has no idea who
    is logged in (until it makes its first API call).
    """
    raise NotImplementedError("STEP 3: render dashboard.html with user context")


@main_bp.route("/settings")
# @login_required
def settings():
    """Profile / preferences page.

    TODO: same pattern as dashboard — apply @login_required, build user
    dict, render_template with user context.
    """
    raise NotImplementedError("STEP 3: render settings.html with user context")


@main_bp.route("/change-password")
# @login_required
def change_password():
    """Security clearance page (shows the change-password form).

    TODO: same pattern. Note the function is named change_password
    (Python identifier) but the route is /change-password (URL).
    """
    raise NotImplementedError("STEP 3: render change-password.html with user context")

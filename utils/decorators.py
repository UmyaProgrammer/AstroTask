"""Auth decorators.

@login_required wraps a view function so that requests without a valid
session are rejected before the view runs. We hand-roll this rather than
using Flask-Login because the implementation is short and learning it
beats hiding it behind a library.
"""

# from functools import wraps
# from flask import session, request, redirect, jsonify, g
# from models.user import User


def login_required(view_func):
    """Reject requests that don't have a valid session.

    Behavior:
      - HTML pages (anything outside /api): redirect to /login on miss.
      - JSON/API routes (path starts with /api): return 401 JSON on miss.
      - On hit: stash the User on flask.g so the view can read g.user.

    -----------------------------------------------------------
    THREAT MODEL
    -----------------------------------------------------------
    - Forged identity. Attacker tries to pass a user_id in headers,
      body, or URL.
      → Mitigation: ONLY trust session['user_id'], which is sealed
        by SECRET_KEY. Never read user identity from anywhere else.
    - Stale session. user_id in session points to a deleted user.
      → Mitigation: actually load the user from DB; if not found,
        clear the session and treat as unauthenticated.
    - Privilege confusion. View functions accidentally trust that
      `current_user is anyone valid` is the same as `is the owner`.
      → Mitigation: this decorator ONLY proves "logged in".
        Ownership (IDOR) is enforced separately, in the SQL of every
        task query. See blueprints/tasks.py for the pattern.

    -----------------------------------------------------------
    YOUR TODO LIST (do in order)
    -----------------------------------------------------------
    1. Use functools.wraps(view_func) on the inner function so Flask
       sees the original name when registering the route.
    2. In the inner function, read session.get('user_id').
    3. If missing: branch on request.path.startswith('/api'):
         - True  → return jsonify({"error": "Authentication required"}), 401
         - False → return redirect(url_for('main.login'))
    4. If present: load the user with User.find_by_id(user_id).
       If load returns None (deleted account, stale session):
         - session.clear()
         - same branch as step 3 (unauthenticated response).
    5. Stash the user on flask.g.user so views can read g.user.
    6. Return view_func(*args, **kwargs).

    -----------------------------------------------------------
    HINTS
    -----------------------------------------------------------
    - The decorator returns a NEW function. Pattern:
        def login_required(view_func):
            @wraps(view_func)
            def wrapper(*args, **kwargs):
                ...
                return view_func(*args, **kwargs)
            return wrapper
    - flask.g is request-scoped storage. Set g.user once here; every
      view in this request can read it without re-querying.

    -----------------------------------------------------------
    DO NOT
    -----------------------------------------------------------
    - DO NOT trust request.headers['X-User-Id'] or anything similar.
      The session cookie is the ONLY authority on identity.
    - DO NOT silently let the request through if the user_id is in
      the session but the user is deleted — that's a stale-session
      bug that's easy to miss in code review.
    - DO NOT redirect API requests to /login. JS fetch() handlers
      need a JSON 401 they can detect — see static/js/script.js
      where AT.api auto-bounces on 401.
    """
    raise NotImplementedError("STEP 3: implement login_required")

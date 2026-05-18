"""Tasks blueprint — CRUD for the user's missions.

EVERY route in this file is @login_required, and EVERY query that
touches the tasks table MUST filter by user_id from g.user.id (set by
the decorator). The user_id filter is the IDOR defense — see the long
comment in models/task.py.

If you ever add a route here and find yourself writing
   Task.find_by_id(...)
without the user_id arg, STOP. That method doesn't exist on purpose.
You must call Task.find_for_user(task_id, g.user.id).
"""

from flask import Blueprint  # , request, jsonify, g
# from utils.decorators import login_required
# from models.task import Task

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api")


# ==============================================================
# GET /api/tasks  — list current user's tasks
# DELETE /api/tasks  — bulk delete (all OR only completed)
# POST /api/tasks  — create
# ==============================================================

@tasks_bp.route("/tasks", methods=["GET"])
# @login_required
def list_tasks():
    """List all tasks owned by the logged-in user.

    Responses:
        200: { "tasks": [ {...}, {...} ] }

    TODO:
      1. tasks = Task.list_for_user(g.user.id)
      2. return jsonify({"tasks": [t.to_dict() for t in tasks]}), 200

    DO NOT: accept a `user_id` query parameter that lets the caller
    list someone else's tasks. The owner is always g.user.id.
    """
    raise NotImplementedError("STEP 3: implement GET /api/tasks")


@tasks_bp.route("/tasks", methods=["POST"])
# @login_required
def create_task():
    """Create a new task for the logged-in user.

    Request body (JSON):
        { "title": str, "desc": str?, "due": "YYYY-MM-DD"?, "prio": "low|med|high" }

    Responses:
        201: { "task": {...} }
        400: { "error": "..." }

    TODO:
      1. body = request.get_json(silent=True). 400 if None.
      2. Validate:
         - title: required, 1..120 chars.
         - desc: optional, <= 280 chars. Default to "".
         - due: optional. If present, must parse as YYYY-MM-DD.
         - prio: must be in {'low', 'med', 'high'}.
         Return 400 with a helpful error on any failure.
      3. task = Task.create(g.user.id, title, desc, due, prio)
      4. return jsonify({"task": task.to_dict()}), 201

    DO NOT: accept `user_id` from the body. Owner is always g.user.id.
    DO NOT: accept `done` from the body. New tasks are always done=False.
    DO NOT: accept `id` or `created_at` from the body. Server-assigned.
    """
    raise NotImplementedError("STEP 3: implement POST /api/tasks")


@tasks_bp.route("/tasks", methods=["DELETE"])
# @login_required
def bulk_delete():
    """Bulk delete tasks. Drives both the dashboard "Burn completed"
    button (?done=true) and the settings "Erase orbit" button (no qs).

    Query parameters:
        ?done=true   → delete only completed tasks
        (none)       → delete ALL of this user's tasks

    Responses:
        200: { "deleted": N }

    TODO:
      1. only_done = request.args.get('done') == 'true'
      2. n = Task.delete_all_for_user(g.user.id, only_done=only_done)
      3. return jsonify({"deleted": n}), 200

    DO NOT: implement this as DELETE FROM tasks WHERE done=TRUE without
    the user_id filter. That deletes EVERY user's completed tasks.
    """
    raise NotImplementedError("STEP 3: implement DELETE /api/tasks (bulk)")


# ==============================================================
# GET/PATCH/DELETE /api/tasks/<id>
# ==============================================================

@tasks_bp.route("/tasks/<int:task_id>", methods=["PATCH"])
# @login_required
def update_task(task_id):
    """Partial update of one task. Used for toggle-done AND for edit-modal.

    Request body (JSON): any subset of {title, desc, due, prio, done}.

    Responses:
        200: { "task": {...} }   — full updated task
        400: { "error": "..." }  — validation failure
        404: { "error": "Not found" }  — task doesn't exist OR isn't yours
                                          (same response for both — see DO NOT)

    TODO:
      1. body = request.get_json(silent=True). 400 if None or empty.
      2. task = Task.find_for_user(task_id, g.user.id)
         If None: return 404 with generic "Not found".
      3. Validate the fields in body using the same rules as create().
         Ignore unknown fields silently (Task.update enforces an
         allowlist; you can additionally pre-validate types here).
      4. task.update(**body)
      5. return jsonify({"task": task.to_dict()}), 200

    DO NOT: return different responses for "task doesn't exist" vs
    "task exists but isn't yours". That distinction is a privacy leak —
    an attacker can probe IDs to learn which exist. 404 for both.

    DO NOT: trust body['user_id'] if the client sends it. Task.update's
    allowlist already drops it, but don't write code that would have
    accepted it in the first place.
    """
    raise NotImplementedError("STEP 3: implement PATCH /api/tasks/<id>")


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
# @login_required
def delete_task(task_id):
    """Delete a single task.

    Responses:
        204: (empty body)
        404: { "error": "Not found" }

    TODO:
      1. task = Task.find_for_user(task_id, g.user.id)
         If None: return 404 generic.
      2. task.delete()
      3. return ('', 204)   — 204 No Content is the conventional
         response for a successful DELETE.

    DO NOT: return 200 with a body here unless you have a reason.
    204 means "done, nothing to say"; clients (including dashboard.js)
    are already wired to tolerate empty responses.
    """
    raise NotImplementedError("STEP 3: implement DELETE /api/tasks/<id>")


# ==============================================================
# (Optional) GET /api/me
# ==============================================================
#
# The frontend reads window.AT_USER on page render (injected by base.html
# from the route handler's `user` kwarg), so a /api/me endpoint isn't
# strictly required. Leave this commented out unless you find a use case
# (e.g. long-lived pages that need to re-fetch user info after a /api/profile
# update).
#
# @tasks_bp.route("/me", methods=["GET"])
# @login_required
# def me():
#     return jsonify({"user": g.user.to_dict()}), 200

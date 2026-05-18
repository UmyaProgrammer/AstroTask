"""Task model.

One row of the `tasks` table — a single mission belonging to a single
user. Every read/write here must be scoped by user_id. The IDOR
defense (Insecure Direct Object Reference) lives in this file's SQL,
not in the route handlers, so it's hard to forget.
"""

# from models.db import get_db


class Task:
    """One row of the tasks table.

    Attributes (match db/schema.sql, written in Step 4):
        id          int, primary key
        user_id     int, foreign key → users.id, NOT NULL
        title       str
        desc        str  (may be '')
        due         date | None  (YYYY-MM-DD)
        prio        str  ('low' | 'med' | 'high')
        done        bool
        created_at  datetime
    """

    def __init__(self, id, user_id, title, desc, due, prio, done, created_at):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.desc = desc
        self.due = due
        self.prio = prio
        self.done = done
        self.created_at = created_at

    @classmethod
    def _from_row(cls, row):
        """Build a Task from a DictCursor row.

        TODO: same shape as User._from_row — None → None, dict → Task.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # IDOR REMINDER (read me before writing ANY method below)
    # ----------------------------------------------------------
    # Every query MUST include `AND user_id = %s` in the WHERE clause.
    # Pretend the URL parameter `task_id` is attacker-controlled (it is —
    # the URL is whatever the browser sent). The user_id comes from
    # session['user_id'] / flask.g.user, which is signed and trustworthy.
    #
    # If you ever write:
    #     SELECT * FROM tasks WHERE id = %s
    # ...with no user_id check, you've handed every task in the database
    # to any logged-in user willing to type "?id=5" in the URL. Don't.

    # ----------------------------------------------------------
    # Reads
    # ----------------------------------------------------------

    @classmethod
    def list_for_user(cls, user_id):
        """All tasks owned by this user.

        TODO: SELECT ... FROM tasks WHERE user_id = %s
              ORDER BY ... (your choice — see dashboard.js sort logic;
              the frontend re-sorts anyway, so any stable order is fine).
        """
        raise NotImplementedError

    @classmethod
    def find_for_user(cls, task_id, user_id):
        """Single task BY ID, BUT only if owned by this user.

        TODO: SELECT ... WHERE id = %s AND user_id = %s LIMIT 1.

        Returns None if either the task doesn't exist OR it's not theirs.
        The route handler treats both cases identically (return 404) so
        an attacker can't distinguish "this id doesn't exist" from
        "this id belongs to someone else" — that distinction would be a
        user-enumeration leak.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Writes (always user_id-scoped)
    # ----------------------------------------------------------

    @classmethod
    def create(cls, user_id, title, desc, due, prio):
        """Insert a new task owned by user_id.

        TODO:
          1. INSERT INTO tasks (user_id, title, desc, due, prio, done, created_at)
             VALUES (%s, %s, %s, %s, %s, FALSE, NOW())
          2. Commit.
          3. Build and return Task from cur.lastrowid + the input fields.

        DO NOT: accept a user_id from the request body. The owner is
        ALWAYS session['user_id'] / g.user.id.
        """
        raise NotImplementedError

    def update(self, **fields):
        """Apply a partial update. Only whitelisted fields are allowed.

        TODO:
          1. ALLOWED = {'title', 'desc', 'due', 'prio', 'done'} — define
             this at the top of the method.
          2. Build a list of (column, value) pairs for keys in ALLOWED.
             Silently ignore any other keys (do not raise — the frontend
             may send extra fields).
          3. Construct the SET clause by joining "col = %s" for each
             allowed key. Pass the values as a tuple.
             (THIS IS THE ONE PLACE you build SQL string fragments —
             only the COLUMN NAMES are interpolated, never values,
             and those names come from a hardcoded ALLOWED set.)
          4. UPDATE tasks SET <set_clause> WHERE id = %s AND user_id = %s
          5. Commit. Update self.* in-memory to match.

        DO NOT:
          - DO NOT loop over `fields.items()` and interpolate the key
            without checking ALLOWED. Attacker would write
            `{"password_hash": "..."}` and target a different table —
            wait, no, you're in the tasks table — but they could write
            `{"user_id": 999}` and re-home the task to themselves.
            ALLOWLIST, not denylist.
        """
        raise NotImplementedError

    def delete(self):
        """DELETE this task. user_id check is redundant if `self` was loaded
        via find_for_user (which already proved ownership), but include it
        anyway as a defense in depth.

        TODO: DELETE FROM tasks WHERE id = %s AND user_id = %s; commit.
        """
        raise NotImplementedError

    @classmethod
    def delete_all_for_user(cls, user_id, only_done=False):
        """Bulk delete. Used by both "Burn completed" (only_done=True)
        and "Erase orbit" (only_done=False).

        TODO:
          - If only_done is True:
              DELETE FROM tasks WHERE user_id = %s AND done = TRUE
          - Else:
              DELETE FROM tasks WHERE user_id = %s
          - Return cur.rowcount so the route can tell the client how
            many were removed.

        DO NOT: skip the user_id filter on the "delete all" branch.
        That's an account-wide nuke for SOMEONE ELSE'S account if you do.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Output
    # ----------------------------------------------------------

    def to_dict(self):
        """JSON shape for API responses. Matches the contract the
        frontend (dashboard.js) expects — see the comment at the top
        of dashboard.js for the field list.

        TODO: return {
            "id": self.id,
            "title": self.title,
            "desc": self.desc or "",
            "due": self.due.isoformat() if self.due else None,
            "prio": self.prio,
            "done": bool(self.done),
            "created": self.created_at.isoformat() if self.created_at else None,
        }

        DO NOT include user_id in the JSON. The frontend has no use for
        it and exposing it just makes the IDOR target larger.
        """
        raise NotImplementedError

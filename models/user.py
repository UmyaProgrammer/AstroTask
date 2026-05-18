"""User model.

A `User` instance is a plain object representing one row of the `users`
table. All SQL that touches the table lives here so it's easy to audit
the data layer for parameterized queries.

NONE of these methods are implemented. Each docstring describes
exactly what you need to write. The signatures are the contract that
blueprints/auth.py already expects — don't change them.
"""

# from werkzeug.security import generate_password_hash, check_password_hash
# from models.db import get_db


class User:
    """One row of the users table.

    Attributes (match the schema in db/schema.sql, which you write in Step 4):
        id              int, primary key
        username        str, unique, case-insensitive recommended
        email           str, unique
        password_hash   str  (NOT the password — never)
        created_at      datetime
        password_changed_at  datetime — for "invalidate other sessions"
        failed_attempts int  — rate-limit counter (Step 5 polish)
        locked_until    datetime | None  — set when too many failures
    """

    def __init__(self, id, username, email, password_hash,
                 created_at=None, password_changed_at=None,
                 failed_attempts=0, locked_until=None):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at
        self.password_changed_at = password_changed_at
        self.failed_attempts = failed_attempts
        self.locked_until = locked_until

    # ----------------------------------------------------------
    # Constructor helpers (build a User from a DB row)
    # ----------------------------------------------------------

    @classmethod
    def _from_row(cls, row):
        """Build a User from a DictCursor row (or None if row is None).

        TODO:
          1. If row is None, return None.
          2. Return cls(id=row['id'], username=row['username'], ...).

        HINT: Centralizing this here means every find_by_* method just
        does the query and hands the row to _from_row.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Reads
    # ----------------------------------------------------------

    @classmethod
    def find_by_id(cls, user_id):
        """SELECT * FROM users WHERE id = %s LIMIT 1.

        TODO:
          1. Get a cursor: cur = get_db().cursor()
          2. Execute the parameterized query with (user_id,).
          3. cur.fetchone() → pass to _from_row.

        DO NOT: build the SQL with f-strings. ALWAYS pass values as the
        second argument to execute().
        """
        raise NotImplementedError

    @classmethod
    def find_by_username(cls, username):
        """Case-insensitive lookup. SELECT ... WHERE LOWER(username) = LOWER(%s).

        Why case-insensitive: 'CmdrVega' and 'cmdrvega' must NOT both
        register — that's a user-impersonation vector.

        TODO: parameterized SELECT, then _from_row.
        """
        raise NotImplementedError

    @classmethod
    def find_by_email(cls, email):
        """Case-insensitive lookup by email. Same parameterization.

        Email comparison must be case-insensitive — RFC 5321 makes the
        local part case-sensitive in theory, but no real-world mail
        provider honors that, and treating them as distinct invites
        duplicate-account confusion.
        """
        raise NotImplementedError

    @classmethod
    def find_by_username_or_email(cls, identifier):
        """For the login route — one query, accepts either form.

        TODO: WHERE LOWER(username) = LOWER(%s) OR LOWER(email) = LOWER(%s),
        passing identifier twice in the params tuple.

        HINT: a single query is faster AND keeps the "user enumeration
        timing" surface identical regardless of which field matches.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Writes
    # ----------------------------------------------------------

    @classmethod
    def create(cls, username, email, password):
        """Insert a new user. Returns the new User (with id populated).

        TODO:
          1. Hash the password:
               password_hash = generate_password_hash(password)
             Werkzeug picks pbkdf2:sha256 with a random per-user salt by
             default. You do NOT manage the salt — it's baked into the
             returned string.
          2. INSERT INTO users (username, email, password_hash, created_at,
             password_changed_at) VALUES (%s, %s, %s, NOW(), NOW())
          3. Commit (autocommit is off — see models/db.py).
          4. cur.lastrowid is the new id. Build and return a User.

        RAISES:
          The DB driver raises an integrity error if username/email
          collides with the UNIQUE constraint. Let it propagate; the
          register route catches it and returns 409 with a nice message.

        DO NOT:
          - DO NOT lowercase/normalize the input before storage; preserve
            what the user typed for the username's display form. The
            UNIQUE collation in MySQL (utf8mb4_0900_ai_ci by default) is
            case-insensitive, which is what we want for lookups.
        """
        raise NotImplementedError

    def update_password(self, new_password):
        """Re-hash and persist the new password. Also bumps
        password_changed_at, which is used to invalidate OTHER sessions
        (see auth.change_password — every session's "issued_at" is
        compared against the user's password_changed_at).

        TODO:
          1. Generate new hash.
          2. UPDATE users SET password_hash = %s, password_changed_at = NOW()
             WHERE id = %s
          3. Commit.
          4. Update self.password_hash so the in-memory copy is fresh.

        DO NOT: log the new password (or the old one, or any password,
        ever). If you're tempted to print() for debugging — stop, write
        a unit test instead.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Auth check
    # ----------------------------------------------------------

    def verify_password(self, candidate):
        """Constant-time password check.

        TODO:
          return check_password_hash(self.password_hash, candidate)

        That function:
          - Parses the algorithm:salt:hash format from password_hash.
          - Hashes `candidate` with the same algorithm + salt.
          - Compares result and stored hash in constant time
            (so an attacker can't learn the hash byte-by-byte from
            timing differences).

        DO NOT: write `if self.password_hash == hash_of(candidate)` —
        regular == on strings short-circuits at the first mismatched
        byte, leaking timing info.
        """
        raise NotImplementedError

    # ----------------------------------------------------------
    # Output
    # ----------------------------------------------------------

    def to_dict(self):
        """Safe dict for JSON responses and Jinja injection.

        TODO: return a dict with ONLY safe fields:
            { "id", "username", "email", "joined" (formatted created_at) }

        DO NOT include:
          - password_hash (ever, anywhere, for any reason)
          - failed_attempts (reveals brute-force activity to an attacker)
          - locked_until
        """
        raise NotImplementedError

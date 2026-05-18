"""Database connection helper.

We use a per-request connection pattern: one connection is opened the
first time the request asks for it, reused for the rest of the request,
and closed by the teardown handler in app.py.

The connection lives on flask.g, which is a Flask-provided
request-scoped storage object. (NOT thread-local globals, NOT module
state.)

This file is INTENTIONALLY a stub. Once you pick a driver in Step 4,
fill in the body of get_db() to instantiate it.
"""

# from flask import g, current_app
# import pymysql            # <-- one example; pick in Step 4
# import mysql.connector    # <-- alternative


def get_db():
    """Return the request-scoped MySQL connection, opening one if needed.

    TODO:
      1. If 'db' is already on flask.g, return g.db.
      2. Otherwise, open a connection using current_app.config values:
           host=current_app.config['DB_HOST']
           port=current_app.config['DB_PORT']
           user=current_app.config['DB_USER']
           password=current_app.config['DB_PASSWORD']
           database=current_app.config['DB_NAME']
         Plus driver-specific options:
           - PyMySQL:           charset='utf8mb4', autocommit=False,
                                cursorclass=pymysql.cursors.DictCursor
           - mysql-connector:   charset='utf8mb4', autocommit=False
      3. Stash on g.db and return.

    HINTS:
      - DictCursor returns rows as dicts — much friendlier than tuples
        when building model objects (row['username'] vs row[1]).
      - autocommit=False so YOU decide when to commit/rollback.
        For multi-statement writes you want this control.

    DO NOT:
      - DO NOT open a connection at import time or module scope. Connections
        belong to requests, not to Python's import graph.
      - DO NOT share a connection across threads. The per-request g pattern
        already prevents this — just don't subvert it.
    """
    raise NotImplementedError("STEP 4: implement get_db once a driver is picked")


def close_db(error=None):
    """Teardown hook: close the request-scoped connection if one exists.

    Registered in app.py via app.teardown_appcontext(close_db).

    TODO:
      1. Pop 'db' off flask.g (g.pop('db', None)).
      2. If the popped value is not None, call .close() on it.
    """
    raise NotImplementedError("STEP 4: implement close_db")

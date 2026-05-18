"""AstroTask — Flask app factory.

The `create_app()` function is the standard Flask pattern: build the app
object inside a function so it can be configured differently in tests,
imported without side effects, and held by gunicorn/wsgi.

THIS FILE IS A SKELETON. Each numbered section below is YOUR work.
Read the HINTs, follow the TODOs, and verify the app boots before
moving on to the route implementations in blueprints/.
"""

from flask import Flask
from config import get_config
from dotenv import load_dotenv

# Load .env into os.environ before anything else reads config.
# In production, env vars are injected by the host — load_dotenv is a no-op
# if there's no .env file, so it's safe to leave in.
load_dotenv()


def create_app():
    app = Flask(__name__)

    # ==========================================================
    # STEP 1 — Load configuration
    # ==========================================================
    # TODO:
    #   1. Import get_config from config.py. +
    #   2. app.config.from_object(get_config())
    #   3. Assert SECRET_KEY is set; raise RuntimeError if not.
    #
    # HINT: `if not app.config.get("SECRET_KEY"): raise RuntimeError(...)`
    #       — fail loud on misconfiguration, never run with a blank key.
    #
    # DO NOT: hardcode SECRET_KEY here. Only load it from config.

    app.config.from_object(get_config())

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("The secret key is missing")
    


    # ==========================================================
    # STEP 2 — Register blueprints
    # ==========================================================
    # TODO:
    #   1. Import main_bp from blueprints.main
    #   2. Import auth_bp from blueprints.auth
    #   3. Import tasks_bp from blueprints.tasks
    #   4. app.register_blueprint(main_bp)
    #   5. app.register_blueprint(auth_bp)
    #   6. app.register_blueprint(tasks_bp)
    #
    # HINT: Blueprints can define their own url_prefix at construction
    #       time. auth.py and tasks.py use prefix '/api'; main.py has
    #       no prefix (it owns the page routes).

    

    # ==========================================================
    # STEP 3 — Error handlers
    # ==========================================================
    # TODO:
    #   1. Define @app.errorhandler(404) → render templates/404.html
    #      with status code 404.
    #   2. (Optional) @app.errorhandler(500) → render a generic error
    #      page; never include exception details in the response.
    #
    # HINT: from flask import render_template
    #       return render_template("404.html"), 404

    # ==========================================================
    # STEP 4 — Database teardown
    # ==========================================================
    # TODO:
    #   1. @app.teardown_appcontext: close the per-request DB connection
    #      stashed on flask.g (see models/db.py).
    #
    # HINT: from models.db import close_db
    #       app.teardown_appcontext(close_db)

    return app


# Allow `python app.py` to run a dev server. In production use gunicorn
# or another WSGI server; this block is for local development only.
if __name__ == "__main__":
    application = create_app()
    application.run(host="127.0.0.1", port=5000, debug=True)

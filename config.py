"""Configuration objects for the Flask app.

The factory in app.py picks one based on FLASK_ENV and calls
`app.config.from_object(...)`.

Every secret comes from environment variables — never hardcoded.
Local secrets live in .env (gitignored); production secrets are
injected by the host (systemd EnvironmentFile, docker --env-file,
your platform's secret manager, etc.).
"""

import os
from datetime import timedelta


class BaseConfig:
    """Shared defaults. Subclasses override what's specific to their env."""

    # --- Secrets ---
    # If SECRET_KEY is missing, Flask sessions cannot be signed safely.
    # We do NOT supply a fallback here — better to crash on startup than
    # to silently run with a known-empty key. App.py should check.
    SECRET_KEY = os.environ.get("SECRET_KEY")

    # --- Session cookie ---
    # Each of these flags is a separate defense. Read what each blocks:
    #
    # SESSION_COOKIE_HTTPONLY = True
    #   Blocks JavaScript (including any XSS payload) from reading the
    #   cookie via document.cookie. Stops session theft via DOM XSS.
    #
    # SESSION_COOKIE_SECURE = True
    #   Browser refuses to send the cookie over plain HTTP. Stops
    #   passive eavesdropping on Wi-Fi etc.
    #
    # SESSION_COOKIE_SAMESITE = "Lax"
    #   Browser won't send the cookie on cross-site state-changing
    #   requests. Primary mitigation for CSRF for modern browsers.
    #   "Strict" is safer but breaks following an external link into
    #   the site while logged in. "Lax" is the sweet spot.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    SESSION_COOKIE_SAMESITE = "Lax"

    # How long a "remember me" session persists. Without `remember`,
    # the cookie lives only for the browser session.
    PERMANENT_SESSION_LIFETIME = timedelta(
        seconds=int(os.environ.get("PERMANENT_SESSION_LIFETIME", 60 * 60 * 24 * 14))
    )

    # --- Database ---
    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    DB_NAME = os.environ.get("DB_NAME", "astrotask")
    DB_USER = os.environ.get("DB_USER")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")


class DevelopmentConfig(BaseConfig):
    """Local dev: debug on, cookies allowed over http://."""
    DEBUG = True
    TESTING = False
    # In dev SECRET_KEY may legitimately be missing on first run —
    # supply a known-dev fallback so you can start the server before
    # you've written .env. NEVER do this in production.
    SECRET_KEY = BaseConfig.SECRET_KEY or "dev-only-insecure-change-me"


class ProductionConfig(BaseConfig):
    """Production: strict cookies, no debug."""
    DEBUG = False
    TESTING = False
    # Force secure cookies in prod regardless of env var. If you can't
    # serve HTTPS you should not be in prod.
    SESSION_COOKIE_SECURE = True


def get_config():
    """Pick a config class based on FLASK_ENV. Called from app factory."""
    env = (os.environ.get("FLASK_ENV") or "development").lower()
    if env == "production":
        return ProductionConfig
    return DevelopmentConfig

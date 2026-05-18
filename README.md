# 🌌 AstroTask

> A galaxy-themed mission log. Flask + MySQL to-do app built from scratch as a security-first learning exercise — hand-rolled auth, no Flask-Login, no ORM.

---

## ✨ Features

- 🪐 Galaxy-themed UI: animated starfield, glassmorphism, neon glow
- ⭐ Tasks classified by priority — **Blue Supergiant** / **Yellow Dwarf** / **Red Giant**
- 🚀 Launch windows (due dates) with overdue + due-soon indicators
- 🔭 Filter by **Active / Completed / All**
- 💾 Real DB persistence (MySQL) — not localStorage
- 🔐 Production-grade auth: hashed passwords, session cookies, CSRF-resistant by default

---

## 🛠️ Tech stack

| Layer | Choice |
|---|---|
| Backend | **Flask 3.x**, **Werkzeug**, Python 3.11+ |
| Database | **MySQL 8.x** via **PyMySQL** |
| Frontend | Vanilla JS + **Bootstrap 5** + Jinja2 templates |
| Auth | Hand-rolled with `werkzeug.security` + Flask sessions (no Flask-Login) |
| Secrets | `python-dotenv` → `.env` |

---

## 🔐 Security highlights

This project treats auth as the main learning goal, not an afterthought.

- **Password hashing** with `werkzeug.security.generate_password_hash` (pbkdf2:sha256, automatic per-user salt)
- **Constant-time** password verification via `check_password_hash` — no timing leaks
- **Generic 401** on bad login — no user enumeration; same response for "wrong user" and "wrong password"
- **Dummy-hash trick** so even non-existent users get a hash check, keeping response time uniform
- **Session fixation prevention** — `session.clear()` before issuing identity
- **Secure cookies**: `HttpOnly`, `SameSite=Lax`, `Secure` in production
- **Parameterized SQL** everywhere — no f-strings, no `.format()`, no `+` in queries
- **IDOR defense** at the model layer — every task query filters by `user_id`
- **Mass-assignment allowlist** on task updates — `id` and `user_id` cannot be smuggled in
- **XSS-safe templating** — Jinja2 autoescape + `|tojson` for `<script>` injection + manual escape for JS-built HTML
- **Secrets isolated** in `.env`, never committed

---

## 📂 Project structure

```
AstroTask/
├── app.py                # Flask app factory
├── config.py             # Environment-driven Dev/Prod configs
├── .env.example          # Template — copy to .env, never commit the real one
├── requirements.txt
├── db/
│   └── schema.sql        # MySQL schema (users, tasks)
├── blueprints/
│   ├── main.py           # Page render routes (/, /login, /dashboard, ...)
│   ├── auth.py           # /api/login, /api/register, /api/logout, /api/change-password
│   └── tasks.py          # /api/tasks CRUD (all @login_required)
├── models/
│   ├── db.py             # Per-request MySQL connection (flask.g)
│   ├── user.py           # User model + password hashing
│   └── task.py           # Task model + IDOR-safe queries
├── utils/
│   └── decorators.py     # @login_required decorator
├── static/
│   ├── css/styles.css
│   └── js/
│       ├── script.js     # AT.api fetch wrapper, AT.logout, renderNav
│       ├── dashboard.js  # Task CRUD via fetch()
│       └── starfield.js  # Animated background
└── templates/
    ├── base.html         # Shared shell — extends to every page
    ├── index.html, login.html, register.html
    ├── dashboard.html, settings.html, change-password.html
    └── 404.html
```

---

## 🚀 Setup

### Prerequisites

- Python 3.11+
- MySQL 8.x (server + Workbench or CLI)

### Steps

```bash
# 1. Clone
git clone https://github.com/<you>/AstroTask.git
cd AstroTask

# 2. Virtual environment
python -m venv .venv
.venv\Scripts\activate              # Windows PowerShell
# source .venv/bin/activate         # Linux / macOS

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure secrets
copy .env.example .env              # Windows
# cp .env.example .env              # Linux / macOS
# Then edit .env and fill in:
#   SECRET_KEY  →  python -c "import secrets; print(secrets.token_urlsafe(64))"
#   DB_USER, DB_PASSWORD, DB_NAME, DB_HOST

# 5. Create the database schema
mysql -u root -p < db/schema.sql

# 6. Run
python app.py
# → http://127.0.0.1:5000
```

---

## 🗺️ Roadmap

- [x] Project layout + Jinja2 templating
- [x] Frontend wired to `fetch()` API with global 401 handling
- [x] MySQL schema with proper indexes + FK constraints
- [x] App factory + environment config loading
- [ ] DB connection helper (`models/db.py`)
- [ ] User model methods
- [ ] Register / login / logout routes
- [ ] `@login_required` decorator
- [ ] Task CRUD endpoints
- [ ] Change password + profile update
- [ ] Brute-force protection (`failed_attempts`, `locked_until`)
- [ ] CSRF tokens
- [ ] Email verification + password reset
- [ ] MFA (TOTP)

---

## 🤖 Built with

- **Frontend** — Designed with Claude
- **Backend** — Hand-rolled to learn Flask, sessions, and SQL security from the ground up

---

## 📜 License

MIT — see [`LICENSE`](LICENSE).

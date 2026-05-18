-- ==================================================================
-- AstroTask — MySQL schema
-- Target: MySQL 8.0+ (uses utf8mb4_0900_ai_ci, ENUM, modern defaults)
--
-- How to run:
--   mysql -u root -p < db/schema.sql
-- or, from MySQL Workbench: open this file and click "execute script".
--
-- This file is idempotent for CREATEs (IF NOT EXISTS) but NOT for
-- DROP/REBUILD. The DROP DATABASE line is commented out — uncomment
-- only when you want to wipe and start over.
-- ==================================================================

-- DESTRUCTIVE: only uncomment when you intentionally want a clean slate.
-- DROP DATABASE IF EXISTS astrotask;

CREATE DATABASE IF NOT EXISTS astrotask
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE astrotask;


-- ==================================================================
-- users
-- ==================================================================
--
-- One row per registered pilot. The password_hash column holds whatever
-- werkzeug.security.generate_password_hash returns (algorithm:salt:hash
-- packed into one string). VARCHAR(255) is comfortable headroom:
--   - pbkdf2:sha256 default output ≈ 150 chars
--   - bcrypt output            =  60 chars
--   - argon2 output            ≈  96 chars
-- 255 keeps every algorithm and lets you change algorithms later
-- without an ALTER TABLE.
--
-- failed_attempts / locked_until are present even though Step 3 stubs
-- only reference them — wiring the columns now means the rate-limit
-- polish in Step 5 is just code, not a migration.
-- ==================================================================
CREATE TABLE IF NOT EXISTS users (
    id                    INT UNSIGNED NOT NULL AUTO_INCREMENT,
    username              VARCHAR(32)  NOT NULL,
    email                 VARCHAR(255) NOT NULL,
    password_hash         VARCHAR(255) NOT NULL,

    -- created_at: row birth time. DEFAULT CURRENT_TIMESTAMP means the
    -- server sets it on INSERT — your INSERT does not need to mention it.
    created_at            DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- password_changed_at: bumped by User.update_password().
    -- Step 5 polish: compare this against the session's "issued at" so
    -- changing your password invalidates OTHER active sessions.
    password_changed_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Counters used by the login route to detect brute force.
    -- INT UNSIGNED so we never see weird negative values from bugs.
    failed_attempts       INT UNSIGNED NOT NULL DEFAULT 0,

    -- NULL if the account is not currently locked. NOT NULL would
    -- force a sentinel date and complicate "is it locked?" checks.
    locked_until          DATETIME NULL,

    -- Profile preferences from settings.html. These are nullable
    -- because they're optional UX state, not required identity data.
    timezone              VARCHAR(64) NULL,
    language              VARCHAR(8)  NULL,

    PRIMARY KEY (id),

    -- Unique constraints. The collation (utf8mb4_0900_ai_ci) is
    -- accent-insensitive AND case-insensitive, so 'Vega' and 'vega'
    -- collide here at the DB level — which is exactly what you want
    -- to prevent the 'CmdrVega' / 'cmdrvega' impersonation case
    -- noted in models/user.py.
    UNIQUE KEY uk_users_username (username),
    UNIQUE KEY uk_users_email    (email)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- ==================================================================
-- tasks
-- ==================================================================
--
-- One row per mission. Every row is owned by exactly one user
-- (FK to users.id). ON DELETE CASCADE means deleting a user
-- wipes their tasks automatically — appropriate here because
-- task rows have no value outside the owning user.
--
-- Note: the JSON field on the frontend is `desc`, but `DESC` is a
-- MySQL reserved word (the descending sort keyword). We use the
-- column name `description` in SQL and the Task model maps:
--     row['description']  →  task.desc
-- See models/task.py — Task._from_row is where you do the mapping.
-- ==================================================================
CREATE TABLE IF NOT EXISTS tasks (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,

    -- The IDOR-defense column. Every SELECT/UPDATE/DELETE in
    -- models/task.py filters by user_id. Indexed below so those
    -- queries don't scan the whole table.
    user_id       INT UNSIGNED NOT NULL,

    title         VARCHAR(120) NOT NULL,

    -- Renamed from `desc` (reserved word). 280-char cap matches the
    -- frontend textarea maxlength=280 in dashboard.html.
    description   VARCHAR(280) NOT NULL DEFAULT '',

    -- DATE, not DATETIME — the UI is "Launch window" (day-level), not
    -- "deadline by 4:32 PM". NULL means the task has no due date.
    due           DATE NULL,

    -- ENUM enforces the three-state constraint at the DB level so a
    -- buggy INSERT can't write 'super-high'. The frontend values are
    -- exactly 'low' / 'med' / 'high' (see dashboard.html). If you
    -- ever need to add a fourth state, ALTER TABLE … MODIFY COLUMN.
    -- Alternative: VARCHAR(8) + a CHECK constraint, which is more
    -- portable to other databases but uglier in MySQL.
    prio          ENUM('low','med','high') NOT NULL DEFAULT 'med',

    -- BOOLEAN in MySQL is an alias for TINYINT(1). Either name works;
    -- TINYINT(1) is the canonical "wire" form. Storing 0/1; the Task
    -- model casts to Python bool in _from_row.
    done          TINYINT(1) NOT NULL DEFAULT 0,

    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),

    -- Single-column index on user_id: every task query starts with
    -- "WHERE user_id = %s ...", so this index is critical. Without
    -- it, every list_for_user call scans the whole tasks table.
    KEY idx_tasks_user (user_id),

    -- Composite index for the dashboard filter tabs (active/completed).
    -- A query like "WHERE user_id = %s AND done = 0" can use this
    -- index to avoid filtering rows post-fetch. Whether you actually
    -- need it depends on how many tasks per user — probably premature
    -- for v1, but it's cheap and the docstring is worth writing now.
    KEY idx_tasks_user_done (user_id, done),

    -- The FK guarantees referential integrity: you can't INSERT a
    -- task with a user_id that doesn't exist in users, and deleting
    -- a user automatically removes their tasks (CASCADE). RESTRICT
    -- would refuse the user delete instead — pick CASCADE here
    -- because we don't want orphan tasks lying around.
    CONSTRAINT fk_tasks_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- ==================================================================
-- Optional: dedicated app user with least-privilege grants.
-- ==================================================================
--
-- Production-best-practice: the app should NOT connect to MySQL as
-- root. Create a user that can only DML (SELECT/INSERT/UPDATE/DELETE)
-- on this schema — no DDL, no GRANT, no access to other databases.
--
-- Uncomment and edit if you want to set this up locally. Replace
-- 'change-me' with the actual password you'll put in .env (DB_PASSWORD).
--
-- CREATE USER IF NOT EXISTS 'astrotask_app'@'localhost' IDENTIFIED BY 'change-me';
-- GRANT SELECT, INSERT, UPDATE, DELETE ON astrotask.* TO 'astrotask_app'@'localhost';
-- FLUSH PRIVILEGES;

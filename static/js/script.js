/* ============================================================
   AstroTask — shared logic
   Step 2 wiring: fetch-based API client, real session-aware
   AT.getUser / AT.logout, Flask URLs in renderNav.

   How user info gets to the client:
     base.html injects `window.AT_USER` from Flask's session on
     authenticated page renders. Pages where the user is not
     logged in (login, register, landing, 404) leave it undefined.

   Cookies vs tokens:
     Every AT.api() call uses { credentials: 'same-origin' } so
     the browser auto-attaches the Flask session cookie. We never
     manually pass auth headers — that's the whole point of
     session-based auth.
   ============================================================ */

const AT = {
  // Backend route paths — single source of truth for URLs the JS calls.
  // If you rename a route in Flask, change it here too. Templates use
  // {{ url_for(...) }} so they self-update; JS doesn't have that luxury.
  URL: {
    LOGIN_PAGE: "/login",
    DASHBOARD_PAGE: "/dashboard",
    SETTINGS_PAGE: "/settings",
    CHANGE_PW_PAGE: "/change-password",

    API_LOGIN: "/api/login",
    API_REGISTER: "/api/register",
    API_LOGOUT: "/api/logout",
    API_CHANGE_PW: "/api/change-password",
    API_PROFILE: "/api/profile",
    API_TASKS: "/api/tasks",
    API_ME: "/api/me"
  },

  // localStorage keys kept around only for UI prefs (theme, etc.) —
  // NOT for auth or task data anymore. Step 2 deletes those usages.
  LS: {
    THEME: "astrotask.theme",
    PREFS: "astrotask.prefs"
  }
};

/* ---------- fetch wrapper ----------
   Centralizes:
     - credentials: 'same-origin' (so the session cookie is sent)
     - JSON content-type / body serialization
     - 401 → bounce to /login automatically
     - structured error throwing (caller does try/catch + toast)

   TODO (when CSRF protection is added in Step 3):
     Read a CSRF token (e.g. from a meta tag rendered by base.html)
     and attach it as `X-CSRFToken` on non-GET requests.
   ----------------------------------- */
AT.api = async function (path, opts) {
  opts = opts || {};
  const method = (opts.method || "GET").toUpperCase();
  const init = {
    method,
    credentials: "same-origin",
    headers: {}
  };
  if (opts.body !== undefined) {
    init.headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(opts.body);
  }

  let res;
  try {
    res = await fetch(path, init);
  } catch (e) {
    // Network error (server down, offline, DNS fail, etc.)
    const err = new Error("Network error — is the server running?");
    err.status = 0;
    throw err;
  }

  // Global 401 handler: any authenticated endpoint returning 401 means
  // the session has expired or was never valid. Bounce to login.
  if (res.status === 401 && opts.redirectOn401 !== false) {
    location.href = AT.URL.LOGIN_PAGE;
    return new Promise(() => {}); // never resolves — page is leaving
  }

  let payload = null;
  // Try to parse JSON, but tolerate empty bodies (204 No Content, etc.)
  const text = await res.text();
  if (text) {
    try { payload = JSON.parse(text); } catch (e) { /* leave as null */ }
  }

  if (!res.ok) {
    const message = (payload && payload.error) || `HTTP ${res.status}`;
    const err = new Error(message);
    err.status = res.status;
    err.payload = payload;
    throw err;
  }
  return payload;
};

/* ---------- User (server-injected) ----------
   AT_USER is set by base.html via Jinja's |tojson filter when the
   session is valid. On unauthenticated pages it's undefined.

   For backwards compatibility with code that called AT.getUser()
   expecting an object, return a safe placeholder when missing —
   but mark it so we don't accidentally rely on it.
   -------------------------------------------- */
AT.getUser = function () {
  if (window.AT_USER) return window.AT_USER;
  // Placeholder so pages don't crash if accidentally rendered without auth.
  return { username: "Guest", email: "", joined: "—", _placeholder: true };
};

/* ---------- Logout ---------- */
AT.logout = async function () {
  try {
    await AT.api(AT.URL.API_LOGOUT, { method: "POST", redirectOn401: false });
  } catch (e) {
    // Logout is best-effort — even if the request fails (e.g. session
    // already expired), we still send the user to /login.
  }
  AT.toast("Signal lost — returning to launchpad", "success");
  setTimeout(() => { location.href = AT.URL.LOGIN_PAGE; }, 600);
};

/* ---------- Toast ---------- */
AT.toast = function (msg, kind) {
  kind = kind || "success";
  let wrap = document.querySelector(".toast-wrap");
  if (!wrap) {
    wrap = document.createElement("div");
    wrap.className = "toast-wrap";
    document.body.appendChild(wrap);
  }
  const t = document.createElement("div");
  t.className = "toast-msg" + (kind === "error" ? " error" : "");
  t.textContent = msg;
  wrap.appendChild(t);
  setTimeout(() => {
    t.style.transition = "opacity 0.25s, transform 0.25s";
    t.style.opacity = "0";
    t.style.transform = "translateY(10px)";
    setTimeout(() => t.remove(), 260);
  }, 2400);
};

/* ---------- Nav bar ---------- */
AT.renderNav = function (current) {
  const user = AT.getUser();
  const nav = document.querySelector("[data-astro-nav]");
  if (!nav) return;
  const items = [
    { href: AT.URL.DASHBOARD_PAGE, label: "Dashboard", key: "dashboard" },
    { href: AT.URL.SETTINGS_PAGE,  label: "Profile",   key: "settings"  },
    { href: AT.URL.CHANGE_PW_PAGE, label: "Security",  key: "password"  }
  ];
  nav.innerHTML = `
    <div class="container">
      <div class="d-flex align-items-center justify-content-between">
        <a class="navbar-brand text-decoration-none" href="${AT.URL.DASHBOARD_PAGE}">
          <div class="brand-glyph"></div>
          <span class="brand-wordmark">AstroTask</span>
        </a>
        <ul class="nav d-none d-md-flex align-items-center gap-1 m-0 p-0">
          ${items.map(i => `
            <li class="nav-item">
              <a class="nav-link ${current === i.key ? "active" : ""}" href="${i.href}">${i.label}</a>
            </li>
          `).join("")}
        </ul>
        <div class="d-flex align-items-center gap-2">
          <a class="nav-user" href="${AT.URL.SETTINGS_PAGE}" title="Profile">
            <span class="d-none d-sm-inline">${escapeText(user.username)}</span>
            <span class="avatar"></span>
          </a>
        </div>
      </div>
    </div>
  `;
};

// Small helper for nav rendering — escape user-controlled text before
// dropping it into innerHTML. Jinja's autoescape protects server-rendered
// HTML; JS-built HTML needs its own escaping.
function escapeText(s) {
  return String(s).replace(/[&<>"']/g, c => ({
    "&":"&amp;", "<":"&lt;", ">":"&gt;", "\"":"&quot;", "'":"&#39;"
  }[c]));
}

/* ---------- Date helpers (unchanged from Step 0) ---------- */
AT.formatDate = function (iso) {
  if (!iso) return "";
  const d = new Date(iso + "T00:00:00");
  if (isNaN(d.getTime())) return "";
  const today = new Date(); today.setHours(0,0,0,0);
  const that = new Date(d); that.setHours(0,0,0,0);
  const diff = Math.round((that - today) / 86400000);
  if (diff === 0) return "Today";
  if (diff === 1) return "Tomorrow";
  if (diff === -1) return "Yesterday";
  if (diff > 1 && diff < 7) return `In ${diff} days`;
  return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
};
AT.dueClass = function (iso) {
  if (!iso) return "";
  const d = new Date(iso + "T00:00:00");
  const today = new Date(); today.setHours(0,0,0,0);
  const that = new Date(d); that.setHours(0,0,0,0);
  const diff = Math.round((that - today) / 86400000);
  if (diff < 0) return "overdue";
  if (diff <= 1) return "due-soon";
  return "";
};

/* ---------- Form helpers (unchanged) ---------- */
AT.validateEmail = function (s) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s); };
AT.passwordStrength = function (s) {
  let score = 0;
  if (s.length >= 8) score++;
  if (/[A-Z]/.test(s)) score++;
  if (/\d/.test(s)) score++;
  if (/[^A-Za-z0-9]/.test(s)) score++;
  return score; // 0..4
};

/* Make available globally for inline scripts */
window.AT = AT;

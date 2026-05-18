/* ============================================================
   AstroTask — dashboard logic
   Step 2 wiring: every CRUD path now goes through AT.api() →
   Flask. The local `tasks` array is a cache of what the server
   last told us; we update it after each mutation and re-render.

   Task object shape (agreed contract with the backend):
     {
       id:       int | string,    // server-assigned
       title:    string,
       desc:     string,           // "" if none
       due:      string | null,    // "YYYY-MM-DD" or null
       prio:     "low"|"med"|"high",
       done:     bool,
       created:  number | string   // ms epoch or ISO — render code only sorts on it
     }

   The render(), sort, filter, and modal code below is unchanged
   from Step 0 — it's UI logic, not backend logic.
   ============================================================ */
(function () {
  AT.renderNav("dashboard");

  // Greeting
  const user = AT.getUser();
  const hour = new Date().getHours();
  const greet = hour < 5 ? "Burning the midnight nebula, "
              : hour < 12 ? "Good morning, "
              : hour < 18 ? "Good afternoon, "
              : "Good evening, ";
  document.getElementById("greeting").textContent = greet + user.username + ".";

  /* ---------- Data layer (now server-backed) ----------
     `tasks` is just a local cache of the server's truth. Every
     write is sent to the server; on success we update the cache
     with whatever the server returned and re-render.

     MOCK / OFFLINE FALLBACK (Step 0 behavior, kept commented):
     // function load() { return JSON.parse(localStorage.getItem("astrotask.tasks") || "[]"); }
     // function save(arr) { localStorage.setItem("astrotask.tasks", JSON.stringify(arr)); }
     -------------------------------------------------- */
  let tasks = [];
  let filter = "all";

  // BACKEND HOOK: GET /api/tasks  — server filters by session user_id
  async function fetchTasks() {
    try {
      const data = await AT.api(AT.URL.API_TASKS);
      // Accept either { tasks: [...] } or a bare array — keeps the
      // frontend forgiving while the backend contract settles.
      tasks = Array.isArray(data) ? data : (data && data.tasks) || [];
    } catch (e) {
      AT.toast("Could not load missions: " + e.message, "error");
      tasks = [];
    }
    render();
  }

  /* ---------- Render (unchanged UI logic) ---------- */
  const listEl = document.getElementById("task-list");
  const emptyEl = document.getElementById("empty-state");
  const stripEl = document.getElementById("stat-strip");

  const PRIO_LABEL = { high: "Red Giant", med: "Yellow Dwarf", low: "Blue Supergiant" };
  const PRIO_CLASS = { high: "high", med: "med", low: "low" };
  const PRIO_TASK_CLASS = { high: "p-high", med: "p-med", low: "p-low" };

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c]));
  }

  function taskHtml(t, opts = {}) {
    const dueText = t.due ? AT.formatDate(t.due) : "";
    const dueCls = t.due && !t.done ? AT.dueClass(t.due) : "";
    return `
      <li class="task ${t.done ? "done" : ""} ${PRIO_TASK_CLASS[t.prio]} ${opts.entering ? "entering" : ""}" data-id="${t.id}">
        <label class="star-check" title="${t.done ? "Reignite" : "Mark complete"}">
          <input type="checkbox" data-act="toggle" ${t.done ? "checked" : ""} />
          <span class="ring"></span>
          <span class="core"></span>
        </label>
        <div>
          <div class="title-line">
            <span class="title">${escapeHtml(t.title)}</span>
            <span class="prio-badge ${PRIO_CLASS[t.prio]}"><span class="star"></span>${PRIO_LABEL[t.prio]}</span>
          </div>
          ${t.desc ? `<span class="desc">${escapeHtml(t.desc)}</span>` : ""}
          <div class="meta mt-2">
            ${dueText ? `<span class="${dueCls}">◴ ${dueText}</span>` : `<span class="faint">◴ Untimed</span>`}
            <span class="faint">· ${t.done ? "Completed" : "In transit"}</span>
          </div>
        </div>
        <div></div>
        <div class="actions">
          <button class="icon-btn" data-act="edit" title="Edit">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>
          </button>
          <button class="icon-btn danger" data-act="delete" title="Delete">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/></svg>
          </button>
        </div>
      </li>
    `;
  }

  function render(opts = {}) {
    // Filter
    const visible = tasks.filter(t =>
      filter === "all" ? true :
      filter === "active" ? !t.done :
      t.done
    );

    // Sort: open first, then by due asc (no due last), then by created desc
    visible.sort((a, b) => {
      if (a.done !== b.done) return a.done ? 1 : -1;
      const ad = a.due ? Date.parse(a.due) : Infinity;
      const bd = b.due ? Date.parse(b.due) : Infinity;
      if (ad !== bd) return ad - bd;
      const ac = typeof a.created === "number" ? a.created : Date.parse(a.created) || 0;
      const bc = typeof b.created === "number" ? b.created : Date.parse(b.created) || 0;
      return bc - ac;
    });

    // Render list
    if (visible.length === 0) {
      listEl.innerHTML = "";
      emptyEl.style.display = "block";
      const h2 = emptyEl.querySelector("h2");
      const p = emptyEl.querySelector("p");
      if (filter === "completed") {
        h2.textContent = "No completed missions yet";
        p.textContent = "Finish a task to see it shine here.";
      } else if (filter === "active") {
        h2.textContent = "All clear in this sector";
        p.textContent = "Every active mission is wrapped. Add a new one or rest the engines.";
      } else {
        h2.textContent = "Your galaxy is empty";
        p.textContent = "No missions in orbit. Add your first task above and watch the stars align. 🚀";
      }
    } else {
      emptyEl.style.display = "none";
      listEl.innerHTML = visible.map(t => taskHtml(t, { entering: opts.newId === t.id })).join("");
    }

    // Counts
    const counts = {
      all: tasks.length,
      active: tasks.filter(t => !t.done).length,
      completed: tasks.filter(t => t.done).length
    };
    document.querySelectorAll("[data-count]").forEach(el => {
      el.textContent = counts[el.dataset.count];
    });

    // Stats strip
    stripEl.innerHTML = `
      <div class="stat-pill"><span class="num">${counts.all}</span> total</div>
      <div class="stat-pill accent"><span class="num">${counts.active}</span> in transit</div>
      <div class="stat-pill accent2"><span class="num">${counts.completed}</span> completed</div>
    `;
  }

  /* ---------- Event handlers ---------- */

  // BACKEND HOOK: POST /api/tasks
  document.getElementById("compose-form").addEventListener("submit", async function (e) {
    e.preventDefault();
    const title = document.getElementById("t-title").value.trim();
    if (!title) return AT.toast("Mission needs a name.", "error");
    const payload = {
      title,
      desc: document.getElementById("t-desc").value.trim(),
      due: document.getElementById("t-due").value || null,
      prio: document.getElementById("t-prio").value
    };
    try {
      const data = await AT.api(AT.URL.API_TASKS, { method: "POST", body: payload });
      const created = (data && data.task) || data; // accept either shape
      tasks.push(created);
      AT.toast("Mission launched into orbit.");
      e.target.reset();
      document.getElementById("t-prio").value = "med";
      render({ newId: created.id });
    } catch (err) {
      AT.toast(err.message, "error");
    }
  });

  // BACKEND HOOK: PATCH /api/tasks/<id>   (toggle done OR field edit)
  // BACKEND HOOK: DELETE /api/tasks/<id>  (delete one)
  listEl.addEventListener("click", async function (e) {
    const li = e.target.closest(".task");
    if (!li) return;
    const id = li.dataset.id;
    const t = tasks.find(x => String(x.id) === String(id));
    if (!t) return;

    const act = e.target.closest("[data-act]")?.dataset.act;
    if (!act) return;

    if (act === "toggle") {
      const newDone = e.target.checked;
      try {
        const data = await AT.api(`${AT.URL.API_TASKS}/${encodeURIComponent(id)}`, {
          method: "PATCH",
          body: { done: newDone }
        });
        const updated = (data && data.task) || data;
        Object.assign(t, updated || { done: newDone });
        if (t.done) {
          li.classList.add("burning");
          setTimeout(() => render(), 460);
        } else {
          render();
        }
      } catch (err) {
        // Revert optimistic checkbox
        e.target.checked = !newDone;
        AT.toast(err.message, "error");
      }
    } else if (act === "edit") {
      openEdit(t);
    } else if (act === "delete") {
      li.classList.add("removing");
      try {
        await AT.api(`${AT.URL.API_TASKS}/${encodeURIComponent(id)}`, { method: "DELETE" });
        setTimeout(() => {
          tasks = tasks.filter(x => String(x.id) !== String(id));
          AT.toast("Mission decommissioned.");
          render();
        }, 380);
      } catch (err) {
        li.classList.remove("removing");
        AT.toast(err.message, "error");
      }
    }
  });

  document.querySelectorAll(".filter-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      filter = btn.dataset.filter;
      render();
    });
  });

  // BACKEND HOOK: DELETE /api/tasks?done=true   (bulk-burn completed tasks)
  document.getElementById("clear-completed").addEventListener("click", async () => {
    const n = tasks.filter(t => t.done).length;
    if (n === 0) return AT.toast("Nothing to burn — no completed missions.");
    if (!confirm(`Burn out ${n} completed mission${n>1?"s":""}? This cannot be undone.`)) return;
    document.querySelectorAll(".task.done").forEach(li => li.classList.add("removing"));
    try {
      await AT.api(`${AT.URL.API_TASKS}?done=true`, { method: "DELETE" });
      setTimeout(() => {
        tasks = tasks.filter(t => !t.done);
        AT.toast(`${n} mission${n>1?"s":""} burned out.`);
        render();
      }, 420);
    } catch (err) {
      document.querySelectorAll(".task.done").forEach(li => li.classList.remove("removing"));
      AT.toast(err.message, "error");
    }
  });

  /* ---------- Edit modal ---------- */
  const editModal = new bootstrap.Modal(document.getElementById("editModal"));
  function openEdit(t) {
    document.getElementById("e-id").value = t.id;
    document.getElementById("e-title").value = t.title;
    document.getElementById("e-desc").value = t.desc || "";
    document.getElementById("e-due").value = t.due || "";
    document.getElementById("e-prio").value = t.prio;
    editModal.show();
  }

  // BACKEND HOOK: PATCH /api/tasks/<id>   (edit fields)
  document.getElementById("save-edit").addEventListener("click", async () => {
    const id = document.getElementById("e-id").value;
    const t = tasks.find(x => String(x.id) === String(id));
    if (!t) return;
    const title = document.getElementById("e-title").value.trim();
    if (!title) return AT.toast("Title required.", "error");
    const payload = {
      title,
      desc: document.getElementById("e-desc").value.trim(),
      due: document.getElementById("e-due").value || null,
      prio: document.getElementById("e-prio").value
    };
    try {
      const data = await AT.api(`${AT.URL.API_TASKS}/${encodeURIComponent(id)}`, {
        method: "PATCH",
        body: payload
      });
      const updated = (data && data.task) || data;
      Object.assign(t, updated || payload);
      editModal.hide();
      AT.toast("Mission updated.");
      render();
    } catch (err) {
      AT.toast(err.message, "error");
    }
  });

  /* ---------- Default date ---------- */
  document.getElementById("t-due").min = new Date().toISOString().slice(0, 10);

  // Initial load — pull tasks from the server, then render.
  fetchTasks();
})();

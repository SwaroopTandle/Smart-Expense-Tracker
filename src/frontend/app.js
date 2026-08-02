/* =========================================================================
   Ledger — Smart Expense Tracker — frontend logic
   Talks to the FastAPI backend over the REST API.
   ========================================================================= */

(() => {
  "use strict";

  // ------------------------------------------------------------------
  // Config / state
  // ------------------------------------------------------------------
  let API_BASE = localStorage.getItem("ledger_api_base") || "http://localhost:8000";
  const LS_THEME = "ledger_theme";

  const CATEGORY_META = {
    Food:          { icon: "🍔", color: "#F5A524" },
    Transport:     { icon: "🚗", color: "#3AA0FF" },
    Shopping:      { icon: "🛍️", color: "#8B7CFF" },
    Entertainment: { icon: "🎬", color: "#F5455C" },
    Bills:         { icon: "🧾", color: "#5B6EF5" },
    Health:        { icon: "💊", color: "#22C55E" },
    Education:     { icon: "🎓", color: "#3AA0FF" },
    Travel:        { icon: "✈️", color: "#22C5B0" },
    Groceries:     { icon: "🛒", color: "#84CC16" },
    Other:         { icon: "📦", color: "#94A3B8" },
  };

  let state = {
    expenses: [],
    categories: [],
    filters: { search: "", category: "", start: "", end: "", sortBy: "date", order: "desc" },
    budget: 20000,
    monthlyTotals: {},
  };

  // ------------------------------------------------------------------
  // Helpers
  // ------------------------------------------------------------------
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  const inr = (n) =>
    "₹" + Number(n || 0).toLocaleString("en-IN", { maximumFractionDigits: 2, minimumFractionDigits: 0 });

  const fmtDate = (iso) => {
    const d = new Date(iso + "T00:00:00");
    return d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
  };

  async function api(path, options = {}) {
    const res = await fetch(`${API_BASE}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    if (!res.ok) {
      let detail = "Request failed";
      try {
        const body = await res.json();
        detail = body.detail || JSON.stringify(body);
      } catch (_) {}
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }
    if (res.status === 204) return null;
    return res.json();
  }

  // ------------------------------------------------------------------
  // Toasts
  // ------------------------------------------------------------------
  function toast(message, icon = "✅") {
    const stack = $("#toastStack");
    const el = document.createElement("div");
    el.className = "toast";
    el.innerHTML = `<span class="toast-icon">${icon}</span><span>${message}</span>`;
    stack.appendChild(el);
    setTimeout(() => {
      el.classList.add("leaving");
      setTimeout(() => el.remove(), 240);
    }, 2600);
  }

  // ------------------------------------------------------------------
  // Theme
  // ------------------------------------------------------------------
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(LS_THEME, theme);
    $("#iconSun").style.display = theme === "dark" ? "block" : "none";
    $("#iconMoon").style.display = theme === "dark" ? "none" : "block";
  }
  function toggleTheme() {
    const current = document.documentElement.getAttribute("data-theme");
    applyTheme(current === "dark" ? "light" : "dark");
  }

  // ------------------------------------------------------------------
  // Navigation
  // ------------------------------------------------------------------
  function switchView(view) {
    $$(".view").forEach((v) => v.classList.remove("active"));
    $(`#view-${view}`).classList.add("active");
    $$(".nav-item").forEach((n) => n.classList.toggle("active", n.dataset.view === view));
    $("#sidebar").classList.remove("open");
    $("#scrim").classList.remove("open");
  }

  // ------------------------------------------------------------------
  // Data loading
  // ------------------------------------------------------------------
  async function loadCategories() {
    try {
      state.categories = await api("/api/categories");
    } catch (e) {
      state.categories = Object.keys(CATEGORY_META);
    }
    const opts = state.categories.map((c) => `<option value="${c}">${c}</option>`).join("");
    $("#fieldCategory").innerHTML = opts;
    $("#filterCategory").innerHTML = `<option value="">All categories</option>` + opts;
  }

  async function loadBudget() {
    try {
      const budget = await api("/api/budget");
      state.budget = Number(budget.amount) || 20000;
    } catch (e) {
      state.budget = 20000;
    }
  }

  async function loadExpenses() {
    const params = new URLSearchParams();
    if (state.filters.category) params.set("category", state.filters.category);
    if (state.filters.start) params.set("start_date", state.filters.start);
    if (state.filters.search) params.set("search", state.filters.search);
    params.set("sort_by", state.filters.sortBy);
    params.set("order", state.filters.order);

    try {
      state.expenses = await api(`/api/expenses?${params.toString()}`);
    } catch (e) {
      toast("Could not reach the API — check Settings for the API base URL", "⚠️");
      state.expenses = [];
    }
    try {
      state.monthlyTotals = await api("/api/analytics/monthly");
    } catch (e) {
      state.monthlyTotals = state.expenses.reduce((totals, expense) => {
        totals[expense.date.slice(0, 7)] = (totals[expense.date.slice(0, 7)] || 0) + expense.amount;
        return totals;
      }, {});
    }
    renderExpenseList();
    renderDashboard();
    renderBudgetPage();
  }

  // ------------------------------------------------------------------
  // Render: expense list
  // ------------------------------------------------------------------
  function renderExpenseList() {
    const list = $("#expenseList");
    const empty = $("#emptyState");
    let items = state.expenses;

    if (items.length === 0) {
      list.innerHTML = "";
      empty.style.display = "flex";
      return;
    }
    empty.style.display = "none";

    list.innerHTML = items
      .map((e) => {
        const meta = CATEGORY_META[e.category] || CATEGORY_META.Other;
        return `
        <div class="expense-card" data-id="${e.id}">
          <div class="expense-cat-icon" style="background:${meta.color}22;color:${meta.color}">${meta.icon}</div>
          <div class="expense-info">
            <div class="expense-title-row">
              <span class="expense-title">${escapeHtml(e.title)}</span>
              <span class="expense-cat-tag" style="background:${meta.color}22;color:${meta.color}">${e.category}</span>
            </div>
            <div class="expense-meta">
              <span>${fmtDate(e.date)}</span>
              ${e.notes ? `<span>· ${escapeHtml(e.notes)}</span>` : ""}
            </div>
          </div>
          <div class="expense-amount mono">${inr(e.amount)}</div>
          <div class="expense-actions">
            <button class="icon-btn edit-btn" title="Edit" data-id="${e.id}">
              <svg viewBox="0 0 24 24" width="15" height="15"><path d="M4 20l4-1 11-11-3-3L5 16l-1 4z" stroke="currentColor" stroke-width="1.7" fill="none" stroke-linejoin="round"/></svg>
            </button>
            <button class="icon-btn danger delete-btn" title="Delete" data-id="${e.id}">
              <svg viewBox="0 0 24 24" width="15" height="15"><path d="M5 7h14M9 7V5a2 2 0 012-2h2a2 2 0 012 2v2m2 0v13a2 2 0 01-2 2H8a2 2 0 01-2-2V7h12z" stroke="currentColor" stroke-width="1.7" fill="none" stroke-linejoin="round"/></svg>
            </button>
          </div>
        </div>`;
      })
      .join("");

    $$(".edit-btn").forEach((b) => b.addEventListener("click", () => openEditModal(b.dataset.id)));
    $$(".delete-btn").forEach((b) => b.addEventListener("click", () => deleteExpense(b.dataset.id)));
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str || "";
    return div.innerHTML;
  }

  // ------------------------------------------------------------------
  // Render: dashboard
  // ------------------------------------------------------------------
  function currentMonthKey() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
  }

  function renderDashboard() {
    const all = state.expenses;
    const total = all.reduce((s, e) => s + e.amount, 0);
    const monthKey = currentMonthKey();
    const monthTotal = all.filter((e) => e.date.startsWith(monthKey)).reduce((s, e) => s + e.amount, 0);
    const remaining = Math.max(state.budget - monthTotal, 0);

    $("#statTotal").textContent = inr(total);
    $("#statTotalSub").textContent = `${all.length} transaction${all.length === 1 ? "" : "s"}`;
    $("#statCount").textContent = all.length;
    $("#statCountSub").textContent = "recorded expenses";
    $("#statMonth").textContent = inr(monthTotal);
    $("#statMonthSub").textContent = new Date().toLocaleDateString("en-IN", { month: "long", year: "numeric" });
    $("#statRemaining").textContent = inr(remaining);
    $("#statRemainingSub").textContent = `of ${inr(state.budget)} monthly limit`;

    updateBudgetRing(monthTotal, "ringFill", "ringPct", "budgetPill", "budgetSpent", "budgetLimit");

    // recent activity
    const recent = [...all].sort((a, b) => (a.date < b.date ? 1 : -1)).slice(0, 6);
    const recentList = $("#recentList");
    if (recent.length === 0) {
      recentList.innerHTML = `<p class="subtle small" style="padding:8px 0">No expenses yet — add your first one to see activity here.</p>`;
    } else {
      recentList.innerHTML = recent
        .map((e) => {
          const meta = CATEGORY_META[e.category] || CATEGORY_META.Other;
          return `<div class="recent-row">
          <div class="recent-icon" style="background:${meta.color}22;color:${meta.color}">${meta.icon}</div>
          <div class="recent-info">
            <div class="recent-title">${escapeHtml(e.title)}</div>
            <div class="recent-date">${fmtDate(e.date)} · ${e.category}</div>
          </div>
          <div class="recent-amount mono">${inr(e.amount)}</div>
        </div>`;
        })
        .join("");
    }

    // mini sidebar budget
    const pct = Math.min(Math.round((monthTotal / state.budget) * 100) || 0, 999);
    $("#miniBudgetPct").textContent = `${pct}%`;
    $("#miniBudgetFill").style.width = `${Math.min(pct, 100)}%`;
    $("#miniBudgetFill").style.background =
      pct >= 100 ? "var(--red)" : pct >= 90 ? "var(--amber)" : "linear-gradient(90deg, var(--accent), var(--accent-2))";
  }

  function updateBudgetRing(spent, ringId, pctId, pillId, spentId, limitId) {
    const pct = state.budget > 0 ? Math.min(spent / state.budget, 1.3) : 0;
    const circumference = 364.4;
    const offset = circumference * (1 - Math.min(pct, 1));
    const ring = $(`#${ringId}`);
    ring.style.strokeDashoffset = offset;

    const pctDisplay = Math.round((spent / state.budget) * 100) || 0;
    $(`#${pctId}`).textContent = `${pctDisplay}%`;

    const pill = $(`#${pillId}`);
    if (pctDisplay >= 100) {
      ring.style.stroke = "var(--red)";
      pill.textContent = "Over budget";
      pill.className = "pill danger";
    } else if (pctDisplay >= 90) {
      ring.style.stroke = "var(--amber)";
      pill.textContent = "Near limit";
      pill.className = "pill warn";
    } else {
      ring.style.stroke = "var(--accent)";
      pill.textContent = "On track";
      pill.className = "pill";
    }
    $(`#${spentId}`).textContent = inr(spent);
    $(`#${limitId}`).textContent = inr(state.budget);
  }

  // ------------------------------------------------------------------
  // Render: budget page
  // ------------------------------------------------------------------
  function renderBudgetPage() {
    const monthKey = currentMonthKey();
    const monthExpenses = state.expenses.filter((e) => e.date.startsWith(monthKey));
    const monthTotal = monthExpenses.reduce((s, e) => s + e.amount, 0);
    updateBudgetRing(monthTotal, "ringFill2", "ringPct2", "budgetPill2", "budgetSpent2", "budgetLimit2");
    $("#budgetInput").value = state.budget;

    const byCat = {};
    monthExpenses.forEach((e) => (byCat[e.category] = (byCat[e.category] || 0) + e.amount));
    const rows = Object.entries(byCat).sort((a, b) => b[1] - a[1]);
    const wrap = $("#categoryBreakdown");
    if (rows.length === 0) {
      wrap.innerHTML = `<p class="subtle small">No spending recorded for this month yet.</p>`;
      renderMonthlyHistory();
      return;
    }
    const max = Math.max(...rows.map((r) => r[1]));
    wrap.innerHTML = rows
      .map(([cat, amt]) => {
        const meta = CATEGORY_META[cat] || CATEGORY_META.Other;
        const pct = Math.round((amt / max) * 100);
        return `<div class="cat-row">
        <div class="cat-row-icon" style="background:${meta.color}22;color:${meta.color}">${meta.icon}</div>
        <div class="cat-row-bar-wrap">
          <div class="cat-row-top"><span>${cat}</span><span class="mono">${inr(amt)}</span></div>
          <div class="cat-row-bar"><div class="cat-row-bar-fill" style="width:${pct}%;background:${meta.color}"></div></div>
        </div>
      </div>`;
      })
      .join("");

    renderMonthlyHistory();
  }

  function renderMonthlyHistory() {
    const history = $("#monthlyHistory");
    const entries = Object.entries(state.monthlyTotals).sort((a, b) => b[0].localeCompare(a[0]));
    if (entries.length === 0) {
      history.innerHTML = `<p class="subtle small">No monthly expenses recorded yet.</p>`;
      return;
    }
    const max = Math.max(...entries.map(([, total]) => total), 1);
    history.innerHTML = entries
      .map(([month, total]) => {
        const label = new Date(`${month}-02T00:00:00`).toLocaleDateString("en-IN", { month: "long", year: "numeric" });
        const width = Math.max(Math.round((total / max) * 100), 2);
        return `<div class="monthly-row">
          <div class="monthly-row-head"><span>${label}</span><span class="mono">${inr(total)}</span></div>
          <div class="monthly-bar"><div class="monthly-bar-fill" style="width:${width}%"></div></div>
        </div>`;
      })
      .join("");
  }

  // ------------------------------------------------------------------
  // Modal / form
  // ------------------------------------------------------------------
  function openAddModal() {
    $("#modalTitle").textContent = "Add expense";
    $("#submitBtn").textContent = "Add expense";
    $("#expenseForm").reset();
    $("#editId").value = "";
    $("#fieldDate").value = new Date().toISOString().slice(0, 10);
    $("#modalBackdrop").classList.add("open");
    setTimeout(() => $("#fieldTitle").focus(), 50);
  }

  function openEditModal(id) {
    const e = state.expenses.find((x) => x.id === id);
    if (!e) return;
    $("#modalTitle").textContent = "Edit expense";
    $("#submitBtn").textContent = "Save changes";
    $("#editId").value = e.id;
    $("#fieldTitle").value = e.title;
    $("#fieldAmount").value = e.amount;
    $("#fieldCategory").value = e.category;
    $("#fieldDate").value = e.date;
    $("#fieldNotes").value = e.notes || "";
    $("#modalBackdrop").classList.add("open");
  }

  function closeModal() {
    $("#modalBackdrop").classList.remove("open");
  }

  async function submitForm(evt) {
    evt.preventDefault();
    const id = $("#editId").value;
    const payload = {
      title: $("#fieldTitle").value.trim(),
      amount: parseFloat($("#fieldAmount").value),
      category: $("#fieldCategory").value,
      date: $("#fieldDate").value,
      notes: $("#fieldNotes").value.trim(),
    };
    if (!payload.title || !payload.amount || !payload.category || !payload.date) {
      toast("Please fill in all required fields", "⚠️");
      return;
    }
    try {
      if (id) {
        await api(`/api/expenses/${id}`, { method: "PUT", body: JSON.stringify(payload) });
        toast("Expense updated", "✏️");
      } else {
        await api("/api/expenses", { method: "POST", body: JSON.stringify(payload) });
        toast("Expense added successfully", "✅");
      }
      closeModal();
      await loadExpenses();
    } catch (e) {
      toast(e.message || "Something went wrong", "⚠️");
    }
  }

  async function deleteExpense(id) {
    if (!confirm("Delete this expense? This cannot be undone.")) return;
    try {
      await api(`/api/expenses/${id}`, { method: "DELETE" });
      toast("Expense deleted", "🗑");
      await loadExpenses();
    } catch (e) {
      toast(e.message || "Could not delete expense", "⚠️");
    }
  }

  // ------------------------------------------------------------------
  // Filters
  // ------------------------------------------------------------------
  let searchDebounce;
  function bindFilters() {
    $("#filterSearch").addEventListener("input", (e) => {
      clearTimeout(searchDebounce);
      searchDebounce = setTimeout(() => {
        state.filters.search = e.target.value;
        loadExpenses();
      }, 250);
    });
    $("#globalSearch").addEventListener("input", (e) => {
      clearTimeout(searchDebounce);
      searchDebounce = setTimeout(() => {
        state.filters.search = e.target.value;
        $("#filterSearch").value = e.target.value;
        switchView("expenses");
        loadExpenses();
      }, 250);
    });
    $("#filterCategory").addEventListener("change", (e) => {
      state.filters.category = e.target.value;
      loadExpenses();
    });
    $("#filterStart").addEventListener("change", (e) => {
      state.filters.start = e.target.value;
      loadExpenses();
    });
    $("#sortBy").addEventListener("change", (e) => {
      state.filters.sortBy = e.target.value;
      loadExpenses();
    });
    $("#sortDirBtn").addEventListener("click", () => {
      state.filters.order = state.filters.order === "desc" ? "asc" : "desc";
      $("#sortDirIcon").style.transform = state.filters.order === "asc" ? "rotate(180deg)" : "rotate(0deg)";
      loadExpenses();
    });
  }

  // ------------------------------------------------------------------
  // Init
  // ------------------------------------------------------------------
  function bindNav() {
    $$(".nav-item").forEach((n) => n.addEventListener("click", () => switchView(n.dataset.view)));
    $$("[data-view-link]").forEach((n) => n.addEventListener("click", () => switchView(n.dataset.viewLink)));
    $("#menuToggle").addEventListener("click", () => {
      $("#sidebar").classList.toggle("open");
      $("#scrim").classList.toggle("open");
    });
    $("#scrim").addEventListener("click", () => {
      $("#sidebar").classList.remove("open");
      $("#scrim").classList.remove("open");
    });
  }

  function bindModal() {
    $("#expAddBtn").addEventListener("click", openAddModal);
    $("#emptyAddBtn").addEventListener("click", openAddModal);
    $("#modalClose").addEventListener("click", closeModal);
    $("#modalBackdrop").addEventListener("click", (e) => {
      if (e.target.id === "modalBackdrop") closeModal();
    });
    $("#expenseForm").addEventListener("submit", submitForm);
    $("#clearFormBtn").addEventListener("click", () => $("#expenseForm").reset());
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeModal();
    });
  }

  function bindSettings() {
    $("#themeToggle").addEventListener("click", toggleTheme);
    $("#settingsThemeBtn").addEventListener("click", toggleTheme);
    $("#apiBaseInput").value = API_BASE;
    $("#apiBaseInput").addEventListener("change", (e) => {
      API_BASE = e.target.value.replace(/\/$/, "");
      localStorage.setItem("ledger_api_base", API_BASE);
      toast("API base URL updated", "🔧");
      loadExpenses();
    });
    $("#clearAllBtn").addEventListener("click", async () => {
      if (!confirm("Delete ALL expenses? This cannot be undone.")) return;
      try {
        for (const e of [...state.expenses]) {
          await api(`/api/expenses/${e.id}`, { method: "DELETE" });
        }
        toast("All expenses cleared", "🗑");
        await loadExpenses();
      } catch (e) {
        toast("Could not clear all data", "⚠️");
      }
    });
    $("#saveBudgetBtn").addEventListener("click", async () => {
      const val = parseFloat($("#budgetInput").value);
      if (!val || val <= 0) {
        toast("Enter a valid budget amount", "⚠️");
        return;
      }
      try {
        const budget = await api("/api/budget", {
          method: "PUT",
          body: JSON.stringify({ amount: val }),
        });
        state.budget = Number(budget.amount);
        toast("Budget updated", "🎯");
        renderDashboard();
        renderBudgetPage();
      } catch (e) {
        toast("Could not save the budget", "⚠️");
      }
    });
  }

  function init() {
    applyTheme(localStorage.getItem(LS_THEME) || "dark");
    bindNav();
    bindModal();
    bindFilters();
    bindSettings();
    Promise.all([loadCategories(), loadBudget()]).then(loadExpenses);
  }

  document.addEventListener("DOMContentLoaded", init);
})();

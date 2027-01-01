/* Main application shell for WM Studio: War-Room Monitor + Snapshot Studio views. */

const state = {
  view: "dashboard",
  theme: localStorage.getItem("wm-theme") || "dark",
  dashboard: null,
  activeRunId: "",
  ops: [],
  meta: null,
  q: "",
  path: "all",
  status: "all",
  selected: new Set(JSON.parse(sessionStorage.getItem("studio-selected") || "[]")),
  warnings: null,
  active: null,
  runs: null,
  archive: null,
  openRun: null,
  openOp: null,
  prevView: "runs",
  docs: null,
  doc: null,
  error: "",
  busy: false,
};

const monitorRoot = document.getElementById("monitor-root");
const studioRoot = document.getElementById("studio-root");
let monitorMounted = false;

function applyTheme(theme) {
  state.theme = theme === "light" ? "light" : "dark";
  document.documentElement.dataset.theme = state.theme;
  localStorage.setItem("wm-theme", state.theme);
  if (window.WMMap) window.WMMap.setTheme(state.theme);
}

applyTheme(state.theme);

function startHktClock() {
  const tick = () => {
    const el = document.getElementById("live-hkt-clock");
    if (!el) return;
    try {
      const fmt = new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Hong_Kong",
        year: "numeric",
        month: "short",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false,
      });
      el.textContent = `${fmt.format(new Date())} HKT`;
    } catch (_e) {
      el.textContent = new Date().toISOString();
    }
  };
  tick();
  setInterval(tick, 1000);
}

document.addEventListener("keydown", (event) => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    openSearchModal();
  } else if (event.key === "Escape") {
    closeSearchModal();
    closeRefreshModal();
    if (window.WMDashboard && window.WMDashboard.getUi().focusedPanel) {
      window.WMDashboard.setPanelFocus(null);
    }
    const drawer = document.getElementById("panels-drawer");
    if (drawer) drawer.hidden = true;
  } else if (event.key === "Enter" && event.target && event.target.id === "refresh-password") {
    event.preventDefault();
    submitRefreshTrigger();
  }
});

document.body.addEventListener("click", (event) => {
  // Clickable row that flies the map/globe to coordinates
  const flyRow = event.target.closest("[data-fly-lat]");
  if (flyRow && !event.target.closest("a, button")) {
    const lat = Number(flyRow.dataset.flyLat);
    const lon = Number(flyRow.dataset.flyLon);
    if (Number.isFinite(lat) && Number.isFinite(lon)) {
      window.WMMap.flyTo(lat, lon, 5.2);
      window.WMDashboard.showPopup({
        lat,
        lon,
        title: flyRow.dataset.flyTitle || "",
        meta: flyRow.dataset.flyMeta || "",
        detail: flyRow.dataset.flyDetail || "",
        url: flyRow.dataset.flyUrl || "",
      });
    }
    return;
  }

  // Operations card selection click
  const card = event.target.closest("article.card");
  if (card && !event.target.closest("input, button, a")) {
    const box = card.querySelector("input[data-op]");
    if (box) {
      box.checked = !box.checked;
      box.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }

  // Mode view switch (Dashboard / Operations / Stored Runs / Docs)
  const view = event.target.closest("[data-view]");
  if (view) {
    state.view = view.dataset.view;
    state.error = "";
    syncTabs();
    render();
    return;
  }

  // Preset tab switch
  const presetBtn = event.target.closest("[data-preset]");
  if (presetBtn) {
    window.WMDashboard.applyPreset(presetBtn.dataset.preset);
    return;
  }

  // Map 2D / 3D switch
  const mapMode = event.target.closest("[data-map-mode]");
  if (mapMode) {
    window.WMMap.setMode(mapMode.dataset.mapMode);
    document.querySelectorAll("[data-map-mode]").forEach((b) => {
      b.classList.toggle("is-on", b.dataset.mapMode === mapMode.dataset.mapMode);
    });
    return;
  }

  // Map time range pills
  const rangeBtn = event.target.closest("[data-map-range]");
  if (rangeBtn) {
    window.WMMap.setRange(rangeBtn.dataset.mapRange);
    document.querySelectorAll("[data-map-range]").forEach((b) => {
      b.classList.toggle("is-on", b.dataset.mapRange === rangeBtn.dataset.mapRange);
    });
    return;
  }

  // Panel grid columns switch (Auto / 1 / 2 / 3)
  const gridColsBtn = event.target.closest("[data-grid-cols]");
  if (gridColsBtn) {
    window.WMDashboard.setGridCols(gridColsBtn.dataset.gridCols);
    return;
  }

  // Panel inner tab switch
  const ptab = event.target.closest("[data-panel-tab]");
  if (ptab) {
    const ui = window.WMDashboard.getUi();
    ui.panelTabs[ptab.dataset.panelTab] = ptab.dataset.tabKey;
    window.WMDashboard.renderPanelsOnly();
    return;
  }

  // Opt-in live news channel switch
  const chan = event.target.closest("[data-live-channel]");
  if (chan) {
    window.WMDashboard.getUi().liveChannel = chan.dataset.liveChannel;
    window.WMDashboard.renderPanelsOnly();
    return;
  }

  // Global search result click
  const sres = event.target.closest("[data-search-idx]");
  if (sres) {
    handleSearchPick(Number(sres.dataset.searchIdx));
    return;
  }

  const action = event.target.closest("[data-action]");
  if (!action) return;
  const name = action.dataset.action;

  if (name === "toggle-theme") applyTheme(state.theme === "dark" ? "light" : "dark");
  if (name === "open-search") openSearchModal();
  if (name === "close-search") closeSearchModal();
  if (name === "open-refresh") openRefreshModal();
  if (name === "close-refresh") closeRefreshModal();
  if (name === "trigger-fetch") submitRefreshTrigger();
  if (name === "check-trigger-status") checkTriggerStatus(false);
  if (name === "logout-trigger") logoutTriggerSession();
  if (name === "reload-site") location.reload();
  if (name === "toggle-panels-drawer") {
    const drawer = document.getElementById("panels-drawer");
    if (drawer) {
      drawer.hidden = !drawer.hidden;
      if (!drawer.hidden) window.WMDashboard.renderPanelsDrawer();
    }
  }
  if (name === "show-posture" && state.dashboard && state.dashboard.posture) {
    const p = state.dashboard.posture;
    window.WMDashboard.showPopup({
      lat: 20,
      lon: 20,
      title: `${p.label} — Local Snapshot Composite (${p.score}/100)`,
      meta: `L4 Advisories: ${p.findings.level4_advisories} · M6+ Quakes: ${p.findings.m6_earthquakes} · GDACS Red: ${p.findings.gdacs_red} · Degraded Cloud: ${p.findings.degraded_services}`,
      detail: p.note,
    });
  }
  if (name === "zoom-in") window.WMMap.zoomBy(1);
  if (name === "zoom-out") window.WMMap.zoomBy(-1);
  if (name === "zoom-home") {
    const reg = document.getElementById("region-select");
    if (reg) reg.value = "global";
    window.WMMap.flyToRegion("global");
  }
  if (name === "toggle-layers-box") {
    const ui = window.WMDashboard.getUi();
    ui.layersCollapsed = !ui.layersCollapsed;
    const box = document.getElementById("wm-layers-box");
    const caret = document.getElementById("wm-layers-caret");
    if (box) box.classList.toggle("collapsed", ui.layersCollapsed);
    if (caret) caret.textContent = ui.layersCollapsed ? "▸" : "▾";
  }
  if (name === "close-popup") window.WMDashboard.hidePopup();
  if (name === "toggle-map-expand") {
    const cur = window.WMDashboard.getUi().mapLayout;
    window.WMDashboard.setMapLayout(cur === "expanded" ? "split" : "expanded");
  }
  if (name === "hide-map") {
    window.WMDashboard.setMapLayout("collapsed");
  }
  if (name === "show-map") {
    window.WMDashboard.setMapLayout("split");
  }
  if (name === "collapse-panel") window.WMDashboard.toggleCollapse(action.dataset.panelId);
  if (name === "span-panel") window.WMDashboard.toggleSpan(action.dataset.panelId);
  if (name === "focus-panel") window.WMDashboard.setPanelFocus(action.dataset.panelId);
  if (name === "unfocus-panel") window.WMDashboard.setPanelFocus(null);
  if (name === "close-panel") window.WMDashboard.closePanel(action.dataset.panelId);
  if (name === "expand-all-panels") window.WMDashboard.expandAllPanels();
  if (name === "collapse-all-panels") window.WMDashboard.collapseAllPanels();
  if (name === "reset-layout") window.WMDashboard.resetLayout();

  // Snapshot Studio actions
  if (name === "select-visible") selectVisible(true);
  if (name === "clear-visible") selectVisible(false);
  if (name === "clear-all") setSelected([]);
  if (name === "warn") checkWindows();
  if (name === "fetch") startFetch();
  if (name === "open-run") openRun(action.dataset.id);
  if (name === "open-op") openOperation(action.dataset.run, action.dataset.op);
  if (name === "back-runs") {
    state.openOp = null;
    state.openRun = null;
    render();
  }
  if (name === "back-ops") {
    state.openOp = null;
    if (!state.openRun && state.prevView && state.prevView !== "runs") {
      state.view = state.prevView;
      syncTabs();
    }
    render();
  }
  if (name === "open-doc") openDoc(action.dataset.id);
  if (name === "back-docs") {
    state.doc = null;
    render();
  }
  if (name === "show-full-json" && state.openOp) {
    state.openOpFull = true;
    renderRuns();
  }
  if (name === "download-json" && state.openOp) {
    downloadOpenOpJson();
  }
});

document.body.addEventListener("change", (event) => {
  const target = event.target;
  if (target.matches("input[data-map-layer]")) {
    window.WMMap.setLayer(target.dataset.mapLayer, target.checked);
    return;
  }
  if (target.matches("input[data-toggle-panel]")) {
    window.WMDashboard.togglePanel(target.dataset.togglePanel, target.checked);
    return;
  }
  if (target.id === "region-select") {
    window.WMMap.flyToRegion(target.value);
    return;
  }
  if (target.id === "run-select") {
    state.activeRunId = target.value;
    loadDashboard(target.value);
    return;
  }
  if (target.matches("input[data-op]")) {
    const next = new Set(state.selected);
    if (target.checked) next.add(target.dataset.op);
    else next.delete(target.dataset.op);
    setSelected([...next]);
    paintCount();
  }
  if (target.id === "path" || target.id === "status") {
    state[target.id] = target.value;
    paintOps();
  }
});

document.body.addEventListener("input", (event) => {
  if (event.target.id === "q") {
    state.q = event.target.value;
    paintOps();
  }
  if (event.target.id === "wm-layers-search") {
    window.WMDashboard.getUi().layerSearch = event.target.value;
    window.WMDashboard.renderLayerDrawerRows();
  }
  if (event.target.id === "wm-ops-explorer-q") {
    window.WMDashboard.getUi().opsExplorerQuery = event.target.value;
    window.WMDashboard.renderOpsExplorerRows();
  }
  if (event.target.id === "global-search-input") {
    paintGlobalSearch(event.target.value);
  }
});

let lastSearchResults = [];

function openSearchModal() {
  const modal = document.getElementById("search-modal");
  const input = document.getElementById("global-search-input");
  if (!modal || !input) return;
  modal.hidden = false;
  input.value = "";
  paintGlobalSearch("");
  input.focus();
}

function closeSearchModal() {
  const modal = document.getElementById("search-modal");
  if (modal) modal.hidden = true;
}

function paintGlobalSearch(query) {
  const box = document.getElementById("global-search-results");
  if (!box) return;
  lastSearchResults = window.WMDashboard.searchAll(query, state.ops);
  if (!lastSearchResults.length) {
    box.innerHTML = `<div class="wm-row"><div class="wm-row-sub">No matching intelligence records.</div></div>`;
    return;
  }
  box.innerHTML = lastSearchResults.map((r, idx) => `
    <div class="wm-row clickable" data-search-idx="${idx}">
      <div class="wm-row-main">
        <div class="wm-row-title">${esc(r.title)}</div>
        <div class="wm-row-sub">${esc(r.meta || "")}</div>
      </div>
      <div class="wm-row-right"><span class="wm-sev low">${esc(r.kind)}</span></div>
    </div>
  `).join("");
}

function handleSearchPick(idx) {
  const item = lastSearchResults[idx];
  closeSearchModal();
  if (!item) return;
  if (item.opId) {
    const matched = state.ops.find((o) => o.operation_id === item.opId);
    const runId = item.runId || (matched && matched.latest_run_id) || "";
    if (runId) {
      openOperation(runId, item.opId);
      return;
    }
    state.view = "operations";
    state.q = item.opId;
    syncTabs();
    render();
    return;
  }
  if (typeof item.lat === "number" && typeof item.lon === "number") {
    if (state.view !== "dashboard") {
      state.view = "dashboard";
      syncTabs();
      render();
    }
    setTimeout(() => {
      window.WMMap.flyTo(item.lat, item.lon, 5.2);
      window.WMDashboard.showPopup(item);
    }, 80);
    return;
  }
  if (item.url) {
    window.open(item.url, "_blank", "noopener,noreferrer");
  }
}

function syncTabs() {
  document.querySelectorAll("[data-view]").forEach((button) => {
    if (button.classList.contains("wm-brand")) return;
    button.classList.toggle("is-on", button.dataset.view === state.view);
  });
  const isDash = state.view === "dashboard";
  const subbar = document.getElementById("dashboard-subbar");
  const hControls = document.getElementById("dashboard-header-controls");
  if (subbar) subbar.hidden = !isDash;
  if (hControls) hControls.style.display = isDash ? "inline-flex" : "none";
}

function setSelected(ids) {
  state.selected = new Set(ids);
  sessionStorage.setItem("studio-selected", JSON.stringify([...state.selected]));
}

const STATIC_MODE = Boolean(
  window.__WM_STATIC_MODE__ || document.querySelector('meta[name="wm-static-mode"]')
);

function resolveApiUrl(path) {
  if (!STATIC_MODE) return path;
  const [rawPath, rawQuery] = path.split("?");
  if (rawPath === "/api/dashboard") {
    const params = new URLSearchParams(rawQuery || "");
    const run = params.get("run");
    return run ? `/api/dashboard/${encodeURIComponent(run)}.json` : "/api/dashboard.json";
  }
  return `${rawPath}.json`;
}

async function api(path, options) {
  if (STATIC_MODE && options && options.method && options.method.toUpperCase() !== "GET") {
    throw new Error("This static export is read-only. Refresh snapshots via GitHub Actions or run wmcollect studio locally.");
  }
  const response = await fetch(resolveApiUrl(path), options);
  if (response.status === 401) {
    location.replace("/");
    return new Promise(() => {});
  }
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.error || `Request failed (${response.status})`);
  }
  return payload;
}

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));
}

function syncHeaderTelemetry(data) {
  if (!data) return;
  const p = data.posture || {};
  const pill = document.getElementById("posture-pill");
  const lvl = document.getElementById("posture-level");
  if (pill && lvl) {
    pill.className = `wm-posture-pill lvl-${p.level || 5}`;
    lvl.textContent = `${p.level || 5} · ${p.score ?? 0}`;
  }
  const findings = document.getElementById("findings-count");
  if (findings && p.findings) {
    findings.textContent = `${p.findings.level4_advisories} L4 · ${p.findings.total_signals} SIG`;
  }
  const cov = data.coverage || {};
  const covChip = document.getElementById("coverage-chip");
  if (covChip) {
    covChip.textContent = `${cov.fetched || 0}/${cov.total_operations || 270} fetched · ${cov.analogues || 0} analogues · ${cov.needs_key || 0} keyed`;
  }
  const ageChip = document.getElementById("snapshot-age-chip");
  if (ageChip) {
    ageChip.textContent = `Snapshot: ${data.snapshot_retrieved_hkt || data.active_run_id || "—"}`;
  }
  const runSel = document.getElementById("run-select");
  if (runSel && Array.isArray(data.runs)) {
    runSel.innerHTML = data.runs
      .filter((r) => r.id !== "repo-products-2026-12-12")
      .map((r) => `<option value="${esc(r.id)}" ${r.id === data.active_run_id ? "selected" : ""}>${esc(r.id)} (${r.operation_count})</option>`)
      .join("");
  }
}

async function loadDashboard(runId = "") {
  const qs = runId ? `?run=${encodeURIComponent(runId)}` : "";
  try {
    const data = await api(`/api/dashboard${qs}`);
    state.dashboard = data;
    state.activeRunId = data.active_run_id || "";
    syncHeaderTelemetry(data);
    if (monitorMounted) {
      window.WMDashboard.updateData(data);
    } else if (state.view === "dashboard") {
      window.WMDashboard.mount(monitorRoot, data, state.theme);
      monitorMounted = true;
    }
  } catch (error) {
    if (state.view === "dashboard") {
      monitorRoot.innerHTML = `<div class="studio-wrap"><p class="error">${esc(error.message)}</p></div>`;
    }
  }
}

function render() {
  state.error = state.error || "";
  const isDash = state.view === "dashboard";
  if (monitorRoot) {
    monitorRoot.hidden = false;
    monitorRoot.classList.toggle("is-offscreen", !isDash);
  }
  if (studioRoot) studioRoot.hidden = isDash;

  if (isDash) {
    window.scrollTo(0, 0);
    if (!state.dashboard) {
      monitorRoot.innerHTML = `<div class="studio-wrap"><p class="panel">Loading Global Situation Dashboard from stored snapshots…</p></div>`;
      loadDashboard(state.activeRunId);
      return;
    }
    if (!monitorMounted) {
      window.WMDashboard.mount(monitorRoot, state.dashboard, state.theme);
      monitorMounted = true;
    } else {
      requestAnimationFrame(() => window.WMMap.resize());
    }
  } else if (state.view === "operations") {
    renderOperations();
  } else if (state.view === "runs") {
    renderRuns();
  } else {
    renderBackground();
  }
}

/* ==========================================================================
   Snapshot Studio Views (Operations / Stored Runs / Background Docs)
   ========================================================================== */

function filtered() {
  const query = state.q.trim().toLowerCase();
  return state.ops.filter((op) => {
    if (state.path !== "all" && op.run_path !== state.path) return false;
    if (state.status !== "all" && op.collector_status !== state.status && op.products_status !== state.status) return false;
    if (!query) return true;
    const haystack = [op.operation_id, op.service, op.what_it_does, op.alternative_name, ...(op.missing_keys || [])].join(" ").toLowerCase();
    return haystack.includes(query);
  });
}

function renderOperations() {
  if (!state.meta) {
    studioRoot.innerHTML = `<div class="studio-wrap"><p class="panel">Loading the 270 operations…</p></div>`;
    return;
  }
  const statuses = statusOptions();
  const staticNotice = STATIC_MODE
    ? `<article class="banner products"><strong>Static Read-Only Export (Cloudflare Pages)</strong>Live fetching is disabled in static mode. Browse all 270 operations, stored runs, and docs here, or trigger the GitHub Actions workflow to collect fresh snapshots.</article>`
    : "";
  studioRoot.innerHTML = `<div class="studio-wrap">
    ${staticNotice}
    <section class="panel">
      <h2>Snapshot studio — Collector &amp; Local Analogues</h2>
      <p>Select any number, including one or all. <strong>${state.meta.collector_count}</strong> operations use the collector fetch path. <strong>${state.meta.products_count}</strong> use the local products module. Latest collector snapshot: ${esc(state.meta.latest_collector_run_id || "repo")} (${esc(state.meta.coverage_generated_at)}). Analogues: ${esc(state.meta.products_generated_at)}. WorldMonitor itself is never called.</p>
      <div class="filters">
        <label>Search<input id="q" type="search" value="${esc(state.q)}" placeholder="Operation, source, or key"></label>
        <label>Path<select id="path">
          <option value="all">All paths</option>
          <option value="collector">Collector fetch</option>
          <option value="products">Local analogues</option>
        </select></label>
        <label>Status<select id="status">${statuses}</select></label>
      </div>
      <div class="row-actions" style="margin-top:0.7rem">
        <button type="button" class="quiet" data-action="select-visible">Select visible</button>
        <button type="button" class="quiet" data-action="clear-visible">Unselect visible</button>
        <button type="button" class="quiet" data-action="clear-all">Clear all</button>
      </div>
    </section>
    <div id="warnings"></div>
    <div id="progress"></div>
    ${state.error ? `<p class="error">${esc(state.error)}</p>` : ""}
    <div class="action-bar">
      <strong id="count"></strong>
      <button type="button" class="secondary" data-action="warn" ${STATIC_MODE ? "disabled title='Disabled in static read-only mode'" : ""}>Check windows</button>
      <button type="button" class="primary" data-action="fetch" id="fetch-button" ${STATIC_MODE ? "disabled title='Disabled in static read-only mode'" : ""}>${STATIC_MODE ? "Read-only export" : "Fetch selected"}</button>
    </div>
    <div id="list"></div>
  </div>`;
  document.getElementById("path").value = state.path;
  document.getElementById("status").value = state.status;
  paintWarnings();
  paintProgress();
  paintCount();
  paintOps();
}

function statusOptions() {
  const values = new Set();
  state.ops.forEach((op) => {
    if (op.collector_status) values.add(op.collector_status);
    if (op.products_status) values.add(op.products_status);
  });
  const options = ['<option value="all">Any status</option>'];
  [...values].sort().forEach((value) => {
    options.push(`<option value="${esc(value)}">${esc(value)}</option>`);
  });
  return options.join("");
}

function paintCount() {
  const count = document.getElementById("count");
  const button = document.getElementById("fetch-button");
  if (!count) return;
  count.textContent = `${state.selected.size} of ${state.ops.length} selected`;
  if (button) button.disabled = STATIC_MODE || state.busy || state.selected.size === 0;
}

function paintOps() {
  const list = document.getElementById("list");
  if (!list) return;
  const rows = filtered();
  if (!rows.length) {
    list.innerHTML = `<p class="panel">No operations match this filter.</p>`;
    return;
  }
  let service = "";
  const html = [];
  rows.forEach((op) => {
    if (op.service !== service) {
      service = op.service;
      html.push(`<h2 class="service">${esc(service)}</h2>`);
    }
    html.push(card(op));
  });
  list.innerHTML = html.join("");
}

function card(op) {
  const checked = state.selected.has(op.operation_id) ? "checked" : "";
  const pathLabel = op.run_path === "products" ? "Local analogues" : "Collector fetch";
  const status = op.run_path === "products" && op.products_status ? op.products_status : op.collector_status;
  const keys = (op.missing_keys || []).length ? `<span class="badge warn">Needs ${(op.missing_keys || []).join(", ")}</span>` : "";
  const windows = (op.window_hosts || []).map((item) => `<span class="badge warn">${esc(item.source)} window</span>`).join("");
  const when = op.last_retrieved_at ? `<span class="badge">${esc(op.last_retrieved_at)}</span>` : "";
  const http = op.last_http_status ? `<span class="badge">HTTP ${esc(op.last_http_status)}</span>` : "";
  const viewBtn = op.latest_run_id
    ? `<button type="button" class="quiet" data-action="open-op" data-run="${esc(op.latest_run_id)}" data-op="${esc(op.operation_id)}">View stored data</button>`
    : "";
  return `<article class="card">
    <input type="checkbox" data-op="${esc(op.operation_id)}" ${checked} aria-label="Select ${esc(op.operation_id)}">
    <div>
      <h3>${esc(op.operation_id)}</h3>
      <p>${esc(op.what_it_does)}</p>
      <div class="badges">
        <span class="badge path-${esc(op.run_path)}">${pathLabel}</span>
        <span class="badge ${badgeClass(status)}">${esc(status)}</span>
        ${http}
        ${when}
        ${keys}
        ${windows}
        ${viewBtn}
      </div>
      <p>${esc(op.status_note)}</p>
      ${op.detail ? `<p>${esc(op.detail)}</p>` : ""}
    </div>
  </article>`;
}

function badgeClass(status) {
  if (status === "fetched" || status === "implemented" || status === "implemented as proxy") return "ok";
  if (status === "fetch_failed" || status === "blocked_by_terms" || status === "not meaningfully implementable") return "bad";
  if (String(status).includes("needs") || status === "not_implementable") return "warn";
  return "";
}

function paintWarnings() {
  const slot = document.getElementById("warnings");
  if (!slot) return;
  if (!state.warnings) {
    slot.innerHTML = "";
    return;
  }
  if (!state.warnings.length) {
    slot.innerHTML = `<section class="panel"><p>No known flow-control window is violated by this selection. The collector still spaces requests to the same host.</p></section>`;
    return;
  }
  const blocks = state.warnings.map((warning) => `
    <article class="warning">
      <p class="window">${esc(warning.source)} · ${esc(warning.window)}</p>
      <p>Operations: ${esc((warning.operations || []).join(", "))}</p>
      <p>${esc(warning.message)}</p>
    </article>
  `).join("");
  slot.innerHTML = `<section class="panel warnings" role="alert"><h2>Rate-limit warning</h2><p>The fetch will wait these windows out. It will not send the requests together, and it will not change the collector user agent.</p>${blocks}</section>`;
}

function paintProgress() {
  const slot = document.getElementById("progress");
  if (!slot) return;
  const run = state.active;
  if (!run) {
    slot.innerHTML = "";
    return;
  }
  const ops = (run.operations || []).map((op) => `
    <div class="progress-item">
      <button type="button" class="quiet" data-action="open-op" data-run="${esc(run.run.id)}" data-op="${esc(op.operation_id)}">${esc(op.operation_id)}</button>
      <span class="badge path-${esc(op.result_kind)}">${esc(op.result_kind)}</span>
      <span class="badge ${badgeClass(op.status)}">${esc(op.status)}</span>
      <span>${esc(op.retrieved_at || "no time yet")}</span>
    </div>
  `).join("");
  slot.innerHTML = `<section class="panel"><h2>${esc(run.run.title)} · ${esc(run.run.status)}</h2><p>${esc(run.run.completed)} of ${esc(run.run.total)} stored. Collector calls run concurrently. Calls that share a paced host wait. Local analogues run beside that, through the products module.</p>${ops}</section>`;
}

function selectVisible(on) {
  const next = new Set(state.selected);
  filtered().forEach((op) => {
    if (on) next.add(op.operation_id);
    else next.delete(op.operation_id);
  });
  setSelected([...next]);
  paintOps();
  paintCount();
}

async function checkWindows() {
  state.error = "";
  try {
    const payload = await api("/api/warnings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation_ids: [...state.selected] }),
    });
    state.warnings = payload.warnings;
    paintWarnings();
  } catch (error) {
    state.error = error.message;
    render();
  }
}

async function startFetch() {
  if (!state.selected.size || state.busy) return;
  state.busy = true;
  state.error = "";
  paintCount();
  try {
    const preview = await api("/api/warnings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation_ids: [...state.selected] }),
    });
    state.warnings = preview.warnings;
    paintWarnings();
    const manifest = await api("/api/runs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation_ids: [...state.selected] }),
    });
    state.active = { run: manifest, operations: [] };
    if (manifest.warnings) state.warnings = manifest.warnings;
    paintWarnings();
    paintProgress();
    poll(manifest.id);
  } catch (error) {
    state.error = error.message;
    state.busy = false;
    render();
  }
}

async function poll(id) {
  try {
    const detail = await api(`/api/runs/${encodeURIComponent(id)}`);
    state.active = detail;
    if (detail.run.warnings) state.warnings = detail.run.warnings;
    paintWarnings();
    paintProgress();
    if (detail.run.status === "running") {
      setTimeout(() => poll(id), 700);
      return;
    }
    state.busy = false;
    paintCount();
    // Refresh dashboard run list after a fetch finishes
    loadDashboard(state.activeRunId);
  } catch (error) {
    state.error = error.message;
    state.busy = false;
    render();
  }
}

const JSON_PREVIEW_LIMIT = 250_000;

function formatBytes(n) {
  if (n >= 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(2)} MB`;
  if (n >= 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${n} B`;
}

function downloadOpenOpJson() {
  if (!state.openOp) return;
  const text = JSON.stringify(state.openOp.body, null, 2);
  const blob = new Blob([text], { type: "application/json;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${state.openOp.operation_id || "snapshot"}.json`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function renderRuns() {
  if (state.openOp) {
    const fullText = JSON.stringify(state.openOp.body, null, 2) || "";
    const isLarge = fullText.length > JSON_PREVIEW_LIMIT;
    const showingPreview = isLarge && !state.openOpFull;
    studioRoot.innerHTML = `<div class="studio-wrap">${operationView(state.openOp, { totalChars: fullText.length, showingPreview })}</div>`;
    const pre = document.getElementById("stored-body");
    if (pre) {
      pre.textContent = showingPreview
        ? `${fullText.slice(0, JSON_PREVIEW_LIMIT)}\n\n… [preview truncated at ${formatBytes(JSON_PREVIEW_LIMIT)} of ${formatBytes(fullText.length)} — click "Show full JSON" or "Download JSON" above]`
        : fullText;
    }
    return;
  }
  if (state.runs === null) {
    studioRoot.innerHTML = `<div class="studio-wrap"><p class="panel">Loading stored runs…</p></div>`;
    loadRuns();
    return;
  }
  const archive = state.archive ? `<p>${esc(state.archive.detail)}</p>` : "";
  const runs = state.runs.map((run) => `
    <button type="button" class="quiet" data-action="open-run" data-id="${esc(run.id)}">
      <strong>${esc(run.title)}</strong><br>
      <span>${esc(run.created_at)} · ${esc(run.status)} · ${esc(run.operation_count)} stored</span>
    </button>
  `).join("");
  const detail = state.openRun ? runView(state.openRun) : `<p>Open a run to read one operation's stored body, status, and time.</p>`;
  studioRoot.innerHTML = `<div class="studio-wrap">
    <div class="run-layout">
      <section class="panel">
        <h2>Stored runs</h2>
        ${archive}
        <div class="doc-list">${runs || "<p>No stored runs.</p>"}</div>
      </section>
      <section class="panel" id="run-detail">${detail}</section>
    </div>
    ${state.error ? `<p class="error">${esc(state.error)}</p>` : ""}
  </div>`;
}

function runView(detail) {
  const warnings = (detail.run.warnings || []).map((warning) => `<p>${esc(warning.message)}</p>`).join("");
  const ops = (detail.operations || []).map((op) => `
    <div class="progress-item">
      <button type="button" class="quiet" data-action="open-op" data-run="${esc(detail.run.id)}" data-op="${esc(op.operation_id)}">${esc(op.operation_id)}</button>
      <span class="badge path-${esc(op.result_kind)}">${esc(kindLabel(op.result_kind))}</span>
      <span class="badge ${badgeClass(op.status)}">${esc(op.status)}</span>
      <span>${esc(op.retrieved_at || "no time")}</span>
    </div>
  `).join("");
  return `
    <button type="button" class="quiet" data-action="back-runs">All runs</button>
    <h2>${esc(detail.run.title)}</h2>
    <p>${esc(detail.run.note || "")}</p>
    <p>${esc(detail.run.created_at)} · ${esc(detail.run.status)} · ${esc((detail.operations || []).length)} operations</p>
    ${warnings ? `<div class="warnings">${warnings}</div>` : ""}
    ${ops || "<p>Nothing stored in this run yet.</p>"}
  `;
}

function operationView(record, opts = {}) {
  const kind = record.result_kind === "products" ? "products" : "collector";
  const title = kind === "products" ? "Local products module" : "Collector fetch";
  const http = (record.http_statuses || []).filter((status) => status !== null && status !== undefined);
  const httpText = http.length
    ? http.join(", ")
    : (kind === "products" ? "No HTTP status. The products module computed this locally." : "No HTTP response was stored.");
  const time = record.retrieved_at || "No time was stored.";
  const backLabel = !state.openRun && state.prevView === "dashboard"
    ? "Back to Monitor"
    : !state.openRun && state.prevView === "operations"
      ? "Back to Operations"
      : "Back to the run";
  const sizeText = opts.totalChars ? ` (${formatBytes(opts.totalChars)})` : "";
  const largeBanner = opts.showingPreview
    ? `<article class="banner products"><strong>Large JSON payload${sizeText}</strong>Showing the first ${formatBytes(JSON_PREVIEW_LIMIT)} for fast browsing. Use <strong>Show full JSON</strong> or <strong>Download JSON</strong> to inspect the entire payload.</article>`
    : "";
  return `
    <div class="row-actions" style="margin-bottom:0.7rem">
      <button type="button" class="quiet" data-action="back-ops">${backLabel}</button>
      <button type="button" class="quiet" data-action="download-json">Download JSON${sizeText}</button>
      ${opts.showingPreview ? `<button type="button" class="secondary" data-action="show-full-json">Show full JSON</button>` : ""}
    </div>
    <article class="banner ${kind}">
      <strong>${title}</strong>
      Status: ${esc(record.status)}. ${esc(record.status_note)}
    </article>
    <dl class="meta">
      <dt>Operation</dt><dd>${esc(record.operation_id)}</dd>
      <dt>Status</dt><dd>${esc(record.status)}</dd>
      <dt>Time</dt><dd>${esc(time)}</dd>
      <dt>HTTP</dt><dd>${esc(httpText)}</dd>
      <dt>Source</dt><dd>${esc(record.source_name || "")}</dd>
      <dt>Detail</dt><dd>${esc(record.detail || record.error || "")}</dd>
    </dl>
    <h2>Stored body${sizeText}</h2>
    ${largeBanner}
    <pre id="stored-body"></pre>
  `;
}

async function loadRuns() {
  try {
    const payload = await api("/api/runs");
    state.runs = payload.runs;
    state.archive = payload.archive;
    if (state.view === "runs" && !state.openOp) render();
  } catch (error) {
    state.runs = [];
    state.error = error.message;
    if (state.view === "runs") render();
  }
}

async function openRun(id) {
  state.error = "";
  state.openOp = null;
  state.openOpFull = false;
  try {
    state.openRun = await api(`/api/runs/${encodeURIComponent(id)}`);
    state.view = "runs";
    syncTabs();
    render();
  } catch (error) {
    state.error = error.message;
    render();
  }
}

async function openOperation(runId, operationId) {
  try {
    const record = await api(`/api/runs/${encodeURIComponent(runId)}/operations/${encodeURIComponent(operationId)}`);
    if (state.view !== "runs") state.prevView = state.view;
    state.openOp = record;
    state.openOpFull = false;
    state.view = "runs";
    syncTabs();
    render();
  } catch (error) {
    state.error = error.message;
    render();
  }
}

function kindLabel(kind) {
  return kind === "products" ? "Local analogues" : "Collector fetch";
}

async function renderBackground() {
  if (state.doc) {
    studioRoot.innerHTML = `<div class="studio-wrap">${documentView(state.doc)}</div>`;
    return;
  }
  studioRoot.innerHTML = `<div class="studio-wrap"><p class="panel">Loading background material…</p></div>`;
  try {
    state.docs = await api("/api/docs");
  } catch (error) {
    studioRoot.innerHTML = `<div class="studio-wrap"><p class="error">${esc(error.message)}</p></div>`;
    return;
  }
  const sections = state.docs.sections.map((section) => {
    const groups = section.groups.map((group) => {
      const buttons = group.docs.map((doc) => `
        <button type="button" class="quiet ${doc.missing ? "missing" : ""}" data-action="open-doc" data-id="${esc(doc.id)}">
          <strong>${esc(doc.title)}</strong><br>
          <span>${doc.missing ? "Not on disk" : esc(doc.source)} · ${esc(doc.filename || "")}</span>
        </button>
      `).join("");
      const heading = group.title ? `<h3>${esc(group.title)}</h3>` : "";
      return `${heading}<div class="doc-list">${buttons}</div>`;
    }).join("");
    return `<section class="panel"><h2>${esc(section.title)}</h2><p>${esc(section.intro)}</p>${groups}</section>`;
  }).join("");
  studioRoot.innerHTML = `<div class="studio-wrap">${sections}</div>`;
}

function documentView(doc) {
  const missing = doc.missing ? `<p class="error">${esc(doc.note)}</p>` : "";
  let body = "";
  if (!doc.missing && doc.html) body = `<div class="reader">${doc.html}</div>`;
  else if (!doc.missing && doc.format === "csv") body = csvTable(doc.text);
  else if (!doc.missing) body = `<pre></pre>`;
  return `
    <button type="button" class="quiet" data-action="back-docs">All background</button>
    <article class="panel doc">
      <h2>${esc(doc.title)}</h2>
      <p>${esc(doc.note || "")}</p>
      <p>Source: ${esc(doc.source || "absent")}${doc.path ? ` · ${esc(doc.path)}` : ""}</p>
      ${missing}
      ${body}
    </article>
  `;
}

function csvTable(text) {
  const rows = parseCsv(text || "");
  if (!rows.length) return "<p>The file is empty.</p>";
  const head = rows[0];
  const body = rows.slice(1, 400).map((row) => `<tr>${head.map((_, index) => `<td>${esc(row[index] || "")}</td>`).join("")}</tr>`).join("");
  const more = rows.length > 401 ? `<p>Showing the first 400 data rows of ${rows.length - 1}.</p>` : "";
  return `${more}<div class="table-wrap"><table><thead><tr>${head.map((cell) => `<th>${esc(cell)}</th>`).join("")}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function parseCsv(text) {
  const rows = [];
  let row = [];
  let cell = "";
  let quoted = false;
  for (let index = 0; index < text.length; index += 1) {
    const character = text[index];
    if (quoted) {
      if (character === '"') {
        if (text[index + 1] === '"') {
          cell += '"';
          index += 1;
        } else quoted = false;
      } else cell += character;
    } else if (character === '"') quoted = true;
    else if (character === ",") {
      row.push(cell);
      cell = "";
    } else if (character === "\n") {
      row.push(cell);
      rows.push(row);
      row = [];
      cell = "";
    } else if (character !== "\r") cell += character;
  }
  if (cell.length || row.length) {
    row.push(cell);
    rows.push(row);
  }
  return rows.filter((item) => item.some((value) => value.length));
}

async function openDoc(id) {
  try {
    state.doc = await api(`/api/docs/${encodeURIComponent(id)}`);
    render();
    const pre = document.querySelector(".doc pre");
    if (pre && state.doc && !state.doc.html) pre.textContent = state.doc.text || "";
  } catch (error) {
    studioRoot.innerHTML = `<div class="studio-wrap"><p class="error">${esc(error.message)}</p></div>`;
  }
}

let refreshPollTimer = null;
let refreshUnlocked = false;

function stopRefreshPoll() {
  if (refreshPollTimer) {
    clearTimeout(refreshPollTimer);
    refreshPollTimer = null;
  }
}

function syncRefreshSessionUi(unlocked) {
  refreshUnlocked = Boolean(unlocked);
  const bar = document.getElementById("refresh-session-bar");
  const pwdField = document.getElementById("refresh-password-field");
  const pwdInput = document.getElementById("refresh-password");
  if (bar) bar.hidden = !refreshUnlocked;
  if (pwdField) pwdField.hidden = refreshUnlocked;
  if (refreshUnlocked && pwdInput) pwdInput.value = "";
}

async function probeTriggerSession() {
  try {
    const resp = await fetch("/api/trigger", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "session" }),
    });
    const data = await resp.json().catch(() => ({}));
    if (resp.ok && data.ok) {
      syncRefreshSessionUi(Boolean(data.authenticated));
    } else {
      syncRefreshSessionUi(false);
    }
  } catch (_e) {
    syncRefreshSessionUi(false);
  }
}

function openRefreshModal() {
  const modal = document.getElementById("refresh-modal");
  if (!modal) return;
  modal.hidden = false;
  syncRefreshSessionUi(refreshUnlocked);
  probeTriggerSession().then(() => {
    if (!refreshUnlocked) {
      const pwd = document.getElementById("refresh-password");
      if (pwd) pwd.focus();
    }
  });
}

function closeRefreshModal() {
  stopRefreshPoll();
  const modal = document.getElementById("refresh-modal");
  if (modal) modal.hidden = true;
}

async function logoutTriggerSession() {
  stopRefreshPoll();
  try {
    await fetch("/api/trigger", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ action: "logout" }),
    });
  } catch (_e) {
    // Ignore network errors on lock
  }
  syncRefreshSessionUi(false);
  setRefreshStatusHtml(`<div class="wm-row-sub">Session locked. Enter your password next time to trigger a fetch.</div>`);
  const pwd = document.getElementById("refresh-password");
  if (pwd) pwd.focus();
}

function fmtHktShort(isoStr) {
  if (!isoStr) return "—";
  try {
    return (
      new Intl.DateTimeFormat("en-GB", {
        timeZone: "Asia/Hong_Kong",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: false,
      }).format(new Date(isoStr)) + " HKT"
    );
  } catch (_e) {
    return isoStr;
  }
}

function setRefreshBusy(busy) {
  const b1 = document.getElementById("refresh-submit-btn");
  const b2 = document.getElementById("refresh-status-btn");
  if (b1) b1.disabled = busy;
  if (b2) b2.disabled = busy;
}

function setRefreshStatusHtml(html) {
  const el = document.getElementById("refresh-status");
  if (el) el.innerHTML = html;
}

async function submitRefreshTrigger() {
  const pwdEl = document.getElementById("refresh-password");
  const setEl = document.getElementById("refresh-op-set");
  const password = pwdEl ? pwdEl.value : "";
  const opSet = setEl ? setEl.value : "fast";
  if (!refreshUnlocked && !password) {
    setRefreshStatusHtml(`<div class="wm-refresh-err">Please enter the trigger password.</div>`);
    return;
  }
  stopRefreshPoll();
  setRefreshBusy(true);
  setRefreshStatusHtml(`<div>Dispatching <strong>${esc(opSet)}</strong> fetch to GitHub Actions…</div>`);
  try {
    const payload = { action: "dispatch", op_set: opSet, include_run_bodies: true };
    if (password) payload.password = password;
    const resp = await fetch("/api/trigger", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json().catch(() => ({}));
    if (resp.status === 401) syncRefreshSessionUi(false);
    if (!resp.ok || !data.ok) {
      setRefreshStatusHtml(`<div class="wm-refresh-err">${esc(data.error || `Request failed (HTTP ${resp.status})`)}</div>`);
      return;
    }
    syncRefreshSessionUi(true);
    setRefreshStatusHtml(`
      <div class="wm-refresh-ok">
        Dispatched <strong>${esc(data.op_set)}</strong> fetch at ${esc(fmtHktShort(data.triggered_at_utc))}.
        <a href="${esc(data.actions_url)}" target="_blank" rel="noopener noreferrer">Open GitHub Actions ↗</a>
      </div>
      <div style="margin-top:6px;color:var(--text-dim)">Polling workflow status every 10s…</div>
    `);
    refreshPollTimer = setTimeout(() => checkTriggerStatus(true), 4000);
  } catch (err) {
    setRefreshStatusHtml(`<div class="wm-refresh-err">${esc(err.message || "Network error calling /api/trigger")}</div>`);
  } finally {
    setRefreshBusy(false);
  }
}

async function checkTriggerStatus(autoPoll) {
  const pwdEl = document.getElementById("refresh-password");
  const password = pwdEl ? pwdEl.value : "";
  if (!refreshUnlocked && !password) {
    if (!autoPoll) setRefreshStatusHtml(`<div class="wm-refresh-err">Enter the trigger password to check workflow status.</div>`);
    return;
  }
  if (!autoPoll) {
    stopRefreshPoll();
    setRefreshBusy(true);
    setRefreshStatusHtml(`<div>Checking latest GitHub Actions runs…</div>`);
  }
  try {
    const payload = { action: "status" };
    if (password) payload.password = password;
    const resp = await fetch("/api/trigger", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json().catch(() => ({}));
    if (resp.status === 401) syncRefreshSessionUi(false);
    if (!resp.ok || !data.ok) {
      stopRefreshPoll();
      setRefreshStatusHtml(`<div class="wm-refresh-err">${esc(data.error || `Status check failed (HTTP ${resp.status})`)}</div>`);
      return;
    }
    syncRefreshSessionUi(true);
    const runs = data.runs || [];
    const latest = runs[0];
    const running = latest && (latest.status === "queued" || latest.status === "in_progress");
    const reloadBanner =
      latest && latest.status === "completed" && latest.conclusion === "success"
        ? `<div class="wm-refresh-ok" style="margin-bottom:6px;display:flex;align-items:center;justify-content:space-between;gap:8px">
            <span>Latest workflow run succeeded!</span>
            <button type="button" class="wm-btn" data-action="reload-site">Reload Dashboard</button>
          </div>`
        : "";
    const rowsHtml = runs
      .map((r) => {
        const badge = r.conclusion || r.status;
        const sev = badge === "success" ? "normal" : badge === "failure" ? "critical" : "elevated";
        return `<div class="wm-row">
          <div class="wm-row-main">
            <div class="wm-row-title"><a href="${esc(r.html_url)}" target="_blank" rel="noopener noreferrer">Run #${esc(r.id)} ↗</a></div>
            <div class="wm-row-sub"><span>${esc(fmtHktShort(r.created_at))}</span><span>${esc(r.event)}</span></div>
          </div>
          <div class="wm-row-right"><span class="wm-sev ${sev}">${esc(badge)}</span></div>
        </div>`;
      })
      .join("");
    setRefreshStatusHtml(`
      ${reloadBanner}
      <div class="wm-item-list">${rowsHtml || `<div class="wm-row-sub">No recent runs found.</div>`}</div>
      ${running ? `<div style="margin-top:6px;color:var(--text-dim)">Workflow is <strong>${esc(latest.status)}</strong> — auto-refreshing every 10s…</div>` : ""}
    `);
    const modal = document.getElementById("refresh-modal");
    if (running && modal && !modal.hidden) {
      refreshPollTimer = setTimeout(() => checkTriggerStatus(true), 10000);
    }
  } catch (err) {
    stopRefreshPoll();
    setRefreshStatusHtml(`<div class="wm-refresh-err">${esc(err.message || "Network error checking status")}</div>`);
  } finally {
    if (!autoPoll) setRefreshBusy(false);
  }
}

async function boot() {
  startHktClock();
  syncTabs();
  if (STATIC_MODE) {
    const ver = document.querySelector(".wm-brand-ver");
    if (ver) ver.textContent = "STATIC";
    const refreshBtn = document.getElementById("open-refresh-btn");
    if (refreshBtn) refreshBtn.hidden = false;
  }
  try {
    const [dash, ops] = await Promise.all([api("/api/dashboard"), api("/api/operations")]);
    state.dashboard = dash;
    state.activeRunId = dash.active_run_id || "";
    state.meta = ops;
    state.ops = ops.operations;
    syncHeaderTelemetry(dash);
    render();
  } catch (error) {
    monitorRoot.innerHTML = `<div class="studio-wrap"><p class="error">${esc(error.message)}</p></div>`;
  }
}

boot();

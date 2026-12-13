const state = {
  view: "operations",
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
  docs: null,
  doc: null,
  error: "",
  busy: false,
};

const app = document.getElementById("app");

document.body.addEventListener("click", (event) => {
  const card = event.target.closest("article.card");
  if (card && !event.target.closest("input, button, a")) {
    const box = card.querySelector("input[data-op]");
    if (box) {
      box.checked = !box.checked;
      box.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }
  const view = event.target.closest("[data-view]");
  if (view) {
    state.view = view.dataset.view;
    state.error = "";
    syncTabs();
    render();
    return;
  }
  const action = event.target.closest("[data-action]");
  if (!action) return;
  const name = action.dataset.action;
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
    render();
  }
  if (name === "open-doc") openDoc(action.dataset.id);
  if (name === "back-docs") {
    state.doc = null;
    render();
  }
});

document.body.addEventListener("change", (event) => {
  const target = event.target;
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
});

function syncTabs() {
  document.querySelectorAll("[data-view]").forEach((button) => {
    button.classList.toggle("is-on", button.dataset.view === state.view);
  });
}

function setSelected(ids) {
  state.selected = new Set(ids);
  sessionStorage.setItem("studio-selected", JSON.stringify([...state.selected]));
}

async function api(path, options) {
  const response = await fetch(path, options);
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

function render() {
  state.error = state.error || "";
  if (state.view === "operations") renderOperations();
  else if (state.view === "runs") renderRuns();
  else renderBackground();
}

function renderOperations() {
  if (!state.meta) {
    app.innerHTML = `<p class="panel">Loading the 270 operations…</p>`;
    return;
  }
  const statuses = statusOptions();
  app.innerHTML = `
    <section class="panel">
      <p>Select any number, including one or all. <strong>${state.meta.collector_count}</strong> operations use the collector fetch path. <strong>${state.meta.products_count}</strong> use the local products module. Coverage was generated ${esc(state.meta.coverage_generated_at)}. Analogues were generated ${esc(state.meta.products_generated_at)}.</p>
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
      <button type="button" class="secondary" data-action="warn">Check windows</button>
      <button type="button" class="primary" data-action="fetch" id="fetch-button">Fetch selected</button>
    </div>
    <div id="list"></div>
  `;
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
  if (button) button.disabled = state.busy || state.selected.size === 0;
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
  return `<article class="card">
    <input type="checkbox" data-op="${esc(op.operation_id)}" ${checked} aria-label="Select ${esc(op.operation_id)}">
    <div>
      <h3>${esc(op.operation_id)}</h3>
      <p>${esc(op.what_it_does)}</p>
      <div class="badges">
        <span class="badge path-${esc(op.run_path)}">${pathLabel}</span>
        <span class="badge ${badgeClass(status)}">${esc(status)}</span>
        ${when}
        ${keys}
        ${windows}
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
  } catch (error) {
    state.error = error.message;
    state.busy = false;
    render();
  }
}

function renderRuns() {
  if (state.openOp) {
    app.innerHTML = operationView(state.openOp);
    const pre = document.getElementById("stored-body");
    if (pre) pre.textContent = JSON.stringify(state.openOp.body, null, 2);
    return;
  }
  if (state.runs === null) {
    app.innerHTML = `<p class="panel">Loading stored runs…</p>`;
    loadRuns();
    return;
  }
  const archive = state.archive
    ? `<p>${esc(state.archive.detail)}</p>`
    : "";
  const runs = state.runs.map((run) => `
    <button type="button" class="quiet" data-action="open-run" data-id="${esc(run.id)}">
      <strong>${esc(run.title)}</strong><br>
      <span>${esc(run.created_at)} · ${esc(run.status)} · ${esc(run.operation_count)} stored</span>
    </button>
  `).join("");
  const detail = state.openRun ? runView(state.openRun) : `<p>Open a run to read one operation's stored body, status, and time.</p>`;
  app.innerHTML = `
    <div class="run-layout">
      <section class="panel">
        <h2>Stored runs</h2>
        ${archive}
        <div class="doc-list">${runs || "<p>No stored runs.</p>"}</div>
      </section>
      <section class="panel" id="run-detail">${detail}</section>
    </div>
    ${state.error ? `<p class="error">${esc(state.error)}</p>` : ""}
  `;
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

function operationView(record) {
  const kind = record.result_kind === "products" ? "products" : "collector";
  const title = kind === "products" ? "Local products module" : "Collector fetch";
  const http = (record.http_statuses || []).filter((status) => status !== null && status !== undefined);
  const httpText = http.length
    ? http.join(", ")
    : (kind === "products" ? "No HTTP status. The products module computed this locally." : "No HTTP response was stored.");
  const time = record.retrieved_at || "No time was stored.";
  return `
    <button type="button" class="quiet" data-action="back-ops">Back to the run</button>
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
    <h2>Stored body</h2>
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
    state.openOp = record;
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
    app.innerHTML = documentView(state.doc);
    return;
  }
  app.innerHTML = `<p class="panel">Loading background material…</p>`;
  try {
    state.docs = await api("/api/docs");
  } catch (error) {
    app.innerHTML = `<p class="error">${esc(error.message)}</p>`;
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
  app.innerHTML = sections;
}

function documentView(doc) {
  const missing = doc.missing
    ? `<p class="error">${esc(doc.note)}</p>`
    : "";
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
    app.innerHTML = `<p class="error">${esc(error.message)}</p>`;
  }
}

async function boot() {
  try {
    state.meta = await api("/api/operations");
    state.ops = state.meta.operations;
    render();
  } catch (error) {
    app.innerHTML = `<p class="error">${esc(error.message)}</p>`;
  }
}

boot();

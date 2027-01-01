/* Modular World Monitor-style War-Room Dashboard panels, presets, search, and layout. */

window.WMDashboard = (function () {
  const PANEL_DEFS = [
    { id: "diff", title: "What Changed? (Cross-Run Delta)", defaultOn: true, presets: ["main", "markets", "threats", "all"] },
    { id: "apac", title: "HK / APAC Corridor Threat Watch", defaultOn: true, presets: ["main", "maritime", "threats", "all"] },
    { id: "news", title: "World News, Tech & Health Feed", defaultOn: true, presets: ["main", "all"] },
    { id: "advisories", title: "Country Risk & Advisories", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "markets", title: "Markets, Equities, Crypto & COT", defaultOn: true, presets: ["main", "markets", "all"] },
    { id: "corporate", title: "Corporate Filings, Earnings & Insiders", defaultOn: false, presets: ["markets", "all"] },
    { id: "chokepoints", title: "Supply Chain, Trade & Sanctions", defaultOn: true, presets: ["main", "maritime", "markets", "all"] },
    { id: "predictions", title: "Prediction Markets", defaultOn: true, presets: ["main", "markets", "all"] },
    { id: "cyber", title: "Cyber, Hacks, Ransomware & DDoS", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "china", title: "China Corridors & Signals", defaultOn: true, presets: ["main", "maritime", "all"] },
    { id: "hazards", title: "Seismic, Fires, Air Quality & Cams", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "macro", title: "Macro, FRED, Energy & Ice", defaultOn: true, presets: ["main", "markets", "all"] },
    { id: "aviation", title: "Aviation, Space & GPS Jamming", defaultOn: false, presets: ["maritime", "threats", "all"] },
    { id: "ai", title: "AI Insights & Local Analogues", defaultOn: true, presets: ["main", "all"] },
    { id: "ops-explorer", title: "All Collected Operations (Raw Data)", defaultOn: false, presets: ["all"] },
    { id: "live-news", title: "Live News Streams (Opt-In)", defaultOn: false, optIn: true, presets: [] },
  ];

  // Active map layers per preset tab (users can still toggle any layer manually afterwards).
  const PRESET_LAYERS = {
    main: ["advisories", "chokepoints", "earthquakes", "naturalEvents"],
    markets: ["advisories", "chokepoints", "climate"],
    maritime: ["chokepoints", "cables", "militaryFlights", "airports"],
    threats: ["earthquakes", "naturalEvents", "fires", "airQuality", "radiation", "satellites", "climate"],
    all: [
      "advisories",
      "chokepoints",
      "earthquakes",
      "naturalEvents",
      "fires",
      "airQuality",
      "militaryFlights",
      "airports",
      "cables",
      "radiation",
      "satellites",
      "climate",
    ],
  };

  // Opt-in public YouTube live channel streams (only loaded if user explicitly enables Live News panel).
  const LIVE_CHANNELS = [
    { id: "bloomberg", label: "BLOOMBERG", embed: "https://www.youtube.com/embed/live_stream?channel=UCIALMKvObZNtJ6AmdCLP7Lg&autoplay=0" },
    { id: "sky", label: "SKY NEWS", embed: "https://www.youtube.com/embed/live_stream?channel=UCoMdktPbSTixAyNGwb-UYkQ&autoplay=0" },
    { id: "dw", label: "DW NEWS", embed: "https://www.youtube.com/embed/live_stream?channel=UCknLrEdhRCp1aegoMqRaCZg&autoplay=0" },
    { id: "france24", label: "FRANCE 24", embed: "https://www.youtube.com/embed/live_stream?channel=UCQfwfsi5VrQ8yKZ-UWmAEFg&autoplay=0" },
    { id: "aljazeera", label: "AL JAZEERA", embed: "https://www.youtube.com/embed/live_stream?channel=UCNye-wNBqNL5ZzHSJj3l8Bg&autoplay=0" },
    { id: "euronews", label: "EURONEWS", embed: "https://www.youtube.com/embed/live_stream?channel=UCSrZ3UV4jOidv8ppoVuvW9Q&autoplay=0" },
    { id: "cna", label: "CNA ASIA", embed: "https://www.youtube.com/embed/live_stream?channel=UCo8bcnLyZH8tBIH9V1mLgqQ&autoplay=0" },
  ];

  function loadJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      return parsed != null ? parsed : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function saveJson(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (_) {
      // Ignore private-mode storage quota errors.
    }
  }

  const savedOrderRaw = loadJson("wm-panel-order", []);
  const savedCollapsedRaw = loadJson("wm-panel-collapsed", []);
  const savedHeightsRaw = loadJson("wm-panel-heights", {});
  const savedSpansRaw = loadJson("wm-panel-spans", {});
  const savedGridCols = localStorage.getItem("wm-grid-cols") || "auto";

  const ui = {
    preset: "main",
    enabledPanels: new Set(PANEL_DEFS.filter((p) => p.defaultOn).map((p) => p.id)),
    collapsedPanels: new Set(Array.isArray(savedCollapsedRaw) ? savedCollapsedRaw : []),
    panelOrder: Array.isArray(savedOrderRaw) ? savedOrderRaw : [],
    panelHeights: savedHeightsRaw && typeof savedHeightsRaw === "object" ? savedHeightsRaw : {},
    panelSpans: savedSpansRaw && typeof savedSpansRaw === "object" ? savedSpansRaw : {},
    gridCols: ["auto", "1", "2", "3"].includes(savedGridCols) ? savedGridCols : "auto",
    focusedPanel: null,
    panelTabs: {
      diff: "multi_day",
      apac: "overview",
      corporate: "earnings",
      news: "all",
      advisories: "all",
      markets: "rates",
      chokepoints: "chokepoints",
      predictions: "contested",
      cyber: "hacks",
      hazards: "earthquakes",
      macro: "energy",
      aviation: "gps",
      "ops-explorer": "collector",
    },
    opsExplorerQuery: "",
    liveChannel: "bloomberg",
    layersCollapsed: false,
    layerSearch: "",
    mapLayout: "split", // "split" | "expanded" | "collapsed"
    mapWidthPct: Number(localStorage.getItem("wm-map-col-w") || 54),
    data: null,
  };

  function getOrderedDefs() {
    const byId = new Map(PANEL_DEFS.map((d) => [d.id, d]));
    const ordered = [];
    const seen = new Set();
    ui.panelOrder.forEach((id) => {
      if (byId.has(id) && !seen.has(id)) {
        ordered.push(byId.get(id));
        seen.add(id);
      }
    });
    PANEL_DEFS.forEach((d) => {
      if (!seen.has(d.id)) ordered.push(d);
    });
    return ordered;
  }

  function persistPanelState() {
    saveJson("wm-panel-order", ui.panelOrder);
    saveJson("wm-panel-collapsed", Array.from(ui.collapsedPanels));
    saveJson("wm-panel-heights", ui.panelHeights);
    saveJson("wm-panel-spans", ui.panelSpans);
    try {
      localStorage.setItem("wm-grid-cols", ui.gridCols);
    } catch (_) {}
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

  function fmtUsd(num) {
    const n = Number(num);
    if (!Number.isFinite(n)) return "—";
    if (n >= 1e9) return `$${(n / 1e9).toFixed(2)}B`;
    if (n >= 1e6) return `$${(n / 1e6).toFixed(1)}M`;
    if (n >= 1e3) return `$${(n / 1e3).toFixed(1)}K`;
    return `$${n.toFixed(0)}`;
  }

  function fmtPrice(num) {
    const n = Number(num);
    if (!Number.isFinite(n)) return "—";
    if (n >= 1000) return `$${n.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
    if (n >= 1) return `$${n.toFixed(2)}`;
    return `$${n.toFixed(4)}`;
  }

  function svgLineChart(points, { labelKey, valueKey, stroke = "var(--green)", suffix = "" }) {
    if (!points || points.length < 2) return "";
    const vals = points.map((p) => Number(p[valueKey])).filter(Number.isFinite);
    if (vals.length < 2) return "";
    const min = Math.min(...vals);
    const max = Math.max(...vals);
    const span = max - min || 1;
    const w = 320;
    const h = 92;
    const padX = 12;
    const padY = 12;
    const coords = points.map((p, idx) => {
      const x = padX + (idx / (points.length - 1)) * (w - padX * 2);
      const y = h - padY - ((Number(p[valueKey]) - min) / span) * (h - padY * 2);
      return { x, y, label: p[labelKey], val: p[valueKey] };
    });
    const path = coords.map((c, i) => `${i === 0 ? "M" : "L"}${c.x.toFixed(1)},${c.y.toFixed(1)}`).join(" ");
    const area = `${path} L${coords[coords.length - 1].x.toFixed(1)},${(h - padY).toFixed(1)} L${coords[0].x.toFixed(1)},${(h - padY).toFixed(1)} Z`;
    const dots = coords.length <= 16
      ? coords.map((c) => `<circle cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="2.6" fill="${stroke}"><title>${esc(c.label)}: ${esc(c.val)}${suffix}</title></circle>`).join("")
      : "";
    const xLabels = [coords[0], coords[Math.floor(coords.length / 2)], coords[coords.length - 1]]
      .map((c, idx) => `<text x="${c.x.toFixed(1)}" y="${h - 1}" fill="var(--text-muted)" font-size="8" text-anchor="${idx === 0 ? "start" : idx === 2 ? "end" : "middle"}">${esc(c.label)}</text>`)
      .join("");
    return `<svg class="wm-chart-svg" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none">
      <line x1="${padX}" y1="${padY}" x2="${w - padX}" y2="${padY}" stroke="var(--border-subtle)" stroke-dasharray="3 3"/>
      <line x1="${padX}" y1="${(h / 2).toFixed(1)}" x2="${w - padX}" y2="${(h / 2).toFixed(1)}" stroke="var(--border-subtle)" stroke-dasharray="3 3"/>
      <path d="${area}" fill="${stroke}" opacity="0.10"/>
      <path d="${path}" fill="none" stroke="${stroke}" stroke-width="1.8"/>
      ${dots}
      <text x="${padX}" y="9" fill="var(--text-dim)" font-size="8">${max.toFixed(2)}${suffix}</text>
      <text x="${w - padX}" y="9" fill="var(--text-dim)" font-size="8" text-anchor="end">min ${min.toFixed(2)}${suffix}</text>
      ${xLabels}
    </svg>`;
  }

  function applyPreset(preset) {
    ui.preset = preset;
    const next = new Set();
    PANEL_DEFS.forEach((p) => {
      if (p.presets.includes(preset)) next.add(p.id);
    });
    // Preserve opt-in live-news if user explicitly enabled it
    if (ui.enabledPanels.has("live-news")) next.add("live-news");
    ui.enabledPanels = next;
    if (PRESET_LAYERS[preset] && window.WMMap && typeof window.WMMap.setLayers === "function") {
      window.WMMap.setLayers(PRESET_LAYERS[preset]);
    }
    renderLayerDrawerRows();
    renderPanelsOnly();
    renderPanelsDrawer();
    document.querySelectorAll(".wm-preset-tab").forEach((btn) => {
      btn.classList.toggle("is-on", btn.dataset.preset === preset);
    });
  }

  function togglePanel(panelId, on) {
    if (on) ui.enabledPanels.add(panelId);
    else ui.enabledPanels.delete(panelId);
    renderPanelsOnly();
    renderPanelsDrawer();
  }

  function renderPanelsDrawer() {
    const list = document.getElementById("panels-drawer-list");
    if (!list) return;
    list.innerHTML = PANEL_DEFS.map((p) => {
      const checked = ui.enabledPanels.has(p.id) ? "checked" : "";
      const tag = p.optIn ? `<span class="wm-sev elevated">OPT-IN</span>` : "";
      return `<label class="wm-drawer-item">
        <span>${esc(p.title)} ${tag}</span>
        <input type="checkbox" data-toggle-panel="${esc(p.id)}" ${checked}>
      </label>`;
    }).join("");
  }

  function renderLayerDrawerRows() {
    const container = document.getElementById("wm-layers-list");
    if (!container || !ui.data) return;
    const q = ui.layerSearch.trim().toLowerCase();
    const layers = ui.data.layers || {};
    const defs = window.WMMap.getLayerDefs()
      .filter((def) => !q || def.label.toLowerCase().includes(q) || def.key.toLowerCase().includes(q))
      .slice()
      .sort((a, b) => Number(window.WMMap.isLayerOn(b.key)) - Number(window.WMMap.isLayerOn(a.key)));
    container.innerHTML = defs
      .map((def) => {
        const count = (layers[def.key] || []).length;
        const checked = window.WMMap.isLayerOn(def.key) ? "checked" : "";
        return `<label class="wm-layer-row">
          <input type="checkbox" data-map-layer="${esc(def.key)}" ${checked}>
          <span class="wm-layer-swatch" style="background:${def.color}"></span>
          <span class="wm-layer-name">${esc(def.label)}</span>
          <span class="wm-layer-count">${count}</span>
        </label>`;
      }).join("");
  }

  function showPopup(pt) {
    const box = document.getElementById("wm-map-popup");
    if (!box || !pt) return;
    box.hidden = false;
    box.innerHTML = `
      <div class="wm-map-popup-head">
        <div class="wm-map-popup-title">${esc(pt.title)}</div>
        <button type="button" class="wm-panel-mini-btn" data-action="close-popup" aria-label="Close popup">✕</button>
      </div>
      <div class="wm-map-popup-meta">${esc(pt.meta || "")} · (${Number(pt.lat).toFixed(2)}, ${Number(pt.lon).toFixed(2)})</div>
      ${pt.detail ? `<div class="wm-map-popup-body">${esc(pt.detail)}</div>` : ""}
      ${pt.url ? `<div style="margin-top:6px"><a href="${esc(pt.url)}" target="_blank" rel="noopener noreferrer">Open source record ↗</a></div>` : ""}
    `;
  }

  function hidePopup() {
    const box = document.getElementById("wm-map-popup");
    if (box) box.hidden = true;
  }

  function panelShell(id, title, { count = "", badge = "", badgeClass = "", tabs = null, activeTab = "", body = "", spanFull = false }) {
    const focused = ui.focusedPanel === id;
    const collapsed = !focused && ui.collapsedPanels.has(id);
    const savedSpan = ui.panelSpans[id];
    const isWide = savedSpan === 2 || (savedSpan !== 1 && spanFull);
    const customH = Number(ui.panelHeights[id]);
    const hasCustomH = !focused && Number.isFinite(customH) && customH >= 140 && customH <= 900;
    const spanClass = spanFull && savedSpan !== 1 ? "span-full" : isWide ? "col-span-2" : "";
    const tabsHtml = tabs
      ? `<div class="wm-panel-tabs">${tabs.map((t) =>
          `<button type="button" class="wm-ptab ${activeTab === t.key ? "is-on" : ""}" data-panel-tab="${esc(id)}" data-tab-key="${esc(t.key)}">${esc(t.label)}</button>`
        ).join("")}</div>`
      : "";
    return `<section class="wm-panel ${spanClass} ${collapsed ? "collapsed" : ""} ${focused ? "is-focused" : ""} ${hasCustomH ? "has-custom-height" : ""}" data-panel-id="${esc(id)}">
      <div class="wm-panel-head" draggable="${focused ? "false" : "true"}" data-drag-panel="${esc(id)}" title="Drag to reorder · Double-click to collapse">
        <div class="wm-panel-title-wrap">
          <span class="wm-drag-grip" aria-hidden="true">⋮⋮</span>
          <h2 class="wm-panel-title">${esc(title)}</h2>
          ${count !== "" ? `<span class="wm-count">${esc(count)}</span>` : ""}
          ${badge ? `<span class="wm-fresh ${badgeClass}">${esc(badge)}</span>` : ""}
        </div>
        <div class="wm-panel-actions">
          ${!focused ? `<button type="button" class="wm-panel-mini-btn ${isWide ? "is-on" : ""}" data-action="span-panel" data-panel-id="${esc(id)}" title="${isWide ? "Normal width (1 col)" : "Wide width (2 cols)"}">↔</button>` : ""}
          <button type="button" class="wm-panel-mini-btn ${focused ? "is-on" : ""}" data-action="focus-panel" data-panel-id="${esc(id)}" title="${focused ? "Restore panel (Esc)" : "Maximize panel"}">${focused ? "⤡" : "⛶"}</button>
          ${!focused ? `<button type="button" class="wm-panel-mini-btn" data-action="collapse-panel" data-panel-id="${esc(id)}" title="${collapsed ? "Expand panel" : "Collapse panel"}">${collapsed ? "▸" : "▾"}</button>` : ""}
          ${!focused ? `<button type="button" class="wm-panel-mini-btn danger" data-action="close-panel" data-panel-id="${esc(id)}" title="Hide panel (re-enable via + Panels)">✕</button>` : ""}
        </div>
      </div>
      ${tabsHtml}
      <div class="wm-panel-body"${hasCustomH ? ` style="height:${Math.round(customH)}px"` : ""}>${body}</div>
      <div class="wm-resize-row" data-resize-row="${esc(id)}" tabindex="0" role="separator" aria-orientation="horizontal" aria-label="Resize ${esc(title)} height" title="Drag to resize height (double-click to reset)"></div>
      <div class="wm-resize-col" data-resize-col="${esc(id)}" tabindex="0" role="separator" aria-orientation="vertical" aria-label="Resize ${esc(title)} width" title="Drag right/left to toggle wide width (double-click to reset)"></div>
    </section>`;
  }

  function fmtDiffVal(val, fmt, unit) {
    if (val == null || !Number.isFinite(Number(val))) return "—";
    const n = Number(val);
    if (fmt === "usd") return `${fmtPrice(n)}${unit || ""}`;
    if (fmt === "pct") return `${n.toFixed(2)}%`;
    if (fmt === "int") return `${Math.round(n).toLocaleString()}${unit || ""}`;
    return `${n.toFixed(2)}${unit || ""}`;
  }

  function fmtSignedDelta(delta, deltaPct, fmt, unit) {
    if (delta == null || !Number.isFinite(Number(delta))) return "—";
    const n = Number(delta);
    const sign = n > 0 ? "+" : "";
    let main = "";
    if (fmt === "usd") main = `${sign}$${Math.abs(n) >= 1000 ? n.toLocaleString(undefined, { maximumFractionDigits: 2 }) : n.toFixed(2)}`;
    else if (fmt === "pct") main = `${sign}${n.toFixed(2)}${unit || "pp"}`;
    else if (fmt === "int") main = `${sign}${Math.round(n).toLocaleString()}${unit || ""}`;
    else main = `${sign}${n.toFixed(2)}${unit || ""}`;
    if (deltaPct != null && Number.isFinite(Number(deltaPct)) && fmt !== "pct") {
      const psign = Number(deltaPct) > 0 ? "+" : "";
      main += ` (${psign}${Number(deltaPct).toFixed(1)}%)`;
    }
    return main;
  }

  function renderPanel(id, data) {
    const p = data.panels || {};
    if (id === "diff") {
      const diffObj = p.diff || { prior: null, multi_day: null };
      const hasMulti = !!diffObj.multi_day;
      const hasPrior = !!diffObj.prior;
      let tab = ui.panelTabs.diff || (hasMulti ? "multi_day" : "prior");
      if (tab === "multi_day" && !hasMulti && hasPrior) tab = "prior";
      if (tab === "prior" && !hasPrior && hasMulti) tab = "multi_day";
      const d = diffObj[tab] || null;
      let body = "";
      if (!d) {
        body = `<div class="wm-row-sub">No earlier ≥100-operation run available to compare against <strong>${esc(data.active_run_id || "")}</strong>.</div>`;
      } else {
        const metrics = d.metrics || [];
        const movers = d.pm_movers || [];
        const newQuakes = d.new_quakes || [];
        const advChg = d.advisory_changes || { added_l4: [], removed_l4: [] };
        body = `
          <div class="wm-row-sub" style="margin-bottom:6px">
            <strong>Active:</strong> ${esc(d.active_run_id)} (${esc(d.active_hkt || "")})<br>
            <strong>vs Baseline:</strong> ${esc(d.baseline_run_id)} (${esc(d.baseline_hkt || "")})
          </div>
          ${metrics.length ? `<table class="wm-table">
            <thead><tr><th>Indicator</th><th class="num">Now</th><th class="num">Delta</th></tr></thead>
            <tbody>
              ${metrics.map((m) => {
                const cls = m.delta == null || m.delta === 0 ? "" : (m.delta > 0 ? "val-pos" : "val-neg");
                return `<tr>
                  <td>${esc(m.label)}</td>
                  <td class="num">${esc(fmtDiffVal(m.current, m.fmt, m.unit))}</td>
                  <td class="num ${cls}">${esc(fmtSignedDelta(m.delta, m.delta_pct, m.fmt, m.unit))}</td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>` : ""}
          ${(advChg.added_l4.length || advChg.removed_l4.length) ? `<div style="margin-top:8px">
            <div class="wm-kpi-label" style="margin-bottom:3px">Level-4 Advisory Changes</div>
            ${advChg.added_l4.length ? `<div class="wm-row-sub val-neg">+ Added L4: ${esc(advChg.added_l4.join(", "))}</div>` : ""}
            ${advChg.removed_l4.length ? `<div class="wm-row-sub val-pos">− Removed L4: ${esc(advChg.removed_l4.join(", "))}</div>` : ""}
          </div>` : ""}
          ${movers.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Polymarket Repricings (≥1.5pp)</div>
          <div class="wm-item-list">${movers.slice(0, 5).map((m) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${m.url ? `<a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.question)}</a>` : esc(m.question)}</div>
                <div class="wm-row-sub"><span>${m.previous_pct}% → ${m.current_pct}%</span><span>Vol ${fmtUsd(m.volume_usd)}</span></div>
              </div>
              <div class="wm-row-right"><strong class="${m.delta_pp > 0 ? "val-pos" : "val-neg"}">${m.delta_pp > 0 ? "+" : ""}${m.delta_pp}pp</strong></div>
            </div>
          `).join("")}</div>` : ""}
          ${newQuakes.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">New M5.0+ Earthquakes (${newQuakes.length})</div>
          <div class="wm-item-list">${newQuakes.slice(0, 5).map((q) => `
            <div class="wm-row clickable" data-fly-lat="${q.lat}" data-fly-lon="${q.lon}" data-fly-title="M${q.mag} — ${esc(q.place)}" data-fly-meta="${esc(q.time_hkt || "")}" data-fly-url="${esc(q.url || "")}">
              <div class="wm-row-main"><div class="wm-row-title">${esc(q.place)}</div><div class="wm-row-sub">${esc(q.time_hkt || "")}</div></div>
              <div class="wm-row-right"><span class="wm-sev ${q.mag >= 6 ? "critical" : "high"}">M${q.mag}</span></div>
            </div>
          `).join("")}</div>` : ""}
        `;
      }
      const tabs = [];
      if (hasMulti) tabs.push({ key: "multi_day", label: "vs Multi-Day (≥24h)" });
      if (hasPrior) tabs.push({ key: "prior", label: "vs Prior Run" });
      return panelShell("diff", "What Changed? (Cross-Run Delta)", {
        count: d ? (d.metrics || []).length : 0,
        badge: "CROSS-RUN DIFF",
        tabs: tabs.length ? tabs : null,
        activeTab: tab,
        body,
      });
    }

    if (id === "apac") {
      const apac = p.apac || {};
      const tab = ui.panelTabs.apac || "overview";
      const ddos = apac.apac_ddos || [];
      const cps = apac.chokepoints || [];
      const quakes = apac.earthquakes || [];
      const events = apac.natural_events || [];
      const advs = apac.advisories || [];
      const newsItems = apac.news || [];
      const hkcert = apac.hkcert || [];
      const hkNotices = apac.hk_notices || [];
      const apacRansom = apac.apac_ransomware || [];
      let body = "";
      if (tab === "overview") {
        const l7Sub = apac.hk_l7_ddos_pct != null ? ` · L7 ${apac.hk_l7_ddos_pct.toFixed(1)}%` : "";
        body = `
          <div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">HK L3 DDoS Share</div><div class="wm-kpi-val ${apac.hk_ddos_pct >= 20 ? "val-neg" : ""}">${apac.hk_ddos_pct != null ? apac.hk_ddos_pct.toFixed(1) + "%" : "—"}</div><div class="wm-kpi-sub">TW ${apac.tw_ddos_pct != null ? apac.tw_ddos_pct.toFixed(1) + "%" : "—"}${l7Sub}</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">APAC Seismic / Alerts</div><div class="wm-kpi-val">${quakes.length} / ${events.length}</div><div class="wm-kpi-sub">${advs.filter((a) => a.level >= 4).length} L4 · ${hkNotices.length + hkcert.length} HK cyber · ${apacRansom.length} ransom</div></div>
            ${apac.gps_latest ? `<div class="wm-kpi"><div class="wm-kpi-label">GPSJAM Global Hexes</div><div class="wm-kpi-val" style="color:var(--amber)">${apac.gps_latest.bad_hexes.toLocaleString()}</div><div class="wm-kpi-sub">${esc(apac.gps_latest.date)}</div></div>` : ""}
            ${apac.csl_total != null ? `<div class="wm-kpi"><div class="wm-kpi-label">US CSL Sanctions</div><div class="wm-kpi-val">${Number(apac.csl_total).toLocaleString()}</div><div class="wm-kpi-sub">Trade.gov Consolidated</div></div>` : ""}
          </div>
          ${ddos.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">APAC Cloudflare Radar L3 DDoS Share (7d, bytes)</div>
          <div class="wm-item-list">${ddos.map((d) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">#${d.rank} ${esc(d.country)} (${esc(d.alpha2)})</div>
                <div class="wm-bar-track"><div class="wm-bar-fill ${d.share_pct >= 25 ? "red" : "amber"}" style="width:${Math.max(3, Math.min(100, d.share_pct))}%"></div></div>
              </div>
              <div class="wm-row-right"><strong>${d.share_pct.toFixed(2)}%</strong></div>
            </div>
          `).join("")}</div>` : ""}
          ${apacRansom.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">APAC Ransomware Victims (${apacRansom.length})</div>
          <div class="wm-item-list">${apacRansom.slice(0, 5).map((r) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.victim)}</a>` : esc(r.victim)}</div>
                <div class="wm-row-sub"><span>${esc(r.country)}</span>${r.sector ? `<span>${esc(r.sector)}</span>` : ""}${r.discovered_hkt ? `<span>${esc(r.discovered_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev critical">${esc(r.group)}</span></div>
            </div>
          `).join("")}</div>` : ""}
          ${cps.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">APAC Maritime Chokepoints</div>
          <div class="wm-item-list">${cps.slice(0, 5).map((c) => `
            <div class="wm-row clickable" data-fly-lat="${c.lat}" data-fly-lon="${c.lon}" data-fly-title="${esc(c.name)}" data-fly-meta="IMF PortWatch · ${(c.vessel_count_total || 0).toLocaleString()} vessels/yr">
              <div class="wm-row-main"><div class="wm-row-title">${esc(c.name)}</div><div class="wm-row-sub">Tankers ${(c.vessel_count_tanker || 0).toLocaleString()} · Containers ${(c.vessel_count_container || 0).toLocaleString()}</div></div>
              <div class="wm-row-right"><strong>${(c.vessel_count_total || 0).toLocaleString()}</strong><div class="wm-row-sub">vessels/yr</div></div>
            </div>
          `).join("")}</div>` : ""}
        `;
      } else if (tab === "hazards") {
        body = `
          ${quakes.length ? `<div class="wm-kpi-label" style="margin-bottom:4px">APAC Earthquakes (−10°–55°N, 95°–155°E)</div>
          <div class="wm-item-list">${quakes.slice(0, 10).map((q) => `
            <div class="wm-row clickable" data-fly-lat="${q.lat}" data-fly-lon="${q.lon}" data-fly-title="M${q.mag} — ${esc(q.place)}" data-fly-meta="${esc(q.time_hkt || q.time)} · Depth ${q.depth_km ?? "?"} km" data-fly-url="${esc(q.url || "")}">
              <div class="wm-row-main"><div class="wm-row-title">${esc(q.place)}</div><div class="wm-row-sub">${esc(q.time_hkt || q.time)}</div></div>
              <div class="wm-row-right"><span class="wm-sev ${esc(q.severity)}">M${q.mag}</span></div>
            </div>
          `).join("")}</div>` : `<div class="wm-row-sub">No APAC earthquakes in this snapshot.</div>`}
          ${events.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">APAC Natural Events &amp; GDACS (${events.length})</div>
          <div class="wm-item-list">${events.slice(0, 8).map((e) => `
            <div class="wm-row clickable" data-fly-lat="${e.lat}" data-fly-lon="${e.lon}" data-fly-title="${esc(e.title)}" data-fly-meta="${esc(e.source)} · ${esc(e.category)}" data-fly-url="${esc(e.url || "")}">
              <div class="wm-row-main"><div class="wm-row-title">${esc(e.title)}</div><div class="wm-row-sub">${esc(e.source)} · ${esc(e.date_hkt || e.date)}</div></div>
              <div class="wm-row-right"><span class="wm-sev ${esc(e.severity)}">${esc(e.alert_level || e.category)}</span></div>
            </div>
          `).join("")}</div>` : ""}
        `;
      } else {
        body = `
          ${hkNotices.length ? `<div class="wm-kpi-label" style="margin-bottom:4px">HK Official Cyber Notices — HKMA, HKSAR Gov &amp; HKCERT News (${hkNotices.length})</div>
          <div class="wm-item-list">${hkNotices.slice(0, 8).map((h) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${h.url ? `<a href="${esc(h.url)}" target="_blank" rel="noopener noreferrer">${esc(h.title)}</a>` : esc(h.title)}</div>
                <div class="wm-row-sub"><span>${esc(h.source || "GovCERT.HK")}</span>${h.published_hkt ? `<span>${esc(h.published_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev ${h.agency === "HKMA" ? "critical" : "high"}">${esc(h.agency || "HK GOV")}</span></div>
            </div>
          `).join("")}</div>` : ""}
          ${hkcert.length ? `<div class="wm-kpi-label" style="margin:${hkNotices.length ? "8px 0 4px" : "0 0 4px"}">HKCERT Security Bulletins (${hkcert.length})</div>
          <div class="wm-item-list">${hkcert.slice(0, 6).map((h) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${h.url ? `<a href="${esc(h.url)}" target="_blank" rel="noopener noreferrer">${esc(h.title)}</a>` : esc(h.title)}</div>
                <div class="wm-row-sub"><span>HKCERT</span>${h.published_hkt ? `<span>${esc(h.published_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev high">HKCERT</span></div>
            </div>
          `).join("")}</div>` : ""}
          ${advs.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">APAC Travel Advisories (Level 2–4)</div>
          <div class="wm-item-list">${advs.slice(0, 8).map((a) => `
            <div class="wm-row ${a.lat != null ? "clickable" : ""}" ${a.lat != null ? `data-fly-lat="${a.lat}" data-fly-lon="${a.lon}" data-fly-title="${esc(a.country + " — Level " + a.level)}" data-fly-meta="${esc(a.level_label)}"` : ""}>
              <div class="wm-row-main"><div class="wm-row-title">${esc(a.country)}</div><div class="wm-row-sub">${esc(a.level_label)}</div></div>
              <div class="wm-row-right"><span class="wm-sev ${esc(a.severity)}">LVL ${a.level}</span></div>
            </div>
          `).join("")}</div>` : ""}
          <div class="wm-kpi-label" style="margin:8px 0 4px">USNI Fleet &amp; APAC Intel Headlines (${newsItems.length})</div>
          <div class="wm-item-list">${newsItems.slice(0, 12).map((n) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${n.url ? `<a href="${esc(n.url)}" target="_blank" rel="noopener noreferrer">${esc(n.title)}</a>` : esc(n.title)}</div>
                <div class="wm-row-sub"><span>${esc(n.source)}</span>${n.published_hkt ? `<span>${esc(n.published_hkt)}</span>` : ""}</div>
              </div>
            </div>
          `).join("") || `<div class="wm-row-sub">No APAC headlines in this run.</div>`}</div>
        `;
      }
      return panelShell("apac", "HK / APAC Corridor Threat Watch", {
        count: quakes.length + events.length + cps.length + ddos.length + hkcert.length + hkNotices.length + apacRansom.length,
        badge: apac.hk_ddos_pct != null ? `HK DDOS ${apac.hk_ddos_pct.toFixed(1)}%` : "APAC WATCH",
        badgeClass: apac.hk_ddos_pct >= 25 ? "critical" : "",
        tabs: [
          { key: "overview", label: "Overview" },
          { key: "hazards", label: `Seismic & Events (${quakes.length + events.length})` },
          { key: "intel", label: `HK Cyber, Advisories & Fleet (${hkNotices.length + hkcert.length + advs.length + newsItems.length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "corporate") {
      const corp = p.corporate || { earnings: [], insiders: [], filings_8k: [] };
      const tab = ui.panelTabs.corporate || "earnings";
      let body = "";
      if (tab === "earnings") {
        const earn = corp.earnings || [];
        body = earn.length ? `
          <div class="wm-row-sub" style="margin-bottom:6px">${corp.earnings_with_est || 0} of ${corp.earnings_total || earn.length} upcoming reporters carry consensus estimates (sorted by revenue estimate).</div>
          <table class="wm-table">
            <thead><tr><th>Ticker</th><th>Date</th><th class="num">EPS Est</th><th class="num">Rev Est</th></tr></thead>
            <tbody>
              ${earn.slice(0, 22).map((e) => `<tr>
                <td><strong>${esc(e.symbol)}</strong> ${e.quarter ? `<span style="opacity:0.65">Q${esc(e.quarter)}</span>` : ""}</td>
                <td>${esc(e.date)}${e.hour ? ` <span style="opacity:0.65">${esc(e.hour)}</span>` : ""}</td>
                <td class="num">${e.eps_est != null ? "$" + e.eps_est.toFixed(2) : "—"}</td>
                <td class="num">${e.rev_est != null ? fmtUsd(e.rev_est) : "—"}</td>
              </tr>`).join("")}
            </tbody>
          </table>
        ` : `<div class="wm-row-sub">No Finnhub earnings calendar stored in this run.</div>`;
      } else if (tab === "insiders") {
        const ins = corp.insiders || [];
        body = `<div class="wm-item-list">${ins.slice(0, 24).map((r) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.reporter || r.issuer)}</a>` : esc(r.reporter || r.issuer)}</div>
              <div class="wm-row-sub">${r.issuer && r.reporter ? `<span>Issuer: ${esc(r.issuer)}</span>` : ""}<span>Filed ${esc(r.filed)}</span>${r.updated_hkt ? `<span>${esc(r.updated_hkt)}</span>` : ""}</div>
            </div>
            <div class="wm-row-right"><span class="wm-sev low">FORM 4</span></div>
          </div>
        `).join("") || `<div class="wm-row-sub">No SEC Form 4 filings stored in this run.</div>`}</div>`;
      } else {
        const f8k = corp.filings_8k || [];
        body = `<div class="wm-item-list">${f8k.slice(0, 24).map((f) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${f.url ? `<a href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(f.company)}</a>` : esc(f.company)}</div>
              <div class="wm-row-sub">${f.items && f.items.length ? esc(f.items.join(" · ")) : `Filed ${esc(f.filed)}`}</div>
            </div>
            <div class="wm-row-right"><span class="wm-sev ${f.high_impact ? "high" : "low"}">${f.item_codes && f.item_codes.length ? "Item " + esc(f.item_codes[0]) : "8-K"}</span></div>
          </div>
        `).join("") || `<div class="wm-row-sub">No SEC 8-K filings stored in this run.</div>`}</div>`;
      }
      return panelShell("corporate", "Corporate Filings, Earnings & Insiders", {
        count: tab === "earnings" ? (corp.earnings || []).length : tab === "insiders" ? (corp.insiders || []).length : (corp.filings_8k || []).length,
        badge: tab === "earnings" ? "FINNHUB" : "SEC EDGAR",
        tabs: [
          { key: "earnings", label: `Earnings (${(corp.earnings || []).length})` },
          { key: "insiders", label: `Form 4 (${(corp.insiders || []).length})` },
          { key: "filings_8k", label: `8-K (${(corp.filings_8k || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "live-news") {
      const active = LIVE_CHANNELS.find((c) => c.id === ui.liveChannel) || LIVE_CHANNELS[0];
      const buttons = LIVE_CHANNELS.map((c) =>
        `<button type="button" class="wm-channel-btn ${c.id === active.id ? "is-on" : ""}" data-live-channel="${esc(c.id)}">${esc(c.label)}</button>`
      ).join("");
      const body = `
        <div class="wm-channel-bar">${buttons}</div>
        <div class="wm-video-frame">
          <iframe src="${esc(active.embed)}" title="${esc(active.label)} Live" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>
        </div>
        <div class="wm-row-sub" style="margin-top:6px">Opt-in third-party YouTube embed. Turn off anytime via + Panels.</div>
      `;
      return panelShell("live-news", "Live News", { badge: "OPT-IN", badgeClass: "analogue", body, spanFull: true });
    }

    if (id === "news") {
      const items = p.news || [];
      const repos = (p.tech && p.tech.repos) || [];
      const tab = ui.panelTabs.news || "all";
      let body = "";
      let count = 0;
      if (tab === "github") {
        count = repos.length;
        body = `<div class="wm-item-list">${repos.map((r) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.name)}</a>` : esc(r.name)}</div>
              <div class="wm-row-sub"><span>${esc(r.description || "")}</span></div>
            </div>
            <div class="wm-row-right"><strong>★ ${r.stars.toLocaleString()}</strong><div class="wm-row-sub">${esc(r.language || "GitHub")}</div></div>
          </div>
        `).join("") || `<div class="wm-row-sub">No GitHub trending repos in this run.</div>`}</div>`;
      } else {
        const filtered = tab === "all" ? items : items.filter((i) => i.category === tab);
        count = filtered.length;
        body = `<div class="wm-item-list">${filtered.slice(0, 35).map((item) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${item.url ? `<a href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">${esc(item.title)}</a>` : esc(item.title)}</div>
              <div class="wm-row-sub">
                <span>${esc(item.source)}</span>
                ${item.published_hkt ? `<span>${esc(item.published_hkt)}</span>` : ""}
                ${item.country ? `<span>${esc(item.country)}</span>` : ""}
              </div>
            </div>
            <div class="wm-row-right"><span class="wm-sev low">${esc(item.category)}</span></div>
          </div>
        `).join("") || `<div class="wm-row-sub">No headlines in this category for the selected run.</div>`}</div>`;
      }
      return panelShell("news", "World News, Tech & Health Feed", {
        count,
        badge: tab === "github" ? "GITHUB API" : "RSS + GDELT",
        tabs: [
          { key: "all", label: "All" },
          { key: "world", label: "World" },
          { key: "cyber", label: "Cyber" },
          { key: "defense", label: "Defense" },
          { key: "health", label: "WHO" },
          { key: "tech", label: "Tech" },
          { key: "github", label: `GitHub (${repos.length})` },
          { key: "markets", label: "SEC 8-K" },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "advisories") {
      const items = p.advisories || [];
      const tab = ui.panelTabs.advisories || "all";
      const filtered = tab === "all" ? items : items.filter((a) => String(a.level) === tab);
      const disp = (p.macro && p.macro.displacement) || null;
      const ch = (p.ai && p.ai.country_history) || {};
      const chPoint = ch.points && ch.points[ch.points.length - 1];
      const kpi = `<div class="wm-kpi-grid">
        <div class="wm-kpi"><div class="wm-kpi-label">Level 4 (Do Not Travel)</div><div class="wm-kpi-val val-neg">${items.filter((a) => a.level >= 4).length}</div><div class="wm-kpi-sub">US State Dept</div></div>
        <div class="wm-kpi"><div class="wm-kpi-label">Level 3 (Reconsider)</div><div class="wm-kpi-val" style="color:var(--orange)">${items.filter((a) => a.level === 3).length}</div><div class="wm-kpi-sub">US State Dept</div></div>
        ${disp ? `<div class="wm-kpi"><div class="wm-kpi-label">Global Refugees</div><div class="wm-kpi-val">${(disp.refugees / 1e6).toFixed(1)}M</div><div class="wm-kpi-sub">UNHCR (${disp.year})</div></div>` : ""}
        ${chPoint ? `<div class="wm-kpi"><div class="wm-kpi-label">Local CII (${esc(ch.country)})</div><div class="wm-kpi-val">${esc(chPoint.cii)}</div><div class="wm-kpi-sub">Resilience ${esc(chPoint.resilience)}</div></div>` : ""}
      </div>`;
      const list = `<div class="wm-item-list">${filtered.slice(0, 40).map((a) => `
        <div class="wm-row ${a.lat != null ? "clickable" : ""}" ${a.lat != null ? `data-fly-lat="${a.lat}" data-fly-lon="${a.lon}" data-fly-title="${esc(a.country + " — Level " + a.level)}" data-fly-meta="${esc(a.level_label + " · " + a.source)}" data-fly-detail="${esc(a.summary || "")}" data-fly-url="${esc(a.url || "")}"` : ""}>
          <div class="wm-row-main">
            <div class="wm-row-title">${esc(a.country)}</div>
            <div class="wm-row-sub">${esc(a.level_label)}${a.updated ? ` · ${esc(a.updated)}` : ""}</div>
          </div>
          <div class="wm-row-right"><span class="wm-sev ${esc(a.severity)}">LVL ${a.level}</span></div>
        </div>
      `).join("")}</div>`;
      return panelShell("advisories", "Country Risk & Advisories", {
        count: filtered.length,
        badge: "STATE DEPT",
        tabs: [
          { key: "all", label: "All" },
          { key: "4", label: "Level 4" },
          { key: "3", label: "Level 3" },
          { key: "2", label: "Level 2" },
        ],
        activeTab: tab,
        body: kpi + list,
      });
    }

    if (id === "markets") {
      const m = p.markets || {};
      const cg = m.coingecko || [];
      const eq = m.equities || [];
      const cot = m.cot || { contracts: [], latest_report_date: "", stale_warning: false };
      const cotRows = cot.contracts || [];
      const tab = ui.panelTabs.markets || "rates";
      let body = "";
      if (tab === "rates") {
        const yc = m.yield_curve || {};
        const debt = m.national_debt;
        const spread = yc.spread_10y_2y;
        const spreadCls = spread != null ? (spread >= 0 ? "val-pos" : "val-neg") : "";
        body = `
          <div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">US 10Y-2Y Spread</div><div class="wm-kpi-val ${spreadCls}">${spread != null ? (spread >= 0 ? "+" : "") + spread.toFixed(2) + "%" : "—"}</div><div class="wm-kpi-sub">${esc(yc.date || "US Treasury")}</div></div>
            ${debt ? `<div class="wm-kpi"><div class="wm-kpi-label">US National Debt</div><div class="wm-kpi-val">$${debt.total_trillions}T</div><div class="wm-kpi-sub">Public $${debt.public_trillions}T (${esc(debt.record_date)})</div></div>` : ""}
          </div>
          ${yc.points && yc.points.length ? `<div class="wm-chart-box">
            <div class="wm-chart-title"><span>US Treasury Par Yield Curve</span><span>${esc(yc.date)}</span></div>
            ${svgLineChart(yc.points, { labelKey: "tenor", valueKey: "rate", stroke: "var(--cyan)", suffix: "%" })}
          </div>` : ""}
          <table class="wm-table">
            <thead><tr><th>Rate / Series</th><th>Date</th><th class="num">Value</th></tr></thead>
            <tbody>
              ${(m.ref_rates || []).map((r) => `<tr><td>${esc(r.type)} (NY Fed)</td><td>${esc(r.effective_date)}</td><td class="num">${r.rate != null ? r.rate.toFixed(2) + "%" : "—"}</td></tr>`).join("")}
              ${(m.bis || []).map((b) => `<tr><td>${esc(b.label)}</td><td>${esc(b.period)}</td><td class="num">${esc(b.value)}</td></tr>`).join("")}
            </tbody>
          </table>
        `;
      } else if (tab === "equities") {
        body = eq.length ? `
          <table class="wm-table">
            <thead><tr><th>Symbol</th><th>Class</th><th class="num">Price</th><th class="num">Change</th></tr></thead>
            <tbody>
              ${eq.map((r) => {
                const cls = (r.change_pct || 0) >= 0 ? "val-pos" : "val-neg";
                const sign = (r.change_pct || 0) >= 0 ? "+" : "";
                return `<tr>
                  <td><strong>${esc(r.symbol)}</strong></td>
                  <td>${esc(r.kind)}</td>
                  <td class="num">${fmtPrice(r.price)}</td>
                  <td class="num ${cls}">${r.change_pct != null ? sign + r.change_pct.toFixed(2) + "%" : "—"}</td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>
          <div class="wm-row-sub" style="margin-top:6px">Source: Finnhub live quote API (stored snapshot).</div>
        ` : `<div class="wm-row-sub">No Finnhub equity quotes stored in this run. Switch to a live run with FINNHUB_API_KEY configured.</div>`;
      } else if (tab === "cot") {
        body = cotRows.length ? `
          ${cot.stale_warning ? `<div class="wm-row-sub" style="margin-bottom:6px;color:var(--amber)">Note: Stored CFTC rows are dated ${esc(cot.latest_report_date)} (pre-descending-sort snapshot). Run a fresh Fast fetch to pull latest weekly COT data.</div>` : `<div class="wm-row-sub" style="margin-bottom:6px">CFTC Legacy Futures Positioning · Report date: <strong>${esc(cot.latest_report_date)}</strong></div>`}
          <table class="wm-table">
            <thead><tr><th>Contract</th><th class="num">Spec Net (%OI)</th><th class="num">Comm Net</th><th class="num">OI</th></tr></thead>
            <tbody>
              ${cotRows.map((c) => {
                const sCls = c.spec_net >= 0 ? "val-pos" : "val-neg";
                const sSign = c.spec_net > 0 ? "+" : "";
                const cSign = c.comm_net > 0 ? "+" : "";
                return `<tr>
                  <td><strong>${esc(c.label)}</strong><div class="wm-row-sub">${esc(c.asset_class)} · ${esc(c.report_date)}</div></td>
                  <td class="num ${sCls}">${sSign}${c.spec_net.toLocaleString()}<div class="wm-row-sub">${sSign}${c.spec_net_pct_oi}%</div></td>
                  <td class="num">${cSign}${c.comm_net.toLocaleString()}</td>
                  <td class="num">${c.open_interest.toLocaleString()}</td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>
          <div class="wm-row-sub" style="margin-top:6px">Source: CFTC Socrata Legacy Futures COT (non-commercial vs. commercial net contracts).</div>
        ` : `<div class="wm-row-sub">No CFTC COT CSV rows parsed in this run.</div>`;
      } else {
        const btc = m.btc;
        body = `
          ${btc ? `<div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">BTC / USD (CoinPaprika)</div><div class="wm-kpi-val">${fmtPrice(btc.price)}</div><div class="wm-kpi-sub">MCap ${fmtUsd(btc.market_cap)}</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">24h / 7d Change</div><div class="wm-kpi-val ${btc.change_24h >= 0 ? "val-pos" : "val-neg"}">${btc.change_24h >= 0 ? "+" : ""}${btc.change_24h}%</div><div class="wm-kpi-sub">7d: ${btc.change_7d >= 0 ? "+" : ""}${btc.change_7d}% · ATH ${fmtPrice(btc.ath_price)}</div></div>
          </div>` : ""}
          ${cg.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">CoinGecko Majors, Stablecoins, DeFi &amp; AI (${cg.length})</div>
          <table class="wm-table">
            <thead><tr><th>Token</th><th>Group</th><th class="num">Price</th><th class="num">24h</th></tr></thead>
            <tbody>
              ${cg.slice(0, 16).map((c) => {
                const cls = (c.change_24h || 0) >= 0 ? "val-pos" : "val-neg";
                const sign = (c.change_24h || 0) >= 0 ? "+" : "";
                return `<tr><td><strong>${esc(c.symbol)}</strong> ${esc(c.name)}</td><td>${esc(c.category)}</td><td class="num">${fmtPrice(c.price)}</td><td class="num ${cls}">${c.change_24h != null ? sign + c.change_24h.toFixed(2) + "%" : "—"}</td></tr>`;
              }).join("")}
            </tbody>
          </table>` : ""}
          <div class="wm-kpi-label" style="margin:8px 0 4px">Hyperliquid Perps</div>
          <table class="wm-table">
            <thead><tr><th>Ticker</th><th>Asset</th><th>Class</th><th class="num">Mid Price</th></tr></thead>
            <tbody>
              ${(m.perps || []).map((r) => `<tr><td><strong>${esc(r.symbol)}</strong></td><td>${esc(r.name)}</td><td>${esc(r.asset_class)}</td><td class="num">${fmtPrice(r.price)}</td></tr>`).join("")}
            </tbody>
          </table>
          <div class="wm-row-sub" style="margin-top:6px">Sources: CoinGecko, CoinPaprika &amp; Hyperliquid (stored snapshot).</div>
        `;
      }
      return panelShell("markets", "Markets, Equities, Crypto & COT", {
        count: (m.perps || []).length + (m.ref_rates || []).length + cg.length + eq.length + cotRows.length,
        badge: tab === "equities" ? "FINNHUB" : tab === "crypto" ? "CG + HL" : tab === "cot" ? "CFTC COT" : "TREASURY",
        tabs: [
          { key: "rates", label: "Rates & Debt" },
          { key: "equities", label: `Equities (${eq.length})` },
          { key: "crypto", label: `Crypto (${cg.length + (m.perps || []).length})` },
          { key: "cot", label: `CFTC COT (${cotRows.length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "chokepoints") {
      const cps = p.chokepoints || [];
      const trade = p.trade || { wto: [], flows: [], sanctions: null };
      const tab = ui.panelTabs.chokepoints || "chokepoints";
      let body = "";
      if (tab === "trade") {
        const sanc = trade.sanctions;
        body = `
          ${sanc ? `<div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">CSL Screening Matches</div><div class="wm-kpi-val">${sanc.total.toLocaleString()}</div><div class="wm-kpi-sub">Trade.gov Consolidated Screening</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">WTO Indicators</div><div class="wm-kpi-val">${(trade.wto || []).length}</div><div class="wm-kpi-sub">WTO Timeseries API</div></div>
          </div>` : ""}
          ${(trade.flows || []).length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">Comtrade &amp; WITS Bilateral Tariffs</div>
          <div class="wm-item-list">${trade.flows.map((f) => `
            <div class="wm-row">
              <div class="wm-row-main"><div class="wm-row-title">${esc(f.label)}</div><div class="wm-row-sub">${esc(f.source)}</div></div>
              <div class="wm-row-right"><strong>${f.value != null ? (f.unit === "USD" ? fmtUsd(f.value) : f.value.toFixed(2) + f.unit) : "—"}</strong></div>
            </div>
          `).join("")}</div>` : ""}
          ${(trade.wto || []).length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">WTO Tariff &amp; Trade Series</div>
          <div class="wm-item-list">${trade.wto.slice(0, 10).map((w) => `
            <div class="wm-row">
              <div class="wm-row-main"><div class="wm-row-title"><strong>${esc(w.code)}</strong> — ${esc(w.name)}</div><div class="wm-row-sub">${esc(w.category)} · ${esc(w.years)} · ${esc(w.unit)}</div></div>
            </div>
          `).join("")}</div>` : ""}
          ${sanc && sanc.sources && sanc.sources.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Trade.gov Sanctions List Breakdown</div>
          <table class="wm-table"><tbody>${sanc.sources.map((s) => `<tr><td>${esc(s.name)}</td><td class="num">${s.count.toLocaleString()}</td></tr>`).join("")}</tbody></table>` : ""}
          ${!(trade.wto || []).length && !(trade.flows || []).length && !sanc ? `<div class="wm-row-sub">No WTO/Comtrade/CSL trade snapshots stored in this run.</div>` : ""}
        `;
      } else {
        const maxTotal = Math.max(1, ...cps.map((c) => c.vessel_count_total || 0));
        body = `<div class="wm-item-list">${cps.map((c) => {
          const pct = Math.round(((c.vessel_count_total || 0) / maxTotal) * 100);
          return `<div class="wm-row clickable" data-fly-lat="${c.lat}" data-fly-lon="${c.lon}" data-fly-title="${esc(c.name)}" data-fly-meta="IMF PortWatch · ${(c.vessel_count_total || 0).toLocaleString()} annual vessels" data-fly-detail="Tankers: ${(c.vessel_count_tanker || 0).toLocaleString()} · Containers: ${(c.vessel_count_container || 0).toLocaleString()}">
            <div class="wm-row-main">
              <div class="wm-row-title">${esc(c.name)}</div>
              <div class="wm-row-sub">
                <span>Tankers: ${(c.vessel_count_tanker || 0).toLocaleString()}</span>
                <span>Containers: ${(c.vessel_count_container || 0).toLocaleString()}</span>
                ${c.latest_daily_tankers != null ? `<span class="val-pos">Daily tankers: ${c.latest_daily_tankers} (${esc(c.latest_date)})</span>` : ""}
              </div>
              <div class="wm-bar-track"><div class="wm-bar-fill" style="width:${pct}%;background:var(--cyan)"></div></div>
            </div>
            <div class="wm-row-right">
              <strong>${(c.vessel_count_total || 0).toLocaleString()}</strong>
              <div class="wm-row-sub">vessels/yr</div>
            </div>
          </div>`;
        }).join("")}</div>`;
      }
      return panelShell("chokepoints", "Supply Chain, Trade & Sanctions", {
        count: tab === "trade" ? (trade.wto || []).length + (trade.flows || []).length : cps.length,
        badge: tab === "trade" ? "WTO + COMTRADE + CSL" : "IMF PORTWATCH",
        tabs: [
          { key: "chokepoints", label: `Chokepoints (${cps.length})` },
          { key: "trade", label: `Trade & Sanctions (${(trade.wto || []).length + (trade.flows || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "predictions") {
      const preds = p.predictions || { polymarket: [], contested: [], filtered_out_count: 0, metaculus: [] };
      const contested = preds.contested || [];
      let tab = ui.panelTabs.predictions || "contested";
      if (tab === "contested" && !contested.length && (preds.polymarket || []).length) tab = "polymarket";
      const renderPolyRows = (rows) => `<div class="wm-item-list">${rows.slice(0, 25).map((m) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${m.url ? `<a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.question)}</a>` : esc(m.question)}</div>
              <div class="wm-row-sub"><span>Vol ${fmtUsd(m.volume_usd)}</span>${m.end_date ? `<span>Ends ${esc(m.end_date)}</span>` : ""}</div>
              <div class="wm-bar-track"><div class="wm-bar-fill ${m.yes_pct >= 65 ? "" : m.yes_pct <= 25 ? "red" : "amber"}" style="width:${Math.max(2, Math.min(100, m.yes_pct))}%"></div></div>
            </div>
            <div class="wm-row-right">
              <strong>${m.yes_pct}%</strong>
              <div class="wm-row-sub">${esc(m.primary_label)}</div>
            </div>
          </div>
        `).join("") || `<div class="wm-row-sub">No markets in this bucket for the selected run.</div>`}</div>`;
      let body = "";
      if (tab === "contested") {
        const note = preds.filtered_out_count
          ? `<div class="wm-row-sub" style="margin-bottom:6px">Showing contested markets (15%–85% Yes); filtered out ${preds.filtered_out_count} extreme/novelty markets (&lt;15% or &gt;85%).</div>`
          : "";
        body = note + renderPolyRows(contested);
      } else if (tab === "polymarket") {
        body = renderPolyRows(preds.polymarket || []);
      } else {
        body = `<div class="wm-item-list">${(preds.metaculus || []).map((m) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${m.url ? `<a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.question)}</a>` : esc(m.question)}</div>
              <div class="wm-row-sub"><span>Metaculus</span><span>${esc(m.status)}</span></div>
            </div>
          </div>
        `).join("")}</div>`;
      }
      return panelShell("predictions", "Prediction Markets", {
        count: (preds[tab] || []).length,
        badge: tab === "metaculus" ? "METACULUS" : tab === "contested" ? "15–85% SIGNAL" : "POLYMARKET",
        tabs: [
          { key: "contested", label: `Contested (${contested.length})` },
          { key: "polymarket", label: `All Poly (${(preds.polymarket || []).length})` },
          { key: "metaculus", label: `Metaculus (${(preds.metaculus || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "cyber") {
      const cyber = p.cyber || { kev: [], meta: {}, services: [], radar_outages: [], ddos_targets: [], ddos_l7_targets: [], ddos_l3_protocols: [], ddos_l3_vectors: [], hacking: {} };
      const radar = cyber.radar_outages || [];
      const ddos = cyber.ddos_targets || [];
      const ddosL7 = cyber.ddos_l7_targets || [];
      const ddosProto = cyber.ddos_l3_protocols || [];
      const ddosVec = cyber.ddos_l3_vectors || [];
      const hack = cyber.hacking || { ransomware: [], top_groups: [], botnet_c2: [], botnet_online: 0, hkcert: [], hk_notices: [], breach_news: [], sec_cyber_8k: [] };
      const ransom = hack.ransomware || [];
      const c2 = hack.botnet_c2 || [];
      const hkcert = hack.hkcert || [];
      const hkNotices = hack.hk_notices || [];
      const bnews = hack.breach_news || [];
      const sec105 = hack.sec_cyber_8k || [];
      const hasHacks = ransom.length > 0 || c2.length > 0 || sec105.length > 0;
      let tab = ui.panelTabs.cyber || (hasHacks ? "hacks" : "kev");
      if (tab === "hacks" && !hasHacks && (cyber.kev || []).length) tab = "kev";
      let body = "";
      if (tab === "hacks") {
        const topGrp = (hack.top_groups || []).map((g) => `${g.group} (${g.count})`).join(" · ");
        body = `
          <div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">Ransomware Claims</div><div class="wm-kpi-val val-neg">${(hack.ransomware_total || ransom.length).toLocaleString()}</div><div class="wm-kpi-sub">ransomware.live recent</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">Feodo Botnet C2s</div><div class="wm-kpi-val">${hack.botnet_online || 0} / ${c2.length}</div><div class="wm-kpi-sub">online / tracked · abuse.ch</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">HK Alerts / SEC 1.05</div><div class="wm-kpi-val">${hkNotices.length + hkcert.length} / ${sec105.length}</div><div class="wm-kpi-sub">HK Gov+HKCERT / 8-K breaches</div></div>
          </div>
          ${topGrp ? `<div class="wm-row-sub" style="margin:4px 0 6px"><strong>Active groups:</strong> ${esc(topGrp)}</div>` : ""}
          ${sec105.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">SEC Form 8-K Item 1.05 (Material Cybersecurity Incidents)</div>
          <div class="wm-item-list">${sec105.map((f) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${f.url ? `<a href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(f.company)}</a>` : esc(f.company)}</div>
                <div class="wm-row-sub">${esc((f.items || []).join(" · ") || "Filed " + f.filed)}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev critical">ITEM 1.05</span></div>
            </div>
          `).join("")}</div>` : ""}
          ${ransom.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">Recent Claimed Ransomware Victims (${ransom.length})</div>
          <div class="wm-item-list">${ransom.slice(0, 22).map((r) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.victim)}</a>` : esc(r.victim)}</div>
                <div class="wm-row-sub">
                  ${r.country ? `<span>${esc(r.country)}</span>` : ""}
                  ${r.sector ? `<span>${esc(r.sector)}</span>` : ""}
                  ${r.data_size ? `<span>${esc(r.data_size)}</span>` : ""}
                  ${r.discovered_hkt ? `<span>${esc(r.discovered_hkt)}</span>` : ""}
                </div>
              </div>
              <div class="wm-row-right"><span class="wm-sev critical">${esc(r.group)}</span></div>
            </div>
          `).join("")}</div>` : `<div class="wm-row-sub">No ransomware.live records stored in this run. Run a fresh Fast fetch to pull live hacking intelligence.</div>`}
          ${c2.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">abuse.ch Feodo Botnet C2 Blocklist (${c2.length})</div>
          <table class="wm-table">
            <thead><tr><th>C2 Endpoint</th><th>Malware</th><th>ASN / Country</th><th class="num">Status</th></tr></thead>
            <tbody>
              ${c2.slice(0, 12).map((x) => `<tr>
                <td><strong>${esc(x.ip)}${x.port ? ":" + esc(x.port) : ""}</strong></td>
                <td>${esc(x.malware)}</td>
                <td>${esc(x.country || "—")} ${esc((x.as_name || "").slice(0, 22))}</td>
                <td class="num"><span class="wm-sev ${esc(x.severity)}">${esc(x.status)}</span></td>
              </tr>`).join("")}
            </tbody>
          </table>` : ""}
        `;
      } else if (tab === "breaches") {
        const hkApacRe = /\b(hong kong|hkma|pcpd|apac|asia|singapore|taiwan|china|chinese|seoul|beijing|shanghai)\b/i;
        body = `
          ${hkNotices.length ? `<div class="wm-kpi-label" style="margin-bottom:4px">HK Official Cyber Notices — HKMA, HKSAR Gov &amp; HKCERT News (${hkNotices.length})</div>
          <div class="wm-item-list">${hkNotices.slice(0, 10).map((h) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${h.url ? `<a href="${esc(h.url)}" target="_blank" rel="noopener noreferrer">${esc(h.title)}</a>` : esc(h.title)}</div>
                <div class="wm-row-sub"><span>${esc(h.source || "GovCERT.HK")}</span>${h.published_hkt ? `<span>${esc(h.published_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev ${h.agency === "HKMA" ? "critical" : "high"}">${esc(h.agency || "HK GOV")}</span></div>
            </div>
          `).join("")}</div>` : ""}
          ${hkcert.length ? `<div class="wm-kpi-label" style="margin:${hkNotices.length ? "8px 0 4px" : "0 0 4px"}">HKCERT Security Bulletins (${hkcert.length})</div>
          <div class="wm-item-list">${hkcert.slice(0, 10).map((h) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${h.url ? `<a href="${esc(h.url)}" target="_blank" rel="noopener noreferrer">${esc(h.title)}</a>` : esc(h.title)}</div>
                <div class="wm-row-sub"><span>HKCERT</span>${h.published_hkt ? `<span>${esc(h.published_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev high">HKCERT</span></div>
            </div>
          `).join("")}</div>` : ""}
          <div class="wm-kpi-label" style="margin:8px 0 4px">Breach &amp; Exploit Coverage — BleepingComputer, The Hacker News, Dark Reading &amp; The Record (${bnews.length})</div>
          <div class="wm-item-list">${bnews.slice(0, 28).map((n) => {
            const isHkApac = hkApacRe.test(`${n.title || ""} ${n.summary || ""}`);
            return `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${n.url ? `<a href="${esc(n.url)}" target="_blank" rel="noopener noreferrer">${esc(n.title)}</a>` : esc(n.title)}</div>
                <div class="wm-row-sub"><span>${esc(n.source)}</span>${n.published_hkt ? `<span>${esc(n.published_hkt)}</span>` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev ${isHkApac ? "high" : "elevated"}">${isHkApac ? "HK/APAC" : "BREACH"}</span></div>
            </div>
          `;
          }).join("") || `<div class="wm-row-sub">No breach RSS feeds stored in this run.</div>`}</div>
        `;
      } else if (tab === "kev") {
        const meta = cyber.meta || {};
        body = `
          <div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">CISA KEV Catalog</div><div class="wm-kpi-val">${meta.catalog_total ? meta.catalog_total.toLocaleString() : cyber.kev.length}</div><div class="wm-kpi-sub">v${esc(meta.catalog_version || "—")}</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">NVD Total CVEs</div><div class="wm-kpi-val">${meta.nvd_total ? meta.nvd_total.toLocaleString() : "—"}</div><div class="wm-kpi-sub">NVD API v2</div></div>
          </div>
          <div class="wm-item-list">${(cyber.kev || []).slice(0, 30).map((k) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title"><strong>${esc(k.cve)}</strong> — ${esc(k.vendor)} ${esc(k.product)}</div>
                <div class="wm-row-sub"><span>${esc(k.name)}</span><span>Added ${esc(k.date_added)}</span></div>
              </div>
              <div class="wm-row-right"><span class="wm-sev ${esc(k.severity)}">${k.ransomware === "Known" ? "RANSOMWARE" : "KEV"}</span></div>
            </div>
          `).join("")}</div>
        `;
      } else if (tab === "ddos") {
        body = (ddos.length || ddosL7.length) ? `
          ${ddos.length ? `<div class="wm-kpi-label" style="margin-bottom:4px">Layer-3 Network DDoS Targets (7d, % of attack bytes)</div>
          <div class="wm-item-list">${ddos.map((d) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">#${d.rank} ${esc(d.country)} (${esc(d.alpha2)})</div>
                <div class="wm-bar-track"><div class="wm-bar-fill ${d.share_pct >= 25 ? "red" : d.share_pct >= 10 ? "amber" : ""}" style="width:${Math.max(2, Math.min(100, d.share_pct))}%"></div></div>
              </div>
              <div class="wm-row-right"><strong>${d.share_pct.toFixed(2)}%</strong><div class="wm-row-sub">L3 bytes</div></div>
            </div>
          `).join("")}</div>` : ""}
          ${ddosProto.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Layer-3 Protocol Split (7d, UDP / TCP / ICMP / GRE)</div>
          <div class="wm-item-list">${ddosProto.map((pr) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${esc(pr.label)}</div>
                <div class="wm-bar-track"><div class="wm-bar-fill ${pr.share_pct >= 50 ? "amber" : ""}" style="width:${Math.max(2, Math.min(100, pr.share_pct))}%"></div></div>
              </div>
              <div class="wm-row-right"><strong>${pr.share_pct.toFixed(2)}%</strong></div>
            </div>
          `).join("")}</div>` : ""}
          ${ddosVec.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Layer-3 Top Attack Vectors (7d)</div>
          <table class="wm-table"><tbody>${ddosVec.slice(0, 6).map((v) => `<tr><td>${esc(v.label)}</td><td class="num">${v.share_pct.toFixed(2)}%</td></tr>`).join("")}</tbody></table>` : ""}
          ${ddosL7.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Layer-7 HTTP DDoS Targets (7d, % of mitigated requests)</div>
          <div class="wm-item-list">${ddosL7.map((d) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">#${d.rank} ${esc(d.country)} (${esc(d.alpha2)})</div>
                <div class="wm-bar-track"><div class="wm-bar-fill" style="width:${Math.max(2, Math.min(100, d.share_pct))}%;background:var(--cyan)"></div></div>
              </div>
              <div class="wm-row-right"><strong>${d.share_pct.toFixed(2)}%</strong><div class="wm-row-sub">L7 HTTP</div></div>
            </div>
          `).join("")}</div>` : ""}
        ` : `<div class="wm-row-sub">No Cloudflare Radar L3/L7 DDoS breakdown stored in this run.</div>`;
      } else if (tab === "radar") {
        body = `<div class="wm-item-list">${radar.map((r) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title">${esc(r.description || "Internet outage annotation")}</div>
              <div class="wm-row-sub"><span>${esc(r.entities || "Global")}</span>${r.start_hkt ? `<span>${esc(r.start_hkt)}</span>` : ""}</div>
            </div>
            <div class="wm-row-right"><span class="wm-sev high">${esc(r.kind)}</span></div>
          </div>
        `).join("") || `<div class="wm-row-sub">No Cloudflare Radar outage annotations stored in this run.</div>`}</div>`;
      } else {
        body = `<div class="wm-item-list">${(cyber.services || []).map((s) => `
          <div class="wm-row">
            <div class="wm-row-main">
              <div class="wm-row-title"><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.name)}</a> — ${esc(s.description)}</div>
              <div class="wm-row-sub"><span>${s.component_count} components</span><span>Updated ${esc(s.updated_hkt || s.updated_at)}</span></div>
              ${s.incidents.map((inc) => `<div class="wm-row-sub" style="color:var(--amber)">• ${esc(inc.name)} (${esc(inc.status)})</div>`).join("")}
            </div>
            <div class="wm-row-right"><span class="wm-sev ${esc(s.severity)}">${esc(s.indicator)}</span></div>
          </div>
        `).join("")}</div>`;
      }
      const badgeMap = {
        hacks: "RANSOM + FEODO",
        breaches: "HK + BREACH NEWS",
        ddos: "CF RADAR L3/L7",
        radar: "CF RADAR",
        kev: "CISA + NVD",
        status: "CLOUD STATUS",
      };
      const countMap = {
        hacks: ransom.length + c2.length + sec105.length,
        breaches: hkNotices.length + hkcert.length + bnews.length,
        kev: (cyber.kev || []).length,
        ddos: ddos.length + ddosL7.length,
        radar: radar.length,
        status: (cyber.services || []).length,
      };
      return panelShell("cyber", "Cyber, Hacks, Ransomware & DDoS", {
        count: countMap[tab] ?? 0,
        badge: badgeMap[tab] || "CYBER INTEL",
        tabs: [
          { key: "hacks", label: `Hacks (${ransom.length + c2.length})` },
          { key: "breaches", label: `HK/News (${hkNotices.length + hkcert.length + bnews.length})` },
          { key: "ddos", label: `L3/L7 DDoS (${ddos.length + ddosL7.length})` },
          { key: "kev", label: `KEV (${(cyber.kev || []).length})` },
          { key: "radar", label: `Outages (${radar.length})` },
          { key: "status", label: `Cloud (${(cyber.services || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "china") {
      const ch = p.china || { corridors: [], signals: {}, nowcast: {} };
      const doms = (ch.signals && ch.signals.domains) || {};
      const pmItems = (doms.predictionMarkets && doms.predictionMarkets.items) || [];
      const newsItems = (doms.news && doms.news.items) || [];
      const body = `
        <div class="wm-item-list">
          ${(ch.corridors || []).map((c) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${esc(c.label || c.id)}</div>
                <div class="wm-row-sub">${esc(c.provenance || "")}</div>
              </div>
              <div class="wm-row-right">
                ${c.latestTankerCount != null ? `<span class="wm-sev normal">${c.latestTankerCount} tankers (${esc(c.latestDate)})</span>` : `<span class="wm-sev elevated">Not in preview</span>`}
              </div>
            </div>
          `).join("")}
        </div>
        ${pmItems.length || newsItems.length ? `<div style="margin-top:8px;padding-top:6px;border-top:1px solid var(--border)">
          <div class="wm-kpi-label" style="margin-bottom:4px">China Decision Signals (Local Analogue)</div>
          ${pmItems.concat(newsItems).slice(0, 8).map((s) => `<div class="wm-row-sub" style="padding:2px 0">• ${esc(s.title)} <span style="opacity:0.7">(${esc(s.source)})</span></div>`).join("")}
        </div>` : ""}
        ${ch.nowcast && ch.nowcast.limitation ? `<div class="wm-row-sub" style="margin-top:8px;color:var(--text-muted)">Nowcast: ${esc(ch.nowcast.limitation)}</div>` : ""}
      `;
      return panelShell("china", "China Corridors & Signals", {
        count: (ch.corridors || []).length,
        badge: "LOCAL ANALOGUE",
        badgeClass: "analogue",
        body,
      });
    }

    if (id === "hazards") {
      const tab = ui.panelTabs.hazards || "earthquakes";
      const quakes = p.earthquakes || [];
      const events = p.naturalEvents || [];
      const aq = p.airQuality || [];
      const fires = p.fires || [];
      const webcams = (p.tech && p.tech.webcams) || [];
      let body = "";
      if (tab === "earthquakes") {
        body = `<div class="wm-item-list">${quakes.slice(0, 35).map((q) => `
          <div class="wm-row clickable" data-fly-lat="${q.lat}" data-fly-lon="${q.lon}" data-fly-title="M${q.mag} — ${esc(q.place)}" data-fly-meta="${esc(q.time_hkt || q.time)} · Depth ${q.depth_km ?? "?"} km" data-fly-url="${esc(q.url)}">
            <div class="wm-row-main">
              <div class="wm-row-title">${esc(q.place)}</div>
              <div class="wm-row-sub"><span>${esc(q.time_hkt || q.time)}</span><span>Depth ${q.depth_km ?? "?"} km</span></div>
            </div>
            <div class="wm-row-right"><span class="wm-sev ${esc(q.severity)}">M${q.mag}</span></div>
          </div>
        `).join("")}</div>`;
      } else if (tab === "air") {
        body = `
          ${fires.length ? `<div class="wm-kpi-label" style="margin-bottom:4px">NASA FIRMS Thermal Detections (${fires.length})</div>
          <div class="wm-item-list">${fires.slice(0, 20).map((f) => `
            <div class="wm-row clickable" data-fly-lat="${f.lat}" data-fly-lon="${f.lon}" data-fly-title="${esc(f.title)}" data-fly-meta="FRP ${f.frp} MW · ${esc(f.satellite)} · ${esc(f.acq)}">
              <div class="wm-row-main"><div class="wm-row-title">${esc(f.title)}</div><div class="wm-row-sub">${esc(f.acq)} · ${esc(f.satellite)}</div></div>
              <div class="wm-row-right"><span class="wm-sev ${esc(f.severity)}">FRP ${f.frp}</span></div>
            </div>
          `).join("")}</div>` : `<div class="wm-row-sub" style="margin-bottom:6px">NASA FIRMS: 0 active hotspots in sampled bounding box.</div>`}
          <div class="wm-kpi-label" style="margin:6px 0 4px">OpenAQ Monitoring Stations (${aq.length})</div>
          <div class="wm-item-list">${aq.slice(0, 20).map((a) => `
            <div class="wm-row clickable" data-fly-lat="${a.lat}" data-fly-lon="${a.lon}" data-fly-title="${esc(a.title)}" data-fly-meta="${esc(a.provider)} · ${esc(a.time_hkt)}" data-fly-detail="${esc(a.sensors ? "Sensors: " + a.sensors : "")}">
              <div class="wm-row-main"><div class="wm-row-title">${esc(a.title)}</div><div class="wm-row-sub">${esc(a.sensors || a.provider)}</div></div>
              <div class="wm-row-right"><span class="wm-sev low">OPENAQ</span></div>
            </div>
          `).join("") || `<div class="wm-row-sub">No OpenAQ stations in this run.</div>`}</div>
          ${webcams.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">Windy Active Webcams (${webcams.length})</div>
          <div class="wm-item-list">${webcams.slice(0, 8).map((w) => `
            <div class="wm-row">
              <div class="wm-row-main"><div class="wm-row-title">${esc(w.title)}</div><div class="wm-row-sub">${w.views.toLocaleString()} views · ${esc(w.updated_hkt || w.status)}</div></div>
              <div class="wm-row-right"><span class="wm-sev normal">${esc(w.status || "live")}</span></div>
            </div>
          `).join("")}</div>` : ""}
        `;
      } else {
        body = `<div class="wm-item-list">${events.slice(0, 40).map((e) => `
          <div class="wm-row clickable" data-fly-lat="${e.lat}" data-fly-lon="${e.lon}" data-fly-title="${esc(e.title)}" data-fly-meta="${esc(e.source)} · ${esc(e.category)} · ${esc(e.date_hkt || e.date)}" data-fly-url="${esc(e.url || "")}">
            <div class="wm-row-main">
              <div class="wm-row-title">${esc(e.title)}</div>
              <div class="wm-row-sub"><span>${esc(e.source)}</span><span>${esc(e.category)}</span>${e.date_hkt ? `<span>${esc(e.date_hkt)}</span>` : ""}</div>
            </div>
            <div class="wm-row-right"><span class="wm-sev ${esc(e.severity)}">${esc(e.alert_level || e.category)}</span></div>
          </div>
        `).join("")}</div>`;
      }
      return panelShell("hazards", "Seismic, Fires, Air Quality & Cams", {
        count: tab === "earthquakes" ? quakes.length : tab === "air" ? aq.length + fires.length + webcams.length : events.length,
        badge: tab === "air" ? "OPENAQ + FIRMS + WINDY" : "USGS + EONET/GDACS",
        tabs: [
          { key: "earthquakes", label: `Earthquakes (${quakes.length})` },
          { key: "natural", label: `EONET / GDACS (${events.length})` },
          { key: "air", label: `AQ / Fires / Cams (${aq.length + fires.length + webcams.length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "macro") {
      const mac = p.macro || {};
      const fred = mac.fred || [];
      const energy = mac.energy || [];
      const customs = mac.customs || null;
      const co2 = mac.co2 || null;
      const ember = mac.ember || null;
      const ice = mac.arctic_ice || null;
      const fao = mac.fao_latest;
      const tab = ui.panelTabs.macro || (fred.length || energy.length ? "energy" : "food");
      let body = "";
      if (tab === "energy") {
        const custYoy = customs && customs.fytd_yoy_pct != null
          ? `<span class="${customs.fytd_yoy_pct >= 0 ? "val-pos" : "val-neg"}"> (${customs.fytd_yoy_pct >= 0 ? "+" : ""}${customs.fytd_yoy_pct}% YoY)</span>`
          : "";
        body = `
          <div class="wm-kpi-grid">
            ${customs ? `<div class="wm-kpi"><div class="wm-kpi-label">US Customs Duties (Mo)</div><div class="wm-kpi-val">${fmtUsd(customs.month_usd)}</div><div class="wm-kpi-sub">FYTD ${fmtUsd(customs.fytd_usd)}${custYoy} · ${esc(customs.date)}</div></div>` : ""}
            ${co2 ? `<div class="wm-kpi"><div class="wm-kpi-label">Mauna Loa CO₂</div><div class="wm-kpi-val">${co2.ppm != null ? co2.ppm.toFixed(1) + " ppm" : "—"}</div><div class="wm-kpi-sub">${esc(co2.date)} · NOAA GML</div></div>` : ""}
          </div>
          ${energy.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">Energy Prices &amp; Storage (EIA / AGSI+)</div>
          <table class="wm-table">
            <thead><tr><th>Series</th><th>Period</th><th class="num">Value</th><th class="num">Δ Prev</th></tr></thead>
            <tbody>
              ${energy.map((e) => {
                const dCls = e.delta == null || e.delta === 0 ? "" : (e.delta > 0 ? "val-pos" : "val-neg");
                const dStr = e.delta != null
                  ? `${e.delta > 0 ? "+" : ""}${Number(e.delta).toLocaleString(undefined, { maximumFractionDigits: 2 })}${e.delta_pct != null ? ` (${e.delta_pct > 0 ? "+" : ""}${e.delta_pct}%)` : ""}`
                  : "—";
                return `<tr><td><strong>${esc(e.series)}</strong> ${esc(e.label)}</td><td>${esc(e.period)}</td><td class="num">${esc(e.value)} ${esc(e.units)}</td><td class="num ${dCls}">${esc(dStr)}</td></tr>`;
              }).join("")}
            </tbody>
          </table>` : ""}
          ${fred.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">FRED &amp; US Macro Indicators</div>
          <table class="wm-table">
            <thead><tr><th>Series</th><th>Date</th><th class="num">Value</th></tr></thead>
            <tbody>
              ${fred.map((f) => `<tr><td><strong>${esc(f.series)}</strong> ${esc(f.name)}</td><td>${esc(f.date)}</td><td class="num">${esc(f.value)} ${esc(f.unit)}</td></tr>`).join("")}
            </tbody>
          </table>` : ""}
          ${!energy.length && !fred.length && !customs && !co2 ? `<div class="wm-row-sub">No FRED/EIA snapshots in this run. Switch to Energy Mix &amp; Ice or Food &amp; Big Mac tab.</div>` : ""}
        `;
      } else if (tab === "mix_ice") {
        body = `
          ${ice ? `<div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">Arctic Sea Ice Extent</div><div class="wm-kpi-val">${ice.extent_m_km2.toFixed(2)}M km²</div><div class="wm-kpi-sub">${esc(ice.date)} · Baseline ${ice.baseline_m_km2 != null ? ice.baseline_m_km2.toFixed(2) + "M" : "—"}</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">vs 1981–2010 Norm</div><div class="wm-kpi-val ${ice.anomaly_m_km2 != null && ice.anomaly_m_km2 < 0 ? "val-neg" : "val-pos"}">${ice.anomaly_m_km2 != null ? (ice.anomaly_m_km2 > 0 ? "+" : "") + ice.anomaly_m_km2.toFixed(2) + "M km²" : "—"}</div><div class="wm-kpi-sub">${ice.sigma != null ? ice.sigma.toFixed(2) + "σ" : ""}${ice.below_10th ? " · BELOW 10TH PCT" : ""}</div></div>
          </div>
          ${ice.trend && ice.trend.length >= 2 ? `<div class="wm-chart-box">
            <div class="wm-chart-title"><span>NSIDC Arctic Sea Ice Daily Extent (30d)</span><span>M km²</span></div>
            ${svgLineChart(ice.trend, { labelKey: "date", valueKey: "extent", stroke: "var(--cyan)", suffix: "M" })}
          </div>` : ""}` : `<div class="wm-row-sub" style="margin-bottom:6px">No NSIDC sea ice telemetry in this run.</div>`}
          ${ember && ember.years && ember.years.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">${esc(ember.entity)} Electricity Mix (Ember)${ember.demand_growth_pct != null ? ` · Demand ${ember.demand_growth_pct > 0 ? "+" : ""}${ember.demand_growth_pct}%` : ""}</div>
          <table class="wm-table">
            <thead><tr><th>Year</th><th class="num">Demand</th><th class="num">Clean</th><th class="num">Wind+Sol</th><th class="num">Fossil</th></tr></thead>
            <tbody>
              ${ember.years.map((y) => `<tr>
                <td><strong>${esc(y.year)}</strong></td>
                <td class="num">${y.demand_twh != null ? y.demand_twh.toLocaleString() + " TWh" : "—"}</td>
                <td class="num val-pos">${y.clean_pct != null ? y.clean_pct.toFixed(1) + "%" : "—"}</td>
                <td class="num">${y.wind_solar_pct != null ? y.wind_solar_pct.toFixed(1) + "%" : "—"}</td>
                <td class="num">${y.fossil_pct != null ? y.fossil_pct.toFixed(1) + "%" : "—"}</td>
              </tr>`).join("")}
            </tbody>
          </table>
          <div class="wm-row-sub" style="margin-top:6px">Sources: ${esc(ember.source)}${ice ? ` &amp; ${esc(ice.source)}` : ""}.</div>` : `<div class="wm-row-sub">No Ember generation mix stored in this run.</div>`}
        `;
      } else {
        body = `
          ${fao ? `<div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">FAO Food Index</div><div class="wm-kpi-val">${fao.food}</div><div class="wm-kpi-sub">${esc(fao.month)} (Base 2014-16=100)</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">Oils / Cereals</div><div class="wm-kpi-val">${fao.oils ?? "—"} / ${fao.cereals ?? "—"}</div><div class="wm-kpi-sub">Meat ${fao.meat ?? "—"} · Dairy ${fao.dairy ?? "—"}</div></div>
          </div>` : ""}
          ${mac.fao_trend && mac.fao_trend.length ? `<div class="wm-chart-box">
            <div class="wm-chart-title"><span>FAO Food Price Index (18-Month Trend)</span><span>FAO Official CSV</span></div>
            ${svgLineChart(mac.fao_trend, { labelKey: "month", valueKey: "food", stroke: "var(--amber)" })}
          </div>` : ""}
          <div class="wm-kpi-label" style="margin:6px 0 4px">Big Mac Index — USD Valuation Spread (The Economist)</div>
          <table class="wm-table">
            <thead><tr><th>Country</th><th>Price (USD)</th><th class="num">vs USD</th></tr></thead>
            <tbody>
              ${(mac.bigmac_top || []).slice(0, 5).concat((mac.bigmac_bottom || []).slice(0, 5)).map((b) => `
                <tr>
                  <td>${esc(b.country)} (${esc(b.currency)})</td>
                  <td>$${b.dollar_price.toFixed(2)}</td>
                  <td class="num ${b.usd_valuation_pct >= 0 ? "val-pos" : "val-neg"}">${b.usd_valuation_pct >= 0 ? "+" : ""}${b.usd_valuation_pct}%</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        `;
      }
      return panelShell("macro", "Macro, FRED, Energy & Ice", {
        count: fred.length + energy.length + (ember && ember.years ? ember.years.length : 0) + (ice ? 1 : 0),
        badge: tab === "mix_ice" ? "EMBER + NSIDC" : tab === "energy" ? "FRED + EIA + TREASURY" : "FAO + ECONOMIST",
        tabs: [
          { key: "energy", label: `Energy & FRED (${energy.length + fred.length})` },
          { key: "mix_ice", label: "Energy Mix & Ice" },
          { key: "food", label: "Food & Big Mac" },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "aviation") {
      const av = p.aviation || {};
      const tab = ui.panelTabs.aviation || "gps";
      let body = "";
      if (tab === "gps") {
        const gps = av.gps_jamming || {};
        body = `
          <div class="wm-kpi-grid">
            <div class="wm-kpi"><div class="wm-kpi-label">Latest Bad Hexes</div><div class="wm-kpi-val">${gps.latest ? gps.latest.bad_hexes.toLocaleString() : "—"}</div><div class="wm-kpi-sub">${gps.latest ? esc(gps.latest.date) : ""}</div></div>
            <div class="wm-kpi"><div class="wm-kpi-label">60d Peak</div><div class="wm-kpi-val" style="color:var(--amber)">${gps.peak_60d ? gps.peak_60d.bad_hexes.toLocaleString() : "—"}</div><div class="wm-kpi-sub">${gps.peak_60d ? esc(gps.peak_60d.date) : ""} · ${gps.total_days || 0}d stored</div></div>
          </div>
          ${gps.series && gps.series.length ? `<div class="wm-chart-box">
            <div class="wm-chart-title"><span>GPSJAM Global Daily Interference (60d)</span><span>gpsjam.org</span></div>
            ${svgLineChart(gps.series, { labelKey: "date", valueKey: "bad_hexes", stroke: "var(--orange)" })}
          </div>` : ""}
        `;
      } else if (tab === "airports") {
        body = `<div class="wm-item-list">${(av.airports || []).map((a) => `
          <div class="wm-row ${a.lat != null ? "clickable" : ""}" ${a.lat != null ? `data-fly-lat="${a.lat}" data-fly-lon="${a.lon}" data-fly-title="${esc(a.code + " — " + a.name)}" data-fly-meta="${esc((a.reasons || []).join(", "))}"` : ""}>
            <div class="wm-row-main"><div class="wm-row-title"><strong>${esc(a.code)}</strong> — ${esc(a.name)}</div><div class="wm-row-sub">${esc((a.reasons || []).join(", "))}</div></div>
            <div class="wm-row-right"><span class="wm-sev ${esc(a.severity)}">${esc(a.severity)}</span></div>
          </div>
        `).join("")}</div>`;
      } else if (tab === "flights") {
        body = `<div class="wm-item-list">${(av.flights || []).map((f) => `
          <div class="wm-row clickable" data-fly-lat="${f.lat}" data-fly-lon="${f.lon}" data-fly-title="ADS-B ${esc(f.callsign)}" data-fly-meta="Hex ${esc(f.hex)} · Alt ${esc(f.alt_baro)} · GS ${f.ground_speed_kt ?? "?"} kt">
            <div class="wm-row-main"><div class="wm-row-title">${esc(f.callsign)} (${esc(f.hex)})</div><div class="wm-row-sub">Alt ${esc(f.alt_baro)} · GS ${f.ground_speed_kt ?? "?"} kt · ${esc(f.type || "ADS-B")}</div></div>
            <div class="wm-row-right"><span class="wm-sev ${esc(f.severity)}">${esc(f.kind)}</span></div>
          </div>
        `).join("")}</div>`;
      } else {
        body = `<div class="wm-item-list">${(av.satellites || []).map((s) => `
          <div class="wm-row clickable" data-fly-lat="${s.lat}" data-fly-lon="${s.lon}" data-fly-title="${esc(s.name)}" data-fly-meta="Inc ${s.inclination_deg}° · Period ${s.period_min ?? "?"} min · CelesTrak">
            <div class="wm-row-main"><div class="wm-row-title">${esc(s.name)}</div><div class="wm-row-sub">${esc(s.object_id)} · Inc ${s.inclination_deg}° · Period ${s.period_min ?? "?"}m</div></div>
            <div class="wm-row-right"><span class="wm-sev low">LEO</span></div>
          </div>
        `).join("")}</div>`;
      }
      return panelShell("aviation", "Aviation, Space & GPS Jamming", {
        count: (av.airports || []).length + (av.flights || []).length + (av.satellites || []).length,
        badge: "FAA + ADS-B + TLE",
        tabs: [
          { key: "gps", label: "GPS Jamming" },
          { key: "airports", label: `FAA (${(av.airports || []).length})` },
          { key: "flights", label: `ADS-B (${(av.flights || []).length})` },
          { key: "sats", label: `Orbital (${(av.satellites || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "ops-explorer") {
      const allOps = p.collected_ops || [];
      const tab = ui.panelTabs["ops-explorer"] || "collector";
      const collCount = allOps.filter((o) => o.run_path === "collector").length;
      const prodCount = allOps.filter((o) => o.run_path === "products").length;
      const body = `
        <input type="search" id="wm-ops-explorer-q" class="wm-layers-search" style="margin-bottom:8px" placeholder="Filter all ${allOps.length} stored operations (e.g. FRED, CoinGecko, FIRMS, WTO, OpenAQ)…" value="${esc(ui.opsExplorerQuery)}">
        <div class="wm-item-list" id="wm-ops-explorer-list">${buildOpsExplorerHtml(allOps, tab, ui.opsExplorerQuery)}</div>
      `;
      return panelShell("ops-explorer", "All Collected Operations (Raw Data)", {
        count: tab === "collector" ? collCount : tab === "products" ? prodCount : allOps.length,
        badge: "100% STORED OPS",
        tabs: [
          { key: "collector", label: `Collector (${collCount})` },
          { key: "products", label: `Analogues (${prodCount})` },
          { key: "all", label: `All (${allOps.length})` },
        ],
        activeTab: tab,
        body,
        spanFull: true,
      });
    }

    if (id === "ai") {
      const ai = p.ai || {};
      const infra = p.infrastructure || [];
      const counts = ai.status_counts || {};
      const body = `
        <div class="wm-kpi-grid">
          <div class="wm-kpi"><div class="wm-kpi-label">AI Provider</div><div class="wm-kpi-val" style="font-size:12px">${ai.ai_configured ? "READY" : "NOT SET"}</div><div class="wm-kpi-sub">${esc(ai.ai_status || "needs_ai_config")}</div></div>
          <div class="wm-kpi"><div class="wm-kpi-label">Local Analogues</div><div class="wm-kpi-val">${ai.total_analogues || 0}</div><div class="wm-kpi-sub">${counts.implemented || 0} impl · ${counts["implemented as proxy"] || 0} proxy</div></div>
        </div>
        <div class="wm-row-sub" style="margin-bottom:8px">${esc(ai.ai_detail || "")} No synthetic AI briefs are invented when unconfigured.</div>
        <div class="wm-kpi-label" style="margin-bottom:4px">Infrastructure &amp; Sanctions Snapshot Provenance</div>
        <div class="wm-item-list">
          ${infra.map((item) => `
            <div class="wm-row">
              <div class="wm-row-main">
                <div class="wm-row-title">${esc(item.label)}</div>
                <div class="wm-row-sub">${esc(item.detail || item.source)} ${item.retrieved_hkt ? `· ${esc(item.retrieved_hkt)}` : ""}</div>
              </div>
              <div class="wm-row-right"><span class="wm-sev ${item.status === "fetched" ? "normal" : "elevated"}">${esc(item.status)}</span></div>
            </div>
          `).join("")}
        </div>
      `;
      return panelShell("ai", "AI Insights & Local Analogues", {
        count: ai.total_analogues || 0,
        badge: "LOCAL ANALOGUE",
        badgeClass: "analogue",
        body,
      });
    }

    return "";
  }

  function buildOpsExplorerHtml(allOps, tab, query) {
    const q = (query || "").trim().toLowerCase();
    const rows = (allOps || []).filter((o) => {
      if (tab !== "all" && o.run_path !== tab) return false;
      if (!q) return true;
      const hay = `${o.operation_id} ${o.service} ${o.source} ${o.status} ${o.preview}`.toLowerCase();
      return hay.includes(q);
    });
    if (!rows.length) {
      return `<div class="wm-row-sub">No stored operations match "${esc(query)}".</div>`;
    }
    return rows.map((o) => {
      const sev = o.status === "fetched" || o.status === "implemented" || o.status === "implemented as proxy"
        ? "normal"
        : o.status === "fetch_failed" ? "critical" : "elevated";
      const btn = o.run_id
        ? `<button type="button" class="wm-btn" style="padding:2px 8px;font-size:10px" data-action="open-op" data-run="${esc(o.run_id)}" data-op="${esc(o.operation_id)}">Inspect JSON</button>`
        : "";
      return `<div class="wm-row">
        <div class="wm-row-main">
          <div class="wm-row-title"><strong>${esc(o.operation_id)}</strong> <span style="opacity:0.7;font-weight:400">· ${esc(o.source)}</span></div>
          <div class="wm-row-sub"><span>${esc(o.preview || o.service)}</span>${o.http ? `<span>HTTP ${esc(o.http)}</span>` : ""}${o.retrieved_hkt ? `<span>${esc(o.retrieved_hkt)}</span>` : ""}</div>
        </div>
        <div class="wm-row-right" style="display:flex;align-items:center;gap:6px">
          <span class="wm-sev ${sev}">${esc(o.status)}</span>
          ${btn}
        </div>
      </div>`;
    }).join("");
  }

  function renderOpsExplorerRows() {
    const list = document.getElementById("wm-ops-explorer-list");
    if (!list || !ui.data || !ui.data.panels) return;
    const allOps = ui.data.panels.collected_ops || [];
    const tab = ui.panelTabs["ops-explorer"] || "collector";
    list.innerHTML = buildOpsExplorerHtml(allOps, tab, ui.opsExplorerQuery);
  }

  function syncFocusBackdrop() {
    const backdrop = document.getElementById("wm-focus-backdrop");
    if (backdrop) backdrop.hidden = !ui.focusedPanel;
  }

  function syncGridColsUI() {
    const grid = document.getElementById("wm-panel-grid");
    if (grid) {
      grid.classList.remove("cols-1", "cols-2", "cols-3");
      if (ui.gridCols !== "auto") grid.classList.add(`cols-${ui.gridCols}`);
    }
    document.querySelectorAll("[data-grid-cols]").forEach((btn) => {
      btn.classList.toggle("is-on", btn.dataset.gridCols === ui.gridCols);
    });
  }

  function renderPanelsOnly() {
    const grid = document.getElementById("wm-panel-grid");
    if (!grid || !ui.data) return;
    if (ui.focusedPanel && !ui.enabledPanels.has(ui.focusedPanel)) {
      ui.focusedPanel = null;
    }
    const html = getOrderedDefs()
      .filter((def) => ui.enabledPanels.has(def.id))
      .map((def) => renderPanel(def.id, ui.data))
      .join("");
    grid.innerHTML = html || `<div class="wm-panel"><div class="wm-panel-body">No panels enabled. Click <strong>+ Panels</strong> to add modules.</div></div>`;
    syncGridColsUI();
    syncFocusBackdrop();
  }

  function toggleCollapse(panelId) {
    if (!panelId) return;
    if (ui.collapsedPanels.has(panelId)) ui.collapsedPanels.delete(panelId);
    else ui.collapsedPanels.add(panelId);
    persistPanelState();
    renderPanelsOnly();
  }

  function toggleSpan(panelId) {
    if (!panelId) return;
    const isCurrentlyWide = ui.panelSpans[panelId] === 2;
    if (isCurrentlyWide) ui.panelSpans[panelId] = 1;
    else ui.panelSpans[panelId] = 2;
    persistPanelState();
    renderPanelsOnly();
  }

  function setPanelFocus(panelId) {
    ui.focusedPanel = panelId && ui.focusedPanel !== panelId ? panelId : null;
    renderPanelsOnly();
  }

  function closePanel(panelId) {
    if (!panelId) return;
    if (ui.focusedPanel === panelId) ui.focusedPanel = null;
    ui.enabledPanels.delete(panelId);
    renderPanelsOnly();
    renderPanelsDrawer();
  }

  function setGridCols(mode) {
    if (!["auto", "1", "2", "3"].includes(mode)) return;
    ui.gridCols = mode;
    persistPanelState();
    syncGridColsUI();
  }

  function expandAllPanels() {
    ui.collapsedPanels.clear();
    persistPanelState();
    renderPanelsOnly();
  }

  function collapseAllPanels() {
    ui.focusedPanel = null;
    ui.enabledPanels.forEach((id) => ui.collapsedPanels.add(id));
    persistPanelState();
    renderPanelsOnly();
  }

  function resetLayout() {
    ui.panelOrder = [];
    ui.panelHeights = {};
    ui.panelSpans = {};
    ui.collapsedPanels.clear();
    ui.gridCols = "auto";
    ui.focusedPanel = null;
    ui.mapWidthPct = 54;
    document.documentElement.style.setProperty("--map-col-w", "54%");
    try {
      localStorage.removeItem("wm-panel-order");
      localStorage.removeItem("wm-panel-heights");
      localStorage.removeItem("wm-panel-spans");
      localStorage.removeItem("wm-panel-collapsed");
      localStorage.removeItem("wm-grid-cols");
      localStorage.removeItem("wm-map-col-w");
    } catch (_) {}
    if (ui.mapLayout !== "split") setMapLayout("split");
    applyPreset(ui.preset || "main");
    window.WMMap.resize();
  }

  function reorderPanel(sourceId, targetId, insertAfter) {
    if (!sourceId || !targetId || sourceId === targetId) return;
    const order = getOrderedDefs().map((d) => d.id);
    const fromIdx = order.indexOf(sourceId);
    if (fromIdx === -1) return;
    order.splice(fromIdx, 1);
    let toIdx = order.indexOf(targetId);
    if (toIdx === -1) return;
    if (insertAfter) toIdx += 1;
    order.splice(toIdx, 0, sourceId);
    ui.panelOrder = order;
    persistPanelState();
    renderPanelsOnly();
  }

  function bindPanelInteractions() {
    const grid = document.getElementById("wm-panel-grid");
    if (!grid || grid.dataset.bound === "1") return;
    grid.dataset.bound = "1";

    // Double-click panel header (outside buttons) to collapse/expand
    grid.addEventListener("dblclick", (e) => {
      const rowHandle = e.target.closest("[data-resize-row]");
      if (rowHandle) {
        const pid = rowHandle.dataset.resizeRow;
        delete ui.panelHeights[pid];
        persistPanelState();
        renderPanelsOnly();
        return;
      }
      const colHandle = e.target.closest("[data-resize-col]");
      if (colHandle) {
        const pid = colHandle.dataset.resizeCol;
        delete ui.panelSpans[pid];
        persistPanelState();
        renderPanelsOnly();
        return;
      }
      const head = e.target.closest(".wm-panel-head");
      if (head && !e.target.closest("button")) {
        const pid = head.dataset.dragPanel;
        if (pid && ui.focusedPanel !== pid) toggleCollapse(pid);
      }
    });

    // HTML5 Drag-and-Drop panel reordering
    let dragId = null;
    const clearDropMarks = () => {
      grid.querySelectorAll(".wm-panel.drop-before, .wm-panel.drop-after, .wm-panel.is-dragging").forEach((el) => {
        el.classList.remove("drop-before", "drop-after", "is-dragging");
      });
    };

    grid.addEventListener("dragstart", (e) => {
      const head = e.target.closest(".wm-panel-head[data-drag-panel]");
      if (!head || e.target.closest("button")) {
        e.preventDefault();
        return;
      }
      dragId = head.dataset.dragPanel;
      const panel = head.closest(".wm-panel");
      if (panel) panel.classList.add("is-dragging");
      if (e.dataTransfer) {
        e.dataTransfer.effectAllowed = "move";
        try {
          e.dataTransfer.setData("text/plain", dragId);
        } catch (_) {}
      }
    });

    grid.addEventListener("dragover", (e) => {
      if (!dragId) return;
      const targetPanel = e.target.closest(".wm-panel[data-panel-id]");
      if (!targetPanel || targetPanel.dataset.panelId === dragId) return;
      e.preventDefault();
      if (e.dataTransfer) e.dataTransfer.dropEffect = "move";
      grid.querySelectorAll(".wm-panel.drop-before, .wm-panel.drop-after").forEach((el) => {
        if (el !== targetPanel) el.classList.remove("drop-before", "drop-after");
      });
      const rect = targetPanel.getBoundingClientRect();
      const after = (e.clientY - rect.top) > rect.height * 0.55 || (e.clientX - rect.left) > rect.width * 0.65;
      targetPanel.classList.toggle("drop-after", after);
      targetPanel.classList.toggle("drop-before", !after);
    });

    grid.addEventListener("drop", (e) => {
      if (!dragId) return;
      const targetPanel = e.target.closest(".wm-panel[data-panel-id]");
      const src = dragId;
      dragId = null;
      if (!targetPanel || targetPanel.dataset.panelId === src) {
        clearDropMarks();
        return;
      }
      e.preventDefault();
      const after = targetPanel.classList.contains("drop-after");
      clearDropMarks();
      reorderPanel(src, targetPanel.dataset.panelId, after);
    });

    grid.addEventListener("dragend", () => {
      dragId = null;
      clearDropMarks();
    });

    // Pointer-based bottom height resize & right width (col-span) resize
    grid.addEventListener("pointerdown", (e) => {
      const rowHandle = e.target.closest("[data-resize-row]");
      if (rowHandle) {
        e.preventDefault();
        const pid = rowHandle.dataset.resizeRow;
        const panel = rowHandle.closest(".wm-panel");
        const bodyEl = panel && panel.querySelector(".wm-panel-body");
        if (!panel || !bodyEl) return;
        const startY = e.clientY;
        const startH = bodyEl.getBoundingClientRect().height;
        panel.classList.add("is-resizing", "has-custom-height");
        document.body.style.cursor = "ns-resize";

        const onMove = (ev) => {
          const nextH = Math.max(140, Math.min(900, Math.round(startH + (ev.clientY - startY))));
          bodyEl.style.height = `${nextH}px`;
          ui.panelHeights[pid] = nextH;
        };
        const onUp = () => {
          window.removeEventListener("pointermove", onMove);
          window.removeEventListener("pointerup", onUp);
          window.removeEventListener("pointercancel", onUp);
          panel.classList.remove("is-resizing");
          document.body.style.cursor = "";
          persistPanelState();
        };
        window.addEventListener("pointermove", onMove);
        window.addEventListener("pointerup", onUp);
        window.addEventListener("pointercancel", onUp);
        return;
      }

      const colHandle = e.target.closest("[data-resize-col]");
      if (colHandle) {
        e.preventDefault();
        const pid = colHandle.dataset.resizeCol;
        const panel = colHandle.closest(".wm-panel");
        if (!panel) return;
        const startX = e.clientX;
        const wasWide = panel.classList.contains("col-span-2") || panel.classList.contains("span-full");
        let nextWide = wasWide;
        panel.classList.add("is-resizing-col");
        document.body.style.cursor = "ew-resize";

        const onMove = (ev) => {
          const dx = ev.clientX - startX;
          if (!wasWide && dx >= 65) nextWide = true;
          else if (wasWide && dx <= -65) nextWide = false;
          panel.classList.toggle("col-span-2", nextWide);
          if (!nextWide) panel.classList.remove("span-full");
        };
        const onUp = () => {
          window.removeEventListener("pointermove", onMove);
          window.removeEventListener("pointerup", onUp);
          window.removeEventListener("pointercancel", onUp);
          panel.classList.remove("is-resizing-col");
          document.body.style.cursor = "";
          if (nextWide !== wasWide) {
            ui.panelSpans[pid] = nextWide ? 2 : 1;
            persistPanelState();
            renderPanelsOnly();
          }
        };
        window.addEventListener("pointermove", onMove);
        window.addEventListener("pointerup", onUp);
        window.addEventListener("pointercancel", onUp);
      }
    });

    // Keyboard resize support on resize separators (accessibility parity with worldmonitor.app)
    grid.addEventListener("keydown", (e) => {
      const rowHandle = e.target.closest("[data-resize-row]");
      if (rowHandle) {
        const pid = rowHandle.dataset.resizeRow;
        const panel = rowHandle.closest(".wm-panel");
        const bodyEl = panel && panel.querySelector(".wm-panel-body");
        if (!bodyEl) return;
        const cur = Number(ui.panelHeights[pid]) || Math.round(bodyEl.getBoundingClientRect().height) || 320;
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault();
          const nextH = Math.max(140, Math.min(900, cur + (e.key === "ArrowDown" ? 40 : -40)));
          ui.panelHeights[pid] = nextH;
          persistPanelState();
          renderPanelsOnly();
        } else if (e.key === "Home" || e.key === "0") {
          e.preventDefault();
          delete ui.panelHeights[pid];
          persistPanelState();
          renderPanelsOnly();
        }
        return;
      }
      const colHandle = e.target.closest("[data-resize-col]");
      if (colHandle) {
        const pid = colHandle.dataset.resizeCol;
        if (e.key === "ArrowRight") {
          e.preventDefault();
          ui.panelSpans[pid] = 2;
          persistPanelState();
          renderPanelsOnly();
        } else if (e.key === "ArrowLeft") {
          e.preventDefault();
          ui.panelSpans[pid] = 1;
          persistPanelState();
          renderPanelsOnly();
        }
      }
    });
  }

  function bindSplitter() {
    const splitter = document.getElementById("wm-splitter");
    const ws = document.getElementById("wm-workspace");
    if (!splitter || !ws) return;
    let dragging = false;
    splitter.addEventListener("mousedown", (e) => {
      e.preventDefault();
      dragging = true;
      splitter.classList.add("dragging");
      document.body.style.cursor = "col-resize";
    });
    window.addEventListener("mousemove", (e) => {
      if (!dragging) return;
      const pct = Math.max(28, Math.min(72, (e.clientX / window.innerWidth) * 100));
      ui.mapWidthPct = pct;
      document.documentElement.style.setProperty("--map-col-w", `${pct.toFixed(1)}%`);
      window.WMMap.resize();
    });
    window.addEventListener("mouseup", () => {
      if (!dragging) return;
      dragging = false;
      splitter.classList.remove("dragging");
      document.body.style.cursor = "";
      localStorage.setItem("wm-map-col-w", String(Math.round(ui.mapWidthPct)));
      window.WMMap.resize();
    });
  }

  function setMapLayout(layout) {
    ui.mapLayout = layout;
    const ws = document.getElementById("wm-workspace");
    if (!ws) return;
    ws.classList.toggle("map-collapsed", layout === "collapsed");
    ws.classList.toggle("map-expanded", layout === "expanded");
    const showBtn = document.getElementById("show-map-btn");
    if (showBtn) showBtn.hidden = layout !== "collapsed";
    setTimeout(() => window.WMMap.resize(), 60);
  }

  function mount(container, data, theme) {
    ui.data = data;
    document.documentElement.style.setProperty("--map-col-w", `${ui.mapWidthPct}%`);
    const curMode = window.WMMap.getMode();
    const curRange = window.WMMap.getRange();

    container.innerHTML = `
      <div class="wm-workspace ${ui.mapLayout === "collapsed" ? "map-collapsed" : ui.mapLayout === "expanded" ? "map-expanded" : ""}" id="wm-workspace">
        <section class="wm-map-pane" aria-label="Global Situation Map">
          <div class="wm-map-bar">
            <span class="wm-map-bar-title">GLOBAL SITUATION</span>
            <span class="wm-map-bar-clock" id="map-snapshot-clock">${esc(data.snapshot_retrieved_hkt || data.generated_at_hkt || "")}</span>
            <div class="wm-map-bar-actions">
              <div class="wm-seg" role="group" aria-label="Map dimension">
                <button type="button" class="wm-seg-btn ${curMode === "2d" ? "is-on" : ""}" data-map-mode="2d">2D</button>
                <button type="button" class="wm-seg-btn ${curMode === "3d" ? "is-on" : ""}" data-map-mode="3d">3D</button>
              </div>
              <button type="button" class="wm-panel-mini-btn" data-action="toggle-map-expand" title="Expand or split map">⛶</button>
              <button type="button" class="wm-panel-mini-btn" data-action="hide-map" title="Hide map for full panel grid">✕</button>
            </div>
          </div>

          <div class="wm-map-stage">
            <div id="maplibre-canvas"></div>
            <div id="globe-canvas" hidden></div>
            <div id="svg-fallback-map" hidden></div>

            <div class="wm-map-ranges" role="group" aria-label="Time window relative to snapshot">
              ${["1h", "6h", "24h", "48h", "7d", "all"].map((rk) =>
                `<button type="button" class="wm-range-btn ${curRange === rk ? "is-on" : ""}" data-map-range="${rk}">${rk === "all" ? "All" : rk}</button>`
              ).join("")}
            </div>

            <div class="wm-map-zoom">
              <button type="button" class="wm-zoom-btn" data-action="zoom-in" aria-label="Zoom in">+</button>
              <button type="button" class="wm-zoom-btn" data-action="zoom-out" aria-label="Zoom out">−</button>
              <button type="button" class="wm-zoom-btn" data-action="zoom-home" aria-label="Reset global view">⌂</button>
            </div>

            <div class="wm-layers-box ${ui.layersCollapsed ? "collapsed" : ""}" id="wm-layers-box">
              <div class="wm-layers-head" data-action="toggle-layers-box">
                <span>LAYERS</span>
                <span id="wm-layers-caret">${ui.layersCollapsed ? "▸" : "▾"}</span>
              </div>
              <div class="wm-layers-body">
                <input type="search" id="wm-layers-search" class="wm-layers-search" placeholder="Search layers…" value="${esc(ui.layerSearch)}">
                <div class="wm-layers-list" id="wm-layers-list"></div>
              </div>
            </div>

            <div class="wm-map-popup" id="wm-map-popup" hidden></div>
          </div>

          <div class="wm-map-footer">
            <div class="wm-legend">
              <span>LEGEND</span>
              <span class="wm-legend-item"><span class="wm-dot" style="background:var(--red)"></span>Critical / L4</span>
              <span class="wm-legend-item"><span class="wm-dot" style="background:var(--orange)"></span>High / L3</span>
              <span class="wm-legend-item"><span class="wm-dot" style="background:var(--amber)"></span>Elevated</span>
              <span class="wm-legend-item"><span class="wm-dot" style="background:var(--cyan)"></span>Chokepoint</span>
              <span class="wm-legend-item"><span class="wm-dot" style="background:var(--green)"></span>Normal</span>
            </div>
            <div>
              <span class="wm-renderer-tag" id="map-renderer-tag">WEBGL</span>
              <span style="margin-left:6px">© OpenFreeMap · © OSM · Local Snapshots Only</span>
            </div>
          </div>
        </section>

        <div class="wm-splitter" id="wm-splitter" title="Drag to resize map width"></div>

        <section class="wm-panels-pane" aria-label="Intelligence Panels">
          <div class="wm-panels-toolbar" role="toolbar" aria-label="Panel layout controls">
            <div class="wm-panels-toolbar-group">
              <button type="button" class="wm-btn" id="show-map-btn" data-action="show-map" ${ui.mapLayout === "collapsed" ? "" : "hidden"}>Show Map</button>
              <span class="wm-panels-toolbar-label">Grid</span>
              <div class="wm-seg" role="group" aria-label="Panel columns">
                <button type="button" class="wm-seg-btn ${ui.gridCols === "auto" ? "is-on" : ""}" data-grid-cols="auto" title="Auto-fit columns">Auto</button>
                <button type="button" class="wm-seg-btn ${ui.gridCols === "1" ? "is-on" : ""}" data-grid-cols="1" title="1 column">1</button>
                <button type="button" class="wm-seg-btn ${ui.gridCols === "2" ? "is-on" : ""}" data-grid-cols="2" title="2 columns">2</button>
                <button type="button" class="wm-seg-btn ${ui.gridCols === "3" ? "is-on" : ""}" data-grid-cols="3" title="3 columns">3</button>
              </div>
            </div>
            <div class="wm-panels-toolbar-group">
              <button type="button" class="wm-panel-mini-btn" data-action="expand-all-panels" title="Expand all panels">Expand All</button>
              <button type="button" class="wm-panel-mini-btn" data-action="collapse-all-panels" title="Collapse all panels">Collapse All</button>
              <button type="button" class="wm-panel-mini-btn" data-action="reset-layout" title="Reset panel order, sizes, and map split">Reset Layout</button>
            </div>
          </div>
          <div class="wm-panel-grid" id="wm-panel-grid"></div>
        </section>
      </div>
      <div id="wm-focus-backdrop" class="wm-focus-backdrop" data-action="unfocus-panel" hidden></div>
    `;

    renderLayerDrawerRows();
    renderPanelsOnly();
    renderPanelsDrawer();
    bindSplitter();
    bindPanelInteractions();
    window.WMMap.mount(data, { onSelect: showPopup, theme });
  }

  function updateData(data) {
    ui.data = data;
    const clock = document.getElementById("map-snapshot-clock");
    if (clock) clock.textContent = data.snapshot_retrieved_hkt || data.generated_at_hkt || "";
    renderLayerDrawerRows();
    renderPanelsOnly();
    window.WMMap.updateData(data);
  }

  function searchAll(query, opsList) {
    const q = query.trim().toLowerCase();
    const results = [];
    const data = ui.data;
    if (data && data.panels) {
      const p = data.panels;
      (p.advisories || []).forEach((a) => {
        if (!q || a.country.toLowerCase().includes(q) || a.level_label.toLowerCase().includes(q)) {
          results.push({
            kind: "COUNTRY",
            title: `${a.country} — Level ${a.level} (${a.level_label})`,
            meta: a.source,
            lat: a.lat,
            lon: a.lon,
            url: a.url,
          });
        }
      });
      (p.chokepoints || []).forEach((c) => {
        if (!q || c.name.toLowerCase().includes(q)) {
          results.push({
            kind: "CHOKEPOINT",
            title: c.name,
            meta: `${(c.vessel_count_total || 0).toLocaleString()} vessels/yr · IMF PortWatch`,
            lat: c.lat,
            lon: c.lon,
          });
        }
      });
      (p.earthquakes || []).forEach((e) => {
        if (!q || e.place.toLowerCase().includes(q)) {
          results.push({
            kind: "SEISMIC",
            title: `M${e.mag} — ${e.place}`,
            meta: `${e.time_hkt || e.time} · USGS`,
            lat: e.lat,
            lon: e.lon,
            url: e.url,
          });
        }
      });
      (p.news || []).forEach((n) => {
        if (!q || n.title.toLowerCase().includes(q) || (n.source || "").toLowerCase().includes(q)) {
          results.push({ kind: "NEWS", title: n.title, meta: `${n.source} · ${n.published_hkt || ""}`, url: n.url });
        }
      });
      ((p.cyber && p.cyber.kev) || []).forEach((k) => {
        if (!q || k.cve.toLowerCase().includes(q) || k.vendor.toLowerCase().includes(q) || k.product.toLowerCase().includes(q)) {
          results.push({ kind: "CVE", title: `${k.cve} — ${k.vendor} ${k.product}`, meta: `${k.name} · CISA KEV` });
        }
      });
      ((p.predictions && p.predictions.polymarket) || []).forEach((m) => {
        if (!q || m.question.toLowerCase().includes(q)) {
          results.push({ kind: "MARKET", title: `${m.question} (${m.yes_pct}% Yes)`, meta: `Vol ${fmtUsd(m.volume_usd)} · Polymarket`, url: m.url });
        }
      });
      ((p.corporate && p.corporate.earnings) || []).forEach((e) => {
        if (q && (e.symbol.toLowerCase().includes(q) || (e.date || "").includes(q))) {
          results.push({ kind: "EARNINGS", title: `${e.symbol} (${e.date})`, meta: `EPS est ${e.eps_est != null ? "$" + e.eps_est : "—"} · Rev ${e.rev_est != null ? fmtUsd(e.rev_est) : "—"} · Finnhub` });
        }
      });
      ((p.corporate && p.corporate.insiders) || []).forEach((r) => {
        const hay = `${r.reporter} ${r.issuer}`.toLowerCase();
        if (q && hay.includes(q)) {
          results.push({ kind: "FORM 4", title: `${r.reporter || r.issuer}${r.issuer && r.reporter ? " → " + r.issuer : ""}`, meta: `Filed ${r.filed} · SEC Form 4`, url: r.url });
        }
      });
      ((p.corporate && p.corporate.filings_8k) || []).forEach((f) => {
        const hay = `${f.company} ${(f.items || []).join(" ")}`.toLowerCase();
        if (q && hay.includes(q)) {
          results.push({ kind: "SEC 8-K", title: f.company, meta: `${(f.items || []).slice(0, 2).join(" · ") || "Filed " + f.filed}`, url: f.url });
        }
      });
      ((p.markets && p.markets.cot && p.markets.cot.contracts) || []).forEach((c) => {
        if (q && (c.label.toLowerCase().includes(q) || c.market.toLowerCase().includes(q))) {
          results.push({ kind: "CFTC COT", title: `${c.label} (${c.spec_net >= 0 ? "+" : ""}${c.spec_net.toLocaleString()} spec net)`, meta: `OI ${c.open_interest.toLocaleString()} · ${c.report_date} · CFTC` });
        }
      });
      ((p.cyber && p.cyber.hacking && p.cyber.hacking.ransomware) || []).forEach((r) => {
        const hay = `${r.victim} ${r.group} ${r.country} ${r.sector}`.toLowerCase();
        if (q && hay.includes(q)) {
          results.push({ kind: "RANSOM", title: `${r.victim} (${r.group})`, meta: `${r.country || ""} ${r.sector || ""} · ${r.discovered_hkt || ""} · ransomware.live`, url: r.url });
        }
      });
      ((p.cyber && p.cyber.hacking && p.cyber.hacking.botnet_c2) || []).forEach((c) => {
        const hay = `${c.ip} ${c.malware} ${c.country} ${c.as_name}`.toLowerCase();
        if (q && hay.includes(q)) {
          results.push({ kind: "C2", title: `${c.ip}${c.port ? ":" + c.port : ""} — ${c.malware}`, meta: `${c.status} · ${c.country} ${c.as_name} · abuse.ch Feodo` });
        }
      });
    }
    if (q && Array.isArray(opsList)) {
      opsList.forEach((op) => {
        const hay = `${op.operation_id} ${op.service || ""} ${op.alternative_name || ""}`.toLowerCase();
        if (hay.includes(q)) {
          const st = op.run_path === "products" && op.products_status ? op.products_status : op.collector_status;
          results.push({
            kind: "OP",
            title: op.operation_id,
            meta: `${op.service} · ${st}${op.latest_run_id ? " · click to view stored JSON" : ""}`,
            opId: op.operation_id,
            runId: op.latest_run_id || "",
          });
        }
      });
    }
    return results.slice(0, 40);
  }

  return {
    mount,
    updateData,
    applyPreset,
    togglePanel,
    toggleCollapse,
    toggleSpan,
    setPanelFocus,
    closePanel,
    setGridCols,
    expandAllPanels,
    collapseAllPanels,
    resetLayout,
    reorderPanel,
    renderPanelsOnly,
    renderLayerDrawerRows,
    renderOpsExplorerRows,
    renderPanelsDrawer,
    showPopup,
    hidePopup,
    setMapLayout,
    searchAll,
    getUi: () => ui,
  };
})();

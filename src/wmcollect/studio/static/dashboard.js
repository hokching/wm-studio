/* Modular World Monitor-style War-Room Dashboard panels, presets, search, and layout. */

window.WMDashboard = (function () {
  const PANEL_DEFS = [
    { id: "news", title: "World News, Tech & Health Feed", defaultOn: true, presets: ["main", "all"] },
    { id: "advisories", title: "Country Risk & Advisories", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "markets", title: "Markets, Equities, Crypto & Yield", defaultOn: true, presets: ["main", "markets", "all"] },
    { id: "chokepoints", title: "Supply Chain, Trade & Sanctions", defaultOn: true, presets: ["main", "maritime", "markets", "all"] },
    { id: "predictions", title: "Prediction Markets", defaultOn: true, presets: ["main", "markets", "all"] },
    { id: "cyber", title: "Cyber, Cloudflare Radar & Cloud", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "china", title: "China Corridors & Signals", defaultOn: true, presets: ["main", "maritime", "all"] },
    { id: "hazards", title: "Seismic, Fires, Air Quality & Cams", defaultOn: true, presets: ["main", "threats", "all"] },
    { id: "macro", title: "Macro, FRED, Energy & Food", defaultOn: true, presets: ["main", "markets", "all"] },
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

  const ui = {
    preset: "main",
    enabledPanels: new Set(PANEL_DEFS.filter((p) => p.defaultOn).map((p) => p.id)),
    collapsedPanels: new Set(),
    panelTabs: {
      news: "all",
      advisories: "all",
      markets: "rates",
      chokepoints: "chokepoints",
      predictions: "polymarket",
      cyber: "kev",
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
    const collapsed = ui.collapsedPanels.has(id);
    const tabsHtml = tabs
      ? `<div class="wm-panel-tabs">${tabs.map((t) =>
          `<button type="button" class="wm-ptab ${activeTab === t.key ? "is-on" : ""}" data-panel-tab="${esc(id)}" data-tab-key="${esc(t.key)}">${esc(t.label)}</button>`
        ).join("")}</div>`
      : "";
    return `<section class="wm-panel ${spanFull ? "span-full" : ""} ${collapsed ? "collapsed" : ""}" data-panel-id="${esc(id)}">
      <div class="wm-panel-head">
        <div class="wm-panel-title-wrap">
          <h2 class="wm-panel-title">${esc(title)}</h2>
          ${count !== "" ? `<span class="wm-count">${esc(count)}</span>` : ""}
          ${badge ? `<span class="wm-fresh ${badgeClass}">${esc(badge)}</span>` : ""}
        </div>
        <div class="wm-panel-actions">
          <button type="button" class="wm-panel-mini-btn" data-action="collapse-panel" data-panel-id="${esc(id)}" title="Collapse or expand">${collapsed ? "▸" : "▾"}</button>
        </div>
      </div>
      ${tabsHtml}
      <div class="wm-panel-body">${body}</div>
    </section>`;
  }

  function renderPanel(id, data) {
    const p = data.panels || {};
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
      return panelShell("markets", "Markets, Equities, Crypto & Yield", {
        count: (m.perps || []).length + (m.ref_rates || []).length + cg.length + eq.length,
        badge: tab === "equities" ? "FINNHUB" : tab === "crypto" ? "CG + HL" : "TREASURY",
        tabs: [
          { key: "rates", label: "Rates & Debt" },
          { key: "equities", label: `Equities (${eq.length})` },
          { key: "crypto", label: `Crypto (${cg.length + (m.perps || []).length})` },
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
      const preds = p.predictions || { polymarket: [], metaculus: [] };
      const tab = ui.panelTabs.predictions || "polymarket";
      let body = "";
      if (tab === "polymarket") {
        body = `<div class="wm-item-list">${(preds.polymarket || []).slice(0, 25).map((m) => `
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
        `).join("")}</div>`;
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
        badge: tab === "polymarket" ? "POLYMARKET" : "METACULUS",
        tabs: [
          { key: "polymarket", label: `Polymarket (${(preds.polymarket || []).length})` },
          { key: "metaculus", label: `Metaculus (${(preds.metaculus || []).length})` },
        ],
        activeTab: tab,
        body,
      });
    }

    if (id === "cyber") {
      const cyber = p.cyber || { kev: [], meta: {}, services: [], radar_outages: [] };
      const radar = cyber.radar_outages || [];
      const tab = ui.panelTabs.cyber || "kev";
      let body = "";
      if (tab === "kev") {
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
      return panelShell("cyber", "Cyber, Cloudflare Radar & Cloud", {
        count: tab === "kev" ? (cyber.kev || []).length : tab === "radar" ? radar.length : (cyber.services || []).length,
        badge: tab === "radar" ? "CF RADAR" : "CISA + STATUS",
        tabs: [
          { key: "kev", label: `CISA KEV (${(cyber.kev || []).length})` },
          { key: "radar", label: `Radar Outages (${radar.length})` },
          { key: "status", label: `Cloud Status (${(cyber.services || []).length})` },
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
      const fao = mac.fao_latest;
      const tab = ui.panelTabs.macro || (fred.length || energy.length ? "energy" : "food");
      let body = "";
      if (tab === "energy") {
        body = `
          <div class="wm-kpi-grid">
            ${customs ? `<div class="wm-kpi"><div class="wm-kpi-label">US Customs Duties (Mo)</div><div class="wm-kpi-val">${fmtUsd(customs.month_usd)}</div><div class="wm-kpi-sub">FYTD ${fmtUsd(customs.fytd_usd)} (${esc(customs.date)})</div></div>` : ""}
            ${co2 ? `<div class="wm-kpi"><div class="wm-kpi-label">Mauna Loa CO₂</div><div class="wm-kpi-val">${co2.ppm != null ? co2.ppm.toFixed(1) + " ppm" : "—"}</div><div class="wm-kpi-sub">${esc(co2.date)} · NOAA GML</div></div>` : ""}
          </div>
          ${energy.length ? `<div class="wm-kpi-label" style="margin:6px 0 4px">Energy Prices &amp; Storage (EIA / AGSI+)</div>
          <table class="wm-table">
            <thead><tr><th>Series</th><th>Period</th><th class="num">Value</th></tr></thead>
            <tbody>
              ${energy.map((e) => `<tr><td><strong>${esc(e.series)}</strong> ${esc(e.label)}</td><td>${esc(e.period)}</td><td class="num">${esc(e.value)} ${esc(e.units)}</td></tr>`).join("")}
            </tbody>
          </table>` : ""}
          ${fred.length ? `<div class="wm-kpi-label" style="margin:8px 0 4px">FRED &amp; US Macro Indicators</div>
          <table class="wm-table">
            <thead><tr><th>Series</th><th>Date</th><th class="num">Value</th></tr></thead>
            <tbody>
              ${fred.map((f) => `<tr><td><strong>${esc(f.series)}</strong> ${esc(f.name)}</td><td>${esc(f.date)}</td><td class="num">${esc(f.value)} ${esc(f.unit)}</td></tr>`).join("")}
            </tbody>
          </table>` : ""}
          ${!energy.length && !fred.length && !customs && !co2 ? `<div class="wm-row-sub">No FRED/EIA snapshots in this run. Switch to Food &amp; Big Mac tab or a keyed live run.</div>` : ""}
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
      return panelShell("macro", "Macro, FRED, Energy & Food", {
        count: fred.length + energy.length + (mac.bigmac_top || []).length + (mac.bigmac_bottom || []).length,
        badge: tab === "energy" ? "FRED + EIA + TREASURY" : "FAO + ECONOMIST",
        tabs: [
          { key: "energy", label: `Energy & FRED (${energy.length + fred.length})` },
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
    return rows.slice(0, 120).map((o) => {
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
    }).join("") + (rows.length > 120 ? `<div class="wm-row-sub" style="padding-top:6px">Showing 120 of ${rows.length} matching operations — type in the box above to narrow down.</div>` : "");
  }

  function renderOpsExplorerRows() {
    const list = document.getElementById("wm-ops-explorer-list");
    if (!list || !ui.data || !ui.data.panels) return;
    const allOps = ui.data.panels.collected_ops || [];
    const tab = ui.panelTabs["ops-explorer"] || "collector";
    list.innerHTML = buildOpsExplorerHtml(allOps, tab, ui.opsExplorerQuery);
  }

  function renderPanelsOnly() {
    const grid = document.getElementById("wm-panel-grid");
    if (!grid || !ui.data) return;
    const html = PANEL_DEFS
      .filter((def) => ui.enabledPanels.has(def.id))
      .map((def) => renderPanel(def.id, ui.data))
      .join("");
    grid.innerHTML = html || `<div class="wm-panel"><div class="wm-panel-body">No panels enabled. Click <strong>+ Panels</strong> to add modules.</div></div>`;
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
    const showBar = document.getElementById("show-map-bar");
    if (showBar) showBar.hidden = layout !== "collapsed";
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
          <div id="show-map-bar" style="margin-bottom:8px" ${ui.mapLayout === "collapsed" ? "" : "hidden"}><button type="button" class="wm-btn" data-action="show-map">Show Global Map</button></div>
          <div class="wm-panel-grid" id="wm-panel-grid"></div>
        </section>
      </div>
    `;

    renderLayerDrawerRows();
    renderPanelsOnly();
    renderPanelsDrawer();
    bindSplitter();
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

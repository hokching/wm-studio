/* Interactive 2D MapLibre GL + 3D Globe (globe.gl) + SVG tactical fallback for WM Studio. */

window.WMMap = (function () {
  const LAYER_DEFS = [
    { key: "advisories", label: "Country Advisories", color: "#ff4444", defaultOn: true },
    { key: "chokepoints", label: "Maritime Chokepoints", color: "#22d3ee", defaultOn: true },
    { key: "earthquakes", label: "Earthquakes (M4.5+)", color: "#ff8800", defaultOn: true },
    { key: "naturalEvents", label: "Natural Events / GDACS", color: "#ffaa00", defaultOn: true },
    { key: "fires", label: "Wildfires / FIRMS", color: "#f97316", defaultOn: false },
    { key: "airQuality", label: "Air Quality (OpenAQ)", color: "#c084fc", defaultOn: false },
    { key: "militaryFlights", label: "Military / ADS-B Flights", color: "#38bdf8", defaultOn: false },
    { key: "airports", label: "FAA Airport Delays", color: "#f59e0b", defaultOn: false },
    { key: "cables", label: "NAVAREA IV / Cables", color: "#3b82f6", defaultOn: false },
    { key: "radiation", label: "Radiation Watch", color: "#a3e635", defaultOn: false },
    { key: "satellites", label: "Orbital Stations", color: "#e8eaed", defaultOn: false },
    { key: "climate", label: "Climate ERA5", color: "#2dd4bf", defaultOn: false },
  ];

  const REGIONS = {
    global: { lat: 20, lon: 20, zoom: 1.55, alt: 2.2 },
    asia: { lat: 24, lon: 112, zoom: 3.2, alt: 1.25 },
    china: { lat: 25.5, lon: 119.5, zoom: 4.3, alt: 0.9 },
    mideast: { lat: 26.5, lon: 48.0, zoom: 4.1, alt: 0.95 },
    europe: { lat: 50.0, lon: 16.0, zoom: 3.7, alt: 1.05 },
    americas: { lat: 23.0, lon: -88.0, zoom: 2.7, alt: 1.45 },
    africa: { lat: 8.0, lon: 26.0, zoom: 3.1, alt: 1.3 },
  };

  const RANGE_HOURS = {
    "1h": 1,
    "6h": 6,
    "24h": 24,
    "48h": 48,
    "7d": 168,
    "all": null,
  };

  const SEV_COLORS = {
    critical: "#ff4444",
    high: "#ff8800",
    elevated: "#ffaa00",
    normal: "#44ff88",
    low: "#3b82f6",
  };

  let state = {
    mode: "2d", // "2d" | "3d"
    range: "all",
    region: "global",
    theme: "dark",
    enabledLayers: new Set(LAYER_DEFS.filter((d) => d.defaultOn).map((d) => d.key)),
    data: null,
    map: null,
    mapReady: false,
    globe: null,
    rendererLabel: "INITIALIZING",
    onSelect: null,
    svgFallback: false,
  };

  function getLayerDefs() {
    return LAYER_DEFS;
  }

  function isLayerOn(key) {
    return state.enabledLayers.has(key);
  }

  function setLayer(key, on) {
    if (on) state.enabledLayers.add(key);
    else state.enabledLayers.delete(key);
    syncDataToView();
  }

  function setLayers(keys) {
    state.enabledLayers = new Set(keys);
    syncDataToView();
  }

  function setRange(rangeKey) {
    state.range = rangeKey;
    syncDataToView();
  }

  function setTheme(theme) {
    state.theme = theme;
    if (state.map && state.mapReady) {
      const styleUrl = theme === "light"
        ? "https://tiles.openfreemap.org/styles/positron"
        : "https://tiles.openfreemap.org/styles/dark";
      state.mapReady = false;
      state.map.setStyle(styleUrl);
      state.map.once("style.load", () => {
        state.mapReady = true;
        setupMapLayers();
        syncDataToView();
      });
    }
    if (state.svgFallback) renderSvgFallback();
  }

  function parseReferenceTimeMs() {
    const raw = state.data && state.data.snapshot_retrieved_at;
    const ms = raw ? Date.parse(raw) : NaN;
    return Number.isFinite(ms) ? ms : Date.now();
  }

  function passesTimeFilter(item) {
    const hours = RANGE_HOURS[state.range];
    if (!hours) return true;
    const raw = item.time || item.date || item.captured_at || item.updated || item.epoch;
    if (!raw) return true;
    const ms = Date.parse(raw);
    if (!Number.isFinite(ms)) return true;
    const refMs = parseReferenceTimeMs();
    return refMs - ms <= hours * 3600 * 1000;
  }

  function buildPoints() {
    const layers = (state.data && state.data.layers) || {};
    const points = [];
    for (const def of LAYER_DEFS) {
      if (!state.enabledLayers.has(def.key)) continue;
      const items = layers[def.key] || [];
      for (const item of items) {
        if (typeof item.lat !== "number" || typeof item.lon !== "number") continue;
        if (!passesTimeFilter(item)) continue;
        let color = def.color;
        let radius = 5;
        let title = item.title || item.name || item.country || item.callsign || item.code || def.label;
        let meta = item.source || def.label;
        let detail = "";
        let url = item.url || "";

        if (def.key === "advisories") {
          color = SEV_COLORS[item.severity] || def.color;
          radius = item.level >= 4 ? 7.5 : item.level === 3 ? 6 : 4.5;
          title = `${item.country} — Level ${item.level}`;
          meta = `${item.level_label} · ${item.source}`;
          detail = item.summary || "";
        } else if (def.key === "chokepoints") {
          color = "#22d3ee";
          radius = item.vessel_count_total >= 20000 ? 8.5 : item.vessel_count_total >= 8000 ? 6.5 : 5;
          meta = `IMF PortWatch · ${(item.vessel_count_total || 0).toLocaleString()} annual vessels (${(item.vessel_count_tanker || 0).toLocaleString()} tankers)`;
          detail = (item.industries && item.industries.length ? `Top cargoes: ${item.industries.join(", ")}. ` : "") +
            (item.latest_daily_tankers != null ? `Latest daily tankers: ${item.latest_daily_tankers} (${item.latest_date}).` : "");
        } else if (def.key === "earthquakes") {
          color = SEV_COLORS[item.severity] || "#ff8800";
          radius = Math.max(4, Math.min(11, (item.mag - 3.5) * 2.4));
          title = `M${item.mag} Earthquake — ${item.place}`;
          meta = `${item.time_hkt || item.time || ""} · Depth ${item.depth_km ?? "?"} km · USGS`;
        } else if (def.key === "naturalEvents") {
          color = SEV_COLORS[item.severity] || "#ffaa00";
          radius = item.severity === "critical" ? 8 : 5;
          meta = `${item.category || "Event"} (${item.alert_level || ""}) · ${item.source} · ${item.date_hkt || item.date || ""}`;
        } else if (def.key === "fires") {
          color = SEV_COLORS[item.severity] || "#f97316";
          radius = item.frp >= 50 ? 7.5 : 5;
          title = item.title || "NASA FIRMS Thermal Detection";
          meta = `FRP ${item.frp ?? "?"} MW · Conf: ${item.confidence || "?"} · ${item.satellite || "VIIRS"} · ${item.acq || ""}`;
        } else if (def.key === "airQuality") {
          color = "#c084fc";
          radius = 5.5;
          title = item.title || item.name || "OpenAQ Station";
          meta = `${item.provider || "OpenAQ"} · ${item.time_hkt || ""}`;
          detail = item.sensors ? `Sensors: ${item.sensors}` : "";
        } else if (def.key === "militaryFlights") {
          color = item.kind === "emergency" ? "#ff4444" : "#38bdf8";
          radius = item.kind === "emergency" ? 8 : 5.5;
          title = `Aircraft ${item.callsign} (${item.hex})`;
          meta = `Alt: ${item.alt_baro} · GS: ${item.ground_speed_kt ?? "?"} kt · ${item.type || "ADS-B"} · adsb.lol`;
        } else if (def.key === "airports") {
          color = SEV_COLORS[item.severity] || "#f59e0b";
          radius = 6;
          title = `${item.code} — ${item.name}`;
          meta = `${(item.reasons || []).join(", ")} · FAA NAS Status`;
        } else if (def.key === "cables") {
          color = item.is_cable_or_infra ? "#3b82f6" : "#60a5fa";
          radius = 4.5;
          meta = `NGA NAVAREA IV Maritime Broadcast`;
          detail = item.excerpt || "";
        } else if (def.key === "radiation") {
          color = SEV_COLORS[item.severity] || "#a3e635";
          radius = 4.5;
          title = `Radiation ${item.value} ${item.unit}`;
          meta = `${item.captured_hkt || item.captured_at || ""} · Safecast`;
        } else if (def.key === "satellites") {
          color = "#e8eaed";
          radius = 4.5;
          title = `${item.name} (${item.object_id})`;
          meta = `Inc ${item.inclination_deg}° · Period ${item.period_min ?? "?"} min · CelesTrak GP epoch projection`;
        } else if (def.key === "climate") {
          color = "#2dd4bf";
          radius = 6;
          const latest = item.days && item.days[item.days.length - 1];
          title = `ERA5 Climate Point (${item.lat}, ${item.lon})`;
          meta = latest ? `Latest ${latest.date}: ${latest.tmin}°C – ${latest.tmax}°C · Open-Meteo ERA5` : "Open-Meteo ERA5";
        }

        points.push({
          layer: def.key,
          lat: item.lat,
          lon: item.lon,
          color,
          radius,
          title,
          meta,
          detail,
          url,
          severity: item.severity || "normal",
        });
      }
    }
    return points;
  }

  function toGeoJson(points) {
    return {
      type: "FeatureCollection",
      features: points.map((pt, idx) => ({
        type: "Feature",
        id: idx,
        geometry: { type: "Point", coordinates: [pt.lon, pt.lat] },
        properties: pt,
      })),
    };
  }

  function setupMapLayers() {
    const map = state.map;
    if (!map) return;
    if (!map.getSource("wm-points")) {
      map.addSource("wm-points", {
        type: "geojson",
        data: { type: "FeatureCollection", features: [] },
      });
    }
    if (!map.getLayer("wm-halo")) {
      map.addLayer({
        id: "wm-halo",
        type: "circle",
        source: "wm-points",
        paint: {
          "circle-radius": ["+", ["get", "radius"], 5],
          "circle-color": ["get", "color"],
          "circle-opacity": 0.2,
        },
      });
    }
    if (!map.getLayer("wm-dots")) {
      map.addLayer({
        id: "wm-dots",
        type: "circle",
        source: "wm-points",
        paint: {
          "circle-radius": ["get", "radius"],
          "circle-color": ["get", "color"],
          "circle-opacity": 0.92,
          "circle-stroke-width": 1.2,
          "circle-stroke-color": "#050708",
        },
      });
    }
    map.on("mouseenter", "wm-dots", () => {
      map.getCanvas().style.cursor = "pointer";
    });
    map.on("mouseleave", "wm-dots", () => {
      map.getCanvas().style.cursor = "";
    });
    map.on("click", "wm-dots", (e) => {
      const f = e.features && e.features[0];
      if (f && state.onSelect) state.onSelect(f.properties);
    });
  }

  function updateRendererBadge(label) {
    state.rendererLabel = label;
    const el = document.getElementById("map-renderer-tag");
    if (el) el.textContent = label;
  }

  function init2D(container) {
    if (!window.maplibregl) {
      activateSvgFallback();
      return;
    }
    try {
      const styleUrl = state.theme === "light"
        ? "https://tiles.openfreemap.org/styles/positron"
        : "https://tiles.openfreemap.org/styles/dark";
      const r = REGIONS[state.region] || REGIONS.global;
      const map = new window.maplibregl.Map({
        container,
        style: styleUrl,
        center: [r.lon, r.lat],
        zoom: r.zoom,
        attributionControl: false,
      });
      state.map = map;
      state.svgFallback = false;
      updateRendererBadge("MAPLIBRE WEBGL");

      map.on("load", () => {
        state.mapReady = true;
        setupMapLayers();
        syncDataToView();
      });

      map.on("error", () => {
        if (!state.mapReady) {
          activateSvgFallback();
        }
      });
    } catch (_err) {
      activateSvgFallback();
    }
  }

  function activateSvgFallback() {
    state.svgFallback = true;
    const ml = document.getElementById("maplibre-canvas");
    const svgWrap = document.getElementById("svg-fallback-map");
    if (ml) ml.hidden = true;
    if (svgWrap) svgWrap.hidden = false;
    updateRendererBadge("TACTICAL SVG");
    renderSvgFallback();
  }

  function renderSvgFallback() {
    const svgWrap = document.getElementById("svg-fallback-map");
    if (!svgWrap) return;
    const points = buildPoints();
    const w = 1000;
    const h = 500;
    const projX = (lon) => ((lon + 180) / 360) * w;
    const projY = (lat) => ((90 - lat) / 180) * h;

    const gridLines = [];
    for (let lon = -150; lon <= 150; lon += 30) {
      const x = projX(lon);
      gridLines.push(`<line x1="${x}" y1="0" x2="${x}" y2="${h}" stroke="var(--map-grid)" stroke-width="1"/>`);
    }
    for (let lat = -60; lat <= 60; lat += 30) {
      const y = projY(lat);
      gridLines.push(`<line x1="0" y1="${y}" x2="${w}" y2="${y}" stroke="var(--map-grid)" stroke-width="1"/>`);
    }
    const eqY = projY(0);
    gridLines.push(`<line x1="0" y1="${eqY}" x2="${w}" y2="${eqY}" stroke="var(--map-stroke)" stroke-width="1" stroke-dasharray="4 4"/>`);

    // Simplified schematic continent polygons for offline/no-WebGL clarity
    const landPaths = [
      "M 95,80 L 230,75 L 280,140 L 250,210 L 200,230 L 140,185 Z", // North America
      "M 265,245 L 330,270 L 345,355 L 305,435 L 275,380 L 260,295 Z", // South America
      "M 455,80 L 585,75 L 605,155 L 495,165 L 460,135 Z", // Europe
      "M 465,180 L 575,185 L 620,275 L 560,385 L 490,340 L 455,245 Z", // Africa
      "M 590,80 L 845,85 L 890,180 L 810,255 L 700,245 L 610,195 Z", // Asia
      "M 790,310 L 895,315 L 905,390 L 805,395 Z", // Australia
    ].map((d) => `<path d="${d}" fill="var(--map-land)" stroke="var(--map-stroke)" stroke-width="1.2"/>`).join("");

    const dots = points.map((pt, idx) => {
      const cx = projX(pt.lon).toFixed(1);
      const cy = projY(pt.lat).toFixed(1);
      const r = Math.max(3, pt.radius * 0.85).toFixed(1);
      return `<g class="svg-pt" data-pt-idx="${idx}" style="cursor:pointer">
        <circle cx="${cx}" cy="${cy}" r="${(Number(r) + 3.5).toFixed(1)}" fill="${pt.color}" opacity="0.22"/>
        <circle cx="${cx}" cy="${cy}" r="${r}" fill="${pt.color}" stroke="#050708" stroke-width="0.9"/>
      </g>`;
    }).join("");

    svgWrap.innerHTML = `<svg viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;display:block;background:var(--map-bg)">
      ${gridLines.join("")}
      ${landPaths}
      ${dots}
    </svg>`;

    svgWrap.onclick = (ev) => {
      const g = ev.target.closest("[data-pt-idx]");
      if (!g || !state.onSelect) return;
      const pt = points[Number(g.dataset.ptIdx)];
      if (pt) state.onSelect(pt);
    };
  }

  let resizeObserver = null;

  function sizeGlobe(container) {
    if (!container || !state.globe) return;
    const rect = container.getBoundingClientRect();
    if (rect.width > 0 && rect.height > 0) {
      state.globe.width(Math.floor(rect.width)).height(Math.floor(rect.height));
    }
  }

  function init3D(container) {
    if (!window.Globe) {
      updateRendererBadge("3D UNAVAILABLE");
      container.innerHTML = `<div style="display:grid;place-items:center;height:100%;color:var(--text-dim);padding:20px;text-align:center;">
        <div><strong>3D Globe library unavailable offline.</strong><br>Switch back to 2D map mode.</div>
      </div>`;
      return;
    }
    if (state.globe) {
      sizeGlobe(container);
      syncDataToView();
      return;
    }
    try {
      const rect = container.getBoundingClientRect();
      const g = window.Globe()(container)
        .width(Math.max(300, Math.floor(rect.width || 640)))
        .height(Math.max(300, Math.floor(rect.height || 520)))
        .backgroundColor("#050a09")
        .globeImageUrl("/static/vendor/earth-night.jpg")
        .bumpImageUrl("/static/vendor/earth-topology.png")
        .atmosphereColor("#22d3ee")
        .atmosphereAltitude(0.16)
        .pointLat("lat")
        .pointLng("lon")
        .pointColor("color")
        .pointRadius((d) => Math.max(0.28, d.radius * 0.08))
        .pointAltitude((d) => (d.layer === "satellites" ? 0.14 : d.severity === "critical" ? 0.05 : 0.015))
        .pointLabel((d) => `<div style="background:#111;border:1px solid #333;padding:4px 7px;font-family:monospace;font-size:11px;color:#eee"><strong>${d.title}</strong><br><span style="color:#aaa">${d.meta}</span></div>`)
        .onPointClick((d) => {
          if (state.onSelect) state.onSelect(d);
        })
        .ringLat("lat")
        .ringLng("lon")
        .ringColor((d) => () => d.color)
        .ringMaxRadius(3.2)
        .ringPropagationSpeed(1.4)
        .ringRepeatPeriod(1500);

      state.globe = g;
      if (window.ResizeObserver) {
        if (resizeObserver) resizeObserver.disconnect();
        resizeObserver = new ResizeObserver(() => sizeGlobe(container));
        resizeObserver.observe(container);
      }
      requestAnimationFrame(() => sizeGlobe(container));
      const r = REGIONS[state.region] || REGIONS.global;
      g.pointOfView({ lat: r.lat, lng: r.lon, altitude: r.alt }, 600);
      updateRendererBadge("3D GLOBE WEBGL");
      syncDataToView();
    } catch (_err) {
      updateRendererBadge("3D FALLBACK");
      container.innerHTML = `<div style="display:grid;place-items:center;height:100%;color:var(--text-dim);padding:20px;text-align:center;">
        <div><strong>WebGL 3D Globe could not initialize in this browser context.</strong><br>Use 2D mode for full interactive layers.</div>
      </div>`;
    }
  }

  function setMode(mode) {
    state.mode = mode === "3d" ? "3d" : "2d";
    const ml = document.getElementById("maplibre-canvas");
    const gl = document.getElementById("globe-canvas");
    const svg = document.getElementById("svg-fallback-map");
    if (state.mode === "3d") {
      if (ml) ml.classList.add("wm-canvas-hidden");
      if (svg) svg.hidden = true;
      if (gl) {
        gl.hidden = false;
        gl.classList.remove("wm-canvas-hidden");
        init3D(gl);
        requestAnimationFrame(() => sizeGlobe(gl));
      }
    } else {
      if (gl) gl.classList.add("wm-canvas-hidden");
      if (state.svgFallback) {
        if (svg) svg.hidden = false;
        updateRendererBadge("TACTICAL SVG");
        renderSvgFallback();
      } else {
        if (ml) {
          ml.hidden = false;
          ml.classList.remove("wm-canvas-hidden");
        }
        updateRendererBadge("MAPLIBRE WEBGL");
        if (state.map) {
          requestAnimationFrame(() => {
            if (state.map) {
              state.map.resize();
              state.map.triggerRepaint();
            }
          });
        }
        syncDataToView();
      }
    }
  }

  function syncDataToView() {
    const points = buildPoints();
    if (state.mode === "3d" && state.globe) {
      state.globe.pointsData(points);
      const rings = points.filter((p) => p.severity === "critical" || p.layer === "chokepoints").slice(0, 30);
      state.globe.ringsData(rings);
      return;
    }
    if (state.map && state.mapReady) {
      const src = state.map.getSource("wm-points");
      if (src) src.setData(toGeoJson(points));
    }
    if (state.svgFallback) {
      renderSvgFallback();
    }
  }

  function flyTo(lat, lon, zoom = 5.0) {
    if (typeof lat !== "number" || typeof lon !== "number") return;
    if (state.mode === "3d" && state.globe) {
      state.globe.pointOfView({ lat, lng: lon, altitude: Math.max(0.55, 2.4 - zoom * 0.3) }, 800);
    } else if (state.map) {
      state.map.flyTo({ center: [lon, lat], zoom, duration: 750 });
    }
  }

  function flyToRegion(regionKey) {
    state.region = regionKey in REGIONS ? regionKey : "global";
    const r = REGIONS[state.region];
    if (state.mode === "3d" && state.globe) {
      state.globe.pointOfView({ lat: r.lat, lng: r.lon, altitude: r.alt }, 800);
    } else if (state.map) {
      state.map.flyTo({ center: [r.lon, r.lat], zoom: r.zoom, duration: 750 });
    }
  }

  function zoomBy(delta) {
    if (state.mode === "3d" && state.globe) {
      const pov = state.globe.pointOfView();
      const nextAlt = Math.max(0.4, Math.min(3.5, (pov.altitude || 2.0) - delta * 0.35));
      state.globe.pointOfView({ ...pov, altitude: nextAlt }, 300);
    } else if (state.map) {
      if (delta > 0) state.map.zoomIn({ duration: 250 });
      else state.map.zoomOut({ duration: 250 });
    }
  }

  function resize() {
    if (state.map) {
      state.map.resize();
      state.map.triggerRepaint();
    }
    const gl = document.getElementById("globe-canvas");
    if (state.globe && gl) sizeGlobe(gl);
  }

  function destroy() {
    if (resizeObserver) {
      resizeObserver.disconnect();
      resizeObserver = null;
    }
    if (state.map) {
      try { state.map.remove(); } catch (_e) {}
      state.map = null;
      state.mapReady = false;
    }
    if (state.globe) {
      try {
        if (typeof state.globe._destructor === "function") state.globe._destructor();
      } catch (_e) {}
      state.globe = null;
    }
  }

  function mount(data, { onSelect, theme }) {
    destroy();
    state.data = data;
    state.onSelect = onSelect;
    state.theme = theme || "dark";
    state.svgFallback = false;
    const ml = document.getElementById("maplibre-canvas");
    if (ml) init2D(ml);
    if (state.mode === "3d") setMode("3d");
  }

  function updateData(data) {
    state.data = data;
    syncDataToView();
  }

  return {
    getLayerDefs,
    isLayerOn,
    setLayer,
    setLayers,
    setRange,
    setTheme,
    setMode,
    flyTo,
    flyToRegion,
    zoomBy,
    resize,
    mount,
    updateData,
    getMode: () => state.mode,
    getRange: () => state.range,
  };
})();

# Intelligence & Market Analytics Modules

WM Studio computes six structured analytical modules directly from locally stored collector snapshots and run history (`src/wmcollect/studio/dashboard.py`, rendered in `src/wmcollect/studio/static/dashboard.js`). All calculations run offline during dashboard assembly or static export—never calling `api.worldmonitor.app` or inventing values when an upstream snapshot is missing.

Timestamps are rendered in **HKT (UTC+8)** alongside each source's own record or report date.

---

## 1. What Changed? (Cross-Run Delta)

- **Where to find it:** Panel **What Changed? (Cross-Run Delta)** on the **Main**, **Markets & Macro**, **Threats & Cyber**, and **All** presets.
- **Sub-tabs:**
  - **`vs Multi-Day (≥24h)`** — compares the active run against the most recent earlier ≥100-operation run at least 24 hours older.
  - **`vs Prior Run`** — compares the active run against the most recent earlier ≥100-operation run at least 30 minutes older (skipping near-duplicate runs fired minutes apart).
- **What it tracks:**
  - **11 numeric deltas:** `BTC / USD`, Finnhub equity/ETF benchmarks (`SPY`, `QQQ`, `GLD`, `USO`), `US 10Y–2Y Spread`, EIA `Brent Crude Spot`, `US Crude Stocks`, `US NatGas Storage`, `Level-4 Advisories`, `M5.0+ Earthquakes`, `GDACS Red Alerts`, `CISA KEV Total`, and `HK L3 DDoS Share`.
  - **Level-4 Advisory changes:** newly added or removed US State Department Do Not Travel countries.
  - **Polymarket repricings:** contracts that moved by **≥ 1.5 percentage points** between the baseline and active runs.
  - **New M5.0+ earthquakes:** USGS events in the active run not present in the baseline (clickable to fly the map directly to the epicenter).
- **Backend extractor:** `_extract_cross_run_diff()` / `_build_single_diff()` (loads only the 14 required JSON files from each baseline run for fast static export).

---

## 2. Institutional Positioning (`CFTC COT`) & EIA Commodity Deltas

- **Where to find it:**
  - **Markets, Equities, Crypto & COT** → **`CFTC COT`** sub-tab (also searchable via `⌘K`).
  - **Macro, FRED, Energy & Ice** → **`Energy & FRED`** sub-tab (**`Δ Prev`** column on EIA rows).
- **Sources:** `GetCotPositioning` / `GetGoldIntelligence` (CFTC Socrata Legacy Futures CSV), `GetEnergyPrices` (`RBRTE` Brent), `GetCrudeInventories` (`WCESTUS1`), `GetNatGasStorage` (`NW2_EPG0_SWO_R48_BCF`).
- **What it tracks:**
  - Parses 10 major benchmark futures contracts: **Gold**, **Silver**, **WTI Crude**, **Copper**, **NatGas**, **S&P 500 E-Mini**, **UST 10Y Note**, **Euro FX**, **Japanese Yen**, and **CME Bitcoin**.
  - Computes **Spec Net** (`noncomm_long − noncomm_short`), **Spec Net % of Open Interest**, **Commercial Net** (`comm_long − comm_short`), and total **Open Interest**, displaying the exact CFTC `report_date`.
  - Displays an honest amber staleness banner if an older archived run predates the descending CFTC Socrata query fix (`$order=report_date_as_yyyy_mm_dd%20DESC&$limit=2000` in `src/wmcollect/endpoints.py`).
  - Computes period-over-period **`Δ Prev`** (absolute and %) on EIA Brent spot, US crude stocks, and US natural gas storage directly from each snapshot's latest two periods (`rows[0]` vs `rows[1]`).
- **Backend extractors:** `_extract_cot_positioning()` and `_extract_keyed_macro_energy()`.

---

## 3. HK / APAC Corridor Threat Watch

- **Where to find it:** Panel **HK / APAC Corridor Threat Watch** on the **Main**, **Maritime & Air**, **Threats & Cyber**, and **All** presets.
- **Sub-tabs:** **`Overview`**, **`Seismic & Events`**, and **`Advisories & Fleet`**.
- **Geographic scope:** APAC bounding box (`−10° to 55°N, 95° to 155°E`) plus APAC ISO-2 country codes (`HK`, `TW`, `CN`, `JP`, `KR`, `SG`, `PH`, `VN`, `TH`, `MY`, `ID`, `AU`, `NZ`, `IN`, etc.) and major East/South Asian maritime chokepoints (Taiwan Strait, Korea Strait, Malacca Strait, Bohai Strait, Lombok/Sunda, Strait of Hormuz).
- **What it tracks:**
  - **Hong Kong & Taiwan Cloudflare Radar 7d Layer-3 DDoS share** (triggers a red header alert badge when HK share is ≥ 25%).
  - **APAC Maritime Chokepoints** (annual vessels, tankers, containers from IMF PortWatch; clickable to fly the map).
  - **APAC Earthquakes & Natural Events** (USGS + NASA EONET + GDACS within the APAC box).
  - **APAC Travel Advisories (Levels 2–4)**, **USNI Fleet Tracker & APAC headlines**, latest **GPSJAM** global bad-hex count, and **Trade.gov CSL** screening total.
- **Backend extractor:** `_extract_apac_watch()`.

---

## 4. Macro, Tariff & Energy Regime Tracker

- **Where to find it:** **Macro, FRED, Energy & Ice** → **`Energy Mix & Ice`** sub-tab (plus **US Customs FYTD YoY %** on the **`Energy & FRED`** tab).
- **Sources:** `GetCountryEnergyProfile` (Ember Energy API), `GetOceanIceData` (NSIDC Sea Ice Index daily extent + 1981–2010 daily climatology), `GetCustomsRevenue` (US Treasury Monthly Treasury Statement).
- **What it tracks:**
  - **NSIDC Arctic Sea Ice Anomaly:** matches the latest daily extent row against the exact Day-of-Year (DOY) 1981–2010 climatology baseline to compute **anomaly in M km²**, **z-score (`σ`)**, **Below 10th Percentile** status flag, and a **30-day daily extent SVG sparkline**.
  - **Ember US Electricity Generation Mix (2023–present):** multi-year table of **Demand (TWh)**, **Clean %**, **Wind+Solar %**, and **Fossil %**, plus cumulative demand growth %.
  - **US Customs Duties YoY %:** compares `current_fytd_rcpt_outly_amt` against `prior_fytd_rcpt_outly_amt`.
- **Backend extractors:** `_extract_ember_energy()`, `_extract_arctic_ice()`, and `_extract_keyed_macro_energy()`.

---

## 5. Cyber, Hacking Intelligence & Signal-to-Noise Filters

- **Where to find it:**
  - **Prediction Markets** → **`Contested`** sub-tab (default when contested markets exist) alongside **`All Poly`** and **`Metaculus`**.
  - **Cyber, Hacks, Ransomware & DDoS** → **`Hacks`**, **`HK/News`**, and **`L3/L7 DDoS`** sub-tabs alongside **`KEV`**, **`Outages`**, and **`Cloud`** (HK official cyber notices, HKCERT alerts, and APAC ransomware victims also surface inside **HK / APAC Corridor Threat Watch** and `⌘K` search).
- **What it tracks:**
  - **Contested Polymarket filter (`15% ≤ Yes ≤ 85%`):** strips out high-volume novelty/extreme contracts (`<15%` or `>85%`) so genuine uncertainty surfaces first, while explicitly reporting how many contracts were filtered out (`filtered_out_count`).
  - **Live Hacking & Ransomware Intelligence (`ListCyberThreats`):**
    - **ransomware.live v2 (`ransomware_live`):** recent claimed ransomware victims (victim, ransomware group, country, sector, exfiltrated data size, HKT timestamp; `.onion` claim URLs are never linked).
    - **abuse.ch Feodo Tracker (`abusech_feodo_c2`):** tracked botnet C2 endpoints (IP, port, malware family, ASN, country, online/offline status).
    - **HK Official Cyber Notices:** **HKMA cyber/scam press releases (`hkma_press_rss`)**, **HKSAR Gov `info.gov.hk` cyber/breach press releases (`hksar_gov_press_rss`)**, **HKCERT Security News (`hkcert_news_rss`)**, and **HKCERT Security Bulletins (`hkcert_alerts_rss`)**.
    - **Global & APAC Breach Coverage:** **BleepingComputer (`bleepingcomputer_rss`)**, **The Hacker News (`thehackernews_rss`)**, **Dark Reading (`darkreading_rss`)**, and **The Record (`therecord_rss`)** RSS feeds, sorted newest-first with automatic **`HK/APAC`** highlighting.
    - **SEC Form 8-K Item 1.05 (*Material Cybersecurity Incidents*):** automatically cross-surfaced from `ListMaterialEvents` inside **Cyber → `Hacks`**.
  - **Cloudflare Radar Layer-3 & Layer-7 DDoS (`ListInternetDdosAttacks`):**
    - **Layer-3 Network DDoS Targets (`radar_l3`), Protocol Split (`UDP/TCP/ICMP/GRE`, `radar_l3_protocol`), and Attack Vectors (`radar_l3_vector`)** — 7-day shares normalized by **mitigated attack bytes** (`units: bytes`), matching `https://radar.cloudflare.com/security/network-layer?dateRange=7d`.
    - **Layer-7 HTTP DDoS Targets (`radar_l7_target`)** — 7-day shares normalized by **mitigated HTTP requests**, matching `https://radar.cloudflare.com/security/application-layer?dateRange=7d`.
- **Backend extractors:** `_extract_prediction_markets()`, `_extract_ddos_details()`, and `_extract_hacking_intel()`.

---

## 6. Corporate Filings, Earnings & Insiders

- **Where to find it:** Panel **Corporate Filings, Earnings & Insiders** on the **Markets & Macro** and **All** presets (also toggleable on any preset via **`+ Panels`**, and searchable via `⌘K`).
- **Sources:** `ListEarningsCalendar` (Finnhub), `GetInsiderTransactions` (SEC EDGAR Form 4 Atom feed), `ListMaterialEvents` / `ListCompanySignals` (SEC EDGAR 8-K Atom feed).
- **Sub-tabs:**
  - **`Earnings`** — upcoming reporters sorted with consensus-estimated companies first by revenue estimate descending, displaying ticker, quarter, date/session (`BMO`/`AMC`), EPS estimate, and revenue estimate.
  - **`Form 4`** — pairs SEC Atom `(Reporting)` and `(Issuer)` entries sharing the same Accession Number (`AccNo`) into clean **`Reporter → Issuer`** rows with HKT filing timestamp and direct SEC EDGAR links.
  - **`8-K`** — parses company name and `Item X.XX` disclosures from SEC 8-K summaries, prioritizing and highlighting high-impact items (`1.01`, `1.02`, `1.03`, `1.05`, `2.01`, `2.02`, `2.06`, `4.02`, `5.01`, `5.02`).
- **Backend extractor:** `_extract_corporate_radar()` and `_parse_sec_atom_entries()`.

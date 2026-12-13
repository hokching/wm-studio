# WorldMonitor case: handoff report for the next agent

- **Prepared:** Friday 11 Dec 2026, about 09:45–09:55 HKT (UTC+8)
- **Prepared for:** Andrew (Hong Kong, UTC+8), by the "Research" agent
- **Prepared from:** files on the shared box, memory notes, and the conversation record of this session (see section 2.4).
- **What this pass changed:** only this report. It did not modify the collector, re-run any fetch, update the dashboard, or push anything. The only network action was DNS lookups with `getent`.

All times are HKT (UTC+8) unless marked `Z` (UTC). To convert, HKT = UTC + 8 h.

---

## 1. Purpose and standing constraints

Andrew is evaluating **WorldMonitor**, a global monitoring product. Its public unified OpenAPI 3.1.0 bundle (API v1.0.0, server `https://api.worldmonitor.app`) describes **270 operations across 40 services**. The work so far has had three parts:

1. Map each operation to a free or open data source, or mark it as product-only.
2. Build and run a collector that fetches those free/open substitutes without API keys.
3. Show the results on a dashboard Page, then diagnose the fetch failures.

Standing constraints that apply to any follow-up work:

- Be concise. Cite sources with dates.
- Do not invent URLs or claim that a source is "free" without evidence.
- Keep **official upstreams** separate from **product-only WorldMonitor features** (scores, briefs, composites, account features).
- This is **not investment advice** and **not a licence opinion**.
- **Do not bypass** captchas, WAFs, Cloudflare, "Security Check" pages, or "Human Verification" challenges.
- **Do not add API keys** unless Andrew asks. When no key is set, leave key-required sources alone.
- Do not call WorldMonitor's own API. Earlier runs state "WorldMonitor's own API was not called."

---

## 2. Timeline of the case

### 2.1 Analysis of the OpenAPI bundle (by 21 Nov 2026)
- Memory note (/bot/organization/worldmonitor, 21 Nov 2026): the bundle is an RPC-style, mostly-GET monitoring API. It supports JMESPath projection, a 20-call batch endpoint, and shipping-v2 signed webhooks. The 10-operation company-monitoring service is still disabled pending dependency #6003.
- Files: `/workspace/worldmonitor-ops.json`, `/workspace/worldmonitor-ops-detailed.json`, `/workspace/worldmonitor-ops-full.txt`, `/workspace/worldmonitor-ops-descriptions.txt`, and the per-service text in `/workspace/wm-desc/`.
- The original bundle Andrew attached is saved at `/home/box/agent-data/agents/e00593e1-8f77-4328-8878-f3c1262d2917/attachments/6699c4267c136726d1049fa5e19fbb9875696bb656bd3fd233e902f588edbb39.yaml` (3.4 MB, `openapi: 3.1.0`, `version: 1.0.0`).

### 2.2 Free/open alternatives map (brief dated 21 Nov 2026)
- Deliverables: `/workspace/worldmonitor-free-alternatives.csv` (270 rows) and `/workspace/worldmonitor-free-alternatives.md`. Working files are in `/workspace/wm-build/`.
- **Verified by recounting the CSV:**
  - **182 of 270** operations have a usable free/open path: 96 `exact_upstream`, 43 `close`, 43 `partial`.
  - **88** have no good public equivalent (`access=none` or `fit=product_only`).
  - By access: open 110, free_key 59, freemium 14, restricted 7, none 80.
  - By fit: exact_upstream 96, close 43, partial 45, product_only 86.
- The brief already recorded, on 21 Nov 2026, that the USGS MCS landing page returned "405 + human verification" while `https://pubs.usgs.gov/publication/mcs2025` returned 200. It also recorded oref.org.il returning 403 and NGA MSI NavWarnings returning 503. So three of the later collector failures had precedents.

### 2.3 Follow-up analytical answers (22 Nov 2026)
Recovered from the conversation record. Summaries of the answers given to Andrew:

- **22 Nov 2026, 00:52 HKT. "If I have accumulated all of these datasets in a certain period of time, what can I infer from that?"**
  A time-aligned archive of this stack is mainly a shock-propagation record. It can show whether official statistics, physical sensors, markets and the news narrative agreed over the window, and which layer moved first. High-frequency proxies (AIS congestion, ADS-B, weekly EIA inventories, Sentinel-5P NO2, FIRMS fire detections, Cloudflare outages, news/GDELT volume) can flag turning points before monthly or quarterly official series, and later revisions let you audit the early read. It can also support a country or theater "state" for the period and a market-versus-physical gap test. It cannot establish causation or produce a WorldMonitor-style composite judgment just from having the files. Frequencies and vintages differ, official series are revised, and sensors are biased (curated news/Telegram, spoofable AIS, dark military aircraft, weather- and revisit-limited satellites). With only the open sources, the 88 product pieces are missing, so those conclusions would have to be computed, not read from the archive. The honest claim: a dated, multi-layer reconstruction of what happened and which signals led, not a proof of why or a single risk score.
- **22 Nov 2026, 00:57 HKT. "How significant are the non-open 88 datasets/services comparing with the remaining services?"**
  The 88 are a third of the operations but not a third of the factual coverage. The 182 are the evidence layer; the 88 are mostly WorldMonitor's judgment layer plus product plumbing. Economic data is almost entirely replaceable (35 of 38), and trade, aviation, climate, conflict, displacement, sanctions, maritime and most hazard feeds are fully replaceable. About a quarter of the 88 is low-significance plumbing (company monitoring, all 10 and still disabled; leads; feedback; batching; webhooks; bootstrap; operator news review). The significant subset is packaged interpretation: resilience and five-factor scorecards, chokepoint and energy-shock models, route and vulnerability scores, forecast and scenario engines, China nowcasts and decision composites, country and regional intel briefs, theater posture, stock-analysis products, and a few feeds with no honest public substitute (monitored X accounts, official S&P 500 breadth). These concentrate in IntelligenceService (17 of 36) and SupplyChainService (12 of 25). Verdict: for a time-bounded archive and independent inference, the 182 matter more; for "what if this chokepoint closes", "score this country's resilience" or "give me the brief", the 88 are the more significant part and the open sources are only inputs.
- **22 Nov 2026, 01:01 HKT. "Would the open items of the whole useful to signal future risks?"**
  Yes, for signaling rising risk, but not the whole set equally and not as a ready-made forecast of a specific event. The leading subset is the high-frequency physical, financial and event feeds: weekly oil and gas inventories, EU storage, energy and food prices, yields and policy rates, the ECB systemic-stress indicator, BIS credit-to-GDP, capital flows, PortWatch and maritime congestion, aviation emergencies and military-flight anomalies, GPS jamming, cable and internet outages, FIRMS and other hazard detections, sanctions updates, conflict and unrest, displacement, SEC 8-Ks, and prediction markets. A large share of the 182 is lagging context (monthly CPI, quarterly GDP, World Bank indicators, lagged Comtrade), better for confirming risk than seeing it early. The open items do not give WorldMonitor's packaged answers. Honest use: an early-warning panel for stress and cross-layer disagreement, privileging the leading subset and requiring more than one domain to move before treating it as a signal.

### 2.3a How to use Andrew's X Premium subscription for this work (29 Nov 2026)
- **16:24 HKT. Using X.** Advice: use X as a live signal layer on top of the 182 official sources, not as a second WorldMonitor and not to redo the map. X helps where WorldMonitor was product-only or lagged (breaking headlines, company and energy-disruption chatter, unrest, shipping or fuel reports, public statements by officials and operators). Treat posts as hypotheses or corroboration, then confirm on official series. X will not recreate the 88 judgment products. Suggested method: three to five watch themes, each with an official-data checklist, following primary sources on X. Public X search is already available; connecting Andrew's X account only matters for his lists, bookmarks or home timeline. A systematic post archive joined to FRED or EIA is usually the separate X API.
- **17:31 HKT. The whole subscription, including Grok Bot and Cursor.** Advice given: this Research chat for briefs, official-plus-X corroboration and a scheduled watch; Cursor is where to build the 182-source collector; X remains the live unstructured layer. Reported plan status at that time: weekly usage limit shared with the other apps on the plan, 5.6% used, resetting Tuesday 1 Dec 2026 18:20 HKT, $0 additional usage credits.

### 2.4 Where the history came from
- Files, file timestamps, memory notes, and the conversation record of this session (including the analytical answers in 2.3 and 2.3a).
- Other threads in this session (the 20 Nov 2026 AI investing briefing, the Hong Kong household-income map fact-check, the HKET article on Home Return Permits and mainland e-wallets, and the Longbridge privacy-policy summary) are not part of the WorldMonitor case and are not covered here.

### 2.5 Collector implementation (requested 10 Dec 2026, 23:45 HKT)
- A cloud agent, `bc-81a069d5-7a25-5669-ac19-fd41f3d9e893`, built the collector. That ID comes from the conversation record and was not found in any file on disk.
- Repository: private Origin repo `hokching/tmp-3addbea462e62d26`, branch `cursor/open-collector-e893`. `main` holds only a starter README.
- **Initial test run:** generated `2026-12-10T16:32:06Z` = **11 Dec 2026 00:32 HKT**, from `coverage.json.partial`.

  | Status | Count |
  |---|---:|
  | fetched | 98 |
  | implemented_needs_key | 64 |
  | blocked_by_terms | 4 |
  | not_implementable | 88 |
  | fetch_failed | 16 |

  - Fetched content: 74 datasets, 9 feeds, 13 official pages, 1 metadata, 1 binary.
  - These snapshots were **truncated previews**.
- **Local partial copies:** `/workspace/collector-snapshots/` holds 88 snapshot JSON files, a truncated `coverage.json.partial` (262,144 bytes, first 248 operations parseable), `viz_payload.json` (dashboard data for the initial run), and helper scripts (`_decode.py`, `_extract.py`).
- **Changes from the initial run to the 07:36 run.** These come from the parseable part of `coverage.json.partial`:
  - Initial failures that later succeeded: GetAirportOpsSummary, ListAirportDelays, GetEnergyCrisisPolicies, GetOilStocksAnalysis, ListUkmtoIncidents.
  - Initial successes that later failed: GetGdeltTopicTimeline, ListCountryHeadlines, ListMediaPerspective, ListNewsPool, SearchClaimHeadlines, SearchHeadlineArchive, ListSatellites, GetPointPasses, GetCriticalMinerals.
  - ListClimateNews and GetOilInventories moved from implemented_needs_key to fetched.

### 2.6 Dashboard Page "Collector snapshot dashboard"
- URL: https://cursor.com/canvas/store-f0440f89-8b68-44d4-a35d-2ed82f4fbbd8/4c017d3a-4a36-442a-a950-9125456d2d27
- canvas_id: `4c017d3a-4a36-442a-a950-9125456d2d27`
- Created 11 Dec 2026 03:14 HKT. Last updated **11 Dec 2026 07:43 HKT** (`updatedAt 2026-12-10T23:43:20Z`), which is the update after the complete fetch.
- Source on disk: `/cursor/stores/user/canvases/4c017d3a-4a36-442a-a950-9125456d2d27/source.canvas.tsx`
- The tile-map fallback text ("The map can't be shown here, so its places are listed") was replaced by a drawn SVG world map. The map is equirectangular and based on Natural Earth 110m. The text no longer appears in the source, and the source has an inline `<svg>` captioned "Drawn world outline (Natural Earth 1:110m)…".
- Related files: `/workspace/drawn-map-component.tsx`, `/workspace/insert-map.tsx`, `/workspace/world-path.txt`, `/workspace/world-path-2.txt`, `/workspace/world-path-3.txt`, `/workspace/world-path-4.txt`, `/workspace/world-preview.png`.
- **The dashboard still shows the 07:36 HKT run: "fetched 96 … fetch failed 20".** It was **not** updated after the failure fixes.

### 2.7 Complete no-key fetch (11 Dec 2026, requested about 07:18 HKT)
- Output: `/workspace/complete-fetch/coverage-run/`. Generated `2026-12-10T23:36:09Z` = **07:36 HKT**. The log is `/workspace/complete-fetch/run.log`.

  | Status | Count |
  |---|---:|
  | fetched | 96 |
  | implemented_needs_key | 62 |
  | blocked_by_terms | 4 |
  | not_implementable | 88 |
  | fetch_failed | 20 |

  - Fetched content: 66 datasets, 18 official pages, 10 feeds, 1 metadata, 1 binary.
- The "complete" mode stores full response bodies. `_shrink()` in `httpclient.py` says "Complete-fetch mode: keep the full parsed body (no preview/omitted trimming)."
- **Size caps, verified from the snapshots:** 12 calls in fetched operations have `"truncated": true`.

  | Operation | Call | Stored bytes (= cap) |
  |---|---|---:|
  | GetCotPositioning | cftc_cot | 8,000,000 |
  | GetGoldIntelligence | cftc_cot (shared retrieval) | 8,000,000 |
  | GetChokepointHistory | portwatch_chokepoints_history | 250,000 |
  | GetChokepointStatus | portwatch_chokepoints_latest | 250,000 |
  | GetCountryPortActivity | portwatch_daily_ports | 250,000 |
  | GetCompanyEnrichment | sec_company_tickers | 250,000 |
  | GetCountryRisk | state_travel_advisories | 250,000 |
  | ListSecurityAdvisories | state_travel_advisories (shared) | 250,000 |
  | ListCyberThreats | cisa_kev | 200,000 |
  | ListFuelPrices | eia_retail_gasoline_xls | 200,000 |
  | GetBisCredit | bis_ws_tc | 180,000 |
  | ListSanctionsPressure | ofac_sdn_advanced | 150,000 |

  - The caps are per-call `max_bytes` values in `endpoints.py`. The default in `models.py` is `max_bytes: int = 8_000_000`.
  - `dashboard-data.json` says the "other truncated ops" were capped at 8,000,000 bytes. **That is inaccurate.** Their stored sizes are 150–250 KB. The dashboard text itself is correct: "12 were cut by a size cap: GetCotPositioning and GetGoldIntelligence at 8 MB, and the other 10 between 150 KB and 250 KB."
  - `dashboard-data.json` records `snapshot_stats: full 105, preview 0, truncated 12`, across 117 operation snapshots.
- The extra file `coverage-run/snapshots/_chokepoint_daily_suez_panama.json` is a supplemental PortWatch query for Suez and Panama only (60 feature rows, retrieved 07:38 HKT). It was made for the dashboard because the collector's chokepoint calls were truncated.

### 2.8 Diagnosis and fixes for the 20 failures (11 Dec 2026, from 08:03 HKT)
- The subset re-run of the 20 failures finished at **08:27 HKT** (`fix-failures/run.log`, `COVERAGE.md` generated 00:27:53Z). Result: 8 fetched, 12 failed.
- A serial GDELT retry at **08:37 HKT** (`gdelt-retry/`) fetched GetGdeltTopicTimeline and ListCountryHeadlines. SearchClaimHeadlines still got HTTP 429.
- A solo SearchClaimHeadlines retry at **08:43 HKT** (`gdelt-retry2/`) got HTTP 429 again.
- `DIAGNOSIS.md` and `coverage-merged.json` were written at 08:52 HKT.
- **Final reported result: 10 of 20 now fetch, and 10 still fail.** The dashboard was not updated.

---

## 3. Current state of code and data (verified from disk)

### 3.1 Local collector
- Path: `/workspace/complete-fetch/collector/`. It is a Python package `wmcollect` under `src/`.
- **It is not a git repository.** `git status` returns "fatal: not a git repository". So the local fixes were **not pushed** to Origin. Whether the Origin branch still has the pre-fix code was not checked.
- File modification times (HKT):
  - `cli.py` and `endpoints.py`: 08:13
  - `httpclient.py`: 08:28
  - everything else: 07:21–07:22
- `pyproject.toml` names `readme = "README.md"`, but there is no README in the local copy. `tests/` and `coverage/` are empty.

**Fixes present in the code:**

1. **Cookie jar** (`httpclient.py`, lines 12, 15, 59–61, 171). The requests go through an opener that keeps cookies:
   ```python
   from http.cookiejar import CookieJar
   from urllib.request import HTTPCookieProcessor, HTTPSHandler, Request, build_opener, urlopen
   ...
   # Cookie jar is required for hosts such as FAA ASPM that 302-loop until the session cookie is sent.
   self._cookie_jar = CookieJar()
   self._opener = build_opener(HTTPCookieProcessor(self._cookie_jar), HTTPSHandler(context=self._ssl))
   ...
   with self._opener.open(request, timeout=call.timeout) as response:
   ```
   robots.txt requests still use plain `urlopen`.

2. **Host spacing and retries** (`httpclient.py`):
   ```python
   HOST_DELAY = {
       "api.gdeltproject.org": 12.0,
       ...
   }
   DEFAULT_DELAY = 0.25
   ...
   while attempts < 5 and _should_retry(result):
   ```
   - `_should_retry` returns true for status 429 or 503, for errors starting with `timeout` or `network_error`, and for `gdelt_query_rejected`.
   - `_retry_pause` waits 30 s for 429, `gdelt_query_rejected`, or any `api.gdeltproject.org` host. It waits 8 s for 503, 3 s for `network_error`, and 2 s otherwise.
   - Up to 5 retries means up to 6 attempts in total.
   - Because 503 is retried, the ECB and NGA 503s are retried too. This repeats the same plain request and does not try to get past the check.
   - `_gdelt_rejected` treats a GDELT body starting with "please limit requests", "invalid mode", "must be surrounded", or "invalid query" as `gdelt_query_rejected`, even on HTTP 429.
   - `_BLOCK_MARKERS` includes "security check" and "just a moment". It only applies to responses with status below 400.

3. **WITS URL** (`endpoints.py`, about line 829):
   ```
   https://wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN/reporter/840/partner/000/product/020110/year/2022/datatype/reported
   ```
   with `params={"format": "JSON"}`. The note reads: "WITS TRAINS using the documented public example: reporter 840 (US), partner 000 (World/MFN), HS 020110, year 2022. Reporter 842 returned NoRecordsFound."
   - The original failing URL used `reporter/842/partner/156` (snapshot excerpt: `{}Not Found - NoRecordsFound`).

4. **USGS alternates** (`endpoints.py`, GetCriticalMinerals) request three URLs:
   - `USGS_MCS = "https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries"`
   - `"https://pubs.usgs.gov/publication/mcs2025"`
   - `"https://pubs.usgs.gov/periodicals/mcs2025/mcs2025.pdf"`, with `max_bytes=250_000`
   - GetMineralProduction also requests both MCS pages.

5. **`--only` flag** (`cli.py`):
   ```python
   run.add_argument("--only", nargs="+", default=None, help="Only fetch these WorldMonitor operation_id values.")
   ```
   Unknown IDs are reported as `unknown --only ids: …`. Other run options are `--catalog` (default `catalog/worldmonitor-free-alternatives.csv`), `--out` (default `coverage`), and `--workers` (default 6).

**How to run** (from `/workspace/complete-fetch/collector`):
```bash
# full no-key run
PYTHONPATH=src python3 -m wmcollect run --out /some/new/output/dir

# subset
PYTHONPATH=src python3 -m wmcollect run --only SearchClaimHeadlines ListAirportFlights --out /some/new/output/dir
```
- Always pass a new `--out`. The default `coverage/` is empty now, but reusing an existing output directory would overwrite it. Keep `coverage-run/` untouched.
- **Do not run fetches unless Andrew asks.**

**Operation status logic** (`runner.py`): an operation is `fetched` if **at least one** of its calls succeeds. Failed sibling calls are listed as "Partial failure". If no call succeeds and keys are missing, the status is `implemented_needs_key`.

### 3.2 The 20 failures, operation by operation

The original errors come from `coverage-run/coverage.json` (07:36 HKT). The final statuses come from `fix-failures/coverage-merged.json` (08:52 HKT) and were cross-checked against the snapshots.

| # | Operation | Source | Original error (07:36) | Diagnosed cause | Fix applied | Final status | Final snapshot |
|---|---|---|---|---|---|---|---|
| 1 | GetCarrierOps | FAA ASPM | `faa_aspm: http_302` (redirect "Object moved" to `https://www.aspm.faa.gov`) | The redirect looped unless the session cookie was kept | Cookie jar | **fetched** (200, official_page, 08:15 HKT) | `fix-failures/snapshots/GetCarrierOps.json` |
| 2 | ListAirportFlights | OpenSky Network REST API | `opensky_arrivals: network_error: [SSL: UNEXPECTED_EOF_WHILE_READING]` | TLS handshake dropped with no response. See the DNS caveat below | None (network-error retries did not help) | fetch_failed | `fix-failures/snapshots/ListAirportFlights.json` |
| 3 | GetAircraftDetails | OpenSky aircraft metadata | same SSL EOF | same | None | fetch_failed | `fix-failures/snapshots/GetAircraftDetails.json` |
| 4 | GetAircraftDetailsBatch | OpenSky aircraft metadata | same SSL EOF (shared retrieval with #3) | same | None | fetch_failed | `fix-failures/snapshots/GetAircraftDetailsBatch.json` |
| 5 | GetEcbFxRates | ECB Data Portal EXR | `ecb_usd_eur: http_503` (HTML title "Security Check") | Upstream security check | None; not bypassed | fetch_failed (503) | `fix-failures/snapshots/GetEcbFxRates.json` |
| 6 | GetEuFsi | ECB Data Portal CISS | `ecb_ciss: http_503` (Security Check) | same | None; not bypassed | fetch_failed (503) | `fix-failures/snapshots/GetEuFsi.json` |
| 7 | GetEuYieldCurve | ECB Data Portal yield curve | `ecb_aaa_10y: http_503` (Security Check) | same | None; not bypassed | fetch_failed (503) | `fix-failures/snapshots/GetEuYieldCurve.json` |
| 8 | GetCableHealth | NGA MSI broadcast warnings | `nga_broadcast_warnings: http_503` (apology page, `apology_objects/`) | Upstream 503 | None | fetch_failed (503) | `fix-failures/snapshots/GetCableHealth.json` |
| 9 | ListNavigationalWarnings | NGA MSI broadcast warnings | same 503 (shared retrieval with #8) | same | None | fetch_failed (503) | `fix-failures/snapshots/ListNavigationalWarnings.json` |
| 10 | GetGdeltTopicTimeline | GDELT DOC 2.0 | `gdelt_timeline: gdelt_query_rejected` (HTTP 429, "Please limit requests to one every 5 seconds") | Rate limit | 12 s GDELT spacing, 30 s retry pause; fetched on the 08:37 serial retry | **fetched** (200, 08:31 HKT) | `fix-failures/snapshots/GetGdeltTopicTimeline.json` (= `gdelt-retry/snapshots/`) |
| 11 | ListCountryHeadlines | GDELT DOC 2.0 | `gdelt_us_headlines: gdelt_query_rejected` (429) | Rate limit | same; fetched on the 08:37 serial retry | **fetched** (200, 08:33 HKT) | `fix-failures/snapshots/ListCountryHeadlines.json` (= `gdelt-retry/snapshots/`) |
| 12 | ListMediaPerspective | GDELT DOC 2.0 | `gdelt_source_country: gdelt_query_rejected` (429) | Rate limit | spacing and retries | **fetched** (200, 08:22 HKT) | `fix-failures/snapshots/ListMediaPerspective.json` |
| 13 | ListNewsPool | GDELT DOC 2.0 | `gdelt_economy: gdelt_query_rejected` (429) | Rate limit | spacing and retries | **fetched** (200, 08:23 HKT) | `fix-failures/snapshots/ListNewsPool.json` |
| 14 | SearchClaimHeadlines | GDELT DOC 2.0 | `gdelt_election: gdelt_query_rejected` (429) | Rate limit that persisted | spacing and retries; still 429 at 08:25, 08:37 and 08:43 HKT | fetch_failed (429) | `fix-failures/gdelt-retry2/snapshots/SearchClaimHeadlines.json` (latest) |
| 15 | SearchHeadlineArchive | GDELT DOC 2.0 | `gdelt_inflation_30d: gdelt_query_rejected` (429) | Rate limit | spacing and retries | **fetched** (200, 08:25 HKT) | `fix-failures/snapshots/SearchHeadlineArchive.json` |
| 16 | ListOrefAlerts | oref.org.il alerts | `oref_alerts: http_403` (CloudFront-style "403 ERROR … Request blocked.") | Upstream block | None; not bypassed | fetch_failed (403) | `fix-failures/snapshots/ListOrefAlerts.json` |
| 17 | ListSatellites | CelesTrak GP | `celestrak_stations: network_error: [SSL: UNEXPECTED_EOF_WHILE_READING]` | Transient TLS drop | network-error retry; the source was responding again | **fetched** (200, 08:17 HKT) | `fix-failures/snapshots/ListSatellites.json` |
| 18 | GetPointPasses | CelesTrak TLE | `celestrak_stations_tle: …SSL…EOF` (shared retrieval with #17) | same | same | **fetched** (200) | `fix-failures/snapshots/GetPointPasses.json` |
| 19 | GetCriticalMinerals | USGS MCS | `usgs_mcs: http_405` ("Human Verification", `awsWafC…`) | WAF human-verification challenge on `www.usgs.gov` | Official alternates on `pubs.usgs.gov` | **fetched** (binary; partial failure recorded, see below) | `fix-failures/snapshots/GetCriticalMinerals.json` |
| 20 | GetBilateralTariff | WITS UNCTAD TRAINS | `wits_trains: http_404` (`NoRecordsFound`) | Reporter code 842 in the query | URL changed to reporter 840 / partner 000 | **fetched** (200, 08:27 HKT) | `fix-failures/snapshots/GetBilateralTariff.json` |

"Final snapshot" gives paths relative to `/workspace/complete-fetch/`.

Details on individual rows:
- **GetCriticalMinerals call results:**
  - `usgs_mcs` (`www.usgs.gov`): HTTP 202 with an empty body, recorded as `empty_body`.
  - `usgs_mcs2025` (`pubs.usgs.gov` page): 200.
  - `usgs_mcs2025_file`: the follow-data-link step requested `https://pubs.usgs.gov/opensearch.xml` and got 404.
  - `usgs_mcs2025_pdf`: 200, **stored truncated at 250,000 bytes**. The page itself lists the PDF as 9.94 MB.
  - The snapshot detail reads "Partial failure: usgs_mcs: empty_body; usgs_mcs2025_file: http_404".
- **SearchClaimHeadlines:** every saved attempt used the quoted query `query=%22election%22`. `DIAGNOSIS.md` says a plain `election` query was also rejected, but **no saved response for the plain query was found**.
- **Stale file:** `fix-failures/COVERAGE.md` and `fix-failures/run.log` still show the 08:27 result (fetched 8, fetch_failed 12). `fix-failures/coverage.json` was rewritten at 08:52 and now shows 10/10, the same as `coverage-merged.json`.
- **Empty folder:** `fix-failures/diag/` is empty.

### 3.3 Caveats to record honestly

- **OpenSky DNS.**
  - `DIAGNOSIS.md` says OpenSky "resolves via fake-ip `198.18.128.8`" and gives a "real A" of `194.209.200.34`. The 194.x address was not independently verified and was not told to Andrew.
  - **Checked at report time (11 Dec 2026, 09:45 HKT) with `getent`:** `opensky-network.org` resolved to **`198.18.128.1`**, not 198.18.128.8.
  - The box resolver is `198.18.0.53`. Every hostname tested resolved into 198.18.128.x, in sequence: opensky .1, celestrak.org .2, ECB .3, GDELT .4, NGA .5, oref .6, www.usgs.gov .7, **pubs.usgs.gov .8**, WITS .9, aspm.faa.gov .10, www.aspm.faa.gov .11, example.com .12.
  - So the 198.18.128.x addresses are assigned by the local egress resolver to **all** hosts. They say nothing specific about OpenSky, and the number recorded earlier was probably just whatever that host was assigned at the time. `dig` is not installed, and no public DNS lookup was made, so the real OpenSky address remains unverified.
  - The diagnosis also says the TLS drop happened with urllib, curl and openssl. That was not re-tested here.
- **GDELT "IP penalty".** `DIAGNOSIS.md` says the spacing "was present but too tight under load / IP penalty". An IP-level penalty was **not proven**. All that is established is that GDELT returned 429 with the "one every 5 seconds" message.
- **Why SearchClaimHeadlines kept failing is unknown.** It is not clear why this one GDELT query kept getting 429 while the other five succeeded with the same spacing.
- **WITS result is not the US–China tariff.**
  - The successful query is reporter 840 (United States), partner 000 (World), HS 020110, 2022.
  - The observation value is **9.84432315826416**.
  - This is the US most-favoured-nation / World rate, **not the US–China bilateral tariff**.
  - The parent conversation reports that reporter 840 with partner 156 (China) also returned 404 NoRecordsFound. No saved response for that test was found on disk.
- **USGS.** The PDF is stored truncated at 250 KB (see 3.2).
- **No bypassing.** The ECB Security Check (503), the Oref 403 "Request blocked", and the USGS Human Verification challenge were not bypassed. The USGS operation succeeded only through the official `pubs.usgs.gov` pages.

### 3.4 Merged status (derived, not a fresh full run)

This folds the 10 recovered fetches from `fix-failures/coverage-merged.json` into the 07:36 HKT run:

| Status | 07:36 run | Derived merged |
|---|---:|---:|
| fetched | 96 | **106** |
| fetch_failed | 20 | **10** |
| implemented_needs_key | 62 | 62 |
| blocked_by_terms | 4 | 4 |
| not_implementable | 88 | 88 |
| Total | 270 | 270 |

- Derived fetched content: datasets 74, official pages 19, feeds 10, metadata 1, binary 2. The 10 recovered operations are 8 datasets, 1 official page (GetCarrierOps) and 1 binary (GetCriticalMinerals).
- The 10 still failing are SearchClaimHeadlines, the 3 OpenSky calls, the 3 ECB calls, the 2 NGA calls, and ListOrefAlerts.

### 3.5 Keys, blocked-by-terms reasons, and product-only gaps (from `coverage-run/COVERAGE.md`)

**Key environment variables.** Operations waiting on each key:

| Variable | Operations |
|---|---:|
| `FRED_API_KEY` | 10 |
| `COINGECKO_API_KEY` | 6 |
| `EIA_API_KEY` | 6 |
| `FINNHUB_API_KEY` | 5 |
| `ALPHAVANTAGE_API_KEY` | 4 |
| `AMADEUS_CLIENT_ID` / `AMADEUS_CLIENT_SECRET` | 4 |
| `UN_COMTRADE_API_KEY` | 4 |
| `WTO_SUBSCRIPTION_KEY` | 4 |
| `CLOUDFLARE_API_TOKEN` | 3 |
| `HDX_APP_IDENTIFIER` | 2 |
| `IOM_DTM_API_KEY` | 2 |
| `NASA_FIRMS_MAP_KEY` | 2 |
| `OPENAQ_API_KEY` | 2 |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` | 2 |
| `RELIEFWEB_APPNAME` | 2 |
| `WINDY_API_KEY` | 2 |
| `AISSTREAM_API_KEY` | 1 |
| `COPERNICUS_CLIENT_ID` / `COPERNICUS_CLIENT_SECRET` | 1 |
| `EARTHDATA_TOKEN` | 1 |
| `EMBER_API_KEY` | 1 |
| `GIE_AGSI_API_KEY` | 1 |
| `GITHUB_TOKEN` | 1 |
| `GOOGLE_FACTCHECK_API_KEY` | 1 |
| `MAXMIND_LICENSE_KEY` | 1 |
| `SAM_GOV_API_KEY` | 1 |
| `TELEGRAM_BOT_TOKEN` | 1 |
| `TRADE_GOV_API_KEY` | 1 |
| `UCDP_ACCESS_TOKEN` | 1 |
| `USDA_FAS_API_KEY` | 1 |
| `USPTO_API_KEY` | 1 |

- No keys were set for any run. Andrew has not provided any.
- ListGulfQuotes is `implemented_needs_key` (needs `EIA_API_KEY`). Its snapshot also records that its keyless ECB FX component failed with `ecb_usd_eur: http_503`.

**Blocked by terms (4):**
- `ListAcledEvents`: ACLED's Open tier does not include API access; access is granted by organization. The API is not called and the site is not scraped.
- `ListIranEvents`: LiveUAMap is not an open API and is not scraped. The ACLED substitute has the same organization-gated terms.
- `GetDefenseIndustrialBase`: SIPRI arms-transfer files are available only after accepting SIPRI terms. There is no unauthenticated API, and the click-wrap download is not automated.
- `ListUnrestEvents`: the verified layer is ACLED, which is organization-gated. GDELT is not used to get around that restriction.

**Not implementable (88):** product-only operations, listed by service in `coverage-run/COVERAGE.md`. The largest groups are IntelligenceService 17, SupplyChainService 12, CompanyMonitoringService 10, MarketService 7 and NewsService 7.

---

## 4. Open items and possible next steps (none of these has been requested by Andrew)

1. **Update the dashboard** with the 10 recovered fetches, if Andrew wants it. The dashboard currently reflects the 07:36 run.
2. **Retry the remaining 10 later:** SearchClaimHeadlines (GDELT 429), 3× OpenSky (TLS drop), 3× ECB (Security Check 503), 2× NGA (503), and Oref (403). The ECB and Oref blocks must not be bypassed. Any retry should be polite and spaced out.
3. **Look for a US–China WITS series that has records**, for example a different year, product, or WITS endpoint. Any such URL must be checked against WITS documentation and not invented.
4. **Push the local fixes to the Origin branch** `cursor/open-collector-e893`, if Andrew wants them saved there. The local copy is not a git checkout, so this needs a proper checkout or clone first.
5. **Keys:** the key-required sources (62 operations) stay untouched unless Andrew provides keys and asks for them to be used.
6. **Truncation:** the 12 size-capped payloads, plus the USGS PDF at 250 KB, could be re-fetched with higher caps if full bodies are needed.
7. **Fix the inaccurate cap note** in `dashboard-data.json` ("8,000,000 bytes" for the other truncated ops). The real caps are 150–250 KB.

---

## 5. File index

**Research and mapping**
| Path | Contents |
|---|---|
| `/workspace/worldmonitor-free-alternatives.md` | Alternatives brief, 21 Nov 2026: counts, gaps, service-by-service mapping, caveats, citations |
| `/workspace/worldmonitor-free-alternatives.csv` | 270-row map: service, method, path, operation_id, alternative, access, fit, licence notes, confidence |
| `/workspace/worldmonitor-ops.json` | 270 operations parsed from the OpenAPI bundle |
| `/workspace/worldmonitor-ops-detailed.json` | Same, with parameters and extensions |
| `/workspace/worldmonitor-ops-full.txt`, `/workspace/worldmonitor-ops-descriptions.txt` | Text dumps of the operations |
| `/workspace/wm-desc/` | Per-service operation descriptions (50 files) |
| `/workspace/wm-build/` | Build parts `part01–09.json`, `urls.txt`, `url-checks.tsv` (URL check results) |
| `/home/box/agent-data/agents/e00593e1-8f77-4328-8878-f3c1262d2917/attachments/` | Andrew's attached OpenAPI YAML, plus copies of the CSV and MD (identical to `/workspace`) |

**Initial test run (partial copies)**
| Path | Contents |
|---|---|
| `/workspace/collector-snapshots/` | 88 snapshot JSON files from the initial run (preview-truncated), `coverage.json.partial` (first 256 KiB of the initial coverage.json, generated 00:32 HKT), `viz_payload.json`, `_names.txt`, `_need.txt`, `_decode.py`, `_extract.py` |

**Complete fetch, 07:36 HKT**
| Path | Contents |
|---|---|
| `/workspace/complete-fetch/run.log` | Full-run log: one line per operation, then the counts |
| `/workspace/complete-fetch/coverage-run/COVERAGE.md` | Coverage report: counts, key table, 20 failures, blocked reasons, 88 product-only operations |
| `/workspace/complete-fetch/coverage-run/coverage.json` / `.csv` / `.sqlite` | Per-operation status records |
| `/workspace/complete-fetch/coverage-run/snapshots/` | 117 operation snapshots plus `_chokepoint_daily_suez_panama.json` |
| `/workspace/complete-fetch/dashboard-data.json` | Data used for the dashboard (07:36 run); includes the inaccurate cap note |

**Failure fixes, 08:05–08:52 HKT**
| Path | Contents |
|---|---|
| `/workspace/complete-fetch/fix-failures/DIAGNOSIS.md` | Diagnosis of the 20 failures (includes the unverified DNS and "IP penalty" statements) |
| `/workspace/complete-fetch/fix-failures/coverage-merged.json` | Merged 20-operation result: 10 fetched, 10 failed |
| `/workspace/complete-fetch/fix-failures/coverage.json` | Rewritten at 08:52 to 10/10 |
| `/workspace/complete-fetch/fix-failures/COVERAGE.md`, `run.log`, `coverage.csv`, `coverage.sqlite` | 08:27 subset run: 8 fetched, 12 failed |
| `/workspace/complete-fetch/fix-failures/snapshots/` | 20 snapshots. GetGdeltTopicTimeline and ListCountryHeadlines were overwritten by the 08:37 retry |
| `/workspace/complete-fetch/fix-failures/gdelt-retry/` | 08:37 retry of 3 GDELT operations: 2 fetched, 1 failed |
| `/workspace/complete-fetch/fix-failures/gdelt-retry2/` | 08:43 solo SearchClaimHeadlines retry: failed |
| `/workspace/complete-fetch/fix-failures/diag/` | Empty |

**Collector code**
| Path | Contents |
|---|---|
| `/workspace/complete-fetch/collector/src/wmcollect/` | `httpclient.py`, `endpoints.py`, `cli.py` (modified), plus `runner.py`, `classify.py`, `keyed.py`, `catalog.py`, `report.py`, `models.py`, `redact.py` |
| `/workspace/complete-fetch/collector/catalog/` | Copy of the alternatives CSV/MD and `openapi-operation-index.json` |
| `/workspace/complete-fetch/collector/pyproject.toml` | Package metadata |

**Dashboard**
| Path | Contents |
|---|---|
| https://cursor.com/canvas/store-f0440f89-8b68-44d4-a35d-2ed82f4fbbd8/4c017d3a-4a36-442a-a950-9125456d2d27 | "Collector snapshot dashboard" Page (canvas_id `4c017d3a-4a36-442a-a950-9125456d2d27`) |
| `/cursor/stores/user/canvases/4c017d3a-4a36-442a-a950-9125456d2d27/source.canvas.tsx` | Dashboard source, last updated 07:43 HKT |
| `/workspace/drawn-map-component.tsx`, `/workspace/insert-map.tsx`, `/workspace/world-path*.txt`, `/workspace/world-preview.png` | Drawn SVG map component and path data |

**This report:** `/workspace/handoff/worldmonitor-case-handoff.md`

Unrelated: `/workspace/hk-income-factcheck/` holds Hong Kong income fact-check files and is not part of this case.

---

## 6. Instructions for the next agent

- Work for Andrew (Hong Kong, UTC+8). Report times in HKT.
- Be concise, cite sources with dates, and do not invent URLs or "free" claims.
- Keep official upstreams separate from product-only WorldMonitor features. Label proxies as proxies.
- This is not investment advice and not a licence opinion.
- Do not bypass captchas, WAFs, Cloudflare, Security Check, or Human Verification pages. This covers ECB, Oref and www.usgs.gov.
- Do not add or use API keys unless Andrew asks. Leave key-required sources alone when no key is set.
- Do not call WorldMonitor's own API.
- Before changing anything, confirm with Andrew. That includes updating the dashboard, re-running fetches, pushing to Origin, and raising size caps.
- Treat the local collector as the only copy of the fixes. It is not under git, so keep backups before editing.
- Write new run outputs to new directories, and keep `coverage-run/` and `fix-failures/` as the record.
- Treat the derived merged counts (106 fetched / 10 failed) as derived. Label them that way until a fresh full run confirms them.

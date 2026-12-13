# Building our own analogues of the 88 not-implementable WorldMonitor operations

**Assessment only — 12 December 2026, Asia/Hong_Kong (HKT, UTC+8).**  
**Scope:** the 88 operations with collector status `not_implementable` in `/workspace/complete-fetch/full-retest-20261212/coverage.json` (full retest finished **11:21 AM HKT, 12 Dec 2026**). Count confirmed: **88 / 270**.  
**Assumption:** we implement functions/data analysis ourselves, rather than hunting for an existing public API that already is the WorldMonitor product.  
**Constraint:** this is an **independent analogue**, not a clone. WorldMonitor formulas, prompts, account state, and vendor payloads are unpublished or proprietary. We do **not** claim exact recreation of the 88 products.

Sources used: coverage.json/csv; `worldmonitor-free-alternatives.csv/.md` (21 Nov 2026); `worldmonitor-ops-detailed.json`; `/workspace/wm-desc/`; collector + full-retest snapshots; handoff notes. The full OpenAPI YAML attachment is private to the parent agent on this box; response-field detail here comes from operation descriptions and the alternatives map, not from a fresh schema dump. Do not invent methodology details the OpenAPI does not state.

Companion table: `/workspace/not-implemented-build/assessment.csv` (one row per operation).

---

## Overall conclusion

About **one third** of the 88 (~28–30) are **product plumbing or disabled surfaces** (company-monitoring still disabled pending #6003, leads, feedback, batch, webhooks, dashboard bootstrap, operator news review, Wingbits config flag, deprecated `RecordBaselineSnapshot`). Those are **not worth building** if the goal is analysis rather than product parity.

The remaining ~58–60 are mostly WorldMonitor’s **judgment layer**: scorecards, chokepoint/route/shock models, China composites, country/regional intel packs, LLM/embeddings products, forecast/scenario engines, market composites, curated shortage registries, and watched-site imagery packaging. Many have **usable inputs already in the collector** (PortWatch chokepoints, China macro snapshot, demographics, minerals, military flights, GPS interference, prediction markets, physical premiums, headlines, pipelines/storage lists) or behind **free keys** (FRED, Comtrade, food stocks, energy profiles). What we lack is **published methodology**, **history stores**, **curation**, and in two cases **licensed/paid feeds** (official S&P 500 constituents for breadth; X firehose for `ListXFeed`).

**Workload (estimates, one capable engineer who already has this collector):**

| Scope | One-time person-days (estimate) | Notes |
|---|---:|---|
| Plumbing only (skip) | **0** | Do not build for analysis goals |
| Shared warehouse (W1) + high-value analysis core (W2 scorecards, W3 chokepoint/shock, W5 FRED composites, W6 baselines/fusion) | **~110–200** | Best cost/value if goal is judgment on top of evidence |
| Core + China + country/regional packs + selective LLM + market proxies + orbital registry | **~180–300** | Still analogues, not WM clones |
| Everything including full forecast/scenario engine and continuous curated registries | **~250–400+** | Plus **months of calendar time** for forecast calibration and ongoing curation FTE |

**Main blockers:** unpublished WM formulas; account-scoped state; S&P constituent licensing (`GetMarketBreadthHistory`); paid X API (`ListXFeed`); commercial war-risk/freight tables; human curation for fuel-shortage/energy-disruption registries; model spend and hallucination risk for LLM briefs; Oref and some upstreams already flaky in the collector.

Consistent with the 22 Nov judgment: the **182 usable operations are the evidence layer**; these **88 are mostly the judgment layer plus plumbing**.

---

## Counts

### Collector status (12 Dec 2026 retest)

| Status | Count |
|---|---:|
| fetched | 108 |
| implemented_needs_key | 62 |
| fetch_failed | 8 |
| blocked_by_terms | 4 |
| **not_implementable** | **88** |

Among the 88 (from alternatives map fields): **86** `fit=product_only`; **80** `access=none`; **78** both. The two non-`product_only` rows are `GetFearGreedIndex` and `GetMarketBreadthHistory` (`fit=partial`, still `access=none`).

### By kind (this assessment)

| Kind | Count | Meaning |
|---|---:|---|
| analysis | 50 | Score, model, brief, forecast, fusion, or curated analytical product |
| plumbing | 31 | Account CRUD, batch, webhooks, bootstrap, operator review, job triggers, caches, config flags |
| mixed | 7 | Facade or registry that mixes packaging with some analysis |

### By difficulty

| Difficulty | Count | Typical reason |
|---|---:|---|
| low | 19 | Thin wrapper, store, or skip |
| medium | 35 | Clear inputs; formula/taxonomy we must design |
| high | 27 | Multi-source fusion, unpublished method, or curation |
| very_high | 7 | Nowcast/forecast engines, vendor route stacks, cost/war-risk, or paid-firehose gaps |

### Flags called out in OpenAPI / notes

- **Disabled pending #6003:** all 10 `CompanyMonitoringService` operations.
- **Deprecated and disabled:** `RecordBaselineSnapshot` (HTTP 403 by design).
- **Not in the 88:** `ListIranEvents` is `blocked_by_terms` (LiveUAMap), not `not_implementable`.

### Skip vs build-for-analysis

| | Count |
|---|---:|
| Marked skip_for_analysis in CSV | 30 |
| Candidates for analysis analogues | 58 |

---

## Workstreams (shared work counted once)

Person-day ranges below are **workstream totals**, not the sum of per-operation CSV estimates (those show relative size inside a shared build).

| ID | Workstream | Ops | Difficulty | One-time pd (est.) | Ongoing | Build for analysis? |
|---|---|---:|---|---:|---|---|
| W0 | Product plumbing & disabled surfaces | 28 | low–medium | 0 (skip) | — | **No** |
| W1 | Shared indicator & event warehouse (infra) | 0 | medium | **20–35** | Data refresh | **Yes — prerequisite** |
| W2 | Resilience + five-factor + bloc scorecards | 6 | high | **25–45** | Quarterly recompute | **Yes** |
| W3 | Chokepoint / route / shock / vulnerability models | 11 | high–very_high | **40–70** | Daily/monthly refresh | **Yes** |
| W4 | China nowcast & decision composites | 2 | high–very_high | **25–45** | Weekly/monthly | **Yes if China focus** |
| W5 | FRED economic-stress & macro-signal composites | 2 | medium | **5–10** | Daily | **Yes — quick win** |
| W6 | Temporal baselines, anomalies, cross-source fusion, theater posture | 4 | medium–high | **20–40** | Continuous ingest | **Yes** |
| W7 | Curated fuel-shortage & energy-disruption registries | 3 | medium–high | **15–30** | **Human curation** | Only if willing to curate |
| W8 | Country/regional intel packaging (coverage, timeline, snapshot, regime, history, signal families) | 6 | medium–high | **25–45** | 6-hourly/daily jobs | **Yes after W2/W6** |
| W9 | LLM & embeddings products (classify, briefs, summarize, deduct, implications, stock analysis, vector search) | 10 | medium–high | **30–55** | **Model $** + eval | Selective |
| W10 | Forecast & scenario engine | 8 | high–very_high | **45–80** | Hourly jobs; **months to calibrate** | Defer |
| W11 | Market composites & technical backtests | 5 | medium–high | **20–35** | Daily prices | Partial (breadth = proxy only) |
| W12 | Orbital watched-site registry & imagery packaging | 2 | high | **15–30** | Site curation | Optional |
| W13 | Monitored X feed | 1 | very_high | N/A without paid X | API fees | **No / paid only** |

**`GetChinaCorridorControlTowers`** is counted in **W3** (corridor composition on logistics caches), not W4.  
**`ComputeEnergyShockScenario`** and **`RouteIntelligence`** are in **W3**.  
**`GetResilienceRuntimeManifest`** is in **W0** (engineering metadata).

### Implied totals (shared-aware)

- **Analysis core (W1+W2+W3+W5+W6):** ~**110–200** person-days.  
- **Core + W4 + W8 + selective W9/W11 + W12:** ~**180–300**.  
- **Full suite including W7+W10:** ~**250–400+**, plus ongoing curation and model spend.  
- **W0+W13:** treat as **0** for analysis goals.

---

## What “building it ourselves” means, by layer

1. **Evidence (mostly already mapped in the 182):** FRED, PortWatch, Comtrade, World Bank/FAO/USDA, OpenSky-style flights, GDELT/headlines, UCDP, FIRMS, AIS, prediction markets, etc. Many snapshots already under `full-retest-20261212/snapshots/`.
2. **Warehouse (W1):** normalize those into country/day and chokepoint/commodity tables with provenance and as-of timestamps (needed for no-lookahead claims).
3. **Judgment (W2–W6, W8, W11):** publish **our** formulas, taxonomies, and confidence rules. Outputs will **differ** from WorldMonitor by design.
4. **Generation (W9–W10):** LLM/embeddings/forecasts on top of (3). Highest variance and cost.
5. **Curation (W7, W12, parts of W8):** humans in the loop; workload is calendar/FTE, not only build days.

---

## Sequencing (sensible order)

1. **W5 FRED composites** — small, high clarity once a FRED key exists; teaches composite discipline.  
2. **W1 warehouse** — harden joins for indicators, trade, chokepoints, activity counts.  
3. **W2 scorecards** — resilience + five-factor + bloc; document weights; compare publicly to INFORM/ND-GAIN as *different* benchmarks.  
4. **W3 chokepoint graph** — exposure indexes and energy-shock scenarios first; defer war-risk/freight/`GetRouteExplorerLane` vendor-parity.  
5. **W6 baselines → anomalies → fusion → theater** — needs weeks of count history (calendar time).  
6. **W8 packaging** — country history/timeline/snapshot once scores and events exist.  
7. **W4 China** — only if China is a priority; nowcast methodology is research-grade.  
8. **W9 selective** — `SummarizeArticle` and `ClassifyEvent` early; briefs/deduction after retrieval quality is good.  
9. **W11** — physical-divergence and Fear & Greed proxy; **breadth only as non-S&P universe**.  
10. **W7 / W12** — only with explicit curation budget.  
11. **W10** — last; without a long forecast archive, scorecards are empty theater.  
12. **Never for analysis goals:** W0 plumbing, disabled company-monitoring, `ListXFeed` without paid X.

---

## Not worth building (if goal is analysis)

Quote these operation ids as skip:

- Entire company-monitoring set: `CreateMonitoredCompany`, `GetCompanyCoverage`, `GetCompanyMaterialEvent`, `GetCompanyMonitoringStatus`, `ImportMonitoredCompanyBatch`, `ListCompanyEventChanges`, `ListCompanyEventImpacts`, `ListMonitoredCompanies`, `SetMonitoredCompanyState`, `UpdateMonitoredCompany` (disabled #6003).  
- Intake/ops: `RegisterInterest`, `SubmitContact`, `SubmitReport`, `SubmitErrorReport`, `ListErrorReports`, `ReviewErrorReport`, `ListSentAlerts`.  
- Platform: `ExecuteBatch`, `GetBootstrapData`, `ListWebhooks`, `RegisterWebhook`, `GetWingbitsStatus`, `GetConsumerPriceFreshness`, `GetResilienceRuntimeManifest`, `GetSummarizeArticleCache`, `ListLabelChanges`, `GetGivingSummary`.  
- Dead: `RecordBaselineSnapshot`.  
- Blocked feed: `ListXFeed`.  
- Job-trigger only (unless building W10): `TriggerSimulation`.

---

## Main blockers (cannot match)

| Blocker | Operations affected (examples) |
|---|---|
| Unpublished WM methodology / weights / prompts | Scorecards, stress indexes, shock models, briefs, forecasts |
| Account-scoped product state | Company monitoring, sent alerts, webhooks, leads |
| Licensed S&P 500 constituents | `GetMarketBreadthHistory` (proxy universe only) |
| Paid X API / no free firehose | `ListXFeed` |
| Commercial war-risk & freight | `GetCountryCostShock`, `GetRouteExplorerLane`, parts of `RouteIntelligence` |
| Human curation at global scale | `ListFuelShortages`, `GetFuelShortageDetail`, `ListEnergyDisruptions`, watched sites |
| Clock time for history & calibration | Baselines, intel timeline, forecast scorecard |
| Upstream collector gaps | Oref 403, some ECB/OpenSky failures — fusion quality capped |

---

## Per-workstream detail (short)

### W0 — Plumbing (28)
Account CRUD, marketing intake, feedback, batch, webhooks, bootstrap cache, operator news review, Wingbits flag, consumer-scrape freshness, giving snapshot, resilience runtime manifest, article-summary cache, deprecated baseline writer. **Skip for analysis.**

### W2 — Scorecards (6)
`GetResilienceScore`, `GetResilienceIndicators`, `GetResilienceRanking`, `GetFiveFactorScorecard`, `ListFiveFactorScorecards`, `GetBlocScorecard`.  
Inputs partially available (`GetDemographicsCapability` fetched; `GetFoodStocks` / energy profiles need keys; minerals fetched). OpenAPI describes pillars (food/energy/demographics/technology/defense for five-factor) but **not** the 1–5 mapping or resilience formula. Build transparent analogues; cite INFORM/ND-GAIN as different public composites.

### W3 — Chokepoint / route / shock (11)
`GetBypassOptions`, `GetChinaCorridorControlTowers`, `GetChokepointDependencies`, `GetCountryChokepointIndex`, `GetCountryCostShock`, `GetCountryVulnerabilities`, `GetMultiSectorCostShock`, `GetRouteExplorerLane`, `ListVulnerabilityRankings`, `RouteIntelligence`, `ComputeEnergyShockScenario`.  
Shared graph from PortWatch (fetched) × Comtrade (needs key). Hardest pieces: war-risk, freight, bypass cost rankings, vendor route explorer payload.

### W4 — China (2)
`GetChinaActivityNowcast`, `GetChinaDecisionSignals`.  
`GetChinaMacroSnapshot` already fetched. Nowcast claims “deterministic, no-lookahead” but method unpublished. The OpenAPI description does not list the six domains, but the example payload does: `macro`, `policy-enforcement`, `cross-strait-activity`, `corporate-disclosures`, `corridor-conditions`, and `activity-nowcast`. How each domain is scored is still unpublished.

### W5 — FRED composites (2)
`GetEconomicStress` (six FRED series → 0–100), `GetMacroSignals` (seven signals → BUY/CASH/UNKNOWN).  
`GetEconomicStress` series IDs and weights are unpublished; the FRED path is `implemented_needs_key`. `GetMacroSignals` is not a FRED composite: the response schema names liquidity (JPY 30-day change), flow structure (BTC vs QQQ), macro regime (QQQ vs XLP), BTC technical trend, Bitcoin hash rate, Mayer-multiple momentum, and crypto Fear & Greed. Fastest path to an honest in-house stress composite; the macro-signal analogue needs market and crypto prices.

### W6 — Baselines & fusion (4)
`GetTemporalBaseline`, `ListTemporalAnomalies`, `ListCrossSourceSignals`, `GetTheaterPosture`.  
Need multi-month activity history. GPS interference and military flights/USNI already fetched; Oref remains a weak leg.

### W7 — Curated registries (3)
`ListFuelShortages`, `GetFuelShortageDetail`, `ListEnergyDisruptions`.  
Severity is **authored at curation time**, not derived. Pipeline/storage lists fetched; still no global official shortage API.

### W8 — Country/regional packaging (6)
`GetCountryCoverage`, `GetCountryHistory`, `GetCountrySignalObservations`, `GetIntelTimeline`, `GetRegimeHistory`, `GetRegionalSnapshot`.  
Depends on W2 scores + event warehouse. `GetCountryHistory` references **CII**, the Composite Instability Index. The schema names four components (news activity, domestic unrest, armed conflict from ACLED/GDELT/OREF, and military activity) but not the weights. Collected risk snapshots are INFORM and travel-advisory proxies, not CII values. Regime log is WM’s own `regime_changed` detector, not V-Dem/Polity.

### W9 — LLM & embeddings (10)
`ClassifyEvent`, `DeductSituation`, `GetCountryIntelBrief`, `GetRegionalBrief`, `SummarizeArticle`, `ListMarketImplications`, `AnalyzeStock`, `GetStockAnalysisHistory`, `SearchIntelHistory`, `GetSimilarEvents`.  
OpenAPI does **not** list the 14 event categories. Treat taxonomies/prompts as ours. Vector search needs a populated W8 timeline first.

### W10 — Forecast & scenario (8)
`GetForecasts`, `GetForecastScorecard`, `GetSimulationPackage`, `GetSimulationOutcome`, `TriggerSimulation`, `ListScenarioTemplates`, `RunScenario`, `GetScenarioStatus`.  
Polymarket/Metaculus are odds building blocks only (`ListPredictionMarkets` fetched). Full engine is large and calibrates on calendar time.

### W11 — Market composites (5)
`GetFearGreedIndex`, `GetMarketBreadthHistory`, `GetPhysicalDivergenceIndex`, `BacktestStock`, `ListStoredStockBacktests`.  
Physical premiums already fetched → divergence is natural. Breadth: **free-universe proxy only**.

### W12 — Orbital (2)
`GetCountryImageryEvidence`, `GetWatchedSiteImagery`.  
Pass/imagery building blocks fetched; watched-site registry and “confirmed change” are the product.

### W13 — X (1)
`ListXFeed` — permalinks/facts from monitored accounts; post text withheld (R4). No credible free substitute.

---

## Caveats

- **Estimates only.** Ranges assume one strong engineer familiar with this collector; a team can parallelize W5/W11 with W1 but W2/W3/W8 are sequential on the warehouse.  
- **Analogues ≠ clones.** Any score we ship should be labeled with **our** methodology version.  
- **Not investment advice.** Especially `GetMacroSignals`, `AnalyzeStock`, `ListMarketImplications`, forecasts.  
- **Not a license opinion.** S&P, X, ACLED, retailer scraping, and commercial war-risk each need their own counsel if pursued.  
- **OpenAPI private to parent this run:** if exact response schemas are required for implementation planning, parent should copy the YAML into `/workspace`.  
- **Disabled/deprecated ops** are included in the 88 for completeness but contribute **0** useful analysis work.

---

## File paths

- This brief: `/workspace/not-implemented-build/assessment.md`  
- Per-operation table: `/workspace/not-implemented-build/assessment.csv`  
- Coverage source: `/workspace/complete-fetch/full-retest-20261212/coverage.json`  
- Alternatives map: `/workspace/worldmonitor-free-alternatives.md`, `.csv`  
- Ops descriptions: `/workspace/worldmonitor-ops-detailed.json`, `/workspace/wm-desc/`

# Local analogues for 88 product-only operations

Generated 2026-12-12T05:23:26Z.

Branch: `cursor/local-product-analogues-565e`.

Module: `wmcollect.products` (`src/wmcollect/products`).

These operations are not part of `wmcollect run`. The fetch command still records them as `not_implementable` and does not call this module. Run the analogues separately:

```bash
PYTHONPATH=src python3 -m wmcollect products
```

That command reads `coverage/snapshots`, updates `data/products.sqlite`, and writes this report plus one JSON envelope per operation under `coverage/products/`.

WorldMonitor's API is not called. Scores, briefs, and indexes in the envelopes are this collector's formulas. Each envelope sets `local_analogue` true and `worldmonitor_product` false. The 51 operations reported as implemented are classified in `coverage/IMPLEMENTED-51.md`.

AI provider, model, embedding provider, embedding model, base URL, and the API-key environment-variable name are read from `config/ai.example.json` (or `--ai-config`), then overridden by `WM_AI_PROVIDER`, `WM_AI_MODEL`, `WM_AI_EMBEDDING_PROVIDER`, `WM_AI_EMBEDDING_MODEL`, `WM_AI_BASE_URL`, `WM_AI_API_KEY_ENV`, `WM_AI_EMBEDDING_BASE_URL`, and `WM_AI_EMBEDDING_API_KEY_ENV`, then by the matching `--ai-*` flags. No model is hardcoded. If chat or embeddings are not configured, those operations return `needs_ai_config` and do not invent model text. Stored AI rows keep the provider and model that produced them.

OpenAI-compatible base URLs cover OpenRouter, OpenAI, and Ollama. `gemini` and `anthropic` are direct adapters. Anthropic is chat-only; embeddings need `openai-compatible` or `gemini`. The `fake` provider is for tests.

## Status counts

| Status | Operations |
|---|---:|
| implemented | 51 |
| implemented as proxy | 17 |
| implemented but needs an AI key/config | 9 |
| implemented but needs a data key | 4 |
| not meaningfully implementable | 7 |
| not finished | 0 |

Operations: **88**.

## implemented

### `CreateMonitoredCompany`

name is required; nothing was stored

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `ExecuteBatch`

5 succeeded, 0 failed

Runs up to 20 local analogue GET handlers in this process. It does not call WorldMonitor. Nested ExecuteBatch calls are rejected.

### `GetBlocScorecard`

no scores emitted

Each pillar is a 0-100 warehouse series named pillar:<factor> for that country, mapped to a 1-5 band (5 at 80 or above, 4 at 60, 3 at 40, 2 at 20, else 1). Global FAO, US debt, and population size are not reused as pillar scores. SIPRI defense files are blocked on the fetch path and are not downloaded here. When no pillar series is stored, the scorecard is unavailable and no 1-5 number is emitted. Presets are local samples (east-asia-sample, gulf-sample, europe-sample), not WorldMonitor blocs.

### `GetBootstrapData`

20 keys, 0 missing

Bundles short JSON summaries of collector snapshots. Fast tier returns at most 20 keys. This is not a WorldMonitor dashboard cache, and no dashboard is served.

### `GetChinaActivityNowcast`

official_missing; stored headline count 0 is not an index

No-lookahead comparison of warehouse series china:official and china:proxy:* dated on or before generatedAt. The gap is official minus the mean of the proxy indexes, and only when both exist in index points. A headline count is stored as a proxy family but is not subtracted from an official index. No number is emitted when the official series is absent.

No nowcast number is produced unless both an official index and at least one proxy index are stored.

### `GetChinaCorridorControlTowers`

Suez Canal 17 on 2026-12-06; not in the stored preview: Strait of Malacca, Taiwan Strait, Strait of Hormuz

Lists Malacca, Taiwan Strait, Suez, and Hormuz with the latest stored PortWatch tanker count and the snapshot it came from. No composite corridor score is computed.

Taiwan Strait had no count in the stored PortWatch preview unless a row mapped to it. Catalog vessel totals from the names layer are not daily tanker counts and are not substituted.

### `GetChinaDecisionSignals`

0 headlines, 1 markets

Groups stored headlines and prediction-market questions that mention China. Domains keep their source. No parity score is computed.

### `GetCompanyCoverage`

company not found

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `GetCompanyMaterialEvent`

impact not found

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `GetCompanyMonitoringStatus`

0 companies, limit 100

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies. Feature flags say the upstream product is disabled and this local store is on.

### `GetCountryCoverage`

VN: 1 headlines

Joins stored news and other events whose country code or title matches the requested country. Threat labels are left blank because they are not classified without the AI client.

### `GetCountryHistory`

US 1 point, cii 48, resilience 39.43

Each products run stores one point per reference country. cii is 12 points per stored event that names the country, capped at 100. resilience is the US debt-to-GDP proxy when both series exist, and null otherwise. Neither series is a WorldMonitor CII or resilience score.

### `GetCountryImageryEvidence`

no sites; centroid redacted

Would list watched sites whose stored scene coordinates fall in the country. The stored Sentinel-2 sample redacts centroid coordinates and keeps only part of the bounding box, so no site is assigned to a country and none are invented.

Imagery coordinates in the stored sample are not usable. A partial bounding box and an MGRS grid code are not turned into a point.

### `GetCountrySignalObservations`

news: 1

Reads one stored event family for a country. The coverage clock is the snapshot day, not a hosted panel clock. Flight pages are not copied from adsb.

### `GetFiveFactorScorecard`

no scores emitted

Each pillar is a 0-100 warehouse series named pillar:<factor> for that country, mapped to a 1-5 band (5 at 80 or above, 4 at 60, 3 at 40, 2 at 20, else 1). Global FAO, US debt, and population size are not reused as pillar scores. SIPRI defense files are blocked on the fetch path and are not downloaded here. When no pillar series is stored, the scorecard is unavailable and no 1-5 number is emitted.

No 1-5 scores are filled from FAO, GDP, or population.

### `GetForecastScorecard`

no resolved forecasts; 0 stored probabilities

Brier score of warehouse forecasts that have both a stored probability and a stored 0/1 outcome. An empty scorecard is healthy emptiness, not a filled accuracy number. No outcomes are inferred.

### `GetForecasts`

0 probabilities; 4 stored questions had no numeric price

Returns stored probabilities. Prediction-market prices are copied only when the snapshot still contains a numeric probability. The archived Polymarket sample omitted outcomePrices, so those markets are not assigned a probability. The stored Metaculus questions also omit their probability fields. These are not WorldMonitor generated forecasts.

### `GetIntelTimeline`

19 records

Newest-first list of events ingested from stored snapshots. This is not an embedding search.

partial is true because snapshot samples are truncated.

### `GetPhysicalDivergenceIndex`

not scored; 0 stored premiums; the SGE page is HTML

Robust z-score of a metal's stored physical premium against its own earlier observations, using median and MAD. Index = clip(50 + 15 * z, 0, 100). Fewer than five prior points is not scored. The Shanghai Gold Exchange page stored by the collector is HTML and is not parsed into a premium.

### `GetRegimeHistory`

0 transitions

Transitions are changes in this module's own region label (quiet, watch, stressed) between products runs, based on how many stored events name the region's countries. They are not a political regime ledger, and none are invented for the first observation of a region.

### `GetResilienceRuntimeManifest`

local-resilience-1

Publishes this module's formula tag and domain list. It is not WorldMonitor's deployed manifest.

### `GetScenarioStatus`

done; loss 8000 kb/d

Reads a job stored by RunScenario.

### `GetSimulationOutcome`

sim_1; empty

Reads an outcome stored by TriggerSimulation. The mean of Bernoulli draws is reported per stored forecast.

### `GetSimulationPackage`

sim_1; no forecasts

Reads a simulation package stored by TriggerSimulation.

### `GetStockAnalysisHistory`

0 stored analyses

Reads stock analyses previously stored by AnalyzeStock, including the provider and model that wrote each narrative.

### `GetSummarizeArticleCache`

not found

Reads a summary previously stored by SummarizeArticle. It does not call a model.

### `GetTemporalBaseline`

learning; gps_bad_aircraft current 714, 5 earlier days (need 8)

Compares the latest stored count with the mean and population standard deviation of earlier days of the same series. A z-score is withheld until 8 earlier days exist (learning). An anomaly flag requires |z| >= 2 after that. Same-weekday baselines are not claimed from shorter samples. The February 2022 GPS file head is not an earlier window for the December 2026 tail, because the snapshot omitted the days in between.

### `GetWatchedSiteImagery`

no scene; no site registry

Looks up one watched site. No site registry is seeded, and the stored scene cannot be placed, so the image fields stay empty.

No watched-site coordinates are stored. The stored scene is not registered as a watched site.

### `GetWingbitsStatus`

Wingbits is not configured

Reports whether this collector is configured to call Wingbits. It is not. Live flight samples, when the fetch path succeeds, come from adsb.lol.

### `ImportMonitoredCompanyBatch`

created 0, rejected 0

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies. At most 100 rows are accepted.

### `ListCompanyEventChanges`

0 changes

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies. The cursor is a local integer, not a signed WorldMonitor cursor.

### `ListCompanyEventImpacts`

0 impacts

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `ListCrossSourceSignals`

3 signals

Ranks GPS, earthquake, crypto, and news signals from stored snapshots. GPS alerts only when the latest bad-aircraft count is at least 1.5 times the median of earlier days. Crypto alerts only when the stored market-cap change is -5 percent or worse. News volume is informational because the snapshot is a short preview.

### `ListEnergyDisruptions`

0 drops; panama 1 day, suez 1 day

A disruption row is written only when a stored PortWatch tanker series falls at least 50% below the mean of its earlier points. Pipeline HTML pages are not turned into events.

### `ListErrorReports`

0 reports

Reads locally stored reader corrections.

### `ListFiveFactorScorecards`

no scores emitted

Each pillar is a 0-100 warehouse series named pillar:<factor> for that country, mapped to a 1-5 band (5 at 80 or above, 4 at 60, 3 at 40, 2 at 20, else 1). Global FAO, US debt, and population size are not reused as pillar scores. SIPRI defense files are blocked on the fetch path and are not downloaded here. When no pillar series is stored, the scorecard is unavailable and no 1-5 number is emitted.

No 1-5 scores are filled from FAO, GDP, or population.

### `ListLabelChanges`

0 changes, 13 stories

A story is corroborated when stored articles with the same normalized title come from two or more domains, otherwise singlePublisher. Changes are diffs against the previous products run.

### `ListMonitoredCompanies`

0 companies

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `ListScenarioTemplates`

3 templates

Three local templates: Hormuz, Suez, and Malacca petroleum disruptions at a default 50 percent closure. These are not WorldMonitor template ids.

### `ListSentAlerts`

0 alerts

Lists alerts this module wrote when a stored GPS or earthquake series crossed its own threshold. Nothing is pushed to an account.

### `ListStoredStockBacktests`

0 stored backtests

Reads technical backtests previously stored by BacktestStock.

### `ListTemporalAnomalies`

0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 5 earlier

Same z-score rule as GetTemporalBaseline, applied to GDELT article counts, earthquakes, military-flight sample counts, and GPS bad-aircraft counts.

Satellite-fire counts are not in the stored snapshots, so they are not a tracked type. The February 2022 GPS file head is not used: the snapshot omitted the days between that head and the December 2026 tail.

### `ListWebhooks`

0 webhooks; delivery disabled

Lists locally registered callback URLs. The secret is omitted. This module does not POST to callback URLs.

### `RegisterWebhook`

callbackUrl and eventType are required

Stores a callback URL and a one-time secret locally. No HTTP request is made to the callback.

### `ReviewErrorReport`

reportId and decision accept|reject are required

Accepts or rejects a local error report.

### `RunScenario`

job_1; JP hormuz loss 8000 kb/d

Runs the local energy-shock arithmetic immediately and stores the job. There is no external scenario queue.

### `SetMonitoredCompanyState`

company id and lifecycle active|paused|removed are required

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

### `SubmitErrorReport`

message required

Stores a reader's correction in the local warehouse. Nothing is sent upstream.

### `SubmitReport`

message required

Stores one feedback report in the local warehouse. It is not sent to WorldMonitor and it is not acted on.

### `TriggerSimulation`

sim_1; no draws

Draws 200 Bernoulli samples from each stored probability with a seeded RNG (seed is the run id). There is no hosted queue; the run finishes in process. Markets without a stored probability are excluded.

### `UpdateMonitoredCompany`

company not found

Local SQLite watchlist in the products warehouse. WorldMonitor company monitoring is a disabled account product; this store is not that account. A material event is recorded only when a monitored company's name or CIK matches a filing parsed from the stored SEC current-filings sample. The stored fields used are the form, filer name, CIK, accession number, filing date, and item codes. Ellipsis-truncated SearchSecFilings fields are not searched. The default products run does not create companies.

## implemented as proxy

### `ComputeEnergyShockScenario`

JP hormuz loss 8000.0 kb/d at 50.0%

Local petroleum-disruption arithmetic. Crude loss uses the reference kb/d constant times the country's exposure share times the disruption percent. It is not a vessel-tracking balance. Gas volumes are not stored, so gas fields are empty rather than estimated.

Not a WorldMonitor energy model.

### `GetBypassOptions`

1 options

Bypass corridors and extra days are static geography stored in this module. They are not a routed ocean network.

Cargo type does not change the static list.

### `GetChokepointDependencies`

10 countries

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. The dependency list is the inverse of the exposure table for one chokepoint.

### `GetConsumerPriceFreshness`

FAO snapshot

Freshness of the FAO Food Price Index snapshot this collector already stored. Retailer scrape success is not available because this collector does not scrape retailers. A feed is stalled when the snapshot is older than 45 days.

### `GetCountryChokepointIndex`

JP index 66.5

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index.

HS2 is echoed and not applied; no trade-by-chapter table is stored.

### `GetCountryCostShock`

deficit 0.0% tier high

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. supplyDeficitPct is 100 * exposureShare * liveStress, so it is 0 when tanker counts have not fallen. warRiskTier is the structural vulnerability band, not an insurance quote. warRiskPremiumBps is 10 * vulnerabilityIndex, a local unit, not a market premium.

HS2 is not applied. Coverage days are not estimated.

### `GetCountryVulnerabilities`

JP crude 66.5

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. Only crude petroleum is scored, because that is the commodity the reference table describes.

### `GetFearGreedIndex`

composite withheld; fewer than two scored categories

Local sentiment composite. Volatility uses VIX when stored: score = clip(100 - (vix - 12) / 28 * 100, 0, 100), so high VIX is fear. Cross-asset uses the stored BTC market-cap percent change: score = clip(50 + change * 5, 0, 100). AAII survey, put/call, and S&P breadth are not in the snapshots and stay degraded. CNN Fear & Greed is not copied. A composite is emitted only when at least two categories have a score; weights of those categories are renormalized.

Survey and S&P breadth components are omitted.

### `GetMarketBreadthHistory`

empty universe

Percent of stored symbols whose latest close is above that symbol's own 20, 50, and 200 day average. The universe is the symbols in the warehouse price table. Official S&P 500 constituents are licensed and are not used. An empty universe returns unavailable rather than a substitute index.

Not S&P 500 breadth.

### `GetMultiSectorCostShock`

index 0.0

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. supplyDeficitPct is 100 * exposureShare * liveStress, so it is 0 when tanker counts have not fallen. warRiskTier is the structural vulnerability band, not an insurance quote. warRiskPremiumBps is 10 * vulnerabilityIndex, a local unit, not a market premium. Sector indexes are deficit percent times 1.0, 0.4, and 0.3. They are not currency amounts.

totalAddedCost is a local index, not dollars.

### `GetResilienceIndicators`

1 indicators

local-resilience-1. The macro domain for the United States is clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100), using the stored Treasury debt total and World Bank NY.GDP.MKTP.CD. Other domains are omitted rather than filled from a global index. The FAO Food Price Index is not assigned as a country's food score. This is not a WorldMonitor resilience score and not INFORM.

### `GetResilienceRanking`

1 scored

local-resilience-1. The macro domain for the United States is clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100), using the stored Treasury debt total and World Bank NY.GDP.MKTP.CD. Other domains are omitted rather than filled from a global index. The FAO Food Price Index is not assigned as a country's food score. This is not a WorldMonitor resilience score and not INFORM. Countries without a scored domain are left off the ranking.

### `GetResilienceScore`

US macro 39.43

local-resilience-1. The macro domain for the United States is clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100), using the stored Treasury debt total and World Bank NY.GDP.MKTP.CD. Other domains are omitted rather than filled from a global index. The FAO Food Price Index is not assigned as a country's food score. This is not a WorldMonitor resilience score and not INFORM.

Only the US macro domain can be scored from the stored debt and GDP snapshots.

### `GetRouteExplorerLane`

SA->JP via malacca score 66.5

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. The lane is the destination country's primary reference chokepoint, not a navigated path. HS2 is not applied. Freight rates are not parsed from the SCFI page. Geometry is not emitted.

The lane is the destination country's primary reference chokepoint, not a navigated path. HS2 is not applied. Freight rates are not parsed from the SCFI page. Geometry is not emitted.

### `GetTheaterPosture`

flights in sample: 75.0

Reports the stored adsb.lol sample size. Positions in that sample are not assigned to a theater because coordinates were not used. postureLevel is unlocated. Vessel counts are null because no AIS sample is joined here. This is not a posture assessment.

Not a theater assessment.

### `ListVulnerabilityRankings`

10 countries

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. Countries are ranked by the vulnerability index.

The ranking covers only countries in the reference table.

### `RouteIntelligence`

SA->JP via malacca score 66.5

Structural exposure shares are this collector's qualitative shipping weights (0 to 1), not measured import shares. A component score is 100 * share * (0.35 + 0.65 * liveStress). liveStress is 0 when fewer than two PortWatch tanker-count days are stored for that chokepoint; otherwise it is the fractional drop of the latest tanker count from the mean of earlier days, clipped at 0. The vulnerability index is the sum of component scores, capped at 100. Oil-flow constants are rounded public EIA chokepoint volumes in kb/d. This is not a WorldMonitor exposure index. The lane is the destination country's primary reference chokepoint, not a navigated path. HS2 is not applied. Freight rates are not parsed from the SCFI page.

The lane is the destination country's primary reference chokepoint, not a navigated path. HS2 is not applied. Freight rates are not parsed from the SCFI page.

## implemented but needs an AI key/config

### `ClassifyEvent`

needs AI config

Sends the headline to the configured chat model and asks for one of 14 local categories (military, conflict, terrorism, cyber, economic, energy, political, diplomatic, social, disaster, health, infrastructure, environmental, other) and the OpenAPI severity enum. Results are cached for 24 hours under the provider and model that produced them. If the AI client is not configured, no category is guessed.

AI provider is not set

### `DeductSituation`

needs AI config

Sends the query and geography to the configured chat model. No reasoning text is written when the AI client is not configured.

AI provider is not set

### `GetCountryIntelBrief`

needs AI config

Evidence lines are taken from stored events that name the country. The brief text itself comes only from the configured model.

AI provider is not set

### `GetRegionalBrief`

needs AI config

Weekly-style brief text is requested from the configured model over stored events in the region. No brief is drafted without a model.

AI provider is not set

### `GetRegionalSnapshot`

structured snapshot stored; narrative needs AI config

Structured fields are counts and event lines from stored snapshots, bucketed at run time rather than on a hosted 6-hour clock. The narrative sentence is requested from the configured model and is left null when AI is not configured.

AI provider is not set

### `GetSimilarEvents`

needs embedding config

Embeds the query and stored event titles with the configured embedding model, then ranks by cosine similarity. Lexical search is not substituted. If embeddings are not configured, no ranking is returned.

embedding provider is not set

### `ListMarketImplications`

needs AI config

Asks the configured model for trade-implication cards from stored headlines. Cards are not filled in when AI is not configured. This is not investment advice.

AI provider is not set

### `SearchIntelHistory`

needs embedding config

Embeds the query and stored event titles with the configured embedding model, then ranks by cosine similarity. Lexical search is not substituted. If embeddings are not configured, no ranking is returned.

embedding provider is not set

### `SummarizeArticle`

needs AI config

Summarizes the supplied headlines and bodies with the configured chat model. The cache key is a hash of the inputs. No summary is invented when AI is not configured.

AI provider is not set

## implemented but needs a data key

### `AnalyzeStock`

needs stored daily closes

Technicals from stored daily closes: SMA 5/10/20/60, Wilder RSI with period 12, and MACD 12/26/9. BUY when MA5 > MA20 and RSI12 < 70. SELL when MA5 < MA20 and RSI12 > 30. Otherwise HOLD. This is not investment advice. AI narrative is added only when the AI client is configured.

Needs at least 21 stored daily closes for the symbol. No price was invented.

### `BacktestStock`

needs stored daily closes

Technicals from stored daily closes: SMA 5/10/20/60, Wilder RSI with period 12, and MACD 12/26/9. BUY when MA5 > MA20 and RSI12 < 70. SELL when MA5 < MA20 and RSI12 > 30. Otherwise HOLD. This is not investment advice. AI narrative is added only when the AI client is configured. Each BUY or SELL is held for 5 sessions. The signed return is the long return for BUY and its negative for SELL.

Needs stored daily closes covering the moving averages plus the hold window.

### `GetEconomicStress`

unavailable; needs FRED observations

Local equal-weight 0-100 stress index from six FRED series: STLFSI4, VIXCLS, BAMLH0A0HYM2, BAMLC0A0CM, T10Y2Y, and UNRATE. Each series is mapped with the rule stored on the component. The composite is the mean of the components that are present. Missing series stay missing and are not filled with zero. This is not the WorldMonitor Economic Stress Index and not STLFSI4 itself. Observations come from the warehouse. A products run copies them from FRED only when FRED_API_KEY is set.

FRED_API_KEY is not set and no observations for the six series are in the warehouse.

### `GetMacroSignals`

UNKNOWN; needs FRED observations

Seven local rules, one per series, returning BUY, CASH, or UNKNOWN. The overall verdict is BUY only when at least four signals are BUY and none are CASH, and CASH only when at least four are CASH and none are BUY. Otherwise UNKNOWN. A missing series is UNKNOWN. These thresholds are documented in the module and are not WorldMonitor's.

Needs FRED observations for T10Y2Y, UNRATE, VIXCLS, BAMLH0A0HYM2, STLFSI4, CPIAUCSL, and ICSA.

## not meaningfully implementable

### `GetFuelShortageDetail`

no curated shortage rows

Fuel-shortage rows in the upstream API are curated. This collector has no curated shortage table, and it does not infer confirmed shortages from headlines or from the unparsed EIA workbook.

Fuel-shortage rows in the upstream API are curated. This collector has no curated shortage table, and it does not infer confirmed shortages from headlines or from the unparsed EIA workbook.

### `GetGivingSummary`

no local donation ledger

WorldMonitor's giving summary is that product's own donation projections. This collector stores no donation ledger and does not invent flows.

### `ListFuelShortages`

no curated shortage rows

Fuel-shortage rows in the upstream API are curated. This collector has no curated shortage table, and it does not infer confirmed shortages from headlines or from the unparsed EIA workbook.

Fuel-shortage rows in the upstream API are curated. This collector has no curated shortage table, and it does not infer confirmed shortages from headlines or from the unparsed EIA workbook.

### `ListXFeed`

X is not scraped

The official X API is paid. This collector does not scrape X and does not return posts.

### `RecordBaselineSnapshot`

rejected client baseline write

The upstream operation is deprecated and rejects client-supplied counts. This module also rejects them. Baselines are written only while reading stored snapshots.

### `RegisterInterest`

refused; Turnstile not bypassed

The upstream form is Turnstile-gated and sends mail. Turnstile is not bypassed, and this collector does not send email. The email is not stored.

### `SubmitContact`

refused; Turnstile not bypassed

The upstream contact form is Turnstile-gated and emails operators. Turnstile is not bypassed, and this collector does not send email. The message is not stored.

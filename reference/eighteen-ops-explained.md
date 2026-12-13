# What the 18 local returns mean

These are results from this collector, read from snapshots it already had. They are not WorldMonitor products. Calling an operation here does not call WorldMonitor.

Every handler returned a status code. Seventeen returned `implemented`. `GetForecasts` returned `implemented_as_proxy`. That code means the handler ran its local path. It does not mean the body is a successful product. Several bodies are empty lists, null scores, or an explicit refusal, and they still carry `implemented`.

The before line is the same handler on the branch's trimmed `coverage/snapshots`. The after line is the same handler after ingest was taught to read three shapes that were already in the 12 December files: daily GPS rows under `lines`, complete feature objects inside a cut-off PortWatch JSON string, and Polymarket `outcomePrices`. No new data was fetched. No pillar series, `china:official` index, physical premium, daily stock close, resolved forecast outcome, AI summary, or watched-site registry was invented. The imagery handlers were not rewritten.

Context time for both runs is `2026-12-12T05:23:26Z`. The simulation run is `sim_1`. `TriggerSimulation` ran first. `GetSimulationPackage` and `GetSimulationOutcome` then asked for the latest run with `{}`.

## GetBlocScorecard

Before: `no scores emitted`. After: `no scores emitted`.

Request `{"preset": "east-asia-sample"}`. The preset is China, Japan, South Korea, and Taiwan. The body says the scorecard is unavailable, lists those four as excluded, and gives the reason `no member had a stored pillar series`.

The scorecard needs a `pillar:<factor>` series for food, energy, demographics, technology, and defense. Those series are not in the 12 December snapshots. GDP, population, and food-price rows were not copied in as pillars. The body is the refusal, not a score.

## GetFiveFactorScorecard

Before: `no scores emitted`. After: `no scores emitted`.

Request `{"countryCode": "US"}`. The body is one United States card. Each of the five factors is `null`, `scored` is false, and `composite` is null. Same missing pillar series as the bloc scorecard. Status `implemented` here means the card was built and then left unscored.

## ListFiveFactorScorecards

Before: `no scores emitted`. After: `no scores emitted`.

Request `{}`. The body lists 29 country cards, all unscored, with `unavailableReason` `no pillar:<factor> observations are stored for these countries`. The list is the set of countries the handler knows. It is not 29 scores.

## GetChinaActivityNowcast

Before: `official_missing; stored headline count 0 is not an index`. After: the same headline.

Request `{}`. `comparisonState` is `official_missing`. `upstreamUnavailable` is true. Inside `payloadJson`, `official` is null, `proxyIndexes` is empty, `headlineCount.value` is `0.0` on `2026-12-12`, and `gap` is null.

The nowcast needs a numeric `china:official` series and `china:proxy:*` series. The China snapshot is a stored NBS page, not an index, and it was not parsed into one. The headline count is how many stored news titles contain "china" or "chinese". That count is still 0. A count of titles would not be an activity index even if it were above zero.

## GetForecasts

Before: `0 probabilities; 4 stored questions had no numeric price`. After: `100 probabilities`.

Request `{}`. Status is `implemented_as_proxy`, not `implemented`. The phrase for that code is "implemented as proxy". The body is 100 forecasts. Each has an id like `mkt_561265`, a stored market title, `domain` `prediction_market`, `origin` `stored_prediction_market`, and a probability taken from the first Polymarket `outcomePrices` number. The first row is "Will Jalen Brunson win the 2028 US Presidential Election?" at `0.0005`. The last row is "Xi Jinping out before 2027?" at `0.0035`. The url field is the market slug.

The 100 Metaculus questions in the same snapshot have titles. 28 of them are marked resolved and 72 are not. They have no `probability`, `community_prediction`, `q2`, or `outcomePrices`. They were stored as market events and left out of this list. No 0/1 outcome was inferred from `resolved`.

This is a list of stored prices. It is not a WorldMonitor forecast product.

## GetForecastScorecard

Before: `no resolved forecasts; 0 stored probabilities`. After: `no resolved forecasts; 100 stored probabilities`.

Request `{}`. `totals.stored` is 100 and `totals.resolved` is 0. `overall` is null. `calibration`, `skill`, and `vsMarketSkill` are null. `methodology` is `brier = mean((probability - outcome)^2)`.

The 100 probabilities are in the warehouse. A Brier score needs a resolved 0 or 1 outcome. None is stored, and none was invented from an open market. The headline's "100 stored probabilities" is a count of inputs. The scorecard itself is empty. Status `implemented` does not mean a skill score was produced.

## TriggerSimulation

Before: `sim_1; no draws`. After: `sim_1`.

Request `{}`. The body is `runId` `sim_1`, `queued` true, `reason` `ran locally in process`, and `pkgFingerprint` `"100"`.

`queued: true` is the handler's own field. The draw ran in this process. There was no queue and no network call. The fingerprint is the count of stored probabilities, 100. On the baseline that count was 0, so the headline said `sim_1; no draws` and the fingerprint was `"0"`. Here the headline is only the run id because draws were made. The draws themselves are not in this body. They are in the package and the outcome.

## GetSimulationPackage

Before: `sim_1; no forecasts`. After: `sim_1`.

Request `{}`, after `TriggerSimulation`, so the empty id selects the latest run, `sim_1`. `found` is true. `theaterCount` is 1, while `forecasts` holds 100 markets. `note` is an empty string. `forecasts` is the same 100 stored probabilities, each with a `draws` array of 200 integers.

Each integer is one seeded Bernoulli draw from that market's probability. The seed is the run id. The note on the empty baseline was exactly `No stored probabilities, so no draws were made.` That note is gone because probabilities were stored. The package is this collector's local draw. It is not a WorldMonitor simulation package.

## GetSimulationOutcome

Before: `sim_1; empty`. After: `sim_1`.

Request `{}` for the same `sim_1`. `completionStatus` is `done`. `theaterCount` and `eligibleTheaterCount` are 1, while the summaries string holds 100 markets. `failedTheaterCount` is 0. `allTheatersFailed` is false. `note` is exactly `Seeded Bernoulli draws. Not a WorldMonitor simulation.`

`theaterSummariesJson` is a JSON string, not the raw draws. Parsed, it is 100 objects with `id`, `title`, `mean`, and `draws`. `draws` here is the count 200, not the draw list. `mean` is the share of those 200 draws that came up 1. The first summary is `{"id": "mkt_561265", "title": "Will Jalen Brunson win the 2028 US Presidential Election?", "mean": 0.0, "draws": 200}`. A probability of 0.0005 can produce a mean of 0.0 across 200 draws. That 0.0 is the draw result, not a resolved market outcome.

## GetPhysicalDivergenceIndex

Before: `not scored; 0 stored premiums; the SGE page is HTML`. After: the same headline.

Request `{"metals": ["gold"]}`. `composite.index` is null, `composite.state` is `insufficient_observations`, and gold `historyPoints` is 0. `premiums` is empty.

The physical-premiums snapshot is a stored SGE HTML page. It was not parsed into a dollar premium. No premium series was invented. Status `implemented` means the handler reported that it cannot score.

## GetCountryImageryEvidence

Before: `no sites; centroid redacted`. After: the same headline.

Request `{"country_code": "US"}`. The body has `siteCount` 0, `sites` [], `stale` true, and `error` empty.

That headline is now inaccurate relative to the stored file. `SearchImagery` in the 12 December set has a numeric centroid, latitude 37.45056 and longitude -122.37953, a full bbox `[-123.000216, 36.951489, -121.750657, 37.947581]`, and 10 features. The branch snapshot had a redacted centroid (`…`) and a shortened bbox. The handler does not read the snapshot. It returns this fixed text. It was left unchanged. Reading the centroid would not create a watched site, and a site list was not invented to make `siteCount` non-zero.

## GetWatchedSiteImagery

Before: `no scene; no site registry`. After: the same headline.

Request `{}`. `siteId` is `""`, `lat` and `lon` are null, `latestImage` is null, `stale` is true.

The same stored centroid is readable. This handler asks for a watched-site registry and a scene, and neither is stored. No registry was created so that the body would contain a scene. The headline matches that fact. It does not mean the imagery snapshot has no coordinates.

## GetTemporalBaseline

Before: `learning; gps_bad_aircraft current 714, 5 earlier days (need 8)`. After: `z=1.214`.

Request `{"type": "gps_bad_aircraft"}`. The body is `anomaly` false, `baseline` 428.758, `learning` false, `sampleCount` 1758, `samplesNeeded` 8, `z` 1.214, `current` 648.0.

The series is `gps:bad_aircraft`. The 12 December GPS file stores 1759 daily rows under `lines`, with `complete: true` and no `tail`, from 2022-02-14 through 2026-12-10. The latest stored value is 648 on 2026-12-10. The baseline 428.758 is the mean of the 1758 earlier stored values. z is `(648 - 428.758)` divided by the population standard deviation of those earlier values, rounded to three decimals. Learning mode ends after 8 earlier days, so `learning` is false. An anomaly requires `|z| >= 2`, so `anomaly` is false. The handler's method note still says the February 2022 file head is not an earlier window. That was true of the trimmed branch snapshot, which had a head and a tail and omitted the middle. On this complete file the February rows are stored and are inside the 1758.

The stored file itself skips 2025-01-01 and 2025-01-02: the row after 2024-12-31 is 2025-01-03. Those two days were not invented. The z-score uses the values that are stored. The branch file only had a six-day tail, so the before run was still in learning mode with current 714 and no z.

## ListTemporalAnomalies

Before: `0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 5 earlier`. After: `0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 1758 earlier`.

Request `{}`. `anomalies` is []. `trackedTypes` is those four names. The headline carries the earlier-day counts. The body does not repeat them.

GPS was evaluated and did not cross `|z| >= 2`. Article counts, earthquake counts, and military-flight counts are still one stored day or none, so they have 0 earlier days and cannot be tested. The empty list is the result of that test. It is not a missing GPS series.

## ListEnergyDisruptions

Before: `0 drops; panama 1 day, suez 1 day`. After: `0 drops; bab 22 days, cape 22 days, gibraltar 22 days, hormuz 22 days, malacca 22 days, panama 22 days, suez 22 days, taiwan 22 days, turkish 22 days`.

Request `{}`. `events` is []. `classifierVersion` is `local-portwatch-drop-1`. `upstreamUnavailable` is false.

The stored PortWatch sample is a 250000-character JSON string that `json.loads` cannot parse. Ingest kept 604 complete feature objects and dropped the unfinished tail. Only `n_tanker` was stored. The names-layer totals, such as a Suez `vessel_count_total` in the tens of thousands, were not copied in as daily tanker counts. Nine names map to series: Bab el-Mandeb, Cape of Good Hope, Gibraltar, Hormuz, Malacca, Panama, Suez, Taiwan, and the Bosporus (`turkish`). Nineteen other names in the file are unmapped and are notes only.

The history call and the latest call stored the same string, so each day is in the warehouse twice, under two source labels. The handler keeps one value when the copies agree. The headline's 22 days is that collapsed count, not 44 raw rows. A disruption row is written only when the latest count is at least 50 percent below the mean of the earlier days. None of the nine series met that. Hormuz's stored tanker counts include 0 and 1. They still did not produce a drop under that rule. The empty `events` list is that evaluation.

## GetStockAnalysisHistory

Before: `0 stored analyses`. After: `0 stored analyses`.

Request `{}`. `items` is []. AnalyzeStock was not called. The snapshots do not contain a daily close series that this history reads, and no closes were invented. The body is an empty history.

## ListStoredStockBacktests

Before: `0 stored backtests`. After: `0 stored backtests`.

Request `{}`. `items` is []. BacktestStock was not called. There is no stored backtest to list.

## GetSummarizeArticleCache

Before: `not found`. After: `not found`.

Request `{}`. `status` inside the body is `not_found`. `statusDetail` is exactly `no stored summary for that cache key`. `summary` is an empty string.

The cache key for an empty request does not match a stored summary. No model was called and no summary was written. The handler status is still `implemented`. The body says the summary is not there.

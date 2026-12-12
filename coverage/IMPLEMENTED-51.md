# Audit of the 51 implemented analogues

Rerun `2026-12-12T05:23:26Z` on branch `cursor/local-product-analogues-565e`.

```bash
PYTHONPATH=src python3 -m wmcollect products \
  --snapshots coverage/snapshots \
  --warehouse /tmp/products-audit-51.sqlite \
  --out coverage/products \
  --report coverage/ANALOGUES.md \
  --ai-config config/ai.example.json
```

The warehouse for that rerun was a fresh temporary file. `data/products.sqlite` was not created. Status counts were unchanged: implemented 51, proxy 17, needs an AI key/config 9, needs a data key 4, not meaningfully implementable 7.

Each of the 51 is in one group below. Group 4 is empty after the correction described under What changed. Group 5 is empty: every operation fit one of the first three groups.

These are local analogues. They are not WorldMonitor products.

## Produced a real result

The envelope is a value computed from the stored snapshots or from this module's own stored state. An empty watchlist or an empty alert list is included here when that emptiness is the store's actual state.

| Operation | Rerun headline |
| --- | --- |
| `ExecuteBatch` | 5 succeeded, 0 failed |
| `GetBootstrapData` | 20 keys, 0 missing |
| `GetChinaCorridorControlTowers` | Suez Canal 17 on 2026-12-06; not in the stored preview: Strait of Malacca, Taiwan Strait, Strait of Hormuz |
| `GetChinaDecisionSignals` | 0 headlines, 1 markets |
| `GetCompanyMonitoringStatus` | 0 companies, limit 100 |
| `GetCountryCoverage` | VN: 1 headlines |
| `GetCountryHistory` | US 1 point, cii 48, resilience 39.43 |
| `GetCountrySignalObservations` | news: 1 |
| `GetIntelTimeline` | 19 records |
| `GetRegimeHistory` | 0 transitions |
| `GetResilienceRuntimeManifest` | local-resilience-1 |
| `GetScenarioStatus` | done; loss 8000 kb/d |
| `GetWingbitsStatus` | Wingbits is not configured |
| `ListCompanyEventChanges` | 0 changes |
| `ListCompanyEventImpacts` | 0 impacts |
| `ListCrossSourceSignals` | 3 signals |
| `ListErrorReports` | 0 reports |
| `ListLabelChanges` | 0 changes, 13 stories |
| `ListMonitoredCompanies` | 0 companies |
| `ListScenarioTemplates` | 3 templates |
| `ListSentAlerts` | 0 alerts |
| `ListWebhooks` | 0 webhooks; delivery disabled |
| `RunScenario` | job_1; JP hormuz loss 8000 kb/d |

Notes on results that look thin:

- `GetChinaCorridorControlTowers` uses the PortWatch daily `n_tanker` for Suez, 17 on 2026-12-06. Panama is in the same sample and is outside this corridor list. Malacca, Taiwan Strait, and Hormuz are not in the stored preview. The names layer's `vessel_count_total` (Suez 19787, Panama 11020) is a different field, and its tanker count is in the omitted keys, so it is not copied in as a daily tanker count.
- `GetChinaDecisionSignals` has one stored market question, "Xi Jinping out before 2027?". None of the stored headline titles contain China.
- `GetCountryHistory` counts four stored events for the United States (12 points each, capped at 100), including the snapshot title `newsroomamerica . com`. Resilience 39.43 is the existing US debt-to-GDP proxy.
- `GetRegimeHistory` has no transition because this run is the first label for the region.
- `ListSentAlerts` evaluated the GPS tail and the earthquake magnitudes. The latest bad-aircraft count, 714, is below 1.5 times the median of the earlier tail days. Both stored quakes are below magnitude 6.
- `ListLabelChanges` stored 13 story labels. A change row appears only on a later run whose publisher set differs.
- Company, error, and webhook lists are empty because the default run did not write those records. The SEC current-filings sample does contain 8-K filers. They are attached only when a monitored company matches, which the default run does not create.

## Empty only because the default run supplied no request arguments

The default request was `{}`. The handler rejected it or stored nothing. The same handlers, given explicit inputs, write and read in a temporary warehouse. That exercise is `test_explicit_writes_read_stored_filings_without_touching_the_lasting_warehouse` in `tests/test_products.py`. It does not write `data/products.sqlite`.

| Operation | Default headline | Isolated input and result |
| --- | --- | --- |
| `CreateMonitoredCompany` | name is required; nothing was stored | `PACCAR INC` is created and coverage is `partial` |
| `UpdateMonitoredCompany` | company not found | Renaming a row to `CASTLE BIOSCIENCES INC` sets coverage to `partial` |
| `SetMonitoredCompanyState` | company id and lifecycle active\|paused\|removed are required | The PACCAR row moves to `paused` |
| `ImportMonitoredCompanyBatch` | created 0, rejected 0 | One named row is created and one nameless row is rejected |
| `GetCompanyCoverage` | company not found | PACCAR coverage source is `ListMaterialEvents` |
| `GetCompanyMaterialEvent` | impact not found | The PACCAR impact cites accession `0001193125-26-492836` and item `5.02` |
| `RegisterWebhook` | callbackUrl and eventType are required | A local row is stored and no HTTP request is made |
| `ReviewErrorReport` | reportId and decision accept\|reject are required | An explicit report is marked `rejected` |
| `SubmitErrorReport` | message required | A message is stored and returns `err_…` |
| `SubmitReport` | message required | A message is stored and returns `rpt_…` |

The match uses the filer name or CIK from the stored atom sample. A two-letter name such as `IN` does not match "Indianapolis". Confidence on the impact is null. Direction stays `unknown`. SearchSecFilings fields that are only an ellipsis are not searched.

`ListCompanyEventImpacts` stays at 0 on the default run because that run still has no monitored company. The isolated test is what shows the stored 8-K.

## Handler present, stored input absent

The handler ran. The snapshots or the warehouse do not contain the series the method requires. No substitute number was filled in.

| Operation | Rerun headline | What is missing |
| --- | --- | --- |
| `GetBlocScorecard` | no scores emitted | No `pillar:<factor>` series for the preset members |
| `GetFiveFactorScorecard` | no scores emitted | No `pillar:<factor>` series for the United States |
| `ListFiveFactorScorecards` | no scores emitted | Same missing pillar series. FAO, US GDP, and population are not used as pillars |
| `GetChinaActivityNowcast` | official_missing; stored headline count 0 is not an index | No numeric `china:official` series. The NBS snapshot is a page. The headline count is stored and is not subtracted from an index |
| `GetForecasts` | 0 probabilities; 4 stored questions had no numeric price | Polymarket `outcomePrices` and the Metaculus probability fields are omitted from the sample |
| `GetForecastScorecard` | no resolved forecasts; 0 stored probabilities | No stored probability and no stored 0/1 outcome |
| `TriggerSimulation` | sim_1; no draws | The run is stored. There is no probability to draw |
| `GetSimulationPackage` | sim_1; no forecasts | Same empty package |
| `GetSimulationOutcome` | sim_1; empty | Completion status is `empty` |
| `GetPhysicalDivergenceIndex` | not scored; 0 stored premiums; the SGE page is HTML | The Shanghai Gold Exchange snapshot is page text. It is not parsed into a premium |
| `GetCountryImageryEvidence` | no sites; centroid redacted | Centroid lat and lon are redacted. The bounding box keeps 2 of 4 numbers. The MGRS grid code is not turned into a point |
| `GetWatchedSiteImagery` | no scene; no site registry | No watched-site row is stored, and the scene above is not registered as one |
| `GetTemporalBaseline` | learning; gps_bad_aircraft current 714, 5 earlier days (need 8) | The December 2026 tail has six days, so five earlier days. The z-score stays withheld. The February 2022 file head is a separate fragment with the middle of the file omitted, so it is not the preceding window |
| `ListTemporalAnomalies` | 0 anomalies; gdelt_articles 0 earlier, earthquakes 0 earlier, military_flights 0 earlier, gps_bad_aircraft 5 earlier | Each tracked series is still inside the learning window. Satellite-fire counts are not in the snapshots |
| `ListEnergyDisruptions` | 0 drops; panama 1 day, suez 1 day | A drop needs an earlier day of the same tanker series. Both straits have only 2026-12-06 |
| `GetStockAnalysisHistory` | 0 stored analyses | `AnalyzeStock` stored nothing. No daily closes are in the warehouse |
| `ListStoredStockBacktests` | 0 stored backtests | `BacktestStock` stored nothing, for the same reason |
| `GetSummarizeArticleCache` | not found | No summary row is stored. The default request also omitted `cache_key`. Passing a key would still miss, because `SummarizeArticle` does not write a summary without an AI config |

## Stored data present, handler failed to use it

This group is empty.

One handler bug was found and fixed before this classification. `ListEnergyDisruptions` counted 2026-12-06 twice, once from `portwatch_chokepoints_latest` and once from `portwatch_chokepoints_history`. Both copies are Suez 17 and Panama 12. Agreeing copies of the same day are now one day. Copies that disagree are dropped and are not averaged. After that correction the sample still has a single calendar day, so the operation is in the group above and the headline is `0 drops; panama 1 day, suez 1 day`.

## Fifth group

This group is empty.

## What changed

- Corridor, history, scenario, forecast, simulation, nowcast, temporal, premium, and imagery headlines now state the figure or the stored count the envelope already computed.
- Same-day PortWatch copies from the latest and history snapshots collapse to one day when the tanker counts agree.
- A monitored company is matched to parsed SEC current-filing entries (form, filer, CIK, accession, date, item codes). The default products run still creates no company, report, or webhook. The isolated test above is the run that uses `PACCAR INC`, `CASTLE BIOSCIENCES INC`, and `Federal Home Loan Bank of Atlanta` from the stored sample.

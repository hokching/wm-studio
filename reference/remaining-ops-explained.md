# What the 60 local returns mean

These are results from this collector, read from the 12 December 2026 snapshots it already had. They are not WorldMonitor products. Calling an operation here does not call WorldMonitor.

The snapshots are the uploaded archive of 117 JSON files. That archive matches the 117 loose JSON files byte for byte. They were loaded into a temporary warehouse. The lasting `data/products.sqlite` was absent before the run and is absent after it. Outbound network was blocked, and nothing tried to connect. No API key and no AI key was set.

Context time is `2026-12-12T05:23:26Z`. Commit `8826906aed62608ceadbbe58b7768048feeeaefa` on `cursor/local-product-analogues-565e`. The handler list is the same 88 names as `coverage/ANALOGUES.md`. These 60 are exactly the names that were not in the earlier 10 and the earlier 18. Collector source was not changed.

Each call used the request the products command would normally supply. `RunScenario` was run first on this temporary warehouse so that `GetScenarioStatus` could read the job it stored. No call was empty only because the request had no arguments, so none was repeated with a second sample.

A status code means the local handler ran. It does not mean the body is a successful product. `implemented` and `implemented as proxy` both appear on zeros, empty lists, withheld scores, and computed figures. `implemented but needs an AI key/config` and `implemented but needs a data key` mean the handler stopped for a missing provider or a missing stored series. `not meaningfully implementable` is a refusal.

## How the 60 came back

Twenty-nine calls returned a computed figure, a filled list, or a stored job: ExecuteBatch, GetBootstrapData, GetChinaCorridorControlTowers, GetChinaDecisionSignals, GetCountryCoverage, GetCountryHistory, GetCountrySignalObservations, GetIntelTimeline, GetResilienceRuntimeManifest, GetScenarioStatus, ListCrossSourceSignals, ListLabelChanges, ListScenarioTemplates, RunScenario, ComputeEnergyShockScenario, GetBypassOptions, GetChokepointDependencies, GetConsumerPriceFreshness, GetCountryChokepointIndex, GetCountryCostShock, GetCountryVulnerabilities, GetMultiSectorCostShock, GetResilienceIndicators, GetResilienceRanking, GetResilienceScore, GetRouteExplorerLane, GetTheaterPosture, ListVulnerabilityRankings, and RouteIntelligence.

Eleven calls came back empty, not configured, or with a score withheld: GetCompanyMonitoringStatus, GetRegimeHistory, GetWingbitsStatus, ListCompanyEventChanges, ListCompanyEventImpacts, ListErrorReports, ListMonitoredCompanies, ListSentAlerts, ListWebhooks, GetFearGreedIndex, and GetMarketBreadthHistory. GetFearGreedIndex did score one category, at 48.75, and then withheld the composite.

Thirteen calls stopped for a missing key or a missing series. The nine AI calls are ClassifyEvent, DeductSituation, GetCountryIntelBrief, GetRegionalBrief, GetRegionalSnapshot, GetSimilarEvents, ListMarketImplications, SearchIntelHistory, and SummarizeArticle. The four data calls are AnalyzeStock, BacktestStock, GetEconomicStress, and GetMacroSignals.

Seven calls refused the operation: GetFuelShortageDetail, GetGivingSummary, ListFuelShortages, ListXFeed, RecordBaselineSnapshot, RegisterInterest, and SubmitContact.

## ExecuteBatch

This runs up to 20 other local handlers in this process. It does not call WorldMonitor.

The request is the sample list the products command uses: GetWingbitsStatus, GetEconomicStress, ListMonitoredCompanies, GetGivingSummary, and ListXFeed. Each of those five was called with an empty request of its own.

Status `implemented`. Headline `5 succeeded, 0 failed`. The body has `failed` 0, `succeeded` 5, and the five nested bodies.

`succeeded` means the nested handler finished. It does not mean the nested body is a successful product. In this same body, GetEconomicStress has phrase `implemented but needs a data key` and a null composite. GetGivingSummary and ListXFeed have phrase `not meaningfully implementable`. GetWingbitsStatus returned `configured` false. ListMonitoredCompanies returned an empty company list. All five are still counted as succeeded.

## GetBootstrapData

This bundles a short status line for each stored snapshot. The fast tier keeps the first 20 names in alphabetical order. It does not return the datasets, and it does not serve a dashboard.

Request `{"tier": "fast"}`. Status `implemented`. Headline `20 keys, 0 missing`. `missing` is an empty list. Each value is a short JSON string with `status`, `retrievedAt`, and `contentKind`.

The first two keys are GetAircraftDetails and GetAircraftDetailsBatch, both `fetch_failed`, retrieved `2026-12-11T23:45:07Z`. The other 18 in this slice are `fetched`. There are 117 snapshots in the directory. The fast tier stopped at 20, so the other 97 are not in this body. That is the tier limit, not a missing file.

## GetChinaCorridorControlTowers

This lists four straits with the latest stored PortWatch tanker count. It does not compute a corridor score.

Request `{}`. Status `implemented`. Headline, exactly:

`Strait of Malacca 69 on 2026-12-06; Taiwan Strait 48 on 2026-12-06; Suez Canal 17 on 2026-12-06; Strait of Hormuz 1 on 2026-12-06`

`upstreamUnavailable` is false. The counts are Malacca 69, Taiwan Strait 48, Suez 17, and Hormuz 1, all on 2026-12-06. The note in the payload is `No single risk score is emitted.`

These are stored tanker counts from the 12 December chokepoint files, after the ingest step kept complete feature objects from a cut-off JSON string. They are not a WorldMonitor corridor index. Hormuz at 1 is the stored count for that day, not a judgment that the strait was closed.

## GetChinaDecisionSignals

This groups stored headlines and prediction-market questions whose titles mention China, Chinese, or Xi. It does not score them.

Request `{}`. Status `implemented`. Headline `0 headlines, 1 markets`.

The one market is `Xi Jinping out before 2027?`, source `polymarket_markets`, url `xi-jinping-out-before-2027`. The headline list is empty. The chokepoint slot only points at GetChinaCorridorControlTowers and does not add a second score.

A title that does not contain those words is left out, even if the question is about the region in some other way. This is a title filter over stored rows, not a China product from WorldMonitor.

## GetCompanyMonitoringStatus

This reports how many companies are in the local watchlist, and it says the upstream account product is off.

Request `{}`. Status `implemented`. Headline `0 companies, limit 100`.

`companyCount` is 0, `companyLimit` is 100, `accessState` is `local`, and `snapshotGeneration` is `0`. The feature flags say the local store is on and the WorldMonitor account is off. No company was created on this run. The empty count is that fact.

## GetCountryCoverage

This joins stored news and other events whose country code is the requested country, or whose title contains the country name. Threat labels are left blank because no model classified them.

Request `{"country_code": "VN"}`. Status `implemented`. Headline `VN: 13 headlines`.

The body is Vietnam, `containment` `snapshot_sample`, `degraded` false, and `windowHours` 0. It includes 13 news headlines from Vietnamese outlets dated 2026-12-12, with `threat` left as an empty string. The source line says `truncated_sample` and `preview rows only`, fetched 2026-12-11.

The 13 is a count of matching news rows inside the newest 300 stored events. It is not a full press review of Vietnam, and it is not a WorldMonitor coverage panel.

## GetCountryHistory

This stores one point per country for this run. The CII figure is 12 points for each stored event that names the country, capped at 100. The resilience figure, for the United States only, is a debt-to-GDP formula. Neither number is a WorldMonitor score.

Request `{"country": "US"}`. Status `implemented`. Headline `US 1 point, cii 100, resilience 39.48`.

There is one point, dated 2026-12-12. `cii` is 100. `keySignals.mentions` is 25, and the rule text is `12 points per matching stored event, capped at 100`. Twenty-five times 12 is 300, which the cap cuts to 100. `resilience` is 39.48. `returnedDays` is 1. `topEvents` is empty.

The 100 does not mean the country scored a perfect index. It means the mention count hit the cap. The 39.48 is the same debt-to-GDP figure explained under GetResilienceScore.

## GetCountrySignalObservations

This reads one event family for one country. The clock is the snapshot day. It does not copy a flight page.

Request `{"country_code": "VN", "family": "news"}`. Status `implemented`. Headline `news: 4`.

`flightPage` is null. `windowIndex` is null. `outcomeJson` is a JSON string holding four Vietnam news records and `coverageClock` `2026-12-11`.

The headline is 4, while GetCountryCoverage reported 13 headlines for the same country. Both numbers are what those handlers returned. Coverage looks through the newest 300 events and found 13 Vietnam news rows. This call looks through the newest 200 events and found 4. The other nine sit further down the stored list. This is not a second measurement of Vietnam.

## GetIntelTimeline

This is a newest-first list of stored events. It is not a search.

Request `{"limit": 20}`. Status `implemented`. Headline `20 records`.

`partial` is true, because the snapshots are samples. `nextCursor` is empty, so this body does not offer a next page. `upstreamUnavailable` is false.

The 20 records are prediction-market questions, starting with `Will Jalen Brunson win the 2028 US Presidential Election?` at probability 0.0005. They sort first because the stored event time is `2028-11-08T04:59:00Z`, which is later than the December 2026 news. Newest-first here follows that stored time. It does not mean these markets are the latest news.

## GetRegimeHistory

This lists changes in this module's own region label from one products run to the next. It does not invent a transition for the first time a region is seen, and it is not a political history.

Request `{"region_id": "east-asia"}`. Status `implemented`. Headline `0 transitions`.

The body is `{"transitions": []}`.

On this same run the regional snapshot's current label for east-asia is `stressed`, because enough stored events name countries in that region. A transition would require an earlier label to differ from that. This warehouse had no earlier run, so the change list is empty. The empty list is not a claim that the region is quiet.

## GetResilienceRuntimeManifest

This publishes the formula tag this module uses. It is not a deployed WorldMonitor manifest.

Request `{}`. Status `implemented`. Headline `local-resilience-1`.

`formulaTag` and `manifestVersion` are `local-resilience-1`. `flags.worldmonitorFormula` is false. `deployedCommitSha` is null. `vercelEnv` is null. `cache` is `sqlite`. The history interval text is `one point per products run`.

## GetScenarioStatus

This reads a job that RunScenario stored on this warehouse.

Request `{}`. That empty id means the latest job, not a missing job. RunScenario had already stored `job_1` on this temporary warehouse. Status `implemented`. Headline `done; loss 8000 kb/d`.

`status` is `done`. `error` is empty. The nested result is the Japan / Hormuz shock: `crudeLossKbd` 8000.0, `disruptionPct` 50.0, `gulfCrudeShare` 0.8, `liveFlowRatio` 3.0, `dataAvailable` true. The assessment text says this is a local analogue and `Not a WorldMonitor assessment.` Gas fields say no gas series is stored.

The 8000 is 20000 kb/d, the module's Hormuz constant, times a 50 percent disruption, times Japan's 0.80 exposure share. The `liveFlowRatio` of 3.0 is separate: the latest stored Hormuz tanker count is 1, and the mean of the earlier stored days is about one third, so 1 divided by that mean is 3. The ratio is not an oil-flow measurement, and the 8000 is not a vessel count.

## GetWingbitsStatus

This says whether this collector is set up to call Wingbits.

Request `{}`. Status `implemented`. Headline `Wingbits is not configured`.

The body is `{"configured": false}`. No flight feed was requested. The status code means the check ran. It does not mean Wingbits returned data.

## ListCompanyEventChanges

This lists local watchlist changes after a cursor. The cursor is a local integer.

Request `{}`, which starts at cursor 0. Status `implemented`. Headline `0 changes`.

`impacts` is empty, `nextCursor` is `0`, and `pollState` is `local`. No company was created and no filing was joined, so there is no change to list.

## ListCompanyEventImpacts

This lists material-event rows in the local watchlist.

Request `{}`. Status `implemented`. Headline `0 impacts`.

`impacts` is empty and `snapshot.generation` is `0`. Same reason as the change list: the watchlist was left empty. No impact was invented from headlines.

## ListCrossSourceSignals

This looks at GPS, earthquakes, crypto, and news volume. GPS alerts only when the latest bad-aircraft count is at least 1.5 times the median of earlier days. Crypto alerts only when the stored bitcoin market-cap change is minus 5 percent or worse. News volume is informational.

Request `{}`. Status `implemented`. Headline `1 signals`.

The one signal has id `local-news`, severity `info`, score 40, and the summary `Stored GDELT sample length is 73.0. The sample is truncated.`

The other three did not produce a row. The latest GPS bad-aircraft count is 648 on 2026-12-10. The median of the earlier stored days is 483, and 1.5 times that median is 724.5. 648 is below 724.5, so GPS did not alert. The stored bitcoin market-cap change is -0.25 percent, which is not minus 5 percent or worse. Earthquake rows are stored, including `Earthquake M6.1 southern East Pacific Rise` and `Earthquake M6.4 Fiji region`, but this scan only looks at the newest 100 events of any kind. Those 100 are prediction markets dated 2028, so the quake rows were not in the window. The single news row is the result of that test. It is not a claim that nothing else was stored.

## ListErrorReports

This reads reader corrections stored in the local warehouse.

Request `{}`. Status `implemented`. Headline `0 reports`.

`reports` is empty and `state` is `local`. Nothing was submitted on this run, and the excluded submit operation was not called.

## ListLabelChanges

This compares story labels with the previous products run. A story is `corroborated` when the same normalized title comes from two or more domains, otherwise `singlePublisher`.

Request `{}`. Status `implemented`. Headline `0 changes, 464 stories`.

`changes` is empty. The counts are `corroborated` 7, `singlePublisher` 457, `stories` 464, `tier4Only` 0, and `unknown` 0. `retentionDays` is 0.

There is no previous run in this temporary warehouse, so the change list is empty even though 464 stories were counted. Seven titles were seen from more than one domain. This is a local label count, not a WorldMonitor corroboration feed.

## ListMonitoredCompanies

This lists the local watchlist.

Request `{}`. Status `implemented`. Headline `0 companies`.

`companies` is empty and `snapshot.generation` is `0`. No company was created. The default products run does not create companies, and this run did not either.

## ListScenarioTemplates

This returns three local scenario templates. They are not WorldMonitor template ids.

Request `{}`. Status `implemented`. Headline `3 templates`.

The templates are `local-hormuz-closure`, `local-suez-closure`, and `local-malacca-closure`. Each has `defaultDisruptionPct` 50. The titles say `Local analogue`.

## ListSentAlerts

This lists alerts this module wrote when a stored GPS series or earthquake series crossed its own threshold. Nothing is pushed to an account.

Request `{}`. Status `implemented`. Headline `0 alerts`.

`alerts` is empty and `state` is `local`.

GPS did not cross the 1.5-times-median rule described under ListCrossSourceSignals. The quake alert looks at the 50 most recent disaster rows and writes one only when a title parses as magnitude 6 or more. Those 50 are below magnitude 6. Two stronger titles are stored further down the list, `Earthquake M6.1 southern East Pacific Rise` on 2026-12-05 and `Earthquake M6.4 Fiji region` on 2026-12-04, and they were not in that 50. The empty alert list means the rule did not fire. It does not mean those two titles are absent from the snapshots.

## ListWebhooks

This lists callback URLs stored locally. The secret is omitted, and this module does not POST to the URL.

Request `{}`. Status `implemented`. Headline `0 webhooks; delivery disabled`.

The body is `{"webhooks": []}`. No webhook was registered. The excluded register operation was not called.

## RunScenario

This runs the local energy-shock arithmetic immediately and stores the job. There is no external queue.

Request `{"scenarioId": "local-hormuz-closure", "iso2": "JP"}`. Status `implemented`. Headline `job_1; JP hormuz loss 8000 kb/d`.

The body is `jobId` `job_1`, `status` `done`, and `statusUrl` `local://scenario/job_1`. The loss figure itself is in GetScenarioStatus, which read this job. The 8000 kb/d is the same local constant described there. It is not a WorldMonitor scenario result. This write happened only in the temporary warehouse.

## ComputeEnergyShockScenario

This is the same local petroleum arithmetic, returned directly instead of through a stored job.

Request `{"country_code": "JP", "chokepoint_id": "hormuz", "disruption_pct": 50}`. Status `implemented_as_proxy`. The phrase is `implemented as proxy`. Headline `JP hormuz loss 8000.0 kb/d at 50.0%`.

`crudeLossKbd` is 8000.0, `gulfCrudeShare` is 0.8, `liveFlowRatio` is 3.0, `portwatchCoverage` is true, and `chokepointConfidence` is `medium`. Gas impact says `No gas series is stored.` The limitations say the loss is the reference constant times the country's exposure share times the disruption percent, and that it is not a vessel-tracking balance.

`implemented as proxy` means this stand-in formula ran. It does not mean WorldMonitor computed an energy shock. The flow ratio of 3.0 is the Hormuz tanker count of 1 divided by an earlier-day mean of about one third. It is not a statement that oil flow tripled.

## GetBypassOptions

This returns a static bypass list stored in this module. Cargo type does not change the list. It is not a routed ocean network.

Request `{"chokepointId": "hormuz", "cargoType": "crude", "closurePct": 50}`. Status `implemented_as_proxy`. Headline `1 options`.

The one option is `cape-of-good-hope`, label `Cape of Good Hope`, `extraTransitDays` 15, `waypointRisk` 0.35. The basis text is `static geography in wmcollect.products.reference`. `primaryChokepointWarRiskTier` is `unknown` in this body. The closure percent is echoed and is not used to build the list.

## GetChokepointDependencies

This lists countries in the local exposure table that have a share for one strait. The shares are this collector's qualitative weights, from 0 to 1. They are not measured import shares.

Request `{"chokepointId": "hormuz"}`. Status `implemented_as_proxy`. Headline `10 countries`.

The ten, from the largest share down, are Qatar 0.95, United Arab Emirates 0.9, Saudi Arabia 0.85, Japan 0.8, South Korea 0.7, India 0.55, China 0.45, Iraq 0.4, Australia 0.15, and the United States 0.05. Commodity id is `crude-petroleum`. `upstreamUnavailable` is false. `methodologyVersion` is `local-exposure-1`.

## GetConsumerPriceFreshness

This reports how old the stored FAO Food Price Index snapshot is. This collector does not scrape retailers. A feed is marked stalled when the snapshot is older than 45 days.

Request `{"market_code": "FAO"}`. Status `implemented_as_proxy`. Headline `FAO snapshot`.

`asOf` is `2026-12-11T23:40:26Z`. `overallFreshnessMin` is 343.0, which is the minutes from that timestamp to the context time. `parseSuccess` is true, `stalled` is false, and `stalledCount` is 0. The retailer name is `FAO Food Price Index` and the note is `Not a retailer feed.` `upstreamUnavailable` is false.

The 343 minutes means the stored file is a few hours older than the context clock. It does not mean a retailer was checked.

## GetCountryChokepointIndex

This sums local exposure scores for one country. A component score is 100 times the share times (0.35 plus 0.65 times live stress). Live stress is 0 when the latest tanker count has not fallen below the mean of earlier days. The index is capped at 100. The HS chapter is echoed and not applied.

Request `{"iso2": "JP", "hs2": "27"}`. Status `implemented_as_proxy`. Headline `JP index 69.97`.

Japan's three components are Hormuz share 0.8, live stress 0, score 28.0; Malacca share 0.85, live stress 0.0627, score 33.22; Taiwan Strait share 0.25, live stress 0, score 8.75. The sum is 69.97. The primary chokepoint is `malacca`. `hs2` is `27`.

Malacca's latest stored count is 69, against an earlier-day mean of about 73.6, so the count is a little below that mean and the stress is 0.0627. Hormuz's latest count is 1 and its flow ratio is 3.0, so stress is 0 and the score stays at the structural 28. This 69.97 is that arithmetic on stored tanker days plus the local share table. It is not a WorldMonitor exposure index.

## GetCountryCostShock

This turns one strait's live stress into a supply-deficit percent: 100 times the country's share times that stress. The war-risk tier is the structural index band, not an insurance quote. The premium field is 10 times the vulnerability index, in this module's own unit.

Request `{"iso2": "JP", "chokepointId": "hormuz"}`. Status `implemented_as_proxy`. Headline `deficit 0.0% tier high`.

`supplyDeficitPct` is 0.0 because Hormuz live stress is 0. `liveFlowRatio` is 3.0. `warRiskTier` is `high` because the Japan index 69.97 sits in the band from 50 up to 75. `warRiskPremiumBps` is 699.7, which is 10 times 69.97. `coverageDays` is null. `hasEnergyModel` is true. `unavailableReason` is empty.

The headline pairs a zero deficit with a high tier. Those are two different things. The deficit is the Hormuz tanker drop, and there is no drop. The tier is the structural index, which is high even when today's count did not fall. `implemented as proxy` does not mean a shortage was measured.

## GetCountryVulnerabilities

This returns the crude-petroleum exposure profile for one country. Only crude is scored, because that is what the local table describes.

Request `{"iso2": "JP"}`. Status `implemented_as_proxy`. Headline `JP crude 69.97`.

One vulnerability item, commodity `crude-petroleum`, index 69.97, with the same three components as the country index. `upstreamUnavailable` is false. This is the same local score, not a second measurement and not a WorldMonitor vulnerability product.

## GetFearGreedIndex

This builds a local sentiment composite. A composite is emitted only when at least two categories have a score. VIX, when stored, is one category. The stored bitcoin market-cap change is another. Survey, put/call, and S&P breadth are not filled in. CNN Fear and Greed is not copied.

Request `{}`. Status `implemented_as_proxy`. Headline `composite withheld; fewer than two scored categories`.

`compositeScore` is null, `compositeLabel` is empty, and `unavailable` is true. `cnnFearGreed` and `cnnLabel` are null. The cross-asset category has score 48.75, weight 0.15, and input `btcMarketCapChange24h` -0.25. That 48.75 is 50 plus 5 times -0.25. Volatility is null because VIX is not in the warehouse. The other seven categories are degraded.

One scored category is not enough, so no composite number was emitted. The 48.75 is that single category, not a fear-and-greed index. The status `implemented as proxy` means the stand-in ran and then withheld the composite.

## GetMarketBreadthHistory

This is the percent of stored symbols whose latest close is above that symbol's own 20, 50, and 200 day average. The universe is whatever symbols are in the warehouse price table. Official S&P 500 constituents are not used.

Request `{}`. Status `implemented_as_proxy`. Headline `empty universe`.

`symbolCount` is 0. The three percentages are null. `history` is empty. `unavailable` is true. `universe` is `stored symbols, not the S&P 500`.

No daily closes were stored, and none were invented. The empty universe is the result. The proxy status does not mean a breadth percentage was calculated.

## GetMultiSectorCostShock

This multiplies the supply-deficit percent by 1.0, 0.4, and 0.3 for energy, food, and manufactures. The results are local index points, not money.

Request `{"iso2": "JP", "chokepointId": "hormuz", "closureDays": 14}`. Status `implemented_as_proxy`. Headline `index 0.0`.

All three sector indexes are 0.0. `totalAddedCost` is 0.0. `warRiskTier` is `high`. `closureDays` is echoed as 14 and does not change the arithmetic. The zero is the Hormuz deficit of 0.0 passed through the three multipliers. It is not a cost in dollars, and the high tier is the same structural band as the cost-shock call.

## GetResilienceIndicators

This reports the US debt-to-GDP inputs behind the local resilience score. Other countries are not given this indicator, and other domains are not filled from a global index.

Request `{"countryCode": "US"}`. Status `implemented_as_proxy`. Headline `1 indicators`.

The one indicator is `debt_to_gdp`, value 1.326, score 39.48, source `treasury total public debt / World Bank NY.GDP.MKTP.CD`. The formula string is `clip(100 - max(0, debt/GDP - 0.6) / 1.2 * 100, 0, 100)`.

The stored debt used here is the 2026-12-10 Treasury total, about 40.81 trillion dollars. The stored GDP is the World Bank 2025 figure, 30.7697 trillion dollars. Their ratio rounds to the reported 1.326, and the formula rounds to 39.48. This is that division, not a WorldMonitor resilience indicator and not INFORM.

## GetResilienceRanking

This ranks countries that have a scored domain. Countries without one are left off the ranking and listed as greyed out.

Request `{}`. Status `implemented_as_proxy`. Headline `1 scored`.

The one item is the United States, score 39.48, level `fragile`, `lowConfidence` true. `scored` is 1, `total` is 29, `coverage` is 0.034, and `partial` is true. Twenty-eight other country codes are in `greyedOut`.

Only the United States has both a stored debt total and a stored GDP in this warehouse, so only the United States is scored. The ranking is not a world table of resilience.

## GetResilienceScore

This is the local resilience score for one country. For the United States the macro domain is the debt-to-GDP formula above. Food, hazard, and displacement are left empty rather than filled from another index.

Request `{"countryCode": "US"}`. Status `implemented_as_proxy`. Headline `US macro 39.48`.

`overallScore` is 39.48. `level` is `fragile`, because the score is under 40. Macro is 39.48 and is not marked imputed. Food, hazard, and displacement are null and imputed. `imputationShare` is 0.75. `headlineEligible` is false. `lowConfidence` is true. `trend` is `unknown`.

`fragile` is this module's label for a score under 40. It is not a WorldMonitor resilience rating. The proxy status means the stand-in formula produced 39.48 from the stored debt and GDP.

## GetRouteExplorerLane

This names the destination country's primary local chokepoint as the lane. It does not navigate a path. HS chapter is not applied. Freight rates are not parsed. Geometry is not emitted.

Request `{"fromIso2": "SA", "toIso2": "JP", "hs2": "27", "cargoType": "crude"}`. Status `implemented_as_proxy`. Headline `SA->JP via malacca score 69.97`.

`primaryRouteId` is `local:malacca`. `disruptionScore` is 69.97, which is Japan's index, not a property of the Saudi origin. `warRiskTier` is `high`. Bypasses are Lombok, 3 extra days, and Sunda, 2 extra days. `primaryRouteGeometry` is null. `estTransitDaysRange` is 7 to 14 days. `estFreightUsdPerTeuRange` is null. `noModeledLane` is false. `hs2` is echoed as `27`.

The origin country is not used to choose the lane. The score is the destination's exposure index. This is not a routed Saudi-to-Japan voyage and not a WorldMonitor lane.

## GetTheaterPosture

This reports the stored military-flight sample size. Positions in that sample are not assigned to a theater. Vessel counts are null because no AIS sample is joined. The posture level is `unlocated`.

Request `{"theater": "unspecified"}`. Status `implemented_as_proxy`. Headline `flights in sample: 14.0`.

The theater name is `unspecified`. `activeFlights` is 14.0. `trackedVessels` and `activeOperations` are null. `postureLevel` is `unlocated`.

The 14 is the length of the aircraft list in the stored 12 December ListMilitaryFlights file, which also has `total` 14. The flights were not placed on a map. `unlocated` means that. The proxy status does not mean a theater was assessed.

## ListVulnerabilityRankings

This ranks countries in the local exposure table by the same vulnerability index, highest first. The request's page size cuts the list.

Request `{"pageSize": 10}`. Status `implemented_as_proxy`. Headline `10 countries`.

The first three are Japan 69.97 high, South Korea 62.76 high, and China 61.88 high. Taiwan is 47.74 medium. The tenth is Qatar 33.25 medium. `methodologyVersion` is `local-exposure-1`. The page has 10 rows because that was the requested page size, not because only 10 countries exist in the table. The scores use the same share table and the same stored tanker stress as the Japan index. They are not a WorldMonitor ranking.

## RouteIntelligence

This is the same lane as GetRouteExplorerLane, without the geometry fields.

Request `{"fromIso2": "SA", "toIso2": "JP", "cargoType": "crude"}`. Status `implemented_as_proxy`. Headline `SA->JP via malacca score 69.97`.

`primaryRouteId` is `local:malacca`, `disruptionScore` is 69.97, `warRiskTier` is `high`, and `hs2` is an empty string because this request did not send one. The bypasses are again Lombok and Sunda. The score is Japan's exposure index. It is not a navigated route and not a WorldMonitor route product.

## ClassifyEvent

This would send a headline to a configured chat model and ask for one category. If no AI client is configured, it does not guess a category.

Request `{"title": "英国10月经济增长停滞", "country": "VN"}`. That title is the first stored headline the products command picked up. It is a Chinese headline about the UK economy stalling in October. The country `VN` is the sample country in the products command, not a country read out of that headline.

Status `needs_ai_config`. The phrase is `implemented but needs an AI key/config`. Headline `needs AI config`.

The body is `{"classification": null}`. No category was chosen. The AI provider is not set. The status means the handler refused to invent a label. It does not mean the headline was classified.

## DeductSituation

This would send a query to a configured chat model. No reasoning text is written when the AI client is not configured.

Request `{"query": "英国10月经济增长停滞", "geoContext": "VN"}`. Same stored headline, same sample geography.

Status `needs_ai_config`. Headline `needs AI config`.

The body is `analysis` null, `model` null, `provider` null. No analysis text was produced.

## GetCountryIntelBrief

This collects stored evidence lines for a country. The brief sentence itself comes only from a configured model.

Request `{"country_code": "VN"}`. Status `needs_ai_config`. Headline `needs AI config`.

`brief` is null and `model` is null. `countryName` is Vietnam. `evidence` is a list of stored Vietnam news titles, the same family of rows as the coverage call, and `sources` repeats those titles and urls. The evidence was read from the warehouse. The brief was not written, because the AI provider is not set. A null brief next to a filled evidence list is that split. It is not a WorldMonitor country brief.

## GetRegionalBrief

This would ask a configured model for a weekly-style brief over stored events in a region. No brief is drafted without a model.

Request `{"region_id": "east-asia"}`. Status `needs_ai_config`. Headline `needs AI config`.

The body is exactly `{"brief": null}`.

Unlike the country brief, this failure body does not include the evidence lines. The null is the whole return. East Asia events are stored, and the regional snapshot below shows some of them, but this call did not draft a recap.

## GetRegionalSnapshot

This fills structured counts from stored snapshots at run time. The narrative sentence is requested from a model and left null when AI is not configured.

Request `{"region_id": "east-asia"}`. Status `needs_ai_config`. Headline `structured snapshot stored; narrative needs AI config`.

The snapshot has actors CN, JP, KR, and TW. `narrative` is null. `meta.narrative` is `needs_ai_config`. `regime` is `stressed`. `mobility.militaryFlightSample` is 14.0. `triggers.earthquakeSample` is 105.0. `balance`, `leverageEdges`, `scenarioSets`, and `transmissionPaths` are empty. Evidence lines are stored news titles that name countries in the region, including Chinese-language and Korean-language headlines.

The 14 and the 105 are sample lengths for the whole stored flight file and the whole stored earthquake file. They are not counts of flights or quakes inside East Asia. `stressed` is this module's label for the region on this first run, the same label GetRegimeHistory had no transition for. The status is `needs_ai_config` because the narrative was not written, even though the structured fields are present. Those fields are this collector's counts, not a WorldMonitor regional snapshot.

## GetSimilarEvents

This would embed the query and the stored titles and rank them by cosine similarity. Lexical search is not used as a substitute. If embeddings are not configured, no ranking is returned.

Request `{"situation": "英国10月经济增长停滞", "limit": 5}`. Status `needs_ai_config`. Headline `needs embedding config`.

`records` is empty. `partial` is false. `query` and `situation` are both that stored headline. The embedding provider is not set, so nothing was ranked and no similar event was guessed.

## ListMarketImplications

This would ask a configured model for trade-implication cards from stored headlines. Cards are not filled in when AI is not configured. This is not investment advice.

Request `{"frameworkId": "local"}`. Status `needs_ai_config`. Headline `needs AI config`.

`cards` is empty. `emptyReason` is `needs_ai_config`. `degraded` is false. No ticker, direction, or narrative was invented.

## SearchIntelHistory

This is the same embedding search as GetSimilarEvents, under the history name.

Request `{"query": "英国10月经济增长停滞", "limit": 5}`. Status `needs_ai_config`. Headline `needs embedding config`.

`records` is empty. `partial` is false. `upstreamUnavailable` is false. The empty list is the missing embedding provider, not a search that looked through history and found nothing. No keyword search was run in its place.

## SummarizeArticle

This would summarize the supplied headlines with a configured chat model. No summary is invented when AI is not configured.

Request headlines `["英国10月经济增长停滞"]`, empty bodies, language `en`, mode `brief`. Status `needs_ai_config`. Headline `needs AI config`.

The body status is `needs_ai_config`. `summary` is null. `fallback` is false. `error` and `statusDetail` are exactly `AI provider is not set`. `errorType` is `needs_ai_config`.

## AnalyzeStock

This would compute moving averages, RSI, and MACD from stored daily closes, and it would add a model narrative only when AI is configured. It needs at least 21 stored daily closes. No price is invented. This is not investment advice.

Request `{"symbol": "AAPL", "name": "Apple"}`. Status `needs_data_key`. The phrase is `implemented but needs a data key`. Headline `needs stored daily closes`.

`available` is false. `summary`, `provider`, and `model` are null. The price table has no symbols. AAPL was not given a made-up close. The data-key status here means the closes are missing, not that a stock key was present and rejected.

## BacktestStock

This would replay those same technical signals over stored closes and hold each buy or sell for the requested number of sessions.

Request `{"symbol": "AAPL", "eval_window_days": 5}`. Status `needs_data_key`. Headline `needs stored daily closes`.

`available` is false. `evaluations` is empty. `evalWindowDays` is 5. No backtest was stored, because there are no closes to replay. No series was invented to make a win rate.

## GetEconomicStress

This is a local equal-weight stress index from six FRED series. Missing series stay missing and are not filled with zero. Observations are copied from FRED only when `FRED_API_KEY` is set. That key was not set, and the network was blocked.

Request `{}`. Status `needs_data_key`. Headline `unavailable; needs FRED observations`.

All six components are `missing` true, with null raw values and null scores: STLFSI4, VIXCLS, BAMLH0A0HYM2, BAMLC0A0CM, T10Y2Y, and UNRATE. `compositeScore` is null. `label` is empty. `unavailable` is true.

The data-key status means the six series are not in the warehouse. It does not mean a stress index was calculated as zero. No FRED call was made.

## GetMacroSignals

This is seven local rules, one per series, each returning BUY, CASH, or UNKNOWN. The overall verdict needs at least four of one side and none of the other. A missing series is UNKNOWN.

Request `{}`. Status `needs_data_key`. Headline `UNKNOWN; needs FRED observations`.

`verdict` is `UNKNOWN`. `unavailable` is true. `bullishCount` is 0. All seven signals are `missing` true and `verdict` `UNKNOWN`: T10Y2Y, UNRATE, VIXCLS, BAMLH0A0HYM2, STLFSI4, CPIAUCSL, and ICSA. `FRED_API_KEY` was not set, so none of these observations were copied. UNKNOWN here means the inputs are absent. It is not a market call.

## GetFuelShortageDetail

Fuel-shortage rows in the upstream API are curated. This collector has no curated shortage table, and it does not infer shortages from headlines.

Request `{}`. Status `not_meaningfully_implementable`. Headline `no curated shortage rows`.

`shortage` is null. `unavailable` is true. The handler ignores any id. There is no stored shortage to look up, and none was created. This is a refusal, not an empty search result that might fill in later from these snapshots.

## GetGivingSummary

WorldMonitor's giving summary is that product's own donation projections. This collector stores no donation ledger and does not invent flows.

Request `{}`. Status `not_meaningfully_implementable`. Headline `no local donation ledger`.

`dataAvailable` is false. `summary` is null. `fetchedAt` is `0`. Nothing was fetched. The status is a refusal.

## ListFuelShortages

Same refusal as the detail call, for the list.

Request `{}`. Status `not_meaningfully_implementable`. Headline `no curated shortage rows`.

`shortages` is empty. `classifierVersion` is `none`. `upstreamUnavailable` is true. No shortage was inferred from the stored files.

## ListXFeed

The official X API is paid. This collector does not scrape X and does not return posts.

Request `{}`. Status `not_meaningfully_implementable`. Headline `X is not scraped`.

`count` is 0, `enabled` is false, `posts` is empty, and `error` is exactly `X is not scraped and the paid X API is not called.` No posts were invented, and X was not called.

## RecordBaselineSnapshot

The upstream operation rejects client-supplied counts. This module also rejects them. Baselines are written only while reading stored snapshots.

Request `{}`. Status `not_meaningfully_implementable`. Headline `rejected client baseline write`.

`updated` is false. `error` is exactly `disabled: client-supplied baseline counts are rejected`. Nothing was written by this call. GPS and tanker baselines that other handlers read were stored during ingest, not by this operation.

## RegisterInterest

The upstream form is behind Turnstile and sends mail. Turnstile was not bypassed, and this collector does not send email. The email is not stored.

Request `{}`. Status `not_meaningfully_implementable`. Headline `refused; Turnstile not bypassed`.

`status` inside the body is `refused`. `emailSuppressed` is true. `position` is 0. `referralCode` is empty. `referralCount` is 0. No address was submitted and no check page was bypassed.

## SubmitContact

The upstream contact form is behind Turnstile and emails operators. Turnstile was not bypassed, and this collector does not send email. The message is not stored.

Request `{}`. Status `not_meaningfully_implementable`. Headline `refused; Turnstile not bypassed`.

`emailSent` is false. Body `status` is `refused`. No message was stored and no mail was sent.

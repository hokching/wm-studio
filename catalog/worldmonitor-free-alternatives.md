# WorldMonitor free and open alternatives

**Research brief — 21 November 2026 (Hong Kong time, Asia/Hong_Kong).**

This maps all **270** operations in the WorldMonitor OpenAPI 3.1 bundle to the best free or open source a person could use instead of WorldMonitor. Preference order: the official upstream the endpoint already wraps; another official / public-sector / IGO API or bulk download; a well-known openly licensed community source; or, for product features, an honest `none` / `product_only` mark plus building blocks where they exist.

This is a source map, not a recommendation to buy or sell anything, and not a license opinion. Access labels and licence notes reflect official documentation consulted on 21 November 2026; several official pages blocked or timed out from the research host and are called out below.

## Bottom line

WorldMonitor is **partly replaceable** with free and open sources, and **partly a product** that official statistics will not reproduce.

- **182 of 270 operations** have a usable free/open path (`access` is not `none`, and `fit` is not `product_only`). Of those, **96** are essentially the official upstream WorldMonitor already wraps (FRED, World Bank, BIS, EIA, ECB, Eurostat, WTO, UN Comtrade, NASA FIRMS, GDELT, SEC EDGAR, Nominatim, CelesTrak, OpenAQ, IMF PortWatch, and others). Another **43** are close (same or very similar data; you do more joining, lag, or coverage work). **43** usable rows are only partial substitutes.
- **88 operations** have no good public equivalent of the *function WorldMonitor actually sells*: **86** are `product_only` (account CRUD, LLM briefs, proprietary scores and scenarios, webhook/batch plumbing, curated registries) and **80** are `access=none` (the two sets overlap). These include the entire 10-operation company-monitoring surface, which is documented as disabled pending dependency #6003, plus `RecordBaselineSnapshot` (deprecated and disabled).
- Near-term, a team could rebuild the **macro, trade, sanctions, hazards, displacement, and many market-quote** slices by calling official APIs directly — usually with a free key, rate limits, and no WorldMonitor-style batch/jmespath wrapper.
- The live gaps that official portals do not close are **proprietary composites** (resilience and five-factor scorecards, economic-stress and fear-and-greed indexes, chokepoint/route shock models, China nowcasts and corridor “control towers”), **LLM and embeddings products**, **retailer-scraped consumer-price baskets**, **account-scoped features**, and a handful of **data functions with no credible free feed** (monitored X accounts; official S&P 500 breadth, whose constituent data is licensed).
- Residual “almost” cases: IEA oil-stock *cover* is a public web tool without a documented free API (detailed MODS is paid); LiveUAMap Iran events are not an open API (use ACLED/UCDP instead); Windy webcams and many market vendors are free-key or freemium, not open data; ACLED, Reddit, and SIPRI are usable only under restricted terms.

## Counts

All counts are out of 270 operations.

### By access

| Access | Operations | Meaning |
|---|---:|---|
| `open` | 110 | No key; official public or openly offered community API/download |
| `free_key` | 59 | Free registration or API key required |
| `freemium` | 14 | A free tier exists but is limited or rate-capped |
| `restricted` | 7 | Academic, humanitarian, or ToS-limited access |
| `none` | 80 | No credible free/open substitute for this operation’s actual function |

### By fit

| Fit | Operations | Meaning |
|---|---:|---|
| `exact_upstream` | 96 | This is (or is essentially) the source WorldMonitor wraps |
| `close` | 43 | Same or very similar data; coverage, lag, or fields may differ |
| `partial` | 45 | Covers only part of the payload, or a weaker proxy |
| `product_only` | 86 | WorldMonitor-specific logic, UX, or account feature |

**Usable free/open path:** 182 operations.

**No good public equivalent of the product function (`access=none` or `fit=product_only`):** 88 operations.

### By confidence

- **high:** 257
- **medium:** 11
- **low:** 2 — `GetCrossBorderMovements` (thin OpenAPI description) and `ListThermalEscalations` (seeded clusters; sensor not named)

Medium-confidence rows: `GetCarrierOps`, `ListReservoirLevels`, `ListCyberThreats`, `GetChinaMacroSnapshot`, `GetGivingSummary`, `GetPizzintStatus`, `ListGpsInterference`, `GetPhysicalPremiums`, `ListGulfQuotes`, `GetDefenseIndustrialBase`, `GetShippingRates`.

## No good public equivalent (short list)

These are the hardest gaps — not every `product_only` row. Building blocks are noted where they exist; they do not reproduce the WorldMonitor operation.

1. **Company-monitoring (10 operations, currently disabled)** — account-scoped watchlists, impacts, and coverage. Building blocks: SEC EDGAR, GDELT.
2. **Resilience and five-factor / bloc scorecards** (`GetResilienceScore`, `GetResilienceIndicators`, `GetResilienceRanking`, `GetResilienceRuntimeManifest`, `GetFiveFactorScorecard`, `ListFiveFactorScorecards`, `GetBlocScorecard`) — INFORM Risk is the closest official composite and is a different model.
3. **Route, chokepoint, and energy-shock models** (`RouteIntelligence`, `GetCountryChokepointIndex`, `GetBypassOptions`, `GetCountryCostShock`, `GetMultiSectorCostShock`, `ComputeEnergyShockScenario`, `GetRouteExplorerLane`, `GetCountryVulnerabilities`, `GetChokepointDependencies`, `ListVulnerabilityRankings`) — IMF PortWatch and UN Comtrade are inputs, not the scores.
4. **LLM / embeddings products** — `ClassifyEvent`, `DeductSituation`, `GetCountryIntelBrief`, `GetRegionalBrief`, `SummarizeArticle`, `AnalyzeStock`, `SearchIntelHistory`, `GetSimilarEvents`, `ListMarketImplications`.
5. **Forecast and scenario engine** — `GetForecasts`, `GetForecastScorecard`, `GetSimulationPackage`, `GetSimulationOutcome`, `TriggerSimulation`, `RunScenario`, `GetScenarioStatus`, `ListScenarioTemplates`. Polymarket/Metaculus can supply crowd odds only.
6. **China product composites** — `GetChinaActivityNowcast`, `GetChinaDecisionSignals`, `GetChinaCorridorControlTowers` (official NBS/PortWatch series are inputs only).
7. **Retailer-scraped consumer prices and grocery baskets** — six ConsumerPrices operations plus `ListGroceryBasketPrices`. Official CPI and FAO GIEWS are lagged, aggregated proxies, not store-level baskets. `GetConsumerPriceFreshness` is scraper telemetry.
8. **Curated fuel-shortage and energy-disruption registries** — `ListFuelShortages`, `GetFuelShortageDetail`, `ListEnergyDisruptions`.
9. **Account and plumbing features** — `ExecuteBatch`, `ListWebhooks`, `RegisterWebhook`, `ListSentAlerts`, `GetBootstrapData`, `SubmitContact`, `RegisterInterest`, `SubmitReport`, news operator-review routes, `GetWingbitsStatus`, `RecordBaselineSnapshot` (disabled).
10. **Monitored X (Twitter) feed** — `ListXFeed`. The official X API is paid; there is no credible free/open firehose.
11. **Official S&P 500 market breadth** — `GetMarketBreadthHistory`. Constituent data is licensed; a non-S&P universe is only a weak proxy.
12. **Fear & Greed composite** — `GetFearGreedIndex`. CNN-style composites have no official free API; AAII, VIX, and put/call are component building blocks only.
13. **Giving-platform snapshot** — `GetGivingSummary`. No public equivalent of the platform-flow compilation.
14. **Country/regional intelligence products** — `GetRiskScores`, `GetCountryHistory`, `GetRegionalSnapshot`, `GetRegimeHistory`, `GetTemporalBaseline`, `ListTemporalAnomalies`, `ListCrossSourceSignals`, `GetTheaterPosture`.

`ListIranEvents` is disabled unless `IRAN_EVENTS_ENABLED` is set. Its named source, LiveUAMap, is not an open API; ACLED or UCDP is the honest partial substitute.

## Service-by-service mapping

Every operation appears once. Links are the recommended official (or best free/open) source page. Licence caveats and series IDs are in the CSV `notes` column.

### EconomicService (38)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetBisCredit` | [BIS Stats API WS_TC](https://stats.bis.org/api-doc/v2/) | `open` | `exact_upstream` |
| `GetBisExchangeRates` | [BIS Stats API WS_EER](https://stats.bis.org/api-doc/v2/) | `open` | `exact_upstream` |
| `GetBisPolicyRates` | [BIS Stats API WS_CBPOL](https://stats.bis.org/api-doc/v2/) | `open` | `exact_upstream` |
| `GetBlsSeries` | [FRED API (USPRIV, ECIALLCIV) or BLS Public Data API](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `exact_upstream` |
| `GetCapitalFlows` | [IMF SDMX (BOP, CPIS, CDIS) and BIS locational banking statistics](https://data.imf.org/en/Resource-Pages/IMF-API) | `open` | `exact_upstream` |
| `GetChinaActivityNowcast` | [No public equivalent (proprietary nowcast); official NBS and Sentinel-5P as inputs](https://www.stats.gov.cn/english/) | `none` | `product_only` |
| `GetChinaMacroSnapshot` | [National Bureau of Statistics of China / official releases](https://www.stats.gov.cn/english/) | `open` | `close` |
| `GetCrudeInventories` | [EIA weekly crude stocks (WCESTUS1 / PET weekly)](https://www.eia.gov/opendata/documentation.php) | `free_key` | `exact_upstream` |
| `GetEcbFxRates` | [ECB Data Portal EXR / euro foreign-exchange reference rates](https://data.ecb.europa.eu/help/api/data) | `open` | `exact_upstream` |
| `GetEconomicCalendar` | [Official FOMC, BLS, BEA, ECB and Eurostat release calendars](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) | `open` | `close` |
| `GetEconomicStress` | [FRED series (inputs only; 0-100 composite is proprietary)](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `product_only` |
| `GetEnergyCapacity` | [EIA Open Data API v2 (electricity capacity)](https://www.eia.gov/opendata/documentation.php) | `free_key` | `exact_upstream` |
| `GetEnergyCrisisPolicies` | [IEA 2026 Energy Crisis Policy Response Tracker](https://www.iea.org/data-and-statistics/data-tools/2026-energy-crisis-policy-response-tracker) | `open` | `exact_upstream` |
| `GetEnergyPrices` | [EIA Open Data API v2](https://www.eia.gov/opendata/documentation.php) | `free_key` | `exact_upstream` |
| `GetEuFsi` | [ECB Data Portal CISS](https://data.ecb.europa.eu/help/api/data) | `open` | `exact_upstream` |
| `GetEuGasStorage` | [GIE AGSI+ API](https://agsi.gie.eu/) | `free_key` | `exact_upstream` |
| `GetEuYieldCurve` | [ECB Data Portal euro area yield curve](https://data.ecb.europa.eu/help/api/data) | `open` | `exact_upstream` |
| `GetEurostatCountryData` | [Eurostat dissemination API (SDMX)](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction) | `open` | `exact_upstream` |
| `GetFaoFoodPriceIndex` | [FAO Food Price Index official CSV](https://www.fao.org/worldfoodsituation/foodpricesindex) | `open` | `exact_upstream` |
| `GetFoodPrices` | [FAO GIEWS FPMA Tool](https://www.fao.org/giews/data-tools/en/) | `open` | `exact_upstream` |
| `GetFredSeries` | [FRED API series observations](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `exact_upstream` |
| `GetFredSeriesBatch` | [FRED API series observations](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `exact_upstream` |
| `GetGovernmentYieldCurve` | [National DMOs/central banks and OECD monthly 10-year government bond yields](https://data.ecb.europa.eu/help/api/data) | `open` | `exact_upstream` |
| `GetMacroSignals` | [FRED series (inputs only; verdict is proprietary)](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `product_only` |
| `GetNatGasStorage` | [EIA weekly natural gas storage (NW2_EPG0_SWO_R48_BCF)](https://www.eia.gov/opendata/documentation.php) | `free_key` | `exact_upstream` |
| `GetNationalDebt` | [IMF WEO and US Treasury Fiscal Data](https://data.imf.org/en/Resource-Pages/IMF-API) | `open` | `exact_upstream` |
| `GetNo2Activity` | [Copernicus Sentinel-5P TROPOMI NO2](https://dataspace.copernicus.eu/) | `free_key` | `partial` |
| `GetOilInventories` | [EIA, GIE AGSI+ and IEA oil-stocks tool](https://www.eia.gov/opendata/documentation.php) | `free_key` | `close` |
| `GetOilStocksAnalysis` | [IEA Oil Stocks of IEA Countries data tool](https://www.iea.org/data-and-statistics/data-tools/oil-stocks-of-iea-countries) | `open` | `exact_upstream` |
| `GetUsCpiMonthly` | [BLS CPI-U via BLS API or FRED](https://www.bls.gov/developers/) | `free_key` | `exact_upstream` |
| `GetUsInterestRates` | [NY Fed reference rates, Fed H.15, and FRED](https://www.newyorkfed.org/markets/reference-rates) | `open` | `exact_upstream` |
| `GetUsTreasuryParYieldCurve` | [US Treasury daily par yield curve XML](https://home.treasury.gov/treasury-daily-interest-rate-xml-feed) | `open` | `exact_upstream` |
| `GetWorldCpiMonthly` | [National CPI, Eurostat HICP, IMF and OECD CPI series](https://data.imf.org/en/Resource-Pages/IMF-API) | `open` | `close` |
| `ListBigMacPrices` | [The Economist Big Mac Index dataset](https://github.com/TheEconomist/big-mac-data) | `open` | `close` |
| `ListFuelPrices` | [EU Weekly Oil Bulletin and US EIA retail fuel prices](https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en) | `open` | `exact_upstream` |
| `ListGlobalTenders` | [Official procurement portals (SAM.gov, TED, Contracts Finder, CanadaBuys, GETS, World Bank)](https://open.gsa.gov/api/get-opportunities-public-api/) | `free_key` | `close` |
| `ListGroceryBasketPrices` | [FAO GIEWS FPMA staple prices (not a 10-item USD basket)](https://www.fao.org/giews/data-tools/en/) | `open` | `partial` |
| `ListWorldBankIndicators` | [World Bank Indicators API v2](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | `open` | `exact_upstream` |

### IntelligenceService (36)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ClassifyEvent` | No public equivalent (LLM classification product) | `none` | `product_only` |
| `ComputeEnergyShockScenario` | [No public equivalent (scenario model); JODI, EIA and IMF PortWatch as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `DeductSituation` | [No public equivalent (LLM product); Polymarket as the odds building block](https://docs.polymarket.com/getting-started/api) | `none` | `product_only` |
| `GetChinaDecisionSignals` | No public equivalent (composite snapshot product) | `none` | `product_only` |
| `GetCompanyEnrichment` | [SEC EDGAR APIs plus Finnhub (market/news layer)](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `free_key` | `exact_upstream` |
| `GetCountryCoverage` | [No public equivalent (panel coverage product); GDELT and ACLED as inputs](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `product_only` |
| `GetCountryEnergyProfile` | [Ember, JODI, IEA, GIE AGSI+ and EIA official sources](https://ember-energy.org/data/api/) | `free_key` | `close` |
| `GetCountryFacts` | [Wikidata SPARQL and MediaWiki APIs](https://www.wikidata.org/wiki/Wikidata:Data_access) | `open` | `exact_upstream` |
| `GetCountryHistory` | No public equivalent (WorldMonitor score history) | `none` | `product_only` |
| `GetCountryIntelBrief` | No public equivalent (LLM brief product) | `none` | `product_only` |
| `GetCountryPortActivity` | [IMF PortWatch daily port activity](https://portwatch.imf.org/pages/data-and-methodology) | `open` | `exact_upstream` |
| `GetCountryRisk` | [Official travel advisories and sanctions lists (score itself is proprietary)](https://cadataapi.state.gov/) | `open` | `partial` |
| `GetCountrySignalObservations` | No public equivalent (country-panel product); official feeds as building blocks | `none` | `product_only` |
| `GetGdeltTopicTimeline` | [GDELT DOC 2.0 timeline modes](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `exact_upstream` |
| `GetIntelTimeline` | [No public equivalent (product event store); GDELT/ACLED/UCDP as building blocks](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `product_only` |
| `GetPizzintStatus` | [pizzint.watch plus GDELT DOC 2.0](https://pizzint.watch/) | `open` | `exact_upstream` |
| `GetRegimeHistory` | No public equivalent (product regime log) | `none` | `product_only` |
| `GetRegionalBrief` | No public equivalent (seeded weekly brief product) | `none` | `product_only` |
| `GetRegionalSnapshot` | No public equivalent (regional snapshot product) | `none` | `product_only` |
| `GetRiskScores` | [INFORM Risk Index (closest official composite); not the same score](https://drmkc.jrc.ec.europa.eu/inform-index) | `open` | `partial` |
| `GetSimilarEvents` | [No public equivalent (embeddings product); UCDP/ACLED as weaker precedents](https://ucdp.uu.se/apidocs/) | `none` | `product_only` |
| `GetSocialVelocity` | [Reddit official Data API](https://www.reddit.com/dev/api/) | `restricted` | `partial` |
| `ListCompanySignals` | [SEC EDGAR 8-K filings](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `open` | `close` |
| `ListCrossSourceSignals` | No public equivalent (cross-source fusion product) | `none` | `product_only` |
| `ListGpsInterference` | [gpsjam.org](https://gpsjam.org/) | `open` | `exact_upstream` |
| `ListMarketImplications` | No public equivalent (AI product) | `none` | `product_only` |
| `ListMaterialEvents` | [SEC EDGAR current 8-K feed](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `open` | `close` |
| `ListOrefAlerts` | [Home Front Command / oref.org.il alerts feed](https://www.oref.org.il/) | `open` | `exact_upstream` |
| `ListSatellites` | [CelesTrak GP/TLE query](https://celestrak.org/NORAD/documentation/gp-data-formats.php) | `open` | `exact_upstream` |
| `ListSecurityAdvisories` | [Official travel and health advisory sources](https://cadataapi.state.gov/) | `open` | `exact_upstream` |
| `ListTelegramFeed` | [Telegram Bot API for public channels you are allowed to read](https://core.telegram.org/bots/api) | `free_key` | `partial` |
| `ListWsbTickers` | [Reddit official Data API](https://www.reddit.com/dev/api/) | `restricted` | `partial` |
| `ListXFeed` | No credible free/open substitute (X API is paid) | `none` | `product_only` |
| `SearchGdeltDocuments` | [GDELT DOC 2.0 API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `exact_upstream` |
| `SearchIntelHistory` | No public equivalent (vector search over WorldMonitor's store) | `none` | `product_only` |
| `SearchSecFilings` | [SEC EDGAR full-text search and data.sec.gov APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `open` | `exact_upstream` |

### MarketService (26)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `AnalyzeStock` | [No public equivalent (AI analysis product); price and SEC/news as inputs](https://finnhub.io/docs/api) | `none` | `product_only` |
| `BacktestStock` | [No public equivalent (product backtest); daily prices from Alpha Vantage/FRED](https://www.alphavantage.co/documentation/) | `none` | `product_only` |
| `GetCotPositioning` | [CFTC Public Reporting Environment (Socrata) COT datasets](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm) | `open` | `exact_upstream` |
| `GetCountryStockIndex` | [Official exchange publications or Finnhub/Alpha Vantage index quotes](https://finnhub.io/docs/api) | `freemium` | `close` |
| `GetFearGreedIndex` | [No official free API for a CNN-style Fear & Greed composite](https://www.aaii.com/sentimentsurvey) | `none` | `partial` |
| `GetGoldIntelligence` | [LBMA/FRED gold prices, CFTC COT, SPDR GLD holdings and IMF reserves](https://fred.stlouisfed.org/docs/api/fred/) | `free_key` | `close` |
| `GetHyperliquidFlow` | [Hyperliquid Info API](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint) | `open` | `exact_upstream` |
| `GetInsiderTransactions` | [SEC EDGAR Form 4 filings (official) or Finnhub insider endpoint](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `open` | `exact_upstream` |
| `GetMarketBreadthHistory` | No credible free official S&P 500 breadth feed (constituent data is licensed) | `none` | `partial` |
| `GetPhysicalDivergenceIndex` | [No public equivalent (composite index); SGE and COMEX/FRED as inputs](https://fred.stlouisfed.org/docs/api/fred/) | `none` | `product_only` |
| `GetPhysicalPremiums` | [Shanghai Gold Exchange published benchmarks and COMEX/FRED gold-silver futures](https://www.sge.com.cn/) | `open` | `partial` |
| `GetPriceHistory` | [Alpha Vantage daily time series (or official/FRED series where available)](https://www.alphavantage.co/documentation/) | `free_key` | `close` |
| `GetSectorSummary` | [Finnhub quotes with a secondary market-data fallback](https://finnhub.io/docs/api) | `freemium` | `exact_upstream` |
| `GetStockAnalysisHistory` | No public equivalent (product analysis store) | `none` | `product_only` |
| `ListAiTokens` | [CoinGecko Demo API (categories / markets)](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListCommodityQuotes` | [Alpha Vantage / official commodity and energy sources (not unofficial Yahoo)](https://www.alphavantage.co/documentation/) | `free_key` | `close` |
| `ListCryptoQuotes` | [CoinGecko Demo API (CoinPaprika fallback)](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListCryptoSectors` | [CoinGecko Demo API (categories / markets)](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListDefiTokens` | [CoinGecko Demo API (categories / markets)](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListEarningsCalendar` | [Finnhub earnings calendar](https://finnhub.io/docs/api) | `freemium` | `exact_upstream` |
| `ListEtfFlows` | [Alpha Vantage or other official-key quote APIs (volume proxy, not true fund flows)](https://www.alphavantage.co/documentation/) | `free_key` | `exact_upstream` |
| `ListGulfQuotes` | [Official GCC exchange pages plus ECB/central-bank FX and EIA oil](https://www.eia.gov/opendata/documentation.php) | `free_key` | `close` |
| `ListMarketQuotes` | [Finnhub or Alpha Vantage quote APIs](https://finnhub.io/docs/api) | `freemium` | `close` |
| `ListOtherTokens` | [CoinGecko Demo API (categories / markets)](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListStablecoinMarkets` | [CoinGecko Demo API](https://docs.coingecko.com/docs/setting-up-your-api-key) | `freemium` | `exact_upstream` |
| `ListStoredStockBacktests` | No public equivalent (product backtest store) | `none` | `product_only` |

### SupplyChainService (25)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetBypassOptions` | No public equivalent (bypass-ranking product) | `none` | `product_only` |
| `GetChinaCorridorControlTowers` | [No public equivalent (corridor composition product); PortWatch, AIS and official customs as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `GetChokepointDependencies` | [No public equivalent (inverse dependency index); PortWatch and Comtrade as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `GetChokepointHistory` | [IMF PortWatch daily chokepoints time series](https://portwatch.imf.org/pages/data-and-methodology) | `open` | `close` |
| `GetChokepointStatus` | [IMF PortWatch daily chokepoints data](https://portwatch.imf.org/pages/data-and-methodology) | `open` | `close` |
| `GetCountryChokepointIndex` | [No public equivalent (exposure-score product); PortWatch and UN Comtrade as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `GetCountryCostShock` | No public equivalent (cost-shock model) | `none` | `product_only` |
| `GetCountryProducts` | [UN Comtrade HS trade (you curate the 'strategic' basket)](https://comtradeplus.un.org/en/api-docs) | `free_key` | `partial` |
| `GetCountryVulnerabilities` | [No public equivalent (vulnerability scores); USGS and Comtrade as inputs](https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries) | `none` | `product_only` |
| `GetCriticalMinerals` | [USGS Mineral Commodity Summaries and related official mineral statistics](https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries) | `open` | `close` |
| `GetFuelShortageDetail` | No public equivalent (curated shortage dossier) | `none` | `product_only` |
| `GetMineralProduction` | [USGS Mineral Commodity Summaries and BGS World Mineral Statistics](https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries) | `open` | `exact_upstream` |
| `GetMultiSectorCostShock` | No public equivalent (multi-sector shock model) | `none` | `product_only` |
| `GetPipelineDetail` | [Global Energy Monitor pipeline tracker (plus official project docs)](https://globalenergymonitor.org/download-data) | `open` | `close` |
| `GetRouteExplorerLane` | [No public equivalent (Route Explorer product); PortWatch, Comtrade and AIS as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `GetRouteImpact` | [UN Comtrade (trade value and concentration only)](https://comtradeplus.un.org/en/api-docs) | `free_key` | `partial` |
| `GetSectorDependency` | [UN Comtrade concentration metrics (flags/profile are proprietary)](https://comtradeplus.un.org/en/api-docs) | `free_key` | `partial` |
| `GetShippingRates` | [Shanghai Shipping Exchange SCFI and other official published freight indices](https://en.sse.net.cn/) | `open` | `partial` |
| `GetShippingStress` | [Free-key market-data APIs for BDRY and carrier equities (score is proprietary)](https://www.alphavantage.co/documentation/) | `free_key` | `partial` |
| `GetStorageFacilityDetail` | [GEM / GIE / EIA facility records (evidence log is product-only)](https://globalenergymonitor.org/download-data) | `open` | `partial` |
| `ListEnergyDisruptions` | [No public equivalent of this asset event log; news, GIE and official notices as proxies](https://agsi.gie.eu/) | `none` | `product_only` |
| `ListFuelShortages` | No public equivalent of this curated global shortage registry | `none` | `product_only` |
| `ListPipelines` | [Global Energy Monitor oil and gas infrastructure trackers](https://globalenergymonitor.org/download-data) | `open` | `close` |
| `ListStorageFacilities` | [GEM infrastructure trackers plus GIE storage map and official SPR lists](https://globalenergymonitor.org/download-data) | `open` | `close` |
| `ListVulnerabilityRankings` | No public equivalent (product ranking) | `none` | `product_only` |

### NewsService (16)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListCountryHeadlines` | [GDELT DOC 2.0 country queries or official publisher RSS](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `partial` |
| `ListErrorReports` | No public equivalent (operator review queue) | `none` | `product_only` |
| `ListFeedDigest` | The same publishers' official RSS feeds (no unified official digest) | `open` | `partial` |
| `ListLabelChanges` | No public equivalent (corroboration-label product) | `none` | `product_only` |
| `ListMediaPerspective` | [GDELT source-country and tone facets (weaker grouping)](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `partial` |
| `ListNewsPool` | [Publisher RSS plus GDELT (no official merged pool)](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `partial` |
| `ListSentAlerts` | No public equivalent (account-scoped alert log) | `none` | `product_only` |
| `ListSourceItems` | Those sources' official RSS or site feeds | `open` | `partial` |
| `ReviewErrorReport` | No public equivalent (operator review action) | `none` | `product_only` |
| `SearchClaimHeadlines` | [GDELT DOC 2.0 or direct RSS keyword search](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `partial` |
| `SearchFactChecks` | [Google Fact Check Tools API (ClaimReview search)](https://developers.google.com/fact-check/tools/api) | `free_key` | `close` |
| `SearchHeadlineArchive` | [GDELT DOC 2.0 (multi-day / full-year search)](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `close` |
| `SearchHeadlines` | [GDELT DOC 2.0 (24h timespan) or publisher RSS](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `partial` |
| `SubmitErrorReport` | No public equivalent (product error-report intake) | `none` | `product_only` |
| `SummarizeArticle` | No public equivalent (LLM summarization product) | `none` | `product_only` |
| `GetSummarizeArticleCache` | No public equivalent (product summary cache) | `none` | `product_only` |

### AviationService (12)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetAirportOpsSummary` | [FAA NAS Status and ASPM/OPS reports](https://nasstatus.faa.gov/api/airport-events) | `open` | `partial` |
| `GetCarrierOps` | [FAA ASPM carrier and airport statistics](https://aspm.faa.gov/) | `open` | `partial` |
| `GetFlightStatus` | [Amadeus Flight Status / Offers APIs (self-service)](https://developers.amadeus.com/self-service/category/flights) | `freemium` | `close` |
| `GetYoutubeLiveStreamInfo` | [YouTube oEmbed endpoint](https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=VIDEO_ID&format=json) | `open` | `exact_upstream` |
| `ListAircraftEmergencies` | [adsb.lol squawk API](https://www.adsb.lol/docs/open-data/api) | `open` | `close` |
| `ListAirportDelays` | [FAA NAS Status airport-events API](https://nasstatus.faa.gov/api/airport-events) | `open` | `partial` |
| `ListAirportFlights` | [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `partial` |
| `ListAviationNews` | [Publisher aviation RSS feeds (e.g. FlightGlobal)](https://www.flightglobal.com/) | `open` | `close` |
| `SearchFlightPrices` | [Amadeus Flight Offers Search API](https://developers.amadeus.com/self-service/category/flights) | `freemium` | `close` |
| `SearchGoogleDates` | [Amadeus Flight Offers Search API](https://developers.amadeus.com/self-service/category/flights) | `freemium` | `partial` |
| `SearchGoogleFlights` | [Amadeus Flight Offers Search API](https://developers.amadeus.com/self-service/category/flights) | `freemium` | `partial` |
| `TrackAircraft` | [OpenSky Network state vectors](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `close` |

### InfrastructureService (12)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetBootstrapData` | No public equivalent (product dashboard cache) | `none` | `product_only` |
| `GetCableHealth` | [NGA Maritime Safety Information navigational warnings](https://msi.nga.mil/NavWarnings) | `open` | `partial` |
| `GetIpGeo` | [MaxMind GeoLite2 (for IP geolocation generally)](https://dev.maxmind.com/geoip/geolite2-free-geolocation-data) | `free_key` | `partial` |
| `GetTemporalBaseline` | No public equivalent (WorldMonitor baseline model) | `none` | `product_only` |
| `ListInternetDdosAttacks` | [Cloudflare Radar API](https://developers.cloudflare.com/radar/) | `free_key` | `exact_upstream` |
| `ListInternetOutages` | [Cloudflare Radar API](https://developers.cloudflare.com/radar/) | `free_key` | `exact_upstream` |
| `ListInternetTrafficAnomalies` | [Cloudflare Radar API](https://developers.cloudflare.com/radar/) | `free_key` | `exact_upstream` |
| `ListServiceStatuses` | [Vendors' official public status pages](https://www.cloudflarestatus.com/) | `open` | `close` |
| `ListTemporalAnomalies` | [No public equivalent (computed anomaly product); GDELT and FIRMS as inputs](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `none` | `product_only` |
| `RecordBaselineSnapshot` | No public equivalent (disabled product mutation) | `none` | `product_only` |
| `ReverseGeocode` | [OpenStreetMap Nominatim reverse API](https://nominatim.org/release-docs/latest/api/Reverse/) | `open` | `exact_upstream` |
| `SearchPlace` | [OpenStreetMap Nominatim search API](https://nominatim.org/release-docs/latest/api/Search/) | `open` | `exact_upstream` |

### CompanyMonitoringService (10)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `CreateMonitoredCompany` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `GetCompanyCoverage` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `GetCompanyMaterialEvent` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `GetCompanyMonitoringStatus` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `ImportMonitoredCompanyBatch` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `ListCompanyEventChanges` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `ListCompanyEventImpacts` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `ListMonitoredCompanies` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `SetMonitoredCompanyState` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |
| `UpdateMonitoredCompany` | No public equivalent (account-scoped product; currently disabled) | `none` | `product_only` |

### MilitaryService (10)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetAircraftDetails` | [OpenSky aircraft database (Wingbits itself is commercial)](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `partial` |
| `GetAircraftDetailsBatch` | [OpenSky aircraft database (batch client-side)](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `partial` |
| `GetDefenseIndustrialBase` | [SIPRI Arms Transfers Database](https://www.sipri.org/databases/armstransfers) | `restricted` | `close` |
| `GetTheaterPosture` | No public equivalent (assessed posture product) | `none` | `product_only` |
| `GetUSNIFleetReport` | [USNI News Fleet Tracker articles](https://news.usni.org/category/fleet-tracker) | `open` | `exact_upstream` |
| `GetWingbitsLiveFlight` | [OpenSky live state by ICAO24 (photo/schedule not included)](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `partial` |
| `GetWingbitsStatus` | No public equivalent (vendor configuration flag) | `none` | `product_only` |
| `ListDefensePatents` | [USPTO Open Data Portal (PatentsView successor)](https://data.uspto.gov/support/transition-guide/patentsview) | `free_key` | `exact_upstream` |
| `ListMilitaryBases` | [OpenStreetMap and US HIFLD military-installation data](https://hifld-geoplatform.opendata.arcgis.com/) | `open` | `close` |
| `ListMilitaryFlights` | [OpenSky Network state vectors (military metadata)](https://openskynetwork.github.io/opensky-api/rest.html) | `open` | `close` |

### TradeService (9)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetBilateralTariff` | [WITS UNCTAD TRAINS API](https://wits.worldbank.org/witsapiintro.aspx?lang=en) | `open` | `exact_upstream` |
| `GetCustomsRevenue` | [US Treasury Fiscal Data Monthly Treasury Statement](https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/) | `open` | `exact_upstream` |
| `GetMonthlySitcTrade` | [Malaysia OpenDOSM monthly trade by SITC section](https://open.dosm.gov.my/data-catalogue/trade_sitc_1d) | `open` | `exact_upstream` |
| `GetTariffTrends` | [WTO Timeseries API and/or WITS](https://apiportal.wto.org/) | `free_key` | `exact_upstream` |
| `GetTradeBarriers` | [WTO Timeseries API (agricultural vs non-agricultural applied tariff averages)](https://apiportal.wto.org/) | `free_key` | `exact_upstream` |
| `GetTradeFlows` | [WTO Timeseries API (ITS merchandise trade values)](https://apiportal.wto.org/) | `free_key` | `exact_upstream` |
| `GetTradeRestrictions` | [WTO Timeseries API (MFN applied tariff indicators)](https://apiportal.wto.org/) | `free_key` | `exact_upstream` |
| `GetUsImportDuty` | [USITC Harmonized Tariff Schedule REST tools](https://hts.usitc.gov/) | `open` | `exact_upstream` |
| `ListComtradeFlows` | [UN Comtrade Plus API](https://comtradeplus.un.org/en/api-docs) | `free_key` | `exact_upstream` |

### ClimateService (7)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetCo2Monitoring` | [NOAA GML carbon-cycle trends data](https://gml.noaa.gov/ccgg/trends/data.html) | `open` | `exact_upstream` |
| `GetOceanIceData` | [NSIDC Sea Ice Index, NASA sea level, NOAA ocean heat and SST](https://nsidc.org/data/g02135) | `open` | `exact_upstream` |
| `ListAirQualityData` | [OpenAQ API v3](https://docs.openaq.org/) | `free_key` | `exact_upstream` |
| `ListClimateAnomalies` | [Open-Meteo Historical Weather API (ERA5)](https://open-meteo.com/en/docs/historical-weather-api) | `open` | `exact_upstream` |
| `ListClimateDisasters` | [ReliefWeb, GDACS, NASA EONET and NASA FIRMS](https://apidoc.reliefweb.int/) | `free_key` | `exact_upstream` |
| `ListClimateNews` | [ReliefWeb reports API and publisher climate RSS](https://apidoc.reliefweb.int/) | `free_key` | `partial` |
| `ListReservoirLevels` | [NASA ICESat-2 ATL13 inland water / Hydroweb](https://nsidc.org/data/atl13) | `free_key` | `close` |

### ConsumerPricesService (6)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetConsumerPriceBasketSeries` | [Official CPI and FAO GIEWS food prices (not retailer scrapes)](https://www.bls.gov/developers/) | `free_key` | `partial` |
| `GetConsumerPriceFreshness` | No public equivalent (scraper operational telemetry) | `none` | `product_only` |
| `GetConsumerPriceOverview` | [Official CPI and FAO GIEWS food prices (not retailer scrapes)](https://www.bls.gov/developers/) | `free_key` | `partial` |
| `ListConsumerPriceCategories` | [Official CPI and FAO GIEWS food prices (not retailer scrapes)](https://www.bls.gov/developers/) | `free_key` | `partial` |
| `ListConsumerPriceMovers` | [Official CPI and FAO GIEWS food prices (not retailer scrapes)](https://www.bls.gov/developers/) | `free_key` | `partial` |
| `ListRetailerPriceSpreads` | [Official CPI and FAO GIEWS food prices (not retailer scrapes)](https://www.bls.gov/developers/) | `free_key` | `partial` |

### ResilienceService (6)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetDemographicsCapability` | [UN World Population Prospects, UNESCO UIS and ILOSTAT / World Bank](https://population.un.org/wpp/) | `open` | `close` |
| `GetFoodStocks` | [USDA FAS PSD API and FAOSTAT](https://apps.fas.usda.gov/psdonline/app/index.html) | `free_key` | `exact_upstream` |
| `GetResilienceIndicators` | [World Bank Indicators, UN and FAO official series (inputs only)](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | `open` | `product_only` |
| `GetResilienceRanking` | [INFORM Risk Index rankings (different methodology)](https://drmkc.jrc.ec.europa.eu/inform-index) | `open` | `product_only` |
| `GetResilienceScore` | [INFORM Risk Index (closest official composite; not the same score)](https://drmkc.jrc.ec.europa.eu/inform-index) | `open` | `product_only` |
| `GetResilienceRuntimeManifest` | No public equivalent (product scoring runtime metadata) | `none` | `product_only` |

### ConflictService (5)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetHumanitarianSummary` | [HDX Humanitarian API (HAPI)](https://docs.humdata.org/build/hdx-apis/hapi) | `free_key` | `exact_upstream` |
| `GetHumanitarianSummaryBatch` | [HDX Humanitarian API (HAPI)](https://docs.humdata.org/build/hdx-apis/hapi) | `free_key` | `close` |
| `ListAcledEvents` | [ACLED API](https://acleddata.com/api-documentation/getting-started) | `restricted` | `exact_upstream` |
| `ListIranEvents` | [ACLED Iran events (LiveUAMap itself is not an open API)](https://acleddata.com/api-documentation/getting-started) | `restricted` | `partial` |
| `ListUcdpEvents` | [UCDP GED API](https://ucdp.uu.se/apidocs/) | `restricted` | `exact_upstream` |

### ForecastService (5)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetForecastScorecard` | No public equivalent (WorldMonitor forecast product); Polymarket/Metaculus as building blocks | `none` | `product_only` |
| `GetForecasts` | [No public equivalent (WorldMonitor forecast product); Polymarket/Metaculus as building blocks](https://docs.polymarket.com/getting-started/api) | `open` | `product_only` |
| `GetSimulationOutcome` | No public equivalent (WorldMonitor forecast product); Polymarket/Metaculus as building blocks | `none` | `product_only` |
| `GetSimulationPackage` | No public equivalent (WorldMonitor forecast product); Polymarket/Metaculus as building blocks | `none` | `product_only` |
| `TriggerSimulation` | No public equivalent (WorldMonitor forecast product); Polymarket/Metaculus as building blocks | `none` | `product_only` |

### DisplacementService (4)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetCrossBorderMovements` | [IOM DTM flow-monitoring / UNHCR population statistics](https://dtm.iom.int/data-and-analysis/dtm-api) | `free_key` | `partial` |
| `GetDisplacementSummary` | [UNHCR Refugee Statistics API](https://api.unhcr.org/docs/refugee-statistics.html) | `open` | `exact_upstream` |
| `GetInternalDisplacement` | [IOM Displacement Tracking Matrix API](https://dtm.iom.int/data-and-analysis/dtm-api) | `free_key` | `exact_upstream` |
| `GetPopulationExposure` | [WorldPop and UN World Population Prospects](https://www.worldpop.org/) | `open` | `close` |

### OrbitalService (4)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetCountryImageryEvidence` | [No public equivalent (watched-site registry product); STAC + CelesTrak as inputs](https://planetarycomputer.microsoft.com/docs/overview/about) | `none` | `product_only` |
| `GetPointPasses` | [CelesTrak TLEs plus local SGP4 propagation (and a STAC catalog for images)](https://celestrak.org/NORAD/documentation/gp-data-formats.php) | `open` | `close` |
| `GetWatchedSiteImagery` | No public equivalent (watched-site registry product) | `none` | `product_only` |
| `ListImagingSatellites` | [CelesTrak TLEs plus a public satellite catalog (UCS/SATCAT)](https://celestrak.org/NORAD/documentation/gp-data-formats.php) | `open` | `partial` |

### ResearchService (4)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListArxivPapers` | [arXiv API](https://info.arxiv.org/help/api/index.html) | `open` | `exact_upstream` |
| `ListHackernewsItems` | [Official Hacker News Firebase API](https://github.com/HackerNews/API) | `open` | `exact_upstream` |
| `ListTechEvents` | [Techmeme and dev.events official pages/feeds](https://www.techmeme.com/) | `open` | `close` |
| `ListTrendingRepos` | [OSSInsight plus GitHub Search API](https://docs.github.com/en/rest) | `free_key` | `exact_upstream` |

### MaritimeService (3)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetVesselSnapshot` | [AISStream WebSocket API](https://aisstream.io/documentation) | `free_key` | `close` |
| `ListNavigationalWarnings` | [NGA Maritime Safety Information broadcast warnings API](https://msi.nga.mil/NavWarnings) | `open` | `exact_upstream` |
| `ListUkmtoIncidents` | [UKMTO official warnings and products](https://www.ukmto.org/ukmto-products) | `open` | `exact_upstream` |

### ScenarioService (3)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetScenarioStatus` | No public equivalent (scenario-engine product) | `none` | `product_only` |
| `ListScenarioTemplates` | No public equivalent (scenario-engine product) | `none` | `product_only` |
| `RunScenario` | No public equivalent (scenario-engine product) | `none` | `product_only` |

### ScorecardService (3)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetBlocScorecard` | [No public equivalent (WorldMonitor five-factor methodology); official series as inputs](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | `none` | `product_only` |
| `GetFiveFactorScorecard` | [No public equivalent (WorldMonitor five-factor methodology); official series as inputs](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | `none` | `product_only` |
| `ListFiveFactorScorecards` | [No public equivalent (WorldMonitor five-factor methodology); official series as inputs](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | `none` | `product_only` |

### ShippingV2Service (3)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `RouteIntelligence` | [No public equivalent (route score product); IMF PortWatch and UN Comtrade as inputs](https://portwatch.imf.org/pages/data-and-methodology) | `none` | `product_only` |
| `ListWebhooks` | No public equivalent (account webhook registry) | `none` | `product_only` |
| `RegisterWebhook` | No public equivalent (account webhook registration) | `none` | `product_only` |

### CyberService (2)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetNetworkInfo` | [RIPEstat Data API](https://stat.ripe.net/docs/02.data-api/) | `open` | `exact_upstream` |
| `ListCyberThreats` | [CISA KEV catalog and NVD CVE API](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | `open` | `partial` |

### HealthService (2)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListAirQualityAlerts` | [OpenAQ API v3 (plus optional WAQI)](https://docs.openaq.org/) | `free_key` | `exact_upstream` |
| `ListDiseaseOutbreaks` | [WHO Disease Outbreak News, CDC, ECDC and related official/alert pages](https://www.who.int/emergencies/disease-outbreak-news) | `open` | `exact_upstream` |

### LeadsService (2)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `RegisterInterest` | No public equivalent (lead-capture product) | `none` | `product_only` |
| `SubmitContact` | No public equivalent (lead-capture product) | `none` | `product_only` |

### SanctionsService (2)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListSanctionsPressure` | [OFAC Sanctions List Service and Canada SEMA consolidated list](https://ofac.treasury.gov/sanctions-list-service) | `open` | `exact_upstream` |
| `LookupSanctionEntity` | [OFAC lists plus the official Consolidated Screening List API](https://www.trade.gov/consolidated-screening-list) | `free_key` | `exact_upstream` |

### WebcamService (2)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetWebcamImage` | [Windy Webcams API](https://api.windy.com/webcams/docs) | `free_key` | `exact_upstream` |
| `ListWebcams` | [Windy Webcams API](https://api.windy.com/webcams/docs) | `free_key` | `exact_upstream` |

### BatchService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ExecuteBatch` | No public equivalent (client-side concurrency) | `none` | `product_only` |

### FeedbackService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `SubmitReport` | No public equivalent (product feedback inbox) | `none` | `product_only` |

### GivingService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetGivingSummary` | No public equivalent of this platform-giving snapshot | `none` | `product_only` |

### ImageryService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `SearchImagery` | [STAC catalogs (Element84 Earth Search, Microsoft Planetary Computer, Copernicus)](https://planetarycomputer.microsoft.com/docs/overview/about) | `open` | `close` |

### NaturalService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListNaturalEvents` | [NASA EONET, GDACS, NHC and HKO official feeds](https://eonet.gsfc.nasa.gov/docs/v3) | `open` | `exact_upstream` |

### PositiveEventsService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListPositiveGeoEvents` | [GDELT GKG / DOC 2.0 (tone and location)](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/) | `open` | `close` |

### PredictionService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListPredictionMarkets` | [Polymarket Gamma API and Metaculus API](https://docs.polymarket.com/getting-started/api) | `open` | `close` |

### RadiationService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListRadiationObservations` | [EPA RadNet and Safecast API](https://www.epa.gov/radnet/radnet-csv-file-downloads) | `open` | `exact_upstream` |

### SafetyService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `GetTorontoSafety` | [Toronto Police Service Public Safety Data Portal](https://opendata-torontops.opendata.arcgis.com/pages/open-data) | `open` | `exact_upstream` |

### SeismologyService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListEarthquakes` | [USGS FDSN Event API and Earthquakes Canada FDSN](https://earthquake.usgs.gov/fdsnws/event/1/) | `open` | `close` |

### ThermalService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListThermalEscalations` | [NASA FIRMS / VIIRS thermal detections (possible upstream; not named)](https://firms.modaps.eosdis.nasa.gov/api/map_key/) | `free_key` | `partial` |

### UnrestService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListUnrestEvents` | [ACLED API plus GDELT DOC/GEO 2.0](https://acleddata.com/api-documentation/getting-started) | `restricted` | `exact_upstream` |

### WildfireService (1)

| Operation | Alternative | Access | Fit |
|---|---|---|---|
| `ListFireDetections` | [NASA FIRMS MAP KEY area API](https://firms.modaps.eosdis.nasa.gov/api/map_key/) | `free_key` | `exact_upstream` |

## Caveats

- **Keys and rate limits.** A free API key is not the same as open data. FRED, EIA, OpenAQ, FIRMS, Cloudflare Radar, GIE AGSI+, WTO, UN Comtrade, USDA PSD, CoinGecko (demo plan), Amadeus, Windy, AISStream, HAPI, IOM DTM, MaxMind GeoLite2, and others require registration and impose quotas. WorldMonitor’s `ExecuteBatch` and per-GET `jmespath` projection have no official equivalent — you must parallelise and trim fields yourself.
- **Restricted terms.** ACLED API access is tiered by organisation and is not on the Open tier. Reddit’s official API is tightly licensed for commercial use. SIPRI arms-transfer downloads typically require accepting non-commercial/research terms. UCDP documentation now describes an access token — confirm current registration before treating it as fully open. Cloudflare Radar is documented as CC BY-NC 4.0 (non-commercial). Nominatim’s public instance is limited to about 1 request/second with a real User-Agent; heavy use requires self-hosting (ODbL attribution).
- **Licence uncertainty.** Where this brief or the CSV says “unknown” or “confirm current terms,” no licence was invented. US government statistical and filing systems (Treasury, SEC, USGS, NOAA, NASA, EIA, BLS, FAA, CFTC, OFAC) are generally public information with attribution expected and fair-access rules (especially SEC User-Agent / 10 r/s). That is not a blanket redistribution opinion for every mirrored series on FRED.
- **Paid sources are not alternatives here.** IEA Monthly Oil Data Service and IEA Releases API, IISS Military Balance, Bloomberg/official S&P 500 data, FlightAware AeroAPI, MarineTraffic/Spire, Wingbits, and the paid X API are mentioned only as context. The IEA *Oil Stocks of IEA Countries* web tool and the *2026 Energy Crisis Policy Response Tracker* are public pages without a documented free machine API.
- **Yahoo Finance is not treated as an official open API**, even where WorldMonitor uses Yahoo symbols. Preferred paths are Finnhub or Alpha Vantage (freemium/free_key), EIA, FRED, or official exchange/DMO publications.
- **WorldMonitor-specific behaviour still has to be rebuilt:** official-calendar unions, 0–100 composites, corroboration labels, watched-site registries, curated “strategic” HS baskets, pipeline/storage classifier badges, and edge-header IP geolocation (`GetIpGeo`).
- **Disabled or degraded WorldMonitor surfaces** do not change the mapping: company-monitoring remains disabled pending #6003; `RecordBaselineSnapshot` is deprecated and returns 403; `ListIranEvents` is off by default. Several query parameters in the spec are documented as currently ignored (no-ops).
- **Examples in the WorldMonitor OpenAPI are often synthetic** and were not used as live values.
- **URL checks (21 November 2026, from this research host).** Two 404s were replaced: the bare YouTube oEmbed path (a parameterized `url`+`format=json` call returned 200) and `https://data.stats.gov.cn/english/` (replaced with `https://www.stats.gov.cn/english/`). The UN WPP Data Portal “about/dataapi” URL timed out and was replaced with `https://population.un.org/wpp/` (the Data Portal home also returned 200). Official pages that **failed with 403, 429, 503, a bot/human-verification interstitial, or a timeout were kept** and annotated in the CSV notes: FRED API docs (timeout / HTTP/2 error), IMF API resource page (403), IOM DTM API page (403), Ember API page (403), ACLED getting-started (403), BLS developers (403), SEC EDGAR API docs (403), UKMTO products (403), USNI Fleet Tracker (403), oref.org.il (403), AAII sentiment survey (403), Reddit API docs (429), NGA MSI NavWarnings (503), USGS Mineral Commodity Summaries landing page (405 + human verification; `https://pubs.usgs.gov/publication/mcs2025` returned 200).

## Source citations (consulted 21 November 2026, Hong Kong time)

Primary official documentation used for this map. Access and licence wording were taken from these pages or their immediate official children, not from scrapers or mirrors, except as noted in URL-check caveats.

- St. Louis Fed, FRED API docs — https://fred.stlouisfed.org/docs/api/fred/
- World Bank Data Help Desk, Indicators API — https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation
- U.S. EIA Open Data API documentation — https://www.eia.gov/opendata/documentation.php
- BIS Stats API v2 — https://stats.bis.org/api-doc/v2/
- ECB Data Portal API — https://data.ecb.europa.eu/help/api/data
- Eurostat API introduction — https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-introduction
- IMF Data API resource page — https://data.imf.org/en/Resource-Pages/IMF-API
- U.S. Treasury Fiscal Data API — https://fiscaldata.treasury.gov/api-documentation/
- U.S. Treasury daily interest-rate XML feed — https://home.treasury.gov/treasury-daily-interest-rate-xml-feed
- WTO Developer Portal — https://apiportal.wto.org/
- UN Comtrade API docs — https://comtradeplus.un.org/en/api-docs
- World Bank WITS / UNCTAD TRAINS API introduction — https://wits.worldbank.org/witsapiintro.aspx?lang=en
- Malaysia OpenDOSM, monthly trade by SITC section — https://open.dosm.gov.my/data-catalogue/trade_sitc_1d
- USITC Harmonized Tariff Schedule — https://hts.usitc.gov/
- GIE AGSI+ — https://agsi.gie.eu/
- FAO Food Price Index — https://www.fao.org/worldfoodsituation/foodpricesindex
- FAO GIEWS data tools — https://www.fao.org/giews/data-tools/en/
- IEA Oil Stocks of IEA Countries — https://www.iea.org/data-and-statistics/data-tools/oil-stocks-of-iea-countries
- IEA 2026 Energy Crisis Policy Response Tracker — https://www.iea.org/data-and-statistics/data-tools/2026-energy-crisis-policy-response-tracker
- European Commission Weekly Oil Bulletin — https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en
- NY Fed reference rates — https://www.newyorkfed.org/markets/reference-rates
- FOMC calendars — https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- BLS developers — https://www.bls.gov/developers/
- USDA FAS PSD Online — https://apps.fas.usda.gov/psdonline/app/index.html
- NBS China (English) — https://www.stats.gov.cn/english/
- ACLED API getting started — https://acleddata.com/api-documentation/getting-started
- UCDP API docs — https://ucdp.uu.se/apidocs/
- HDX HAPI — https://docs.humdata.org/build/hdx-apis/hapi
- UNHCR Refugee Statistics API — https://api.unhcr.org/docs/refugee-statistics.html
- IOM DTM API — https://dtm.iom.int/data-and-analysis/dtm-api
- UN World Population Prospects — https://population.un.org/wpp/
- WorldPop — https://www.worldpop.org/
- INFORM Risk Index — https://drmkc.jrc.ec.europa.eu/inform-index
- OFAC Sanctions List Service — https://ofac.treasury.gov/sanctions-list-service
- ITA Consolidated Screening List — https://www.trade.gov/consolidated-screening-list
- SEC EDGAR APIs — https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- GDELT DOC 2.0 announcement / documentation — https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
- CelesTrak GP data formats — https://celestrak.org/NORAD/documentation/gp-data-formats.php
- U.S. State Department Consular Affairs Data API — https://cadataapi.state.gov/
- Wikidata data access — https://www.wikidata.org/wiki/Wikidata:Data_access
- IMF PortWatch data and methodology — https://portwatch.imf.org/pages/data-and-methodology
- Ember electricity data API — https://ember-energy.org/data/api/
- Open-Meteo Historical Weather API — https://open-meteo.com/en/docs/historical-weather-api
- NOAA GML CO2 trends data — https://gml.noaa.gov/ccgg/trends/data.html
- NSIDC Sea Ice Index (G02135) — https://nsidc.org/data/g02135
- ICESat-2 ATL13 — https://nsidc.org/data/atl13
- OpenAQ docs — https://docs.openaq.org/
- ReliefWeb API — https://apidoc.reliefweb.int/
- NASA EONET v3 — https://eonet.gsfc.nasa.gov/docs/v3
- NASA FIRMS MAP KEY — https://firms.modaps.eosdis.nasa.gov/api/map_key/
- Copernicus Data Space — https://dataspace.copernicus.eu/
- USGS FDSN Event API — https://earthquake.usgs.gov/fdsnws/event/1/
- USGS Mineral Commodity Summaries — https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries
- EPA RadNet CSV downloads — https://www.epa.gov/radnet/radnet-csv-file-downloads
- WHO Disease Outbreak News — https://www.who.int/emergencies/disease-outbreak-news
- OpenSky Network REST API — https://openskynetwork.github.io/opensky-api/rest.html
- FAA NAS Status airport-events — https://nasstatus.faa.gov/api/airport-events
- adsb.lol open data API — https://www.adsb.lol/docs/open-data/api
- Amadeus Self-Service Flights — https://developers.amadeus.com/self-service/category/flights
- Cloudflare Radar docs — https://developers.cloudflare.com/radar/
- Nominatim Reverse and Search APIs and OSMF usage policy — https://nominatim.org/release-docs/latest/api/Reverse/ ; https://operations.osmfoundation.org/policies/nominatim/
- RIPEstat Data API — https://stat.ripe.net/docs/02.data-api/
- NGA Maritime Safety Information — https://msi.nga.mil/NavWarnings
- UKMTO products — https://www.ukmto.org/ukmto-products
- AISStream documentation — https://aisstream.io/documentation
- CFTC Commitments of Traders — https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- CoinGecko API key setup — https://docs.coingecko.com/docs/setting-up-your-api-key
- Alpha Vantage documentation — https://www.alphavantage.co/documentation/
- Finnhub API docs — https://finnhub.io/docs/api
- Hyperliquid Info endpoint — https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint
- Polymarket API getting started — https://docs.polymarket.com/getting-started/api
- Google Fact Check Tools API — https://developers.google.com/fact-check/tools/api
- arXiv API — https://info.arxiv.org/help/api/index.html
- Official Hacker News API — https://github.com/HackerNews/API
- GitHub REST API — https://docs.github.com/en/rest
- USPTO Open Data Portal / PatentsView transition — https://data.uspto.gov/support/transition-guide/patentsview
- Toronto Police Service Public Safety Data Portal — https://opendata-torontops.opendata.arcgis.com/pages/open-data
- Global Energy Monitor download data — https://globalenergymonitor.org/download-data
- SIPRI Arms Transfers Database — https://www.sipri.org/databases/armstransfers
- Windy Webcams API docs — https://api.windy.com/webcams/docs
- Microsoft Planetary Computer docs — https://planetarycomputer.microsoft.com/docs/overview/about
- GSA SAM.gov Get Opportunities Public API — https://open.gsa.gov/api/get-opportunities-public-api/
- The Economist Big Mac Index data repo — https://github.com/TheEconomist/big-mac-data
- CISA Known Exploited Vulnerabilities Catalog — https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- YouTube oEmbed (parameterized request verified 200) — https://www.youtube.com/oembed

Full per-operation notes, series IDs, and licence wording are in `/workspace/worldmonitor-free-alternatives.csv` (270 data rows plus header).

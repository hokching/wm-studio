# WorldMonitor open collector

Local archive of free and open substitutes for the 270 operations in the WorldMonitor API, using the 21 November 2026 source map in `catalog/`. The collector calls the named upstreams. It does not call WorldMonitor, and it does not reconstruct proprietary scores, nowcasts, resilience indexes, scenario engines, or LLM briefs.

This is a data collector and archive. It is not investment advice.

Repository: https://origin.cursor.com/git/hokching/tmp-3addbea462e62d26

## Run

From this directory, with Python 3.11+:

```bash
PYTHONPATH=src python3 -m wmcollect run
```

That reads `catalog/worldmonitor-free-alternatives.csv`, fetches sources that can be called without a paid subscription, and overwrites `coverage/`.

Open sources are fetched even when no keys are set. A missing free key does not stop the run. Restricted sources are called only when their public terms allow unauthenticated or free registered access. ACLED and SIPRI are not called. X is not scraped.

Optional keys are read from the environment. Put them in a `.env` file only if you load it yourself; the CLI does not read `.env`, and that file is gitignored. Keys are redacted from stored URLs and samples.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Coverage from the 10 December 2026 run

All 270 operations have a status. Counts:

| Status | Operations |
|---|---:|
| `fetched` | 98 |
| `implemented_needs_key` | 64 |
| `blocked_by_terms` | 4 |
| `not_implementable` | 88 |
| `fetch_failed` | 16 |

The map's own split still holds: 182 operations have a usable free or open path, and 88 do not. Of those 182, this run fetched 98, left 64 waiting on a key, blocked 4 on terms, and recorded 16 failed fetches.

Among the 98 fetches:

| What came back | Operations |
|---|---:|
| Machine-readable dataset | 74 |
| Feed (RSS, Atom, or similar) | 9 |
| Official page, not a parsed series | 13 |
| SDMX dataflow metadata, not observations | 1 |
| Binary file, stored as a hash and a truncated sample | 1 |

`GetCapitalFlows` is the metadata row. `dataservices.imf.org` did not resolve, and the BIS locational-banking request returned a dataflow structure rather than observations. `ListFuelPrices` is the binary row: the EIA weekly retail gasoline workbook.

The 13 official pages include portals that do not publish a single bulk API (NBS English releases, FOMC calendar, FAO FPMA, INFORM, Shanghai Gold Exchange, SCFI, Global Energy Monitor's download page, HIFLD, FlightGlobal, and gpsjam.org). The page text is archived. No series was invented from it.

### Fetch failures

These were attempted and failed. Nothing was filled in.

| Operation | What happened |
|---|---|
| `GetAirportOpsSummary`, `ListAirportDelays` | FAA NAS Status returned HTTP 403 |
| `GetCarrierOps` | FAA ASPM returned HTTP 403 |
| `ListAirportFlights`, `GetAircraftDetails`, `GetAircraftDetailsBatch` | OpenSky TLS handshake timed out. Live positions for other aviation operations came from adsb.lol, which the map names as a fallback |
| `GetEcbFxRates`, `GetEuFsi`, `GetEuYieldCurve` | ECB Data Portal returned a security interstitial (HTTP 503) after earlier successful calls from this host. The US Treasury par curve and NY Fed rates were fetched separately |
| `GetEnergyCrisisPolicies`, `GetOilStocksAnalysis` | IEA tool pages returned HTTP 403 |
| `GetCableHealth`, `ListNavigationalWarnings` | NGA broadcast-warning API returned HTTP 503 |
| `ListUkmtoIncidents` | UKMTO returned HTTP 403 |
| `ListOrefAlerts` | Home Front Command alerts JSON returned HTTP 403 |
| `GetBilateralTariff` | The WITS URL pattern in the source map returned HTTP 404 |

`GetPizzintStatus` is `fetched` from GDELT only. `pizzint.watch` disallows this collector in `robots.txt`, so that page was not fetched.

### Follow-up for five of those failures

Checked again on 11 December 2026. The 10 December coverage files above are unchanged.

- `ListNavigationalWarnings` and `GetCableHealth`: the broadcast-warning JSON API still returns HTTP 503. NGA's maintenance page links five plain-text files: NAVAREA IV, NAVAREA XII, HYDROLANT, HYDROPAC, and HYDROARC. Those files are fetched when the JSON call does not succeed. On 11 December 2026 they were last modified 10 December 2026 00:44 HKT and headed `IN FORCE AS OF 091440Z DEC`. `GetCableHealth` remains a stand-in for that warnings feed and is not a submarine-cable health score.
- `GetEcbFxRates` and `GetEuYieldCurve`: the series URLs are unchanged. Each returned CSV when requested without the collector's repository URL in the user agent. The collector retries HTTP 503 from `data-api.ecb.europa.eu` with that same request. It does not change the URL or headers to get past a security check, captcha, or WAF. On the 11 December collector run, the identifying user agent received HTTP 503 Security Check for both series after those retries, so both operations stayed `fetch_failed`.
- `GetEuFsi`: `CISS/M.U2.Z0Z.4F_C_SOV.SOV.EW.IDX` returns 404 No Series. The daily systemic composite `SS_CI.IDX` still responds, and its latest observation is 2 May 2025, so it is not used. The euro-area daily CISS index keys that currently exist are `SOV_EWN`, `SOV_GDPWN`, `SS_CI`, and `SS_CIN`. `SOV_EWN` is equal-country-weight sovereign stress, the closest current match to the old sovereign equal-weight key, with an observation on 10 December 2026. `SOV_GDPWN` is the GDP-weighted sovereign series. `SS_CIN` is the new systemic-stress composite, not the sovereign series. The same collector run received HTTP 503 Security Check for `SOV_EWN` as well. A separate request to that series, without the repository URL in the user agent, returned the 10 December 2026 observation.

OpenSky, Home Front Command alerts, and GDELT `SearchClaimHeadlines` are unchanged.

### Blocked by terms

- `ListAcledEvents`, `ListIranEvents`, `ListUnrestEvents`: ACLED API access is not on the Open tier. LiveUAMap is not an open API. Neither was scraped. GDELT was not used as a substitute for the ACLED layer.
- `GetDefenseIndustrialBase`: SIPRI files require accepting SIPRI terms. The click-wrap download was not automated.

UCDP and Reddit allow free registered access, so their clients are implemented and marked `implemented_needs_key` until `UCDP_ACCESS_TOKEN` or Reddit app credentials are set. Reddit is called only through the official OAuth API.

### Not implementable

88 operations have no public equivalent of the WorldMonitor function: account and company-monitoring plumbing, LLM briefs, proprietary composites, scenario and forecast engines, retailer-scraped baskets' freshness telemetry, the monitored X feed, and licensed S&P 500 breadth. Where the map names building-block inputs, those URLs are stored in `proxy_links` and labeled `proxy`. They are not treated as successful substitutes.

The OpenAPI bundle contains one extra operation, `ChokepointDisruptionWebhook`, that is not in the 270-row map. It is not given a substitute.

The full per-operation table, including the 88 gaps by service, is `coverage/COVERAGE.md`.

## Local analogues for those 88

The fetch command does not compute them. A separate command, in the same package, reads the snapshots the fetch already stored:

```bash
PYTHONPATH=src python3 -m wmcollect products
```

The code is `src/wmcollect/products`. It writes `coverage/ANALOGUES.md` and `coverage/products/*.json`, and keeps history in `data/products.sqlite`. Formulas are local. They are not WorldMonitor scores. Plumbing that is only a WorldMonitor account, a Turnstile form, a paid X feed, or a curated list this collector does not have is reported as not meaningfully implementable instead of a fake feature.

## Snapshot studio

A local web app for choosing operations, fetching them, and reading stored values. It calls this repository's collector and products module. It does not reimplement those fetchers, and it does not call WorldMonitor.

```bash
PYTHONPATH=src python3 -m wmcollect studio --host 127.0.0.1 --port 43123
```

Then open http://127.0.0.1:43123/ on that same computer. With no password set, this loopback address stays open. The server refuses to start on any other address until `WM_STUDIO_PASSWORD` is set in the environment. The password is not a flag, and it is not stored in this repository.

```bash
export WM_STUDIO_PASSWORD
PYTHONPATH=src python3 -m wmcollect studio --host 0.0.0.0 --port 43123
```

Every page, static file, stored run, background document, and API route then requires that password. The first response is a password prompt. A request without a session does not read stored data and does not start a fetch. Set the variable in the environment before launching the process. Do not put the password on the command line.

Collector-path operations go through `wmcollect.runner.execute_plan`. The 88 product-only operations go through `wmcollect.products.run.run_products`. A missing key stays `implemented_needs_key`. A products status of `implemented` means the local handler ran, not that the body is a WorldMonitor product.

Each fetch is a new run under `data/studio/runs/`. Earlier runs stay. The snapshots already in `coverage/snapshots` (retrieved 10 December 2026) and the analogues in `coverage/products` are listed as their own stored sets and are not overwritten. The 117 JSON files from `full-retest-20261212-snapshots.tar.gz` are committed in `reference/snapshots-2026-12-12/` and listed as run `retest-2026-12-12`. Reference documents for the background pages are in `reference/`.

Before a fetch, the app warns when the selection would break a known per-host window (GDELT's five-second request, Nominatim's one request per second, the collector's own host spacing, and the ECB security check). The fetch waits. It does not change the collector user agent and does not try to pass a security check, captcha, or WAF.

Background pages show the original files in `reference/` (the OpenAPI bundle, operation descriptions, alternatives map, handoff, key notes, and the explanations and recorded values for the 10, the 18, and the other 60). A file that is not on disk is marked missing. Its text is not invented.

AI calls go through `wmcollect.products.ai`. Copy `config/ai.example.json` if you want a local file, or pass flags. A flag overrides an environment variable, which overrides the file. The settings are the provider, model, embedding provider, embedding model, base URL, and the environment-variable name that holds the API key (`WM_AI_PROVIDER`, `WM_AI_MODEL`, `WM_AI_EMBEDDING_PROVIDER`, `WM_AI_EMBEDDING_MODEL`, `WM_AI_BASE_URL`, `WM_AI_API_KEY_ENV`, and the embedding base URL and key-name equivalents). OpenAI-compatible hosts (OpenRouter, OpenAI, Ollama, or any other base URL), Gemini, and Anthropic chat are supported. No model name is built in. Without a provider, model, and key, AI operations return a needs-config status and do not invent text. The `fake` provider is for tests.

### Built-in analytics modules

WM Studio derives six offline analytical views from stored snapshot runs (detailed in [`docs/analytics-modules.md`](docs/analytics-modules.md) and readable inside the app's **Reference Docs** tab):

1. **What Changed? (Cross-Run Delta):** Compares the active snapshot against both a multi-day (≥24h) and prior (≥30m) ≥100-op run across BTC, SPY/ETFs, 10Y–2Y spread, EIA Brent/Crude/NatGas, Level-4 advisories, M5.0+ earthquakes, GDACS Red alerts, CISA KEV, HK L3 DDoS share, and Polymarket ≥1.5pp movers.
2. **CFTC COT & EIA Commodity Deltas:** Parses 10 benchmark CFTC Legacy Futures contracts (Spec Net % OI, Comm Net, Open Interest, exact `report_date`) in **Markets → CFTC COT**, plus period-over-period `Δ Prev` deltas on EIA energy series.
3. **HK / APAC Corridor Threat Watch:** Dedicated APAC threat panel combining Cloudflare Radar 7d L3 DDoS share (with red alert badge when HK ≥ 25%), APAC maritime chokepoints, APAC earthquakes/events, Levels 2–4 advisories, USNI Fleet headlines, GPSJAM hexes, and Trade.gov CSL totals.
4. **Macro, Tariff & Energy Regime Tracker:** Adds **Macro → Energy Mix & Ice** (NSIDC Arctic Sea Ice anomaly vs 1981–2010 DOY baseline in M km² and `σ` + 30-day sparkline; Ember US multi-year electricity demand & Clean/Wind+Solar/Fossil shares) and US Customs FYTD YoY % change.
5. **Cyber, Hacking Intelligence & Signal-to-Noise Filters:** Defaults **Prediction Markets** to **`Contested (15–85%)`** and upgrades **Cyber, Hacks, Ransomware & DDoS** with **`Hacks`** (`ransomware.live` victims, `abuse.ch` Feodo botnet C2s, SEC 8-K `Item 1.05` breach filings), **`HKCERT/News`** (HKCERT bulletins, BleepingComputer, The Hacker News), and **`L3/L7 DDoS`** (Cloudflare Radar L3 targets/protocols/vectors by bytes + L7 HTTP targets by mitigated requests).
6. **Corporate Filings, Earnings & Insiders:** Dedicated panel (and `⌘K` search index) for Finnhub upcoming consensus earnings, SEC Form 4 filings paired by Accession Number (`Reporter → Issuer`), and SEC 8-K filings with prioritized high-impact `Item X.XX` disclosures.

## Optional keys

No key was set for this run. Setting one and re-running calls that client. CPI operations accept `FRED_API_KEY` or `BLS_API_KEY`. `BLS_API_KEY` is the alternate and is not listed below because `FRED_API_KEY` is preferred.

| Variable | Operations | Signup |
|---|---:|---|
| `FRED_API_KEY` | 10 | https://fred.stlouisfed.org/docs/api/api_key.html |
| `EIA_API_KEY` | 6 | https://www.eia.gov/opendata/register.php |
| `COINGECKO_API_KEY` | 6 | https://www.coingecko.com/en/api/pricing |
| `FINNHUB_API_KEY` | 5 | https://finnhub.io/register |
| `ALPHAVANTAGE_API_KEY` | 4 | https://www.alphavantage.co/support/#api-key |
| `AMADEUS_CLIENT_ID` and `AMADEUS_CLIENT_SECRET` | 4 | https://developers.amadeus.com/self-service/category/flights |
| `UN_COMTRADE_API_KEY` | 4 | https://comtradeplus.un.org/ |
| `WTO_SUBSCRIPTION_KEY` | 4 | https://apiportal.wto.org/ |
| `CLOUDFLARE_API_TOKEN` | 3 | https://developers.cloudflare.com/radar/ |
| `HDX_APP_IDENTIFIER` | 2 | https://hapi.humdata.org/docs |
| `IOM_DTM_API_KEY` | 2 | https://dtm.iom.int/data-and-analysis/dtm-api |
| `NASA_FIRMS_MAP_KEY` | 2 | https://firms.modaps.eosdis.nasa.gov/api/map_key/ |
| `OPENAQ_API_KEY` | 2 | https://docs.openaq.org/ |
| `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` | 2 | https://www.reddit.com/dev/api/ |
| `RELIEFWEB_APPNAME` | 2 | https://apidoc.reliefweb.int/ |
| `WINDY_API_KEY` | 2 | https://api.windy.com/webcams/docs |
| `AISSTREAM_API_KEY` | 1 | https://aisstream.io/documentation |
| `COPERNICUS_CLIENT_ID` and `COPERNICUS_CLIENT_SECRET` | 1 | https://dataspace.copernicus.eu/ |
| `EARTHDATA_TOKEN` | 1 | https://urs.earthdata.nasa.gov/ |
| `EMBER_API_KEY` | 1 | https://ember-energy.org/data/api/ |
| `GIE_AGSI_API_KEY` | 1 | https://agsi.gie.eu/ |
| `GITHUB_TOKEN` | 1 | https://github.com/settings/tokens |
| `GOOGLE_FACTCHECK_API_KEY` | 1 | https://developers.google.com/fact-check/tools/api |
| `MAXMIND_LICENSE_KEY` | 1 | https://dev.maxmind.com/geoip/geolite2-free-geolocation-data |
| `SAM_GOV_API_KEY` | 1 | https://open.gsa.gov/api/get-opportunities-public-api/ |
| `TELEGRAM_BOT_TOKEN` | 1 | https://core.telegram.org/bots/api |
| `TRADE_GOV_API_KEY` | 1 | https://developer.trade.gov/ |
| `UCDP_ACCESS_TOKEN` | 1 | https://ucdp.uu.se/apidocs/ |
| `USDA_FAS_API_KEY` | 1 | https://apps.fas.usda.gov/psdonline/app/index.html |
| `USPTO_API_KEY` | 1 | https://data.uspto.gov/support/transition-guide/patentsview |

`ListTrendingRepos` uses GitHub search. The OSS Insight API returned HTTP 410 on 4 December 2026 and is not called. `TELEGRAM_CHANNEL` is optional and is read only when the bot is allowed to see that chat. `IOM_DTM_BASE_URL` overrides the DTM path if the current docs differ. `REDDIT_USER_AGENT` overrides the default User-Agent. UCDP tokens are issued by email from the API docs, not from an instant signup form. Reddit use has to stay inside the official Data API terms; the collector does not scrape Reddit.

## Storage

| Path | Contents |
|---|---|
| `catalog/worldmonitor-free-alternatives.csv` | The 270-row source map |
| `catalog/worldmonitor-free-alternatives.md` | The research brief for that map |
| `catalog/openapi-operation-index.json` | Operation ids and summaries from the WorldMonitor OpenAPI 3.1 bundle. The API itself is not called |
| `coverage/COVERAGE.md` | Status counts, keys, failures, and the 88 gaps |
| `coverage/coverage.csv` | One row per operation |
| `coverage/coverage.json` | The same rows |
| `coverage/coverage.sqlite` | Table `coverage` |
| `coverage/snapshots/<OperationId>.json` | Sample for each operation that was attempted |

Each snapshot stores the source name, source URL, retrieval time in UTC, the WorldMonitor `operation_id` it stands in for, the access and fit labels, and the license note from the CSV. Samples are truncated. A `shared_retrieval` flag means the bytes were downloaded once and reused for another operation that names the same URL.

HTML pages are fetched only when `robots.txt` allows this user agent. Documented APIs are called under the provider's own rate limits. Nominatim is limited to one request a second. GDELT is limited to one request every eight seconds. SEC requests use an identifying User-Agent.

"""Clients for free-key, freemium, and restricted sources that allow a free registration.

Nothing in this module is called unless the named environment variables are set.
Series identifiers are taken from the source map or from the provider's own examples.
Proprietary scores are not computed.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from wmcollect.models import Call

Env = Mapping[str, str]
Builder = Callable[[Env], list[Call]]


@dataclass(frozen=True)
class KeySpec:
    operation_id: str
    groups: tuple[tuple[str, ...], ...]
    signup_url: str
    signup_note: str
    build: Builder

    def satisfied(self, env: Env) -> bool:
        return any(all(env.get(name, "").strip() for name in group) for group in self.groups)

    def preferred_env(self) -> list[str]:
        return list(self.groups[0])


def _get(url: str, label: str, **kwargs) -> Call:
    return Call("GET", url, label, **kwargs)


def _ymd(days_ago: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%Y-%m-%d")


def _mdy(days_ago: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days_ago)).strftime("%m/%d/%Y")


def _fred(env: Env, series_id: str, label: str) -> Call:
    return _get(
        "https://api.stlouisfed.org/fred/series/observations",
        label,
        params={
            "series_id": series_id,
            "api_key": env["FRED_API_KEY"],
            "file_type": "json",
            "sort_order": "desc",
            "limit": "5",
        },
        note=f"FRED series {series_id}, five latest observations.",
    )


def _bls(env: Env, series_id: str, label: str) -> Call:
    year = datetime.now(timezone.utc).year
    body = json.dumps(
        {
            "seriesid": [series_id],
            "startyear": str(year - 1),
            "endyear": str(year),
            "registrationkey": env["BLS_API_KEY"],
        }
    ).encode()
    return Call(
        "POST",
        "https://api.bls.gov/publicAPI/v2/timeseries/data/",
        label,
        body=body,
        content_type="application/json",
        note=f"BLS public API v2 series {series_id}.",
    )


def _fred_or_bls(series_fred: str, series_bls: str) -> Builder:
    def build(env: Env) -> list[Call]:
        if env.get("FRED_API_KEY", "").strip():
            return [_fred(env, series_fred, f"fred_{series_fred}")]
        return [_bls(env, series_bls, f"bls_{series_bls}")]

    return build


def _eia(env: Env, route: str, series: str | None, label: str, frequency: str = "weekly") -> Call:
    params = {
        "api_key": env["EIA_API_KEY"],
        "frequency": frequency,
        "data[0]": "value",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": "5",
    }
    if series:
        params["facets[series][]"] = series
    return _get(f"https://api.eia.gov/v2/{route}/data/", label, params=params, note="EIA Open Data API v2.")


def _finnhub(env: Env, path: str, label: str, params: dict[str, str] | None = None) -> Call:
    query = {"token": env["FINNHUB_API_KEY"]}
    if params:
        query.update(params)
    return _get(f"https://finnhub.io/api/v1/{path}", label, params=query, note="Finnhub free tier. Not investment advice.")


def _alpha(env: Env, function: str, label: str, **params: str) -> Call:
    query = {"function": function, "apikey": env["ALPHAVANTAGE_API_KEY"], **params}
    return _get(
        "https://www.alphavantage.co/query",
        label,
        params=query,
        note="Alpha Vantage. A quote or volume series is not a fund-flow or stress score.",
    )


def _coingecko(env: Env, path: str, label: str, params: dict[str, str]) -> Call:
    return _get(
        f"https://api.coingecko.com/api/v3/{path}",
        label,
        params=params,
        headers={"x-cg-demo-api-key": env["COINGECKO_API_KEY"]},
        note="CoinGecko demo API. Not investment advice.",
    )


def _amadeus_offers(env: Env, label: str, note: str) -> list[Call]:
    token = _amadeus_token(env)
    # The token call is executed by the runner because it is a normal Call.
    # The flight-offers call cannot know the token yet, so both are returned only
    # when a pre-minted AMADEUS_ACCESS_TOKEN exists; otherwise the runner's
    # amadeus hook mints a token and then issues the offer request.
    if env.get("AMADEUS_ACCESS_TOKEN", "").strip():
        return [
            _amadeus_offer_call(env["AMADEUS_ACCESS_TOKEN"], label, note),
        ]
    return [token, Call("GET", "amadeus-pending", label, note=note)]


def _amadeus_token(env: Env) -> Call:
    body = "grant_type=client_credentials".encode()
    return Call(
        "POST",
        "https://test.api.amadeus.com/v1/security/oauth2/token",
        "amadeus_token",
        body=body,
        content_type="application/x-www-form-urlencoded",
        headers=_basic_auth_header(env["AMADEUS_CLIENT_ID"], env["AMADEUS_CLIENT_SECRET"]),
        note="Amadeus test-environment client-credentials token.",
    )


def _amadeus_offer_call(token: str, label: str, note: str) -> Call:
    departure = _ymd(-21) if False else (datetime.now(timezone.utc) + timedelta(days=30)).strftime("%Y-%m-%d")
    body = json.dumps(
        {
            "currencyCode": "USD",
            "originDestinations": [
                {
                    "id": "1",
                    "originLocationCode": "MAD",
                    "destinationLocationCode": "NYC",
                    "departureDateTimeRange": {"date": departure},
                }
            ],
            "travelers": [{"id": "1", "travelerType": "ADULT"}],
            "sources": ["GDS"],
            "searchCriteria": {"maxFlightOffers": 2},
        }
    ).encode()
    return Call(
        "POST",
        "https://test.api.amadeus.com/v2/shopping/flight-offers",
        label,
        body=body,
        content_type="application/json",
        headers={"Authorization": f"Bearer {token}"},
        note=note,
    )


def _basic_auth_header(client_id: str, client_secret: str) -> dict[str, str]:
    import base64

    raw = f"{client_id}:{client_secret}".encode()
    return {"Authorization": "Basic " + base64.b64encode(raw).decode()}


def _reliefweb(env: Env, resource: str, label: str) -> Call:
    return _get(
        f"https://api.reliefweb.int/v1/{resource}",
        label,
        params={"appname": env["RELIEFWEB_APPNAME"], "limit": "5", "profile": "list"},
        note="ReliefWeb API. The appname is a registered identifier, not a secret printed in the report.",
    )


def _firms(env: Env, label: str) -> Call:
    key = env["NASA_FIRMS_MAP_KEY"]
    return _get(
        f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/{key}/VIIRS_SNPP_NRT/40,-74,41,-73/1",
        label,
        note="NASA FIRMS VIIRS, one day, a small box around New York. Not a global pull.",
    )


def _comtrade(env: Env, label: str) -> Call:
    return _get(
        "https://comtradeapi.un.org/data/v1/get/C/A/HS",
        label,
        params={
            "reporterCode": "842",
            "period": "2022",
            "partnerCode": "0",
            "cmdCode": "TOTAL",
            "flowCode": "M",
            "maxRecords": "5",
        },
        headers={"Ocp-Apim-Subscription-Key": env["UN_COMTRADE_API_KEY"]},
        note="UN Comtrade annual HS total for the US, 2022, world partner. TOTAL is the documented aggregate, not a made-up HS code. No concentration flag is computed.",
    )


def _wto_indicators(env: Env, label: str, query: str) -> Call:
    return _get(
        "https://api.wto.org/timeseries/v1/indicators",
        label,
        params={"max": "10", "q": query},
        headers={"Ocp-Apim-Subscription-Key": env["WTO_SUBSCRIPTION_KEY"]},
        note="WTO indicator catalog sample. No indicator code was hardcoded; pick one from this list before requesting a series.",
    )


def _cloudflare(
    env: Env,
    path: str,
    label: str,
    extra_params: dict[str, str] | None = None,
    *,
    include_limit: bool = True,
) -> Call:
    params: dict[str, str] = {"limit": "5"} if include_limit else {}
    if extra_params:
        params.update(extra_params)
    return _get(
        f"https://api.cloudflare.com/client/v4/radar/{path}",
        label,
        params=params,
        headers={"Authorization": f"Bearer {env['CLOUDFLARE_API_TOKEN']}"},
        note="Cloudflare Radar.",
    )


FRED_SIGNUP = "https://fred.stlouisfed.org/docs/api/api_key.html"
EIA_SIGNUP = "https://www.eia.gov/opendata/register.php"
BLS_SIGNUP = "https://www.bls.gov/developers/home.htm"
FINNHUB_SIGNUP = "https://finnhub.io/register"
ALPHA_SIGNUP = "https://www.alphavantage.co/support/#api-key"
COINGECKO_SIGNUP = "https://www.coingecko.com/en/api/pricing"
AMADEUS_SIGNUP = "https://developers.amadeus.com/self-service/category/flights"


def _spec(operation_id: str, groups, signup_url: str, note: str, build: Builder) -> KeySpec:
    return KeySpec(operation_id, groups, signup_url, note, build)


def key_specs() -> dict[str, KeySpec]:
    specs = [
        _spec(
            "GetFlightStatus",
            (("AMADEUS_CLIENT_ID", "AMADEUS_CLIENT_SECRET"),),
            AMADEUS_SIGNUP,
            "Amadeus self-service test key. Flight status is requested on the test host after the token call.",
            lambda env: _amadeus_offers(env, "amadeus_flight_offers", "Offer sample standing in for live IATA status. Not a gate-status board."),
        ),
        _spec(
            "SearchFlightPrices",
            (("AMADEUS_CLIENT_ID", "AMADEUS_CLIENT_SECRET"),),
            AMADEUS_SIGNUP,
            "Amadeus Flight Offers Search, two offers, one route and date.",
            lambda env: _amadeus_offers(env, "amadeus_offers", "One route and one departure date."),
        ),
        _spec(
            "SearchGoogleDates",
            (("AMADEUS_CLIENT_ID", "AMADEUS_CLIENT_SECRET"),),
            AMADEUS_SIGNUP,
            "A date grid would be one Amadeus search per day. This client requests a single date so it does not fan out.",
            lambda env: _amadeus_offers(env, "amadeus_one_date", "Single-date sample, not Google's cheapest-date grid."),
        ),
        _spec(
            "SearchGoogleFlights",
            (("AMADEUS_CLIENT_ID", "AMADEUS_CLIENT_SECRET"),),
            AMADEUS_SIGNUP,
            "Amadeus itineraries. Not Google Flights ranking, and Google is not scraped.",
            lambda env: _amadeus_offers(env, "amadeus_itineraries", "Not Google's ranking."),
        ),
        _spec(
            "ListAirQualityData",
            (("OPENAQ_API_KEY",),),
            "https://docs.openaq.org/",
            "OpenAQ API key sent as X-API-Key.",
            lambda env: [
                _get(
                    "https://api.openaq.org/v3/locations",
                    "openaq_locations",
                    params={"limit": "5", "parameters_id": "2"},
                    headers={"X-API-Key": env["OPENAQ_API_KEY"]},
                    note="OpenAQ locations filtered toward PM2.5 (parameter id 2). AQI is not recomputed.",
                )
            ],
        ),
        _spec(
            "ListAirQualityAlerts",
            (("OPENAQ_API_KEY",),),
            "https://docs.openaq.org/",
            "Same OpenAQ key. Alerts are recent measurements, not a WorldMonitor alert object.",
            lambda env: [
                _get(
                    "https://api.openaq.org/v3/parameters",
                    "openaq_parameters",
                    params={"limit": "5"},
                    headers={"X-API-Key": env["OPENAQ_API_KEY"]},
                )
            ],
        ),
        _spec(
            "ListClimateDisasters",
            (("RELIEFWEB_APPNAME",),),
            "https://apidoc.reliefweb.int/",
            "ReliefWeb appname. NASA FIRMS remains a separate key. EONET is fetched without a key.",
            lambda env: [_reliefweb(env, "disasters", "reliefweb_disasters")],
        ),
        _spec(
            "ListClimateNews",
            (("RELIEFWEB_APPNAME",),),
            "https://apidoc.reliefweb.int/",
            "ReliefWeb reports. Publisher RSS is a separate open attempt.",
            lambda env: [_reliefweb(env, "reports", "reliefweb_reports")],
        ),
        _spec(
            "ListReservoirLevels",
            (("EARTHDATA_TOKEN",),),
            "https://urs.earthdata.nasa.gov/",
            "Earthdata bearer token for protected granules. CMR search is also attempted without a token. Reservoir levels are not computed.",
            lambda env: [
                _get(
                    "https://cmr.earthdata.nasa.gov/search/granules.json",
                    "cmr_atl13_authorized",
                    params={"short_name": "ATL13", "page_size": "1"},
                    headers={"Authorization": f"Bearer {env['EARTHDATA_TOKEN']}"},
                    note="Authorized CMR lookup. The HDF granule itself is not downloaded.",
                )
            ],
        ),
        _spec(
            "GetHumanitarianSummary",
            (("HDX_APP_IDENTIFIER",),),
            "https://hapi.humdata.org/docs",
            "HDX HAPI app identifier.",
            lambda env: [
                _get(
                    "https://hapi.humdata.org/api/v2/coordination-context/conflict-event",
                    "hapi_conflict_events",
                    params={"app_identifier": env["HDX_APP_IDENTIFIER"], "limit": "5", "output_format": "json"},
                    note="HAPI conflict-event theme. Fatalities and demonstrations are not rolled into a WorldMonitor summary.",
                )
            ],
        ),
        _spec(
            "GetHumanitarianSummaryBatch",
            (("HDX_APP_IDENTIFIER",),),
            "https://hapi.humdata.org/docs",
            "Same HAPI client. Batching multiple countries is left to the caller; one request is sent.",
            lambda env: [
                _get(
                    "https://hapi.humdata.org/api/v2/metadata/location",
                    "hapi_locations",
                    params={"app_identifier": env["HDX_APP_IDENTIFIER"], "limit": "5", "output_format": "json"},
                )
            ],
        ),
        _spec(
            "GetBlsSeries",
            (("FRED_API_KEY",),),
            FRED_SIGNUP,
            "FRED series USPRIV and ECIALLCIV, the two series named in the source map. A BLS series id is not guessed.",
            lambda env: [_fred(env, "USPRIV", "fred_USPRIV"), _fred(env, "ECIALLCIV", "fred_ECIALLCIV")],
        ),
        _spec("GetCrudeInventories", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA weekly crude stocks WCESTUS1, the series named in the map.", lambda env: [_eia(env, "petroleum/stoc/wstk", "WCESTUS1", "eia_wcestus1")]),
        _spec("GetEnergyCapacity", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA electricity operating-generator capacity, five rows. No plant is invented.", lambda env: [_eia(env, "electricity/operating-generator-capacity", None, "eia_capacity", frequency="monthly")]),
        _spec("GetEnergyPrices", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA Brent spot RBRTE.", lambda env: [_eia(env, "petroleum/pri/spt", "RBRTE", "eia_rbrte", frequency="daily")]),
        _spec(
            "GetEuGasStorage",
            (("GIE_AGSI_API_KEY",),),
            "https://agsi.gie.eu/",
            "GIE AGSI+ x-key header.",
            lambda env: [
                _get(
                    "https://agsi.gie.eu/api",
                    "agsi_eu",
                    params={"country": "eu", "size": "5"},
                    headers={"x-key": env["GIE_AGSI_API_KEY"]},
                    note="EU gas storage aggregate, five rows.",
                )
            ],
        ),
        _spec("GetFredSeries", (("FRED_API_KEY",),), FRED_SIGNUP, "FRED observations. GDP is the series used in FRED's own quickstart.", lambda env: [_fred(env, "GDP", "fred_GDP")]),
        _spec("GetFredSeriesBatch", (("FRED_API_KEY",),), FRED_SIGNUP, "Two FRED series, GDP and UNRATE, instead of a proprietary batch wrapper.", lambda env: [_fred(env, "GDP", "fred_GDP"), _fred(env, "UNRATE", "fred_UNRATE")]),
        _spec("GetNatGasStorage", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA weekly natural gas storage NW2_EPG0_SWO_R48_BCF, the series named in the map.", lambda env: [_eia(env, "natural-gas/stor/wkly", "NW2_EPG0_SWO_R48_BCF", "eia_natgas")]),
        _spec(
            "GetNo2Activity",
            (("COPERNICUS_CLIENT_ID", "COPERNICUS_CLIENT_SECRET"), ("COPERNICUS_ACCESS_TOKEN",)),
            "https://dataspace.copernicus.eu/",
            "Copernicus Data Space catalog record for Sentinel-5P. The satellite file is not downloaded and no country NO2 index is computed.",
            _copernicus_calls,
        ),
        _spec("GetOilInventories", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA crude stocks when a key is present. The IEA page is attempted without a key.", lambda env: [_eia(env, "petroleum/stoc/wstk", "WCESTUS1", "eia_wcestus1")]),
        _spec("GetUsCpiMonthly", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "CPI-U. FRED series CPIAUCSL or BLS series CUUR0000SA0.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec(
            "ListGlobalTenders",
            (("SAM_GOV_API_KEY",),),
            "https://open.gsa.gov/api/get-opportunities-public-api/",
            "SAM.gov Get Opportunities Public API. One page of recent notices, not every national portal.",
            lambda env: [
                _get(
                    "https://api.sam.gov/prod/opportunities/v2/search",
                    "sam_opportunities",
                    params={
                        "api_key": env["SAM_GOV_API_KEY"],
                        "limit": "5",
                        "postedFrom": _mdy(7),
                        "postedTo": _mdy(0),
                    },
                )
            ],
        ),
        _spec("GetConsumerPriceBasketSeries", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "Official CPI sample. Not a retailer basket.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec("GetConsumerPriceOverview", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "Official CPI sample. Not a retailer basket.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec("ListConsumerPriceCategories", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "Official CPI sample. Not store categories.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec("ListConsumerPriceMovers", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "Official CPI sample. Movers are not ranked.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec("ListRetailerPriceSpreads", (("FRED_API_KEY",), ("BLS_API_KEY",)), BLS_SIGNUP, "Official CPI sample. Retailer spreads are not computed.", _fred_or_bls("CPIAUCSL", "CUUR0000SA0")),
        _spec(
            "GetCrossBorderMovements",
            (("IOM_DTM_API_KEY",),),
            "https://dtm.iom.int/data-and-analysis/dtm-api",
            "IOM DTM key. The base URL can be overridden with IOM_DTM_BASE_URL after you read the current docs.",
            lambda env: [_iom(env, "GetCrossBorderMovements")],
        ),
        _spec(
            "GetInternalDisplacement",
            (("IOM_DTM_API_KEY",),),
            "https://dtm.iom.int/data-and-analysis/dtm-api",
            "IOM DTM key.",
            lambda env: [_iom(env, "GetInternalDisplacement")],
        ),
        _spec(
            "GetIpGeo",
            (("MAXMIND_LICENSE_KEY",),),
            "https://dev.maxmind.com/geoip/geolite2-free-geolocation-data",
            "GeoLite2 City download, first kilobyte only, via Range. The database is not stored. Caller IP geolocation from edge headers is not reproduced.",
            lambda env: [
                _get(
                    "https://download.maxmind.com/app/geoip_download",
                    "geolite2_city_header",
                    params={
                        "edition_id": "GeoLite2-City",
                        "license_key": env["MAXMIND_LICENSE_KEY"],
                        "suffix": "tar.gz",
                    },
                    headers={"Range": "bytes=0-1023"},
                    max_bytes=2_048,
                    note="Range request. The GeoLite2 database is not saved.",
                )
            ],
        ),
        _spec(
            "ListInternetDdosAttacks",
            (("CLOUDFLARE_API_TOKEN",),),
            "https://developers.cloudflare.com/radar/",
            "Cloudflare Radar API token.",
            lambda env: [
                _cloudflare(env, "attacks/layer3/top/locations/target", "radar_l3", {"dateRange": "7d"}),
                _cloudflare(env, "attacks/layer7/top/locations/target", "radar_l7_target", {"dateRange": "7d"}),
                _cloudflare(env, "attacks/layer3/summary/protocol", "radar_l3_protocol", {"dateRange": "7d"}, include_limit=False),
                _cloudflare(env, "attacks/layer3/summary/vector", "radar_l3_vector", {"dateRange": "7d"}, include_limit=False),
            ],
        ),
        _spec("ListInternetOutages", (("CLOUDFLARE_API_TOKEN",),), "https://developers.cloudflare.com/radar/", "Cloudflare Radar API token.", lambda env: [_cloudflare(env, "annotations/outages", "radar_outages")]),
        _spec("ListInternetTrafficAnomalies", (("CLOUDFLARE_API_TOKEN",),), "https://developers.cloudflare.com/radar/", "Cloudflare Radar API token.", lambda env: [_cloudflare(env, "annotations", "radar_annotations")]),
        _spec(
            "GetCompanyEnrichment",
            (("FINNHUB_API_KEY",),),
            FINNHUB_SIGNUP,
            "Finnhub profile. SEC ticker file is fetched without this key.",
            lambda env: [_finnhub(env, "stock/profile2", "finnhub_profile", {"symbol": "AAPL"})],
        ),
        _spec(
            "GetCountryEnergyProfile",
            (("EMBER_API_KEY",),),
            "https://ember-energy.org/data/api/",
            "Ember API. No capacity or generation total is invented if the call fails.",
            lambda env: [
                _get(
                    "https://api.ember-energy.org/v1/electricity-generation/yearly",
                    "ember_generation",
                    params={
                        "entity_code": "USA",
                        "start_date": "2023",
                        "is_aggregate_series": "true",
                        "api_key": env["EMBER_API_KEY"],
                    },
                    note="Ember yearly generation for the US via documented api_key query parameter.",
                )
            ],
        ),
        _spec(
            "ListTelegramFeed",
            (("TELEGRAM_BOT_TOKEN",),),
            "https://core.telegram.org/bots/api",
            "getMe proves the token. A channel is read only when TELEGRAM_CHANNEL is also set, and only if that bot is allowed to read it.",
            _telegram_calls,
        ),
        _spec(
            "GetVesselSnapshot",
            (("AISSTREAM_API_KEY",),),
            "https://aisstream.io/documentation",
            "AISStream WebSocket. One bounding-box subscription, one message, then close. No military or tanker label is added.",
            lambda env: [
                Call(
                    "WEBSOCKET",
                    "wss://stream.aisstream.io/v0/stream",
                    "aisstream_one_message",
                    body=json.dumps(
                        {
                            "APIKey": env["AISSTREAM_API_KEY"],
                            "BoundingBoxes": [[[40.0, -74.1], [40.8, -73.7]]],
                            "FilterMessageTypes": ["PositionReport"],
                        }
                    ).encode(),
                    note="Official AISStream subscription for a small New York box.",
                )
            ],
        ),
        _spec("GetCountryStockIndex", (("FINNHUB_API_KEY",),), FINNHUB_SIGNUP, "Finnhub quote. The symbol is the provider example style, not a claim of index membership.", lambda env: [_finnhub(env, "quote", "finnhub_spy", {"symbol": "SPY"})]),
        _spec("GetGoldIntelligence", (("FRED_API_KEY",),), FRED_SIGNUP, "FRED LBMA gold series GOLDAMGBD228NLBM. COT is fetched without a key. No gold composite is computed.", lambda env: [_fred(env, "GOLDAMGBD228NLBM", "fred_gold")]),
        _spec("GetPriceHistory", (("ALPHAVANTAGE_API_KEY",),), ALPHA_SIGNUP, "Alpha Vantage daily series. IBM is the symbol in Alpha Vantage's own examples.", lambda env: [_alpha(env, "TIME_SERIES_DAILY", "av_ibm", symbol="IBM")]),
        _spec("GetSectorSummary", (("FINNHUB_API_KEY",),), FINNHUB_SIGNUP, "Three sector-ETF quotes. Not an official GICS sector summary.", lambda env: [_finnhub(env, "quote", "finnhub_xlk", {"symbol": "XLK"}), _finnhub(env, "quote", "finnhub_xlf", {"symbol": "XLF"})]),
        _spec("ListAiTokens", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko markets in the artificial-intelligence category.", lambda env: [_coingecko(env, "coins/markets", "coingecko_ai", {"vs_currency": "usd", "category": "artificial-intelligence", "per_page": "5", "page": "1"})]),
        _spec("ListCommodityQuotes", (("ALPHAVANTAGE_API_KEY",),), ALPHA_SIGNUP, "Alpha Vantage WTI function. Not an unofficial equity scrape.", lambda env: [_alpha(env, "WTI", "av_wti")]),
        _spec("ListCryptoQuotes", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko bitcoin and ethereum. CoinPaprika is already attempted without a key.", lambda env: [_coingecko(env, "coins/markets", "coingecko_majors", {"vs_currency": "usd", "ids": "bitcoin,ethereum", "per_page": "2", "page": "1"})]),
        _spec("ListCryptoSectors", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko categories.", lambda env: [_coingecko(env, "coins/categories", "coingecko_categories", {"order": "market_cap_desc"})]),
        _spec("ListDefiTokens", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko decentralized-finance category.", lambda env: [_coingecko(env, "coins/markets", "coingecko_defi", {"vs_currency": "usd", "category": "decentralized-finance-defi", "per_page": "5", "page": "1"})]),
        _spec("ListEarningsCalendar", (("FINNHUB_API_KEY",),), FINNHUB_SIGNUP, "Finnhub earnings calendar, seven-day window.", lambda env: [_finnhub(env, "calendar/earnings", "finnhub_earnings", {"from": _ymd(0), "to": _ymd(-7)})]),
        _spec("ListEtfFlows", (("ALPHAVANTAGE_API_KEY",),), ALPHA_SIGNUP, "SPY daily volume. Volume is not a fund flow, and no flow score is computed.", lambda env: [_alpha(env, "TIME_SERIES_DAILY", "av_spy_volume", symbol="SPY")]),
        _spec("ListGulfQuotes", (("EIA_API_KEY",),), EIA_SIGNUP, "EIA Brent spot as the oil component. ECB FX is fetched without a key. GCC equities are not scraped.", lambda env: [_eia(env, "petroleum/pri/spt", "RBRTE", "eia_brent", frequency="daily")]),
        _spec("ListMarketQuotes", (("FINNHUB_API_KEY",),), FINNHUB_SIGNUP, "One Finnhub quote.", lambda env: [_finnhub(env, "quote", "finnhub_aapl", {"symbol": "AAPL"})]),
        _spec("ListOtherTokens", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko markets page. Not WorldMonitor's other-token bucket.", lambda env: [_coingecko(env, "coins/markets", "coingecko_markets", {"vs_currency": "usd", "order": "market_cap_desc", "per_page": "5", "page": "1"})]),
        _spec("ListStablecoinMarkets", (("COINGECKO_API_KEY",),), COINGECKO_SIGNUP, "CoinGecko stablecoins category.", lambda env: [_coingecko(env, "coins/markets", "coingecko_stable", {"vs_currency": "usd", "category": "stablecoins", "per_page": "5", "page": "1"})]),
        _spec(
            "ListDefensePatents",
            (("USPTO_API_KEY",),),
            "https://data.uspto.gov/support/transition-guide/patentsview",
            "USPTO PatentsView successor. A recent patent page, not a curated defense-assignee list.",
            lambda env: [
                _get(
                    "https://search.patentsview.org/api/v1/patent/",
                    "patentsview",
                    params={"o": '{"size":5}', "s": '[{"patent_date":"desc"}]', "f": '["patent_id","patent_title","patent_date"]'},
                    headers={"X-Api-Key": env["USPTO_API_KEY"]},
                    note="Recent patents. CPC defense filters are not applied, so this is not a defense-only slice.",
                )
            ],
        ),
        _spec(
            "SearchFactChecks",
            (("GOOGLE_FACTCHECK_API_KEY",),),
            "https://developers.google.com/fact-check/tools/api",
            "Google Fact Check Tools claims.search.",
            lambda env: [
                _get(
                    "https://factchecktools.googleapis.com/v1alpha1/claims:search",
                    "factcheck_search",
                    params={"query": "election", "pageSize": "5", "key": env["GOOGLE_FACTCHECK_API_KEY"]},
                )
            ],
        ),
        _spec(
            "ListTrendingRepos",
            (("GITHUB_TOKEN",),),
            "https://github.com/settings/tokens",
            "GitHub Search API. OSS Insight's public API returned HTTP 410 on 10 Dec 2026 and is not called.",
            lambda env: [
                _get(
                    "https://api.github.com/search/repositories",
                    "github_search",
                    params={
                        "q": f"language:Python pushed:>{_ymd(7)}",
                        "sort": "stars",
                        "order": "desc",
                        "per_page": "5",
                    },
                    headers={
                        "Authorization": f"Bearer {env['GITHUB_TOKEN']}",
                        "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28",
                    },
                    note="Recently pushed Python repositories by stars. Not the retired OSS Insight trending index.",
                )
            ],
        ),
        _spec(
            "GetFoodStocks",
            (("USDA_FAS_API_KEY",),),
            "https://apps.fas.usda.gov/psdonline/app/index.html",
            "USDA FAS PSD. Wheat commodity code 0410000 is the official PSD code named by the crop in the source map.",
            lambda env: [
                _get(
                    "https://apps.fas.usda.gov/OpenData/api/psd/commodity/0410000/country/US/year/2024",
                    "usda_psd_wheat",
                    headers={"API_KEY": env["USDA_FAS_API_KEY"]},
                    note="PSD wheat, United States, market year 2024.",
                )
            ],
        ),
        _spec(
            "LookupSanctionEntity",
            (("TRADE_GOV_API_KEY",),),
            "https://developer.trade.gov/",
            "US Consolidated Screening List search. OFAC SDN is collected separately without this key.",
            lambda env: [
                _get(
                    "https://data.trade.gov/consolidated_screening_list/v1/search",
                    "csl_search",
                    params={"name": "cuba", "fuzzy_name": "true", "size": "3"},
                    headers={"subscription-key": env["TRADE_GOV_API_KEY"]},
                    note="CSL name search. The query word is an example, not a screening determination.",
                )
            ],
        ),
        _spec("GetCountryProducts", (("UN_COMTRADE_API_KEY",),), "https://comtradeplus.un.org/", "UN Comtrade Plus key.", lambda env: [_comtrade(env, "comtrade_total")]),
        _spec("GetRouteImpact", (("UN_COMTRADE_API_KEY",),), "https://comtradeplus.un.org/", "Trade value only. No route-shock score is computed.", lambda env: [_comtrade(env, "comtrade_total")]),
        _spec("GetSectorDependency", (("UN_COMTRADE_API_KEY",),), "https://comtradeplus.un.org/", "Trade value only. No concentration flag or proprietary profile is computed.", lambda env: [_comtrade(env, "comtrade_total")]),
        _spec(
            "GetShippingStress",
            (("ALPHAVANTAGE_API_KEY",),),
            ALPHA_SIGNUP,
            "A quote request only. The WorldMonitor stress score is not computed.",
            lambda env: [_alpha(env, "GLOBAL_QUOTE", "av_bdry", symbol="BDRY")],
        ),
        _spec("ListThermalEscalations", (("NASA_FIRMS_MAP_KEY",),), "https://firms.modaps.eosdis.nasa.gov/api/map_key/", "FIRMS detections in a small box. Clusters and escalations are not scored.", lambda env: [_firms(env, "firms_box")]),
        _spec("GetTariffTrends", (("WTO_SUBSCRIPTION_KEY",),), "https://apiportal.wto.org/", "WTO indicator catalog filtered by the word tariff.", lambda env: [_wto_indicators(env, "wto_tariff_indicators", "tariff")]),
        _spec("GetTradeBarriers", (("WTO_SUBSCRIPTION_KEY",),), "https://apiportal.wto.org/", "WTO indicator catalog. Applied agricultural tariff averages are selected from the catalog, not hardcoded.", lambda env: [_wto_indicators(env, "wto_tariff_indicators", "agricultural tariff")]),
        _spec("GetTradeFlows", (("WTO_SUBSCRIPTION_KEY",),), "https://apiportal.wto.org/", "WTO indicator catalog for merchandise trade.", lambda env: [_wto_indicators(env, "wto_trade_indicators", "merchandise")]),
        _spec("GetTradeRestrictions", (("WTO_SUBSCRIPTION_KEY",),), "https://apiportal.wto.org/", "WTO indicator catalog for MFN applied tariffs.", lambda env: [_wto_indicators(env, "wto_mfn_indicators", "MFN")]),
        _spec("ListComtradeFlows", (("UN_COMTRADE_API_KEY",),), "https://comtradeplus.un.org/", "UN Comtrade Plus key.", lambda env: [_comtrade(env, "comtrade_total")]),
        _spec("GetWebcamImage", (("WINDY_API_KEY",),), "https://api.windy.com/webcams/docs", "Windy webcams list. An image is requested only for the first id the list returns.", _windy_calls),
        _spec("ListWebcams", (("WINDY_API_KEY",),), "https://api.windy.com/webcams/docs", "Windy webcams, three results.", lambda env: [_windy_list(env)]),
        _spec("ListFireDetections", (("NASA_FIRMS_MAP_KEY",),), "https://firms.modaps.eosdis.nasa.gov/api/map_key/", "FIRMS area API, small box, one day.", lambda env: [_firms(env, "firms_box")]),
        _spec(
            "ListUcdpEvents",
            (("UCDP_ACCESS_TOKEN",),),
            "https://ucdp.uu.se/apidocs/",
            "UCDP issues a free token by email after a short description of use. Header x-ucdp-access-token. Version 26.1 is the version named in the current API docs.",
            lambda env: [
                _get(
                    "https://ucdpapi.pcr.uu.se/api/gedevents/26.1",
                    "ucdp_ged",
                    params={"pagesize": "5", "page": "1"},
                    headers={"x-ucdp-access-token": env["UCDP_ACCESS_TOKEN"]},
                    note="Five GED events. Cite UCDP. This is not an ACLED extract.",
                )
            ],
        ),
        _spec(
            "GetSocialVelocity",
            (("REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"),),
            "https://www.reddit.com/dev/api/",
            "Reddit official OAuth, non-commercial terms. Upvotes and timestamps are stored. The WorldMonitor velocity score is not computed. Reddit is not scraped.",
            lambda env: _reddit(env, "worldnews", "reddit_worldnews"),
        ),
        _spec(
            "ListWsbTickers",
            (("REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"),),
            "https://www.reddit.com/dev/api/",
            "Reddit official OAuth for r/wallstreetbets new posts. Ticker counts are not computed. Reddit is not scraped.",
            lambda env: _reddit(env, "wallstreetbets", "reddit_wsb"),
        ),
    ]
    return {spec.operation_id: spec for spec in specs}


def _iom(env: Env, label: str) -> Call:
    base = env.get("IOM_DTM_BASE_URL", "https://dtm.iom.int").rstrip("/")
    return _get(
        base + "/api/displacement",
        label,
        headers={"x-api-key": env["IOM_DTM_API_KEY"]},
        params={"limit": "5"},
        note="IOM DTM. Set IOM_DTM_BASE_URL if the current documentation uses a different path.",
    )


def _telegram_calls(env: Env) -> list[Call]:
    token = env["TELEGRAM_BOT_TOKEN"]
    calls = [
        _get(
            f"https://api.telegram.org/bot{token}/getMe",
            "telegram_get_me",
            note="Telegram getMe. The token is redacted before the URL is stored.",
        )
    ]
    channel = env.get("TELEGRAM_CHANNEL", "").strip()
    if channel:
        calls.append(
            _get(
                f"https://api.telegram.org/bot{token}/getChat",
                "telegram_get_chat",
                params={"chat_id": channel},
                note="getChat for TELEGRAM_CHANNEL. Only a channel this bot is allowed to read.",
            )
        )
    return calls


def _reddit(env: Env, subreddit: str, label: str) -> list[Call]:
    import base64

    basic = base64.b64encode(f"{env['REDDIT_CLIENT_ID']}:{env['REDDIT_CLIENT_SECRET']}".encode()).decode()
    user_agent = env.get("REDDIT_USER_AGENT", "").strip() or "worldmonitor-open-collector/0.1"
    return [
        Call(
            "POST",
            "https://www.reddit.com/api/v1/access_token",
            "reddit_token",
            body=b"grant_type=client_credentials",
            content_type="application/x-www-form-urlencoded",
            headers={"Authorization": f"Basic {basic}", "User-Agent": user_agent},
            note="Reddit client-credentials token. Non-commercial Data API terms apply.",
        ),
        Call(
            "GET",
            f"https://oauth.reddit.com/r/{subreddit}/new",
            label,
            params={"limit": "5"},
            headers={"User-Agent": user_agent},
            note="Listing is sent only after the token call succeeds. The runner attaches the bearer token.",
            expand="reddit_listing",
        ),
    ]


def _windy_list(env: Env) -> Call:
    return _get(
        "https://api.windy.com/webcams/api/v3/webcams",
        "windy_webcams",
        params={"limit": "3"},
        headers={"x-windy-api-key": env["WINDY_API_KEY"]},
        note="Windy webcams, three records.",
    )


def _windy_calls(env: Env) -> list[Call]:
    listing = _windy_list(env)
    listing.expand = "windy_first_image"
    return [listing]


def _copernicus_calls(env: Env) -> list[Call]:
    token = env.get("COPERNICUS_ACCESS_TOKEN", "").strip()
    calls: list[Call] = []
    if not token:
        body = (
            "grant_type=client_credentials"
            f"&client_id={env['COPERNICUS_CLIENT_ID']}"
            f"&client_secret={env['COPERNICUS_CLIENT_SECRET']}"
        ).encode()
        calls.append(
            Call(
                "POST",
                "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token",
                "copernicus_token",
                body=body,
                content_type="application/x-www-form-urlencoded",
                note="Copernicus Data Space access token.",
            )
        )
    calls.append(
        _get(
            "https://catalogue.dataspace.copernicus.eu/odata/v1/Products",
            "sentinel5p_catalog",
            params={
                "$top": "1",
                "$orderby": "ContentDate/Start desc",
                "$filter": "Collection/Name eq 'SENTINEL-5P'",
            },
            headers={"Authorization": f"Bearer {token}"} if token else None,
            expand="copernicus_bearer",
            note="One Sentinel-5P catalog record. The product file is not downloaded.",
        )
    )
    return calls

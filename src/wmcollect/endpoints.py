"""Open calls for WorldMonitor operations whose named source can be requested without a key.

URLs are official endpoints named in the 21 Nov 2026 source map, or a small sample of
that same endpoint. Series identifiers appear only when the map or the provider's own
example names them. Failures stay failures.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from wmcollect.models import Call


def _get(url: str, label: str, **kwargs) -> Call:
    return Call("GET", url, label, **kwargs)


def _page(url: str, label: str, note: str = "", timeout: float = 25.0) -> Call:
    return Call(
        "GET",
        url,
        label,
        follow_data_link=True,
        check_robots=True,
        timeout=timeout,
        note=note or "Official page. A same-host data file is followed when the page links one.",
    )


def _gdelt(query: str, mode: str, label: str, timespan: str = "24h", maxrecords: int | None = 250) -> Call:
    params = {"query": query, "mode": mode, "format": "json", "timespan": timespan}
    if maxrecords is not None and mode.lower() == "artlist":
        params["maxrecords"] = str(maxrecords)
    return _get(
        "https://api.gdeltproject.org/api/v2/doc/doc",
        label,
        params=params,
        timeout=40,
        note="GDELT DOC 2.0. The project asks for at most one request every five seconds.",
    )


def _year() -> int:
    return datetime.now(timezone.utc).year


def _iso_days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")


def _opensky_arrival() -> Call:
    now = datetime.now(timezone.utc)
    end = datetime(now.year, now.month, now.day, tzinfo=timezone.utc) - timedelta(days=1)
    begin = end - timedelta(hours=2)
    return _get(
        "https://opensky-network.org/api/flights/arrival",
        "opensky_arrivals",
        params={
            "airport": "KJFK",
            "begin": str(int(begin.timestamp())),
            "end": str(int(end.timestamp())),
        },
        timeout=12,
        note="OpenSky historical arrivals for a two-hour window. Not a live gate board.",
    )


def _treasury() -> Call:
    return _get(
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml",
        "treasury_par_yield_xml",
        params={"data": "daily_treasury_yield_curve", "field_tdr_date_value": str(_year())},
        note="US Treasury daily par yield curve XML for the current calendar year.",
    )


def _wikidata() -> Call:
    query = """
    SELECT ?country ?countryLabel ?population ?iso WHERE {
      ?country wdt:P31 wd:Q6256; wdt:P1082 ?population; wdt:P298 ?iso.
      FILTER(?iso IN ("US", "DE", "JP", "BR", "NG"))
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
    } LIMIT 50
    """.strip()
    return _get(
        "https://query.wikidata.org/sparql",
        "wikidata_country_facts",
        params={"query": query, "format": "json"},
        timeout=40,
        note="Wikidata SPARQL sample of five countries: population and ISO code.",
    )


def _stac() -> Call:
    body = (
        b'{"collections":["sentinel-2-l2a"],"limit":10,'
        b'"bbox":[-122.4,37.7,-122.3,37.8]}'
    )
    return Call(
        "POST",
        "https://earth-search.aws.element84.com/v1/search",
        "earth_search_sentinel2",
        body=body,
        content_type="application/json",
        note="Element84 Earth Search STAC sample, one Sentinel-2 scene.",
    )


def _hyperliquid() -> Call:
    return Call(
        "POST",
        "https://api.hyperliquid.xyz/info",
        "hyperliquid_all_mids",
        body=b'{"type":"allMids"}',
        content_type="application/json",
        max_bytes=250_000,
        note="Hyperliquid info endpoint, allMids. Not a reconstructed flow score.",
    )

def _port(service: str, label: str, count: str, order_by_date: bool = True) -> Call:
    params = {
        "where": "1=1",
        "outFields": "*",
        "returnGeometry": "false",
        "resultRecordCount": count,
        "f": "json",
    }
    if order_by_date:
        params["orderByFields"] = "date DESC"
    return _get(
        f"https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/{service}/FeatureServer/0/query",
        label,
        params=params,
        max_bytes=250_000,
        note="IMF PortWatch feature service on imf-dataviz (org weJ1QsnbMYJlCHdG).",
    )


FAA_EVENTS = "https://nasstatus.faa.gov/api/airport-events"
EONET = "https://eonet.gsfc.nasa.gov/api/v3/events?limit=500&status=open"
CFTC = "https://publicreporting.cftc.gov/resource/6dca-aqww.csv?$limit=2000&$order=report_date_as_yyyy_mm_dd%20DESC"
ECB_FX = "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=120&format=csvdata"
ECB_10Y = "https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y?lastNObservations=120&format=csvdata"
FAO_FPI = "https://www.fao.org/media/docs/worldfoodsituationlibraries/wfs-library/food_price_indices_data.csv"
SEC_8K = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&owner=include&count=100&output=atom"
TRAVEL = "https://cadataapi.state.gov/api/TravelAdvisories"
NGA = "https://msi.nga.mil/api/publications/broadcast-warn?status=active&output=json"
# Official plain-text warnings linked from the NGA maintenance page while the JSON API returns HTTP 503.
NGA_TEXT_FALLBACKS = (
    ("https://msi.nga.mil/apology_objects/DailyMemIV.txt", "nga_dailymem_iv", "NAVAREA IV"),
    ("https://msi.nga.mil/apology_objects/DailyMemXII.txt", "nga_dailymem_xii", "NAVAREA XII"),
    ("https://msi.nga.mil/apology_objects/DailyMemLAN.txt", "nga_dailymem_lan", "HYDROLANT"),
    ("https://msi.nga.mil/apology_objects/DailyMemPAC.txt", "nga_dailymem_pac", "HYDROPAC"),
    ("https://msi.nga.mil/apology_objects/DailyMemARC.txt", "nga_dailymem_arc", "HYDROARC"),
)


def _nga_warning_calls(note: str) -> list[Call]:
    calls = [
        _get(NGA, "nga_broadcast_warnings", max_bytes=200_000, timeout=30, note=note),
    ]
    for url, label, area in NGA_TEXT_FALLBACKS:
        calls.append(
            _get(
                url,
                label,
                max_bytes=200_000,
                timeout=30,
                note=f"{note} Official plain-text fallback ({area}) linked from NGA's maintenance page.",
            )
        )
    return calls
CELESTRAK_STATIONS = "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=json"
ADSB_AREA = "https://api.adsb.lol/v2/lat/51.47/lon/-0.45/dist/25"
FPMA = "https://fpma.fao.org/giews/fpmat4/"
GEM = "https://globalenergymonitor.org/download-data"
USGS_MCS = "https://www.usgs.gov/centers/national-minerals-information-center/mineral-commodity-summaries"
IEA_OIL = "https://www.iea.org/data-and-statistics/data-tools/oil-stocks-of-iea-countries"
IEA_CRISIS = "https://www.iea.org/data-and-statistics/data-tools/2026-energy-crisis-policy-response-tracker"


def open_calls() -> dict[str, list[Call]]:
    """One entry for every map row with access=open and fit other than product_only."""
    return {
        "GetAirportOpsSummary": [
            _get(FAA_EVENTS, "faa_airport_events", timeout=20, note="FAA NAS Status airport events."),
        ],
        "GetCarrierOps": [
            _page("https://aspm.faa.gov/", "faa_aspm", "FAA ASPM portal. There is no single global carrier-ops API."),
        ],
        "GetYoutubeLiveStreamInfo": [
            _get(
                "https://www.youtube.com/oembed",
                "youtube_oembed",
                params={"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "format": "json"},
                note="YouTube oEmbed for a public video id. This does not detect live streams.",
            )
        ],
        "ListAircraftEmergencies": [
            _get(
                "https://api.adsb.lol/v2/sqk/7500,7600,7700",
                "adsb_emergency_squawks",
                note="adsb.lol emergency squawks. Anonymous use is capped per IP.",
            )
        ],
        "ListAirportDelays": [
            _get(FAA_EVENTS, "faa_airport_events", timeout=20, note="US delays and closures only."),
        ],
        "ListAirportFlights": [_opensky_arrival()],
        "ListAviationNews": [
            _page("https://www.flightglobal.com/", "flightglobal", "Publisher page for FlightGlobal. Journalism stays copyrighted."),
        ],
        "TrackAircraft": [
            _get(
                "https://opensky-network.org/api/states/all",
                "opensky_states",
                params={"lamin": "51.3", "lomin": "-0.6", "lamax": "51.7", "lomax": "0.2"},
                timeout=12,
                note="OpenSky state vectors in a small box. adsb.lol is the documented fallback.",
            ),
            _get(ADSB_AREA, "adsb_lol_area", max_bytes=180_000, note="adsb.lol live positions, 25 km around Heathrow."),
        ],
        "GetCo2Monitoring": [
            _get(
                "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv",
                "mauna_loa_co2_monthly",
                note="NOAA GML monthly Mauna Loa CO2. Trends are not recomputed here.",
            )
        ],
        "GetOceanIceData": [
            _get(
                "https://noaadata.apps.nsidc.org/NOAA/G02135/north/daily/data/N_seaice_extent_daily_v4.0.csv",
                "nsidc_arctic_extent_daily",
                max_bytes=2_200_000,
                note="NSIDC Sea Ice Index daily Arctic extent, filename listed in the official directory.",
            ),
            _get(
                "https://noaadata.apps.nsidc.org/NOAA/G02135/north/daily/data/N_seaice_extent_climatology_1981-2010_v4.0.csv",
                "nsidc_arctic_climatology",
                note="NSIDC Arctic extent climatology file.",
            ),
            _page("https://sealevel.nasa.gov/", "nasa_sea_level", "NASA sea-level portal named beside the sea-ice files."),
        ],
        "ListClimateAnomalies": [
            _get(
                "https://archive-api.open-meteo.com/v1/archive",
                "open_meteo_era5",
                params={
                    "latitude": "52.52",
                    "longitude": "13.41",
                    "start_date": "2024-06-01",
                    "end_date": "2024-06-07",
                    "daily": "temperature_2m_mean,precipitation_sum",
                    "models": "era5",
                },
                note="Open-Meteo ERA5 daily sample. 1991-2020 departures are not computed. Non-commercial API terms apply.",
            )
        ],
        "GetNetworkInfo": [
            _get(
                "https://stat.ripe.net/data/network-info/data.json",
                "ripestat_network_info",
                params={"resource": "193.0.0.0"},
                note="RIPEstat network-info for the documentation-style resource 193.0.0.0.",
            )
        ],
        "ListCyberThreats": [
            _get(
                "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json",
                "cisa_kev",
                max_bytes=200_000,
                note="CISA Known Exploited Vulnerabilities catalog. Sample is truncated.",
            ),
            _get(
                "https://services.nvd.nist.gov/rest/json/cves/2.0",
                "nvd_cve",
                params={"resultsPerPage": "1"},
                max_bytes=200_000,
                note="NVD CVE 2.0, one record. No NVD API key is sent.",
            ),
            _get(
                "https://api.ransomware.live/v2/recentvictims",
                "ransomware_live",
                max_bytes=250_000,
                note="ransomware.live v2 recent claimed ransomware victims (public API, no key).",
            ),
            _get(
                "https://feodotracker.abuse.ch/downloads/ipblocklist.json",
                "abusech_feodo_c2",
                max_bytes=200_000,
                note="abuse.ch Feodo Tracker botnet C2 IP blocklist (public JSON, CC0).",
            ),
            _get(
                "https://www.hkcert.org/getrss/security-bulletin",
                "hkcert_alerts_rss",
                max_bytes=120_000,
                note="Official Hong Kong Computer Emergency Response Team (HKCERT) security bulletins RSS.",
            ),
            _get(
                "https://www.hkcert.org/getrss/security-news",
                "hkcert_news_rss",
                max_bytes=120_000,
                note="Official HKCERT Infosec Express security news RSS feed.",
            ),
            _get(
                "https://www.info.gov.hk/gia/rss/general_en.xml",
                "hksar_gov_press_rss",
                max_bytes=150_000,
                note="Official HKSAR Government (info.gov.hk) press releases RSS (filtered to cyber, data breach, scam, and phishing notices).",
            ),
            _get(
                "https://www.hkma.gov.hk/eng/other-information/rss/rss_press-release.xml",
                "hkma_press_rss",
                max_bytes=150_000,
                note="Official Hong Kong Monetary Authority (HKMA) press releases RSS (filtered to cyber, scam, and fraud alerts).",
            ),
            _get(
                "https://www.bleepingcomputer.com/feed/",
                "bleepingcomputer_rss",
                max_bytes=120_000,
                note="BleepingComputer breach, ransomware, and vulnerability RSS feed.",
            ),
            _get(
                "https://feeds.feedburner.com/TheHackersNews",
                "thehackernews_rss",
                max_bytes=150_000,
                note="The Hacker News cybersecurity incidents and exploits RSS feed.",
            ),
            _get(
                "https://www.darkreading.com/rss.xml",
                "darkreading_rss",
                max_bytes=150_000,
                note="Dark Reading global and APAC cybersecurity / financial breach news RSS feed.",
            ),
            _get(
                "https://therecord.media/feed",
                "therecord_rss",
                max_bytes=120_000,
                note="The Record (Recorded Future News) ransomware, state-actor, and breach RSS feed.",
            ),
        ],
        "GetDisplacementSummary": [
            _get(
                "https://api.unhcr.org/population/v1/population/",
                "unhcr_population",
                params={"limit": "200", "year": "2023"},
                note="UNHCR Refugee Statistics population endpoint, five rows for 2023.",
            )
        ],
        "GetPopulationExposure": [
            _get(
                "https://www.worldpop.org/rest/data/pop/wpgp",
                "worldpop_catalog",
                params={"iso3": "USA"},
                note="WorldPop dataset listing for the United States. Not a point-exposure grid.",
            ),
            _get(
                "https://api.worldbank.org/v2/country/USA/indicator/SP.POP.TOTL",
                "world_bank_population",
                params={"format": "json", "mrv": "2"},
                note="World Bank total population, latest two values.",
            ),
        ],
        "GetBisCredit": [
            _get(
                "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_TC/2.0",
                "bis_ws_tc",
                params={"format": "csv", "lastNObservations": "1"},
                max_bytes=180_000,
                note="BIS WS_TC 2.0, last observation slice. Version 2.0 is the published dataflow version.",
            )
        ],
        "GetBisExchangeRates": [
            _get(
                "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_EER/1.0/M.R.B.US",
                "bis_ws_eer_us",
                params={"format": "csv", "lastNObservations": "3"},
                note="BIS effective exchange rates, US real broad index, three observations.",
            )
        ],
        "GetBisPolicyRates": [
            _get(
                "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/M.US",
                "bis_policy_us",
                params={"format": "csv", "lastNObservations": "3"},
                note="BIS policy rates, United States, three observations.",
            )
        ],
        "GetCapitalFlows": [
            _get(
                "https://dataservices.imf.org/REST/SDMX_JSON.svc/CompactData/BOP/A.US.BCA_BP6_USD",
                "imf_bop_us_current_account",
                params={"startPeriod": "2022", "endPeriod": "2024"},
                timeout=12,
                note="Legacy IMF SDMX BOP current-account request. The hostname may not resolve.",
            ),
            _get(
                "https://stats.bis.org/api/v2/structure/dataflow/BIS/WS_LBS_D_PUB",
                "bis_lbs_structure",
                params={"references": "none", "detail": "allstubs"},
                note="BIS locational banking dataflow structure when that dataflow id is published.",
            ),
        ],
        "GetChinaMacroSnapshot": [
            _page(
                "https://www.stats.gov.cn/english/",
                "nbs_english",
                "NBS English portal. There is no single official China macro snapshot API.",
            )
        ],
        "GetEcbFxRates": [
            _get(ECB_FX, "ecb_usd_eur", note="ECB reference rate, USD per EUR, eight observations."),
        ],
        "GetEconomicCalendar": [
            _page(
                "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
                "fomc_calendar",
                "FOMC calendar. Not a merged global release calendar.",
            )
        ],
        "GetEnergyCrisisPolicies": [
            _page(IEA_CRISIS, "iea_crisis_tracker", "IEA 2026 Energy Crisis Policy Response Tracker page."),
        ],
        "GetEuFsi": [
            _get(
                "https://data-api.ecb.europa.eu/service/data/CISS/D.U2.Z0Z.4F.EC.SOV_EWN.IDX",
                "ecb_ciss",
                params={"lastNObservations": "6", "format": "csvdata"},
                note="ECB daily euro-area sovereign stress, equal-country weights (SOV_EWN). The previous monthly key M.U2.Z0Z.4F_C_SOV.SOV.EW.IDX returns 404. A security interstitial is recorded as a failure.",
            )
        ],
        "GetEuYieldCurve": [
            _get(ECB_10Y, "ecb_aaa_10y", note="ECB euro area yield curve, 10-year, eight observations."),
        ],
        "GetEurostatCountryData": [
            _get(
                "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/prc_hicp_manr/M.RCH_A.CP00.DE",
                "eurostat_hicp_de",
                params={"format": "JSON", "startPeriod": "2025-01"},
                note="Eurostat HICP for Germany. One country series, not the full dissemination database.",
            )
        ],
        "GetFaoFoodPriceIndex": [
            _get(FAO_FPI, "fao_ffpi_csv", note="FAO Food Price Index CSV linked from the official FFPI page."),
        ],
        "GetFoodPrices": [
            _page(FPMA, "fao_fpma", "FAO GIEWS FPMA tool. Local market prices are not reconstructed here."),
        ],
        "GetGovernmentYieldCurve": [
            _treasury(),
            _get(ECB_10Y, "ecb_aaa_10y", note="Euro area 10-year beside the US par curve."),
        ],
        "GetNationalDebt": [
            _get(
                "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny",
                "treasury_debt_to_penny",
                params={"sort": "-record_date", "page[size]": "5"},
                note="US Treasury debt to the penny. IMF WEO is a separate host and is not invented here.",
            )
        ],
        "GetOilStocksAnalysis": [
            _page(IEA_OIL, "iea_oil_stocks", "IEA oil-stocks tool page. Days of cover are not recomputed."),
        ],
        "GetUsInterestRates": [
            _get(
                "https://markets.newyorkfed.org/api/rates/all/latest.json",
                "nyfed_reference_rates",
                note="NY Fed published reference rates, latest.",
            )
        ],
        "GetUsTreasuryParYieldCurve": [_treasury()],
        "GetWorldCpiMonthly": [
            _get(
                "https://api.worldbank.org/v2/country/USA;CHN;DEU/indicator/FP.CPI.TOTL.ZG",
                "world_bank_inflation",
                params={"format": "json", "mrv": "2"},
                note="World Bank consumer-price inflation, three reporters, latest two years.",
            ),
            _get(
                "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/prc_hicp_manr/M.RCH_A.CP00.EA",
                "eurostat_hicp_ea",
                params={"format": "JSON", "startPeriod": "2025-01"},
                note="Eurostat euro-area HICP.",
            ),
        ],
        "ListBigMacPrices": [
            _get(
                "https://raw.githubusercontent.com/TheEconomist/big-mac-data/master/output-data/big-mac-full-index.csv",
                "big_mac_index",
                max_bytes=500_000,
                note="The Economist Big Mac Index CSV from the official repository.",
            )
        ],
        "ListFuelPrices": [
            _get(
                "https://www.eia.gov/petroleum/gasdiesel/xls/pswrgvwall.xls",
                "eia_retail_gasoline_xls",
                max_bytes=200_000,
                note="EIA public weekly retail gasoline workbook. Binary; a hash is stored, not a parsed price.",
            ),
            _page(
                "https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en",
                "eu_weekly_oil_bulletin",
                "European Commission Weekly Oil Bulletin page.",
            ),
        ],
        "ListGroceryBasketPrices": [
            _page(
                FPMA,
                "fao_fpma_staples",
                "FAO staple-price tool. This is not a 10-item USD grocery basket.",
            )
        ],
        "ListWorldBankIndicators": [
            _get(
                "https://api.worldbank.org/v2/country/US/indicator/NY.GDP.MKTP.CD",
                "world_bank_gdp",
                params={"format": "json", "mrv": "3"},
                note="World Bank Indicators API, US GDP, latest three values.",
            )
        ],
        "ListDiseaseOutbreaks": [
            _page(
                "https://www.who.int/emergencies/disease-outbreak-news",
                "who_don",
                "WHO Disease Outbreak News page.",
            ),
            _get(
                "https://www.who.int/rss-feeds/news-english.xml",
                "who_news_rss",
                note="WHO English news RSS. Broader than outbreak notices.",
            ),
        ],
        "SearchImagery": [_stac()],
        "GetCableHealth": _nga_warning_calls(
            "NGA broadcast warnings. Not a submarine-cable health score."
        ),
        "ListServiceStatuses": [
            _get("https://www.cloudflarestatus.com/api/v2/summary.json", "cloudflare_status"),
            _get("https://www.githubstatus.com/api/v2/summary.json", "github_status", note="Two vendor status pages, not a universal rollup."),
        ],
        "ReverseGeocode": [
            _get(
                "https://nominatim.openstreetmap.org/reverse",
                "nominatim_reverse",
                params={"lat": "51.9496", "lon": "4.1453", "format": "jsonv2"},
                note="Nominatim reverse sample at the Port of Rotterdam. One request per second.",
            )
        ],
        "SearchPlace": [
            _get(
                "https://nominatim.openstreetmap.org/search",
                "nominatim_search",
                params={"q": "Port of Rotterdam", "format": "jsonv2", "limit": "1"},
                note="Nominatim search sample.",
            )
        ],
        "GetCountryFacts": [_wikidata()],
        "GetCountryPortActivity": [
            _port("Daily_Ports_Data", "portwatch_daily_ports", "2000"),
        ],
        "GetCountryRisk": [
            _get(TRAVEL, "state_travel_advisories", max_bytes=250_000, note="US travel advisories. No proprietary risk score is computed."),
        ],
        "GetGdeltTopicTimeline": [_gdelt("climate", "TimelineVol", "gdelt_timeline", timespan="7d", maxrecords=None)],
        "GetPizzintStatus": [
            _page("https://pizzint.watch/", "pizzint_watch", "pizzint.watch page. A stable machine API was not verified."),
            _gdelt("pizza pentagon", "ArtList", "gdelt_pizza", timespan="7d", maxrecords=250),
        ],
        "GetRiskScores": [
            _page(
                "https://drmkc.jrc.ec.europa.eu/inform-index",
                "inform_risk",
                "INFORM Risk page. This is a different model from any WorldMonitor score.",
            )
        ],
        "ListCompanySignals": [
            _get(SEC_8K, "sec_8k_current", note="SEC current 8-K atom feed, 10 filings."),
        ],
        "ListGpsInterference": [
            _page("https://gpsjam.org/", "gpsjam", "gpsjam.org page. A stable download API was not verified in the source map."),
        ],
        "ListMaterialEvents": [
            _get(SEC_8K, "sec_8k_current", note="SEC current 8-K atom feed."),
        ],
        "ListOrefAlerts": [
            _get(
                "https://www.oref.org.il/WarningMessages/alert/alerts.json",
                "oref_alerts",
                timeout=20,
                note="Home Front Command alerts JSON named in the source map.",
            )
        ],
        "ListSatellites": [
            _get(
                CELESTRAK_STATIONS,
                "celestrak_stations",
                note="CelesTrak GP query, stations group, so the snapshot stays small. GROUP=active is the full catalog.",
            )
        ],
        "ListSecurityAdvisories": [
            _get(TRAVEL, "state_travel_advisories", max_bytes=250_000, note="US Department of State travel advisories."),
        ],
        "SearchGdeltDocuments": [_gdelt("sanctions", "ArtList", "gdelt_sanctions", maxrecords=250)],
        "SearchSecFilings": [
            _get(
                "https://efts.sec.gov/LATEST/search-index",
                "sec_full_text",
                params={
                    "q": "earnings",
                    "forms": "8-K",
                    "dateRange": "custom",
                    "startdt": _iso_days_ago(10),
                    "enddt": _iso_days_ago(0),
                },
                max_bytes=180_000,
                note="SEC full-text search, recent 8-K filings mentioning earnings.",
            )
        ],
        "ListNavigationalWarnings": _nga_warning_calls("NGA active broadcast warnings."),
        "ListUkmtoIncidents": [
            _page("https://www.ukmto.org/ukmto-products/warnings", "ukmto_warnings", "UKMTO warnings page."),
        ],
        "GetCotPositioning": [
            _get(CFTC, "cftc_cot", note="CFTC public reporting COT file, five rows."),
        ],
        "GetHyperliquidFlow": [_hyperliquid()],
        "GetInsiderTransactions": [
            _get(
                "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=4&owner=include&count=100&output=atom",
                "sec_form4_current",
                note="SEC current Form 4 atom feed. Holdings are not parsed into a proprietary score.",
            )
        ],
        "GetPhysicalPremiums": [
            _page(
                "https://www.sge.com.cn/",
                "shanghai_gold_exchange",
                "Shanghai Gold Exchange page. No free SGE REST API was verified. No premium index is computed.",
            )
        ],
        "GetAircraftDetails": [
            _get(
                "https://opensky-network.org/api/metadata/aircraft/icao/3c6444",
                "opensky_aircraft_metadata",
                timeout=12,
                note="OpenSky aircraft metadata for icao24 3c6444, the example used in OpenSky's own REST documentation.",
            )
        ],
        "GetAircraftDetailsBatch": [
            _get(
                "https://opensky-network.org/api/metadata/aircraft/icao/3c6444",
                "opensky_aircraft_metadata",
                timeout=12,
                note="Same metadata endpoint. Batching multiple icao24 values is client-side; one record is requested.",
            )
        ],
        "GetUSNIFleetReport": [
            _get(
                "https://news.usni.org/category/fleet-tracker/feed",
                "usni_fleet_tracker_rss",
                note="USNI News Fleet Tracker RSS. Articles, not a structured order of battle.",
            )
        ],
        "GetWingbitsLiveFlight": [
            _get(
                ADSB_AREA,
                "adsb_lol_area",
                max_bytes=180_000,
                note="Live position sample. Wingbits is commercial and is not called. No photo or schedule is included.",
            )
        ],
        "ListMilitaryBases": [
            _page(
                "https://hifld-geoplatform.opendata.arcgis.com/",
                "hifld_portal",
                "HIFLD open-data portal. The catalog search API rejected this client.",
            ),
            _get(
                "https://hifld-geoplatform.opendata.arcgis.com/api/search/v1/collections/dataset/items",
                "hifld_search",
                params={"q": "military installations", "limit": "100"},
                note="HIFLD open-data catalog search.",
            ),
            Call(
                "POST",
                "https://overpass-api.de/api/interpreter",
                "overpass_military_airfield",
                body=b'data=[out:json][timeout:20];node["military"="airfield"](38.85,-77.15,38.95,-77.00);out 3;',
                content_type="application/x-www-form-urlencoded",
                timeout=22,
                note="Small Overpass sample of military airfields near Washington. Not a global base registry.",
            ),
        ],
        "ListMilitaryFlights": [
            _get(
                ADSB_AREA,
                "adsb_lol_area",
                max_bytes=180_000,
                note="Live traffic sample. Aircraft are not labeled military by this collector.",
            )
        ],
        "ListNaturalEvents": [
            _get(EONET, "nasa_eonet", note="NASA EONET open events."),
            _get("https://www.gdacs.org/xml/rss.xml", "gdacs_rss", note="GDACS public RSS."),
            _get("https://www.nhc.noaa.gov/CurrentStorms.json", "nhc_current_storms", note="NHC current storms."),
            _get(
                "https://data.weather.gov.hk/weatherAPI/opendata/weather.php",
                "hko_warnings",
                params={"dataType": "warnsum", "lang": "en"},
                note="Hong Kong Observatory warning summary.",
            ),
        ],
        "ListCountryHeadlines": [_gdelt("sourcecountry:US", "ArtList", "gdelt_us_headlines")],
        "ListFeedDigest": [
            _get(
                "https://feeds.bbci.co.uk/news/world/rss.xml",
                "bbc_world_rss",
                note="One official publisher RSS feed, as an example. Not WorldMonitor's seed list or a multilingual digest.",
            )
        ],
        "ListMediaPerspective": [
            _gdelt("ukraine", "TimelineSourceCountry", "gdelt_source_country", maxrecords=None)
        ],
        "ListNewsPool": [_gdelt("economy", "ArtList", "gdelt_economy")],
        "ListSourceItems": [
            _get(
                "https://www.who.int/rss-feeds/news-english.xml",
                "who_news_rss",
                note="One official publisher feed. Not the cached WorldMonitor source pool.",
            )
        ],
        "SearchClaimHeadlines": [_gdelt('"election"', "ArtList", "gdelt_election")],
        "SearchHeadlineArchive": [_gdelt("inflation", "ArtList", "gdelt_inflation_30d", timespan="30d")],
        "SearchHeadlines": [_gdelt("energy", "ArtList", "gdelt_energy_24h", timespan="24h")],
        "GetPointPasses": [
            _get(
                CELESTRAK_STATIONS,
                "celestrak_stations_tle",
                note="TLE sample only. Pass times are not propagated and none are invented.",
            )
        ],
        "ListImagingSatellites": [
            _get(
                "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=json",
                "celestrak_resource",
                max_bytes=400_000,
                note="CelesTrak earth-resources group. Imagery tasking is not computed.",
            )
        ],
        "ListPositiveGeoEvents": [
            _gdelt('(ceasefire OR "peace agreement")', "ToneChart", "gdelt_tone", timespan="7d", maxrecords=None)
        ],
        "ListPredictionMarkets": [
            _get(
                "https://gamma-api.polymarket.com/markets",
                "polymarket_markets",
                params={"limit": "100", "active": "true"},
                note="Polymarket Gamma markets. Crowd contracts, not a forecast product.",
            ),
            _get(
                "https://www.metaculus.com/api2/questions/",
                "metaculus_questions",
                params={"limit": "100"},
                note="Metaculus public questions.",
            ),
        ],
        "ListRadiationObservations": [
            _get(
                "https://api.safecast.org/measurements.json",
                "safecast_measurements",
                params={"distance": "400", "latitude": "35.68", "longitude": "139.69"},
                max_bytes=200_000,
                note="Safecast measurements near Tokyo. An empty list is a real response.",
            ),
            _page(
                "https://www.epa.gov/radnet/radnet-csv-file-downloads",
                "epa_radnet",
                "EPA RadNet download page.",
            ),
        ],
        "ListArxivPapers": [
            _get(
                "https://export.arxiv.org/api/query",
                "arxiv_query",
                params={"search_query": "cat:cs.CR", "start": "0", "max_results": "3"},
                note="arXiv API, three recent computer-security papers.",
            )
        ],
        "ListHackernewsItems": [
            Call(
                "GET",
                "https://hacker-news.firebaseio.com/v0/topstories.json",
                "hn_topstories",
                expand="hn_first_item",
                note="Official Hacker News Firebase API. The first story id is then requested.",
            )
        ],
        "ListTechEvents": [
            _get("https://www.techmeme.com/feed.xml", "techmeme_rss", note="Techmeme RSS."),
            _page("https://dev.events/", "dev_events", "dev.events page."),
        ],
        "GetDemographicsCapability": [
            _get(
                "https://api.worldbank.org/v2/country/USA;NGA;JPN/indicator/SP.POP.TOTL",
                "world_bank_population_multi",
                params={"format": "json", "mrv": "1"},
                note="World Bank population. UNESCO UIS and ILOSTAT are not called.",
            ),
            _get(
                "https://api.worldbank.org/v2/country/USA/indicator/SP.DYN.LE00.IN",
                "world_bank_life_expectancy",
                params={"format": "json", "mrv": "1"},
            ),
            _get(
                "https://population.un.org/dataportalapi/api/v1/indicators",
                "un_wpp_indicators",
                params={"pageNumber": "1", "pageSize": "2"},
                note="UN World Population Prospects data-portal indicator catalog, two rows. No indicator id was guessed.",
            ),
        ],
        "GetTorontoSafety": [
            _get(
                "https://opendata-torontops.opendata.arcgis.com/api/search/v1/collections/dataset/items",
                "toronto_police_catalog",
                params={"limit": "100"},
                note="Toronto Police open-data catalog search.",
            ),
            _page("https://data.torontopolice.on.ca/", "toronto_police_portal", "Toronto Police Service open-data portal."),
        ],
        "ListSanctionsPressure": [
            _get(
                "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN_ADVANCED.XML",
                "ofac_sdn_advanced",
                max_bytes=150_000,
                timeout=40,
                note="OFAC SDN Advanced XML, truncated sample. Canada SEMA is the page below.",
            ),
            _page(
                "https://www.international.gc.ca/world-monde/international_relations-relations_internationales/sanctions/sema-lmes.aspx?lang=eng",
                "canada_sema",
                "Global Affairs Canada SEMA sanctions page.",
            ),
        ],
        "ListEarthquakes": [
            _get(
                "https://earthquake.usgs.gov/fdsnws/event/1/query",
                "usgs_fdsn",
                params={"format": "geojson", "starttime": _iso_days_ago(7), "minmagnitude": "4.5", "limit": "200"},
                note="USGS FDSN events, magnitude 4.5 and above, last seven days.",
            ),
            _get(
                "https://www.earthquakescanada.nrcan.gc.ca/fdsnws/event/1/query",
                "canada_fdsn",
                params={"format": "text", "starttime": _iso_days_ago(14), "minmagnitude": "3", "limit": "200"},
                note="Earthquakes Canada FDSN text format. geojson is rejected by that service.",
            ),
        ],
        "GetChokepointHistory": [
            _port("Daily_Chokepoints_Data", "portwatch_chokepoints_history", "2000"),
        ],
        "GetChokepointStatus": [
            _port("Daily_Chokepoints_Data", "portwatch_chokepoints_latest", "2000"),
            _port("PortWatch_chokepoints_database", "portwatch_chokepoint_names", "2000", order_by_date=False),
        ],
        "GetCriticalMinerals": [
            _page(USGS_MCS, "usgs_mcs", "USGS Mineral Commodity Summaries page. No criticality score is computed."),
            _page(
                "https://pubs.usgs.gov/publication/mcs2025",
                "usgs_mcs2025",
                "USGS MCS 2025 publication page on pubs.usgs.gov (official alternate when www.usgs.gov serves a WAF challenge).",
            ),
            _get(
                "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025.pdf",
                "usgs_mcs2025_pdf",
                max_bytes=250_000,
                timeout=40,
                note="Official USGS Mineral Commodity Summaries 2025 PDF.",
            ),
        ],
        "GetMineralProduction": [
            _page(USGS_MCS, "usgs_mcs", "USGS Mineral Commodity Summaries page."),
            _page("https://pubs.usgs.gov/publication/mcs2025", "usgs_mcs2025", "USGS MCS 2025 publication page."),
        ],
        "GetPipelineDetail": [
            _page(GEM, "gem_download", "Global Energy Monitor download page. No pipeline record is fabricated."),
        ],
        "GetShippingRates": [
            _page(
                "https://en.sse.net.cn/indices/scfinew.jsp",
                "sse_scfi",
                "Shanghai Shipping Exchange SCFI page. A rate series is not reconstructed from the HTML.",
            )
        ],
        "GetStorageFacilityDetail": [
            _page(
                GEM,
                "gem_download",
                "GEM download page. The product evidence log is not recreated.",
            )
        ],
        "ListPipelines": [_page(GEM, "gem_download", "Global Energy Monitor infrastructure download page.")],
        "ListStorageFacilities": [_page(GEM, "gem_download", "GEM download page for infrastructure trackers.")],
        "GetBilateralTariff": [
            _get(
                "https://wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN/reporter/840/partner/000/product/020110/year/2022/datatype/reported",
                "wits_trains",
                params={"format": "JSON"},
                timeout=60,
                note="WITS TRAINS using the documented public example: reporter 840 (US), partner 000 (World/MFN), HS 020110, year 2022. Reporter 842 returned NoRecordsFound.",
            )
        ],
        "GetCustomsRevenue": [
            _get(
                "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_9",
                "treasury_mts_customs",
                params={
                    "filter": "classification_desc:eq:Customs Duties",
                    "sort": "-record_date",
                    "page[size]": "5",
                },
                note="Monthly Treasury Statement receipts filtered to Customs Duties.",
            )
        ],
        "GetMonthlySitcTrade": [
            _get(
                "https://api.data.gov.my/opendosm",
                "opendosm_sitc",
                params={"id": "trade_sitc_1d", "limit": "200"},
                note="Malaysia OpenDOSM monthly trade by SITC section.",
            )
        ],
        "GetUsImportDuty": [
            _get(
                "https://hts.usitc.gov/reststop/search",
                "usitc_hts_search",
                params={"keyword": "010121"},
                max_bytes=200_000,
                note="USITC HTS search for heading 010121.",
            )
        ],
    }


def component_calls() -> dict[str, list[Call]]:
    """Keyless pieces of rows whose map access is free_key or freemium.

    These run even when the key is absent. They do not replace the keyed source.
    """
    return {
        "ListClimateDisasters": [
            _get(EONET, "nasa_eonet", note="EONET is the keyless component named beside ReliefWeb and FIRMS."),
        ],
        "ListClimateNews": [
            _page(
                "https://www.carbonbrief.org/feed/",
                "carbon_brief_feed",
                "Carbon Brief feed, the publisher example named in the source map.",
            )
        ],
        "GetOilInventories": [
            _page(IEA_OIL, "iea_oil_stocks", "IEA oil-stocks page. EIA weekly stocks still need EIA_API_KEY."),
        ],
        "GetGoldIntelligence": [
            _get(CFTC, "cftc_cot", note="CFTC COT component. LBMA/FRED gold prices need FRED_API_KEY. No gold index is computed."),
        ],
        "ListGulfQuotes": [
            _get(ECB_FX, "ecb_usd_eur", note="ECB FX component only. GCC equity quotes and EIA oil need keys. No quote is invented."),
        ],
        "GetConsumerPriceBasketSeries": [_fao_component()],
        "GetConsumerPriceOverview": [_fao_component()],
        "ListConsumerPriceCategories": [_fao_component()],
        "ListConsumerPriceMovers": [_fao_component()],
        "ListRetailerPriceSpreads": [_fao_component()],
        "GetCompanyEnrichment": [
            _get(
                "https://www.sec.gov/files/company_tickers.json",
                "sec_company_tickers",
                max_bytes=250_000,
                note="SEC company ticker file. Finnhub market data needs FINNHUB_API_KEY.",
            )
        ],
        "ListCryptoQuotes": [
            _get(
                "https://api.coinpaprika.com/v1/tickers/btc-bitcoin",
                "coinpaprika_btc",
                note="CoinPaprika fallback named beside CoinGecko. One ticker. Not investment advice.",
            )
        ],
        "ListReservoirLevels": [
            _get(
                "https://cmr.earthdata.nasa.gov/search/granules.json",
                "cmr_atl13",
                params={"short_name": "ATL13", "page_size": "1"},
                note="NASA CMR granule search for ICESat-2 ATL13. File download still needs an Earthdata login. Levels are not computed.",
            )
        ],
    }


def _fao_component() -> Call:
    return _get(
        FAO_FPI,
        "fao_ffpi_csv",
        note="FAO Food Price Index. Not a retailer basket and not store-level prices. BLS or FRED CPI still needs a key.",
    )


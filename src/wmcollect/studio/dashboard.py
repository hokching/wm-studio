"""Build structured war-room dashboard payloads from stored studio runs and local analogues.

Reads only local snapshot runs and local analogue envelopes already stored in this
repository or ``data/studio/runs/``. Never calls ``api.worldmonitor.app`` or any
network endpoint. All values stay grounded in stored records; truncated samples
yield only complete parsed objects and keep explicit provenance.
"""

from __future__ import annotations

import csv
import html as _html
import io
import json
import math
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from wmcollect.products.snapshots import _stored_object, as_float, usable

HKT = timezone(timedelta(hours=8))

# Well-known FAA IATA coordinates for airports returned by FAA NAS Status.
_FAA_AIRPORTS: dict[str, tuple[str, float, float]] = {
    "ATL": ("Hartsfield-Jackson Atlanta", 33.6407, -84.4277),
    "BOS": ("Boston Logan", 42.3656, -71.0096),
    "BWI": ("Baltimore/Washington", 39.1774, -76.6684),
    "CAK": ("Akron-Canton", 40.9161, -81.4422),
    "CLT": ("Charlotte Douglas", 35.2140, -80.9431),
    "CVG": ("Cincinnati/Northern Kentucky", 39.0488, -84.6678),
    "DCA": ("Reagan National", 38.8512, -77.0402),
    "DEN": ("Denver Intl", 39.8561, -104.6737),
    "DFW": ("Dallas/Fort Worth", 32.8998, -97.0403),
    "DTW": ("Detroit Metro", 42.2162, -83.3554),
    "EWR": ("Newark Liberty", 40.6895, -74.1745),
    "FLL": ("Fort Lauderdale", 26.0742, -80.1506),
    "HNL": ("Honolulu Intl", 21.3187, -157.9225),
    "IAD": ("Washington Dulles", 38.9531, -77.4565),
    "IAH": ("George Bush Intercontinental", 29.9902, -95.3368),
    "JFK": ("John F. Kennedy Intl", 40.6413, -73.7781),
    "LAS": ("Harry Reid Intl", 36.0840, -115.1537),
    "LAX": ("Los Angeles Intl", 33.9416, -118.4085),
    "LGA": ("LaGuardia", 40.7769, -73.8740),
    "MCO": ("Orlando Intl", 28.4312, -81.3081),
    "MDW": ("Chicago Midway", 41.7868, -87.7522),
    "MEM": ("Memphis Intl", 35.0424, -89.9767),
    "MIA": ("Miami Intl", 25.7959, -80.2870),
    "MSP": ("Minneapolis-Saint Paul", 44.8848, -93.2223),
    "ORD": ("Chicago O'Hare", 41.9742, -87.9073),
    "PDX": ("Portland Intl", 45.5898, -122.5951),
    "PHL": ("Philadelphia Intl", 39.8744, -75.2424),
    "PHX": ("Phoenix Sky Harbor", 33.4373, -112.0078),
    "PIT": ("Pittsburgh Intl", 40.4915, -80.2329),
    "SAN": ("San Diego Intl", 32.7338, -117.1933),
    "SEA": ("Seattle-Tacoma", 47.4502, -122.3088),
    "SFO": ("San Francisco Intl", 37.6213, -122.3790),
    "SLC": ("Salt Lake City Intl", 40.7899, -111.9791),
    "STL": ("St. Louis Lambert", 38.7487, -90.3700),
    "TEB": ("Teterboro", 40.8501, -74.0608),
    "TPA": ("Tampa Intl", 27.9755, -82.5332),
}

# Country centroids (lat, lon, iso2) for mapping US State Dept Travel Advisories & CII points.
_COUNTRY_CENTROIDS: dict[str, tuple[float, float, str]] = {
    "afghanistan": (33.94, 67.71, "AF"),
    "albania": (41.15, 20.17, "AL"),
    "algeria": (28.03, 1.66, "DZ"),
    "angola": (-11.20, 17.87, "AO"),
    "argentina": (-38.42, -63.62, "AR"),
    "armenia": (40.07, 45.04, "AM"),
    "australia": (-25.27, 133.78, "AU"),
    "austria": (47.52, 14.55, "AT"),
    "azerbaijan": (40.14, 47.58, "AZ"),
    "bahrain": (26.07, 50.56, "BH"),
    "bangladesh": (23.68, 90.36, "BD"),
    "belarus": (53.71, 27.95, "BY"),
    "belgium": (50.50, 4.47, "BE"),
    "belize": (17.19, -88.50, "BZ"),
    "benin": (9.31, 2.32, "BJ"),
    "bolivia": (-16.29, -63.59, "BO"),
    "bosnia and herzegovina": (43.92, 17.68, "BA"),
    "brazil": (-14.24, -51.93, "BR"),
    "bulgaria": (42.73, 25.49, "BG"),
    "burkina faso": (12.24, -1.56, "BF"),
    "burma": (21.92, 95.96, "MM"),
    "burundi": (-3.37, 29.92, "BI"),
    "cambodia": (12.57, 104.99, "KH"),
    "cameroon": (7.37, 12.35, "CM"),
    "canada": (56.13, -106.35, "CA"),
    "central african republic": (6.61, 20.94, "CF"),
    "chad": (15.45, 18.73, "TD"),
    "chile": (-35.68, -71.54, "CL"),
    "china": (35.86, 104.20, "CN"),
    "colombia": (4.57, -74.30, "CO"),
    "congo": (-0.23, 15.83, "CG"),
    "costa rica": (9.75, -83.75, "CR"),
    "cote d'ivoire": (7.54, -5.55, "CI"),
    "cuba": (21.52, -77.78, "CU"),
    "cyprus": (35.13, 33.43, "CY"),
    "czech republic": (49.82, 15.47, "CZ"),
    "democratic republic of the congo": (-4.04, 21.76, "CD"),
    "denmark": (56.26, 9.50, "DK"),
    "djibouti": (11.83, 42.59, "DJ"),
    "dominican republic": (18.74, -70.16, "DO"),
    "ecuador": (-1.83, -78.18, "EC"),
    "egypt": (26.82, 30.80, "EG"),
    "el salvador": (13.79, -88.90, "SV"),
    "eritrea": (15.18, 39.78, "ER"),
    "estonia": (58.60, 25.01, "EE"),
    "ethiopia": (9.15, 40.49, "ET"),
    "finland": (61.92, 25.75, "FI"),
    "france": (46.23, 2.21, "FR"),
    "gabon": (-0.80, 11.61, "GA"),
    "gaza": (31.35, 34.31, "PS"),
    "georgia": (42.32, 43.36, "GE"),
    "germany": (51.17, 10.45, "DE"),
    "ghana": (7.95, -1.02, "GH"),
    "greece": (39.07, 21.82, "GR"),
    "guatemala": (15.78, -90.23, "GT"),
    "guinea": (9.95, -9.70, "GN"),
    "guinea-bissau": (11.80, -15.18, "GW"),
    "guyana": (4.86, -58.93, "GY"),
    "haiti": (18.97, -72.29, "HT"),
    "honduras": (15.20, -86.24, "HN"),
    "hong kong": (22.32, 114.17, "HK"),
    "hungary": (47.16, 19.50, "HU"),
    "iceland": (64.96, -19.02, "IS"),
    "india": (20.59, 78.96, "IN"),
    "indonesia": (-0.79, 113.92, "ID"),
    "iran": (32.43, 53.69, "IR"),
    "iraq": (33.22, 43.68, "IQ"),
    "ireland": (53.14, -7.69, "IE"),
    "israel": (31.05, 34.85, "IL"),
    "italy": (41.87, 12.57, "IT"),
    "jamaica": (18.11, -77.30, "JM"),
    "japan": (36.20, 138.25, "JP"),
    "jordan": (30.59, 36.24, "JO"),
    "kazakhstan": (48.02, 66.92, "KZ"),
    "kenya": (-0.02, 37.91, "KE"),
    "kosovo": (42.60, 20.90, "XK"),
    "kuwait": (29.31, 47.48, "KW"),
    "kyrgyzstan": (41.20, 74.77, "KG"),
    "laos": (19.86, 102.50, "LA"),
    "latvia": (56.88, 24.60, "LV"),
    "lebanon": (33.85, 35.86, "LB"),
    "liberia": (6.43, -9.43, "LR"),
    "libya": (26.34, 17.23, "LY"),
    "lithuania": (55.17, 23.88, "LT"),
    "macau": (22.20, 113.54, "MO"),
    "madagascar": (-18.77, 46.87, "MG"),
    "malaysia": (4.21, 101.98, "MY"),
    "mali": (17.57, -4.00, "ML"),
    "mauritania": (21.01, -10.94, "MR"),
    "mexico": (23.63, -102.55, "MX"),
    "moldova": (47.41, 28.37, "MD"),
    "mongolia": (46.86, 103.85, "MN"),
    "morocco": (31.79, -7.09, "MA"),
    "mozambique": (-18.67, 35.53, "MZ"),
    "myanmar": (21.92, 95.96, "MM"),
    "nepal": (28.39, 84.12, "NP"),
    "netherlands": (52.13, 5.29, "NL"),
    "new zealand": (-40.90, 174.89, "NZ"),
    "nicaragua": (12.87, -85.21, "NI"),
    "niger": (17.61, 8.08, "NE"),
    "nigeria": (9.08, 8.68, "NG"),
    "north korea": (40.34, 127.51, "KP"),
    "norway": (60.47, 8.47, "NO"),
    "oman": (21.47, 55.98, "OM"),
    "pakistan": (30.38, 69.35, "PK"),
    "panama": (8.54, -80.78, "PA"),
    "papua new guinea": (-6.31, 143.96, "PG"),
    "paraguay": (-23.44, -58.44, "PY"),
    "peru": (-9.19, -75.02, "PE"),
    "philippines": (12.88, 121.77, "PH"),
    "poland": (51.92, 19.15, "PL"),
    "portugal": (39.40, -8.22, "PT"),
    "qatar": (25.35, 51.18, "QA"),
    "romania": (45.94, 24.97, "RO"),
    "russia": (61.52, 105.32, "RU"),
    "rwanda": (-1.94, 29.87, "RW"),
    "saudi arabia": (23.89, 45.08, "SA"),
    "senegal": (14.50, -14.45, "SN"),
    "serbia": (44.02, 21.01, "RS"),
    "sierra leone": (8.46, -11.78, "SL"),
    "singapore": (1.35, 103.82, "SG"),
    "somalia": (5.15, 46.20, "SO"),
    "south africa": (-30.56, 22.94, "ZA"),
    "south korea": (35.91, 127.77, "KR"),
    "south sudan": (6.88, 31.31, "SS"),
    "spain": (40.46, -3.75, "ES"),
    "sri lanka": (7.87, 80.77, "LK"),
    "sudan": (12.86, 30.22, "SD"),
    "sweden": (60.13, 18.64, "SE"),
    "switzerland": (46.82, 8.23, "CH"),
    "syria": (34.80, 39.00, "SY"),
    "taiwan": (23.70, 120.96, "TW"),
    "tajikistan": (38.86, 71.28, "TJ"),
    "tanzania": (-6.37, 34.89, "TZ"),
    "thailand": (15.87, 100.99, "TH"),
    "trinidad and tobago": (10.69, -61.22, "TT"),
    "tunisia": (33.89, 9.54, "TN"),
    "turkey": (38.96, 35.24, "TR"),
    "turkmenistan": (38.97, 59.56, "TM"),
    "uganda": (1.37, 32.29, "UG"),
    "ukraine": (48.38, 31.17, "UA"),
    "united arab emirates": (23.42, 53.85, "AE"),
    "united kingdom": (55.38, -3.44, "GB"),
    "united states": (37.09, -95.71, "US"),
    "uruguay": (-32.52, -55.77, "UY"),
    "uzbekistan": (41.38, 64.59, "UZ"),
    "venezuela": (6.42, -66.59, "VE"),
    "vietnam": (14.06, 108.28, "VN"),
    "west bank": (31.95, 35.30, "PS"),
    "yemen": (15.55, 48.52, "YE"),
    "zambia": (-13.13, 27.85, "ZM"),
    "zimbabwe": (-19.02, 29.15, "ZW"),
}

# Featured Hyperliquid perpetual tickers shown in the Markets panel when present in snapshot.
_FEATURED_PERPS = [
    ("BTC", "Bitcoin", "Crypto"),
    ("ETH", "Ethereum", "Crypto"),
    ("SOL", "Solana", "Crypto"),
    ("XRP", "XRP", "Crypto"),
    ("HYPE", "Hyperliquid", "Crypto"),
    ("PAXG", "Gold (PAXG)", "Metal"),
    ("BNB", "BNB", "Crypto"),
    ("AVAX", "Avalanche", "Crypto"),
    ("LINK", "Chainlink", "Crypto"),
    ("SUI", "Sui", "Crypto"),
    ("DOGE", "Dogecoin", "Crypto"),
    ("AAVE", "Aave", "DeFi"),
    ("LTC", "Litecoin", "Crypto"),
    ("UNI", "Uniswap", "DeFi"),
]


def format_hkt(iso_str: str | None) -> str:
    """Convert an ISO-8601 or RFC-2822 timestamp to HKT (UTC+8) display string."""
    if not iso_str:
        return ""
    raw = str(iso_str).strip()
    if not raw:
        return ""
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(HKT).strftime("%Y-%m-%d %H:%M HKT")
    except ValueError:
        pass
    try:
        from email.utils import parsedate_to_datetime

        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(HKT).strftime("%Y-%m-%d %H:%M HKT")
    except (TypeError, ValueError):
        return raw


def _epoch_to_iso(value: Any) -> str:
    num = as_float(value)
    if num is None or num <= 0:
        return ""
    if num > 1e12:
        num /= 1000.0
    try:
        return datetime.fromtimestamp(num, tz=timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except (ValueError, OSError, OverflowError):
        return ""


def _strip_html(text: str | None) -> str:
    if not text:
        return ""
    cleaned = _html.unescape(str(text)).replace("\ufeff", "")
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = _html.unescape(cleaned).replace("\xa0", " ").replace("\ufeff", "")
    return re.sub(r"\s+", " ", cleaned).strip()


def _parse_pub_timestamp(value: str | None) -> float:
    """Parse ISO-8601 or RFC-2822 publication timestamps into UTC epoch seconds."""
    if not value:
        return 0.0
    raw = str(value).strip()
    if not raw:
        return 0.0
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except ValueError:
        pass
    try:
        from email.utils import parsedate_to_datetime

        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except (TypeError, ValueError):
        return 0.0


def _sample_as_text(sample: Any) -> str:
    """Unwrap a stored call sample into text whether stored as str or {'lines': [...]}."""
    if isinstance(sample, str):
        return sample
    if isinstance(sample, dict):
        lines = sample.get("lines")
        if isinstance(lines, list):
            return "\n".join(str(line) for line in lines)
        text = sample.get("text")
        if isinstance(text, str):
            return text
    return ""


def _parse_complete_json_objects_from_array(raw: str, array_key: str | None = None, limit: int = 200) -> list[dict]:
    """Recover complete JSON objects from a truncated JSON array or wrapper object."""
    if not isinstance(raw, str) or not raw.strip():
        return []
    text = raw
    start = 0
    if array_key:
        match = re.search(rf'"{re.escape(array_key)}"\s*:\s*\[', text)
        if not match:
            return []
        start = match.end()
    else:
        bracket = text.find("[")
        if bracket < 0:
            return []
        start = bracket + 1

    decoder = json.JSONDecoder()
    items: list[dict] = []
    pos = start
    length = len(text)
    while pos < length and len(items) < limit:
        while pos < length and text[pos] in " \t\r\n,":
            pos += 1
        if pos >= length or text[pos] == "]":
            break
        if text[pos] != "{":
            break
        try:
            obj, end = decoder.raw_decode(text, pos)
        except json.JSONDecodeError:
            break
        if isinstance(obj, dict):
            items.append(obj)
        pos = end
    return items


def _call_sample(doc: dict | None, label: str | None = None) -> tuple[Any, dict | None]:
    if not isinstance(doc, dict):
        return None, None
    for call in doc.get("calls") or []:
        if not isinstance(call, dict) or not call.get("ok"):
            continue
        if label is None or call.get("label") == label:
            return call.get("sample"), call
    return None, None


def _xml_tag_text(block: str, tag_names: tuple[str, ...]) -> str:
    """Extract inner text (unwrapping CDATA) from the first matching XML tag in a block."""
    for name in tag_names:
        m = re.search(rf"<(?:[\w.-]+:)?{re.escape(name)}(?:\s[^>]*)?>(.*?)</(?:[\w.-]+:)?{re.escape(name)}>", block, re.S | re.I)
        if m:
            val = m.group(1).strip()
            cdata = re.match(r"^<!\[CDATA\[(.*)\]\]>$", val, re.S)
            if cdata:
                val = cdata.group(1)
            return val.strip()
    return ""


def _parse_rss_or_atom_fallback(cleaned: str, source_label: str, category: str, limit: int = 30) -> list[dict]:
    """Recover complete <item> or <entry> blocks from truncated or malformed RSS/Atom XML."""
    blocks = re.findall(r"<item(?:\s[^>]*)?>.*?</item>", cleaned, re.S | re.I)
    is_atom = False
    if not blocks:
        blocks = re.findall(r"<entry(?:\s[^>]*)?>.*?</entry>", cleaned, re.S | re.I)
        is_atom = bool(blocks)
    items: list[dict] = []
    for block in blocks:
        title = _strip_html(_xml_tag_text(block, ("title",)))
        if not title:
            continue
        url = ""
        if is_atom:
            href_m = re.search(r'<link\b[^>]*\bhref=["\']([^"\']+)["\']', block, re.I)
            if href_m:
                url = _html.unescape(href_m.group(1)).strip()
        if not url:
            url = _html.unescape(_xml_tag_text(block, ("link",))).strip()
        pub = _html.unescape(_xml_tag_text(block, ("pubDate", "updated", "published", "date"))).strip()
        summary = _strip_html(_xml_tag_text(block, ("description", "summary", "content")))[:220]
        items.append({
            "title": title,
            "url": url,
            "source": source_label,
            "category": category,
            "published_at": pub,
            "published_hkt": format_hkt(pub),
            "summary": summary,
        })
        if len(items) >= limit:
            break
    return items


def _parse_rss_or_atom(xml_sample: Any, source_label: str, category: str, limit: int = 30) -> list[dict]:
    xml_text = _sample_as_text(xml_sample)
    if not xml_text.strip():
        return []
    cleaned = xml_text.lstrip("\ufeff").strip()
    try:
        root = ET.fromstring(cleaned)
    except ET.ParseError:
        return _parse_rss_or_atom_fallback(cleaned, source_label, category, limit=limit)
    items: list[dict] = []
    tag_lower = root.tag.lower()
    if tag_lower.endswith("feed"):
        for entry in root.findall(".//{*}entry"):
            title = _strip_html(entry.findtext("{*}title"))
            if not title:
                continue
            link_el = entry.find("{*}link")
            url = link_el.attrib.get("href", "") if link_el is not None else ""
            if not url and link_el is not None and link_el.text:
                url = link_el.text.strip()
            pub = (entry.findtext("{*}updated") or entry.findtext("{*}published") or "").strip()
            summary = _strip_html(entry.findtext("{*}summary") or entry.findtext("{*}content"))[:220]
            items.append({
                "title": title,
                "url": url,
                "source": source_label,
                "category": category,
                "published_at": pub,
                "published_hkt": format_hkt(pub),
                "summary": summary,
            })
            if len(items) >= limit:
                break
    else:
        xml_items = root.findall(".//item") or root.findall(".//{*}item")
        for item in xml_items:
            title = _strip_html(item.findtext("title") or item.findtext("{*}title"))
            if not title:
                continue
            url = (item.findtext("link") or item.findtext("{*}link") or "").strip()
            pub = (
                item.findtext("pubDate")
                or item.findtext("{http://purl.org/dc/elements/1.1/}date")
                or item.findtext("{*}pubDate")
                or item.findtext("{*}date")
                or ""
            ).strip()
            summary = _strip_html(item.findtext("description") or item.findtext("{*}description"))[:220]
            items.append({
                "title": title,
                "url": url,
                "source": source_label,
                "category": category,
                "published_at": pub,
                "published_hkt": format_hkt(pub),
                "summary": summary,
            })
            if len(items) >= limit:
                break
    return items



def _parse_gdacs_rss(xml_text: str) -> list[dict]:
    if not isinstance(xml_text, str) or not xml_text.strip():
        return []
    blocks = re.findall(r"<item>.*?</item>", xml_text, re.S)
    events: list[dict] = []
    for block in blocks:
        lat_m = re.search(r"<geo:lat>([^<]+)</geo:lat>", block)
        lon_m = re.search(r"<geo:long>([^<]+)</geo:long>", block)
        lat = as_float(lat_m.group(1)) if lat_m else None
        lon = as_float(lon_m.group(1)) if lon_m else None
        if lat is None or lon is None:
            pt_m = re.search(r"<georss:point>([^<]+)</georss:point>", block)
            if pt_m:
                parts = pt_m.group(1).strip().split()
                if len(parts) == 2:
                    lat = as_float(parts[0])
                    lon = as_float(parts[1])
        if lat is None or lon is None:
            continue
        title_m = re.search(r"<title>(.*?)</title>", block, re.S)
        alert_m = re.search(r"<gdacs:alertlevel>([^<]+)</gdacs:alertlevel>", block)
        type_m = re.search(r"<gdacs:eventtype>([^<]+)</gdacs:eventtype>", block)
        country_m = re.search(r"<gdacs:country>([^<]*)</gdacs:country>", block)
        pub_m = re.search(r"<pubDate>([^<]+)</pubDate>", block)
        link_m = re.search(r"<link>([^<]+)</link>", block)
        title = _strip_html(title_m.group(1) if title_m else "GDACS Alert")
        alert = (alert_m.group(1) if alert_m else "Green").strip()
        etype = (type_m.group(1) if type_m else "Event").strip()
        country = (country_m.group(1) if country_m else "").strip()
        pub = (pub_m.group(1) if pub_m else "").strip()
        url = (link_m.group(1) if link_m else "").strip()
        severity = "critical" if alert.lower() == "red" else "high" if alert.lower() == "orange" else "normal"
        events.append({
            "id": f"gdacs-{len(events)}",
            "title": title,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "category": etype,
            "alert_level": alert,
            "severity": severity,
            "country": country,
            "date": pub,
            "date_hkt": format_hkt(pub),
            "url": url,
            "source": "GDACS",
        })
        if len(events) >= 120:
            break
    # Prioritize Red/Orange alerts first
    order = {"critical": 0, "high": 1, "elevated": 2, "normal": 3}
    events.sort(key=lambda e: order.get(e["severity"], 4))
    return events


def _unwrap_list(node: Any) -> list:
    if isinstance(node, list):
        return node
    if isinstance(node, dict) and isinstance(node.get("preview"), list):
        return node["preview"]
    return []


def _extract_earthquakes(doc: dict | None) -> list[dict]:
    sample, _ = _call_sample(doc, "usgs_fdsn")
    if not isinstance(sample, dict):
        return []
    features = _unwrap_list(sample.get("features"))
    quakes: list[dict] = []
    for feat in features:
        if not isinstance(feat, dict):
            continue
        geom = feat.get("geometry") if isinstance(feat.get("geometry"), dict) else {}
        coords = _unwrap_list(geom.get("coordinates"))
        props = feat.get("properties") if isinstance(feat.get("properties"), dict) else {}
        if len(coords) < 2:
            continue
        lon = as_float(coords[0])
        lat = as_float(coords[1])
        depth = as_float(coords[2]) if len(coords) > 2 else None
        mag = as_float(props.get("mag"))
        if lon is None or lat is None or mag is None:
            continue
        ts = _epoch_to_iso(props.get("time"))
        severity = "critical" if mag >= 6.5 else "high" if mag >= 5.5 else "elevated" if mag >= 5.0 else "normal"
        quakes.append({
            "id": str(feat.get("id") or f"eq-{len(quakes)}"),
            "mag": round(mag, 2),
            "place": str(props.get("place") or "Unknown location"),
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "depth_km": round(depth, 1) if depth is not None else None,
            "time": ts,
            "time_hkt": format_hkt(ts),
            "url": str(props.get("url") or "") if usable(props.get("url")) else "",
            "severity": severity,
            "source": "USGS FDSN",
        })
    quakes.sort(key=lambda q: q["mag"], reverse=True)
    return quakes


def _extract_natural_events(doc: dict | None) -> list[dict]:
    events: list[dict] = []
    eonet_sample, _ = _call_sample(doc, "nasa_eonet")
    if isinstance(eonet_sample, dict):
        raw_events = _unwrap_list(eonet_sample.get("events"))
        for ev in raw_events[:220]:
            if not isinstance(ev, dict):
                continue
            geoms = _unwrap_list(ev.get("geometry"))
            if not geoms:
                continue
            g0 = geoms[-1]
            coords = _unwrap_list(g0.get("coordinates")) if isinstance(g0, dict) else []
            if len(coords) < 2:
                continue
            if isinstance(coords[0], list):
                continue
            lon = as_float(coords[0])
            lat = as_float(coords[1])
            if lon is None or lat is None:
                continue
            cats = _unwrap_list(ev.get("categories"))
            cat = cats[0].get("title", "Natural Event") if cats and isinstance(cats[0], dict) else "Natural Event"
            cat_id = cats[0].get("id", "") if cats and isinstance(cats[0], dict) else ""
            severity = "high" if cat_id in {"volcanoes", "severeStorms"} else "elevated" if cat_id == "wildfires" else "low"
            date = str(g0.get("date") or "")
            sources = _unwrap_list(ev.get("sources"))
            url = sources[0].get("url", "") if sources and isinstance(sources[0], dict) else str(ev.get("link") or "")
            events.append({
                "id": str(ev.get("id") or f"eonet-{len(events)}"),
                "title": str(ev.get("title") or "Natural Event"),
                "lat": round(lat, 4),
                "lon": round(lon, 4),
                "category": cat,
                "alert_level": cat,
                "severity": severity,
                "date": date,
                "date_hkt": format_hkt(date),
                "url": url,
                "source": "NASA EONET",
            })
    gdacs_sample, _ = _call_sample(doc, "gdacs_rss")
    if isinstance(gdacs_sample, str):
        events.extend(_parse_gdacs_rss(gdacs_sample))
    return events


def _extract_chokepoints(doc: dict | None, corridor_prod: dict | None) -> list[dict]:
    latest_by_name: dict[str, dict] = {}
    raw_latest, _ = _call_sample(doc, "portwatch_chokepoints_latest")
    if raw_latest is not None:
        parsed_obj, _ = _stored_object(raw_latest)
        feats = parsed_obj.get("features") if isinstance(parsed_obj, dict) else []
        if isinstance(feats, dict) and isinstance(feats.get("preview"), list):
            feats = feats["preview"]
        for feat in feats or []:
            attrs = feat.get("attributes") if isinstance(feat, dict) and isinstance(feat.get("attributes"), dict) else feat
            if not isinstance(attrs, dict):
                continue
            name = str(attrs.get("portname") or "").strip()
            day = str(attrs.get("date") or "")
            if not name:
                continue
            prev = latest_by_name.get(name.lower())
            if prev is None or day > str(prev.get("date") or ""):
                latest_by_name[name.lower()] = attrs

    # Also pull any daily tanker readings from local China corridor analogue
    corridor_notes: dict[str, dict] = {}
    if isinstance(corridor_prod, dict):
        res = corridor_prod.get("result") or {}
        if isinstance(res.get("payloadJson"), str):
            try:
                cp = json.loads(res["payloadJson"])
                for item in cp.get("corridors") or []:
                    if isinstance(item, dict) and item.get("label"):
                        corridor_notes[str(item["label"]).lower()] = item
            except json.JSONDecodeError:
                pass

    names_sample, _ = _call_sample(doc, "portwatch_chokepoint_names")
    feats = names_sample.get("features") if isinstance(names_sample, dict) else []
    if isinstance(feats, dict) and isinstance(feats.get("preview"), list):
        feats = feats["preview"]

    points: list[dict] = []
    for feat in feats or []:
        if not isinstance(feat, dict):
            continue
        attrs = feat.get("attributes") if isinstance(feat.get("attributes"), dict) else feat
        name = str(attrs.get("portname") or attrs.get("fullname") or "").strip()
        lat = as_float(attrs.get("lat"))
        lon = as_float(attrs.get("lon"))
        if not name or lat is None or lon is None:
            continue
        total = int(as_float(attrs.get("vessel_count_total")) or 0)
        tankers = int(as_float(attrs.get("vessel_count_tanker")) or 0)
        containers = int(as_float(attrs.get("vessel_count_container")) or 0)
        bulk = int(as_float(attrs.get("vessel_count_dry_bulk")) or 0)
        latest = latest_by_name.get(name.lower())
        corridor = corridor_notes.get(name.lower())
        latest_tanker = as_float(latest.get("n_tanker")) if latest else (as_float(corridor.get("latestTankerCount")) if corridor else None)
        latest_total = as_float(latest.get("n_total")) if latest else None
        latest_date = str(latest.get("date") or "") if latest else (str(corridor.get("latestDate") or "") if corridor else "")
        top_industries = [
            str(attrs.get(k))
            for k in ("industry_top1", "industry_top2", "industry_top3")
            if usable(attrs.get(k))
        ]
        # Classify relative strategic volume
        tier = "critical" if total >= 25000 else "high" if total >= 12000 else "elevated" if total >= 4000 else "normal"
        points.append({
            "id": str(attrs.get("portid") or f"cp-{len(points)}"),
            "name": name,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "vessel_count_total": total,
            "vessel_count_tanker": tankers,
            "vessel_count_container": containers,
            "vessel_count_dry_bulk": bulk,
            "latest_daily_tankers": int(latest_tanker) if latest_tanker is not None else None,
            "latest_daily_total": int(latest_total) if latest_total is not None else None,
            "latest_date": latest_date,
            "industries": top_industries,
            "severity": tier,
            "source": "IMF PortWatch",
        })
    points.sort(key=lambda p: p["vessel_count_total"], reverse=True)
    return points


def _extract_military_flights(flights_doc: dict | None, emerg_doc: dict | None) -> list[dict]:
    aircraft: list[dict] = []
    for doc, kind in ((emerg_doc, "emergency"), (flights_doc, "tracked")):
        sample, _ = _call_sample(doc)
        if not isinstance(sample, dict):
            continue
        for ac in _unwrap_list(sample.get("ac")):
            if not isinstance(ac, dict):
                continue
            lat = as_float(ac.get("lat"))
            lon = as_float(ac.get("lon"))
            if lat is None or lon is None:
                continue
            alt = ac.get("alt_baro")
            gs = as_float(ac.get("gs"))
            aircraft.append({
                "id": str(ac.get("hex") or f"ac-{len(aircraft)}"),
                "hex": str(ac.get("hex") or ""),
                "callsign": str(ac.get("flight") or ac.get("r") or ac.get("hex") or "UNKNOWN").strip(),
                "registration": str(ac.get("r") or ""),
                "type": str(ac.get("t") or ac.get("category") or ""),
                "squawk": str(ac.get("squawk") or ""),
                "alt_baro": str(alt) if alt is not None else "n/a",
                "ground_speed_kt": round(gs, 1) if gs is not None else None,
                "track": as_float(ac.get("track")),
                "lat": round(lat, 4),
                "lon": round(lon, 4),
                "kind": kind,
                "severity": "critical" if kind == "emergency" else "low",
                "source": "adsb.lol",
            })
    return aircraft


def _extract_radiation(doc: dict | None) -> list[dict]:
    sample, _ = _call_sample(doc, "safecast_measurements")
    rows = _unwrap_list(sample)
    obs: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        lat = as_float(row.get("latitude"))
        lon = as_float(row.get("longitude"))
        val = as_float(row.get("value"))
        if lat is None or lon is None or val is None:
            continue
        unit = str(row.get("unit") or "cpm")
        severity = "high" if (unit == "cpm" and val >= 150) else "elevated" if (unit == "cpm" and val >= 80) else "normal"
        obs.append({
            "id": str(row.get("id") or f"rad-{len(obs)}"),
            "value": round(val, 2),
            "unit": unit,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "captured_at": str(row.get("captured_at") or ""),
            "captured_hkt": format_hkt(row.get("captured_at")),
            "severity": severity,
            "source": "Safecast",
        })
    return obs


def _extract_airports(doc: dict | None) -> list[dict]:
    sample, _ = _call_sample(doc, "faa_airport_events")
    rows = _unwrap_list(sample)
    items: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        code = str(row.get("airportId") or "").upper()
        if not code:
            continue
        reasons = []
        severity = "normal"
        if row.get("airportClosure"):
            reasons.append("Airport Closure")
            severity = "critical"
        if row.get("groundStop"):
            reasons.append("Ground Stop")
            severity = "critical"
        if row.get("groundDelay"):
            reasons.append("Ground Delay")
            severity = "high" if severity != "critical" else severity
        if row.get("arrivalDelay"):
            reasons.append("Arrival Delay")
            severity = "elevated" if severity == "normal" else severity
        if row.get("departureDelay"):
            reasons.append("Departure Delay")
            severity = "elevated" if severity == "normal" else severity
        if row.get("deicing"):
            reasons.append("De-icing Ops")
            severity = "elevated" if severity == "normal" else severity
        if row.get("freeForm") and not reasons:
            reasons.append("Advisory")
        if not reasons:
            reasons.append("NAS Event")
        meta = _FAA_AIRPORTS.get(code)
        items.append({
            "code": code,
            "name": meta[0] if meta else f"{code} Airport",
            "lat": meta[1] if meta else None,
            "lon": meta[2] if meta else None,
            "reasons": reasons,
            "severity": severity,
            "source": "FAA NAS Status",
        })
    return items


def _extract_navarea_warnings(doc: dict | None) -> list[dict]:
    sample, _ = _call_sample(doc, "nga_dailymem_iv")
    if not isinstance(sample, str):
        return []
    blocks = re.split(r"\n(?=\d{2}/\d{2}\s+NAVAREA|\bNAVAREA\s+IV\s+\d+/\d+)", sample)
    coord_re = re.compile(r"(\d{2})-(\d{2}(?:\.\d+)?)\s*([NS])\s+(\d{3})-(\d{2}(?:\.\d+)?)\s*([EW])")
    warnings: list[dict] = []
    for block in blocks:
        m = coord_re.search(block)
        if not m:
            continue
        lat_d, lat_m, lat_h, lon_d, lon_m, lon_h = m.groups()
        lat = int(lat_d) + float(lat_m) / 60.0
        if lat_h == "S":
            lat = -lat
        lon = int(lon_d) + float(lon_m) / 60.0
        if lon_h == "W":
            lon = -lon
        first_line = next((ln.strip() for ln in block.splitlines() if ln.strip()), "NAVAREA IV Warning")
        excerpt = " ".join(ln.strip() for ln in block.splitlines()[:4] if ln.strip())[:220]
        is_cable = any(word in block.upper() for word in ("CABLE", "PIPELINE", "SURVEY", "DRILLING", "HAZARD"))
        warnings.append({
            "id": f"navarea-{len(warnings)}",
            "title": first_line[:90],
            "excerpt": excerpt,
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "is_cable_or_infra": is_cable,
            "severity": "elevated" if is_cable else "low",
            "source": "NGA NAVAREA IV",
        })
        if len(warnings) >= 40:
            break
    return warnings


def _extract_satellites(doc: dict | None) -> list[dict]:
    sample, _ = _call_sample(doc, "celestrak_stations")
    rows = _unwrap_list(sample)
    sats: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = str(row.get("OBJECT_NAME") or "").strip()
        inc = as_float(row.get("INCLINATION"))
        raan = as_float(row.get("RA_OF_ASC_NODE"))
        argp = as_float(row.get("ARG_OF_PERICENTER"))
        ma = as_float(row.get("MEAN_ANOMALY"))
        mm = as_float(row.get("MEAN_MOTION"))
        if not name or inc is None or raan is None or argp is None or ma is None:
            continue
        # Approximate sub-satellite point at catalog epoch from Keplerian argument of latitude.
        u = math.radians((argp + ma) % 360.0)
        inc_r = math.radians(inc)
        lat = math.degrees(math.asin(max(-1.0, min(1.0, math.sin(inc_r) * math.sin(u)))))
        dlon = math.degrees(math.atan2(math.cos(inc_r) * math.sin(u), math.cos(u)))
        lon = ((raan + dlon + 180.0) % 360.0) - 180.0
        period_min = round(1440.0 / mm, 1) if mm and mm > 0 else None
        sats.append({
            "id": str(row.get("NORAD_CAT_ID") or row.get("OBJECT_ID") or f"sat-{len(sats)}"),
            "name": name,
            "object_id": str(row.get("OBJECT_ID") or ""),
            "epoch": str(row.get("EPOCH") or ""),
            "inclination_deg": round(inc, 2),
            "mean_motion_rev_day": round(mm, 3) if mm is not None else None,
            "period_min": period_min,
            "lat": round(lat, 3),
            "lon": round(lon, 3),
            "source": "CelesTrak GP",
        })
    return sats


def _extract_travel_advisories(doc: dict | None) -> list[dict]:
    raw, _ = _call_sample(doc, "state_travel_advisories")
    items: list[dict] = []
    if isinstance(raw, list):
        objects = [item for item in raw if isinstance(item, dict)]
    elif isinstance(raw, str):
        objects = _parse_complete_json_objects_from_array(raw, None, limit=250)
    else:
        objects = []

    level_re = re.compile(r"Level\s*(\d)\s*:\s*([^–—-]+)$", re.I)
    for obj in objects:
        title = str(obj.get("Title") or "").strip()
        if not title:
            continue
        m = level_re.search(title)
        level = int(m.group(1)) if m else 1
        level_label = m.group(2).strip() if m else "Advisory"
        country = title.split(" - Level")[0].strip()
        key = country.lower()
        # Try clean fallbacks for compound names
        centroid = _COUNTRY_CENTROIDS.get(key)
        if centroid is None:
            for cname, coords in _COUNTRY_CENTROIDS.items():
                if cname in key or key in cname:
                    centroid = coords
                    break
        severity = "critical" if level >= 4 else "high" if level == 3 else "elevated" if level == 2 else "normal"
        items.append({
            "country": country,
            "iso2": centroid[2] if centroid else "",
            "lat": centroid[0] if centroid else None,
            "lon": centroid[1] if centroid else None,
            "level": level,
            "level_label": level_label,
            "severity": severity,
            "title": title,
            "url": str(obj.get("Link") or ""),
            "summary": _strip_html(obj.get("Summary"))[:260],
            "updated": format_hkt(obj.get("Updated") or obj.get("Published")),
            "source": "US State Dept",
        })
    items.sort(key=lambda x: (-x["level"], x["country"]))
    return items


def _extract_cisa_kev(doc: dict | None) -> tuple[list[dict], dict]:
    raw, _ = _call_sample(doc, "cisa_kev")
    meta: dict[str, Any] = {"catalog_total": None, "catalog_version": "", "nvd_total": None}
    items: list[dict] = []
    if isinstance(raw, str):
        cm = re.search(r'"count"\s*:\s*(\d+)', raw)
        vm = re.search(r'"catalogVersion"\s*:\s*"([^"]+)"', raw)
        if cm:
            meta["catalog_total"] = int(cm.group(1))
        if vm:
            meta["catalog_version"] = vm.group(1)
        objects = _parse_complete_json_objects_from_array(raw, "vulnerabilities", limit=60)
    elif isinstance(raw, dict):
        meta["catalog_total"] = raw.get("count")
        meta["catalog_version"] = str(raw.get("catalogVersion") or "")
        objects = [v for v in _unwrap_list(raw.get("vulnerabilities")) if isinstance(v, dict)][:60]
    else:
        objects = []

    for obj in objects:
        cve = str(obj.get("cveID") or "").strip()
        if not cve:
            continue
        ransomware = str(obj.get("knownRansomwareCampaignUse") or "Unknown")
        items.append({
            "cve": cve,
            "vendor": str(obj.get("vendorProject") or ""),
            "product": str(obj.get("product") or ""),
            "name": str(obj.get("vulnerabilityName") or ""),
            "date_added": str(obj.get("dateAdded") or ""),
            "due_date": str(obj.get("dueDate") or ""),
            "ransomware": ransomware,
            "severity": "critical" if ransomware.lower() == "known" else "high",
            "source": "CISA KEV",
        })

    nvd_sample, _ = _call_sample(doc, "nvd_cve")
    if isinstance(nvd_sample, dict) and nvd_sample.get("totalResults") is not None:
        meta["nvd_total"] = nvd_sample.get("totalResults")
    return items, meta


def _extract_service_statuses(doc: dict | None) -> list[dict]:
    if not isinstance(doc, dict):
        return []
    services: list[dict] = []
    for call in doc.get("calls") or []:
        if not isinstance(call, dict) or not call.get("ok"):
            continue
        sample = call.get("sample")
        if not isinstance(sample, dict) or "page" not in sample:
            continue
        page = sample.get("page") if isinstance(sample.get("page"), dict) else {}
        st = sample.get("status") if isinstance(sample.get("status"), dict) else {}
        indicator = str(st.get("indicator") or "none")
        incidents = [
            {
                "name": str(inc.get("name") or ""),
                "status": str(inc.get("status") or ""),
                "updated_hkt": format_hkt(inc.get("updated_at")),
            }
            for inc in _unwrap_list(sample.get("incidents"))[:5]
            if isinstance(inc, dict)
        ]
        comps_raw = sample.get("components")
        comps = _unwrap_list(comps_raw)
        comp_count = comps_raw.get("length", len(comps)) if isinstance(comps_raw, dict) else len(comps)
        degraded = [c.get("name") for c in comps if isinstance(c, dict) and c.get("status") not in {"operational", None}]
        severity = "critical" if indicator in {"major", "critical"} else "elevated" if indicator == "minor" else "normal"
        services.append({
            "name": str(page.get("name") or call.get("label") or "Service"),
            "url": str(page.get("url") or ""),
            "indicator": indicator,
            "description": str(st.get("description") or ""),
            "updated_at": str(page.get("updated_at") or ""),
            "updated_hkt": format_hkt(page.get("updated_at")),
            "component_count": comp_count,
            "degraded_components": degraded[:8],
            "incidents": incidents,
            "severity": severity,
        })
    return services


def _extract_prediction_markets(doc: dict | None) -> dict:
    poly_items: list[dict] = []
    poly_sample, _ = _call_sample(doc, "polymarket_markets")
    for row in _unwrap_list(poly_sample):
        if not isinstance(row, dict):
            continue
        question = str(row.get("question") or "").strip()
        if not question:
            continue
        prices = row.get("outcomePrices")
        if isinstance(prices, str):
            try:
                prices = json.loads(prices)
            except json.JSONDecodeError:
                prices = []
        outcomes = row.get("outcomes")
        if isinstance(outcomes, str):
            try:
                outcomes = json.loads(outcomes)
            except json.JSONDecodeError:
                outcomes = ["Yes", "No"]
        yes_prob = as_float(prices[0]) if isinstance(prices, list) and prices else None
        if yes_prob is None:
            continue
        vol = as_float(row.get("volumeNum") or row.get("volume")) or 0.0
        slug = str(row.get("slug") or "")
        poly_items.append({
            "question": question,
            "yes_pct": round(yes_prob * 100.0, 1),
            "no_pct": round((1.0 - yes_prob) * 100.0, 1),
            "primary_label": str(outcomes[0]) if isinstance(outcomes, list) and outcomes else "Yes",
            "volume_usd": round(vol, 0),
            "end_date": str(row.get("endDate") or "")[:10],
            "url": f"https://polymarket.com/event/{slug}" if slug else "",
            "source": "Polymarket",
        })
    poly_items.sort(key=lambda m: m["volume_usd"], reverse=True)

    meta_items: list[dict] = []
    meta_sample, _ = _call_sample(doc, "metaculus_questions")
    if isinstance(meta_sample, dict):
        for row in _unwrap_list(meta_sample.get("results"))[:40]:
            if not isinstance(row, dict):
                continue
            title = str(row.get("title") or "").strip()
            if not title:
                continue
            qid = row.get("id")
            meta_items.append({
                "question": title,
                "status": str(row.get("status") or ""),
                "forecasts_count": row.get("forecasts_count"),
                "url": f"https://www.metaculus.com/questions/{qid}/" if qid else "",
                "source": "Metaculus",
            })

    contested_all = [m for m in poly_items if 15.0 <= m["yes_pct"] <= 85.0]
    return {
        "polymarket": poly_items[:35],
        "contested": contested_all[:25],
        "filtered_out_count": max(0, len(poly_items) - len(contested_all)),
        "metaculus": meta_items[:25],
    }


def _extract_markets(
    crypto_doc: dict | None,
    hl_doc: dict | None,
    yield_doc: dict | None,
    rates_doc: dict | None,
    debt_doc: dict | None,
    bis_policy_doc: dict | None,
    bis_fx_doc: dict | None,
) -> dict:
    # CoinPaprika BTC
    btc: dict[str, Any] | None = None
    cp_sample, _ = _call_sample(crypto_doc, "coinpaprika_btc")
    if isinstance(cp_sample, dict):
        usd = (cp_sample.get("quotes") or {}).get("USD") or {}
        if isinstance(usd, dict) and as_float(usd.get("price")) is not None:
            btc = {
                "symbol": str(cp_sample.get("symbol") or "BTC"),
                "name": str(cp_sample.get("name") or "Bitcoin"),
                "price": round(float(usd["price"]), 2),
                "change_24h": round(float(as_float(usd.get("percent_change_24h")) or 0.0), 2),
                "change_7d": round(float(as_float(usd.get("percent_change_7d")) or 0.0), 2),
                "change_30d": round(float(as_float(usd.get("percent_change_30d")) or 0.0), 2),
                "volume_24h": round(float(as_float(usd.get("volume_24h")) or 0.0), 0),
                "market_cap": round(float(as_float(usd.get("market_cap")) or 0.0), 0),
                "ath_price": round(float(as_float(usd.get("ath_price")) or 0.0), 2),
                "source": "CoinPaprika",
            }

    # Hyperliquid perpetual mids
    perps: list[dict] = []
    hl_sample, _ = _call_sample(hl_doc, "hyperliquid_all_mids")
    if isinstance(hl_sample, dict):
        for sym, label, asset_class in _FEATURED_PERPS:
            val = as_float(hl_sample.get(sym))
            if val is not None:
                perps.append({
                    "symbol": sym,
                    "name": label,
                    "asset_class": asset_class,
                    "price": round(val, 4 if val < 10 else 2),
                    "source": "Hyperliquid",
                })

    # US Treasury Par Yield Curve XML
    yield_curve: dict[str, Any] = {"date": "", "points": [], "spread_10y_2y": None, "source": "US Treasury"}
    xml_raw, _ = _call_sample(yield_doc, "treasury_par_yield_xml")
    if isinstance(xml_raw, str):
        blocks = re.findall(r"<m:properties>.*?</m:properties>", xml_raw, re.S)
        if blocks:
            last = blocks[-1]
            dm = re.search(r"<d:NEW_DATE[^>]*>([^<]+)</d:NEW_DATE>", last)
            yield_curve["date"] = dm.group(1)[:10] if dm else ""
            tenors = [
                ("1M", "BC_1MONTH"),
                ("3M", "BC_3MONTH"),
                ("6M", "BC_6MONTH"),
                ("1Y", "BC_1YEAR"),
                ("2Y", "BC_2YEAR"),
                ("3Y", "BC_3YEAR"),
                ("5Y", "BC_5YEAR"),
                ("7Y", "BC_7YEAR"),
                ("10Y", "BC_10YEAR"),
                ("20Y", "BC_20YEAR"),
                ("30Y", "BC_30YEAR"),
            ]
            by_tenor: dict[str, float] = {}
            for label, tag in tenors:
                tm = re.search(rf"<d:{tag}[^>]*>([^<]+)</d:{tag}>", last)
                val = as_float(tm.group(1)) if tm else None
                if val is not None:
                    by_tenor[label] = round(val, 2)
                    yield_curve["points"].append({"tenor": label, "rate": round(val, 2)})
            if "10Y" in by_tenor and "2Y" in by_tenor:
                yield_curve["spread_10y_2y"] = round(by_tenor["10Y"] - by_tenor["2Y"], 2)

    # NY Fed Reference Rates
    ref_rates: list[dict] = []
    rf_sample, _ = _call_sample(rates_doc, "nyfed_reference_rates")
    if isinstance(rf_sample, dict):
        for row in _unwrap_list(rf_sample.get("refRates")):
            if not isinstance(row, dict):
                continue
            rate = as_float(row.get("percentRate"))
            avg30 = as_float(row.get("average30day"))
            ref_rates.append({
                "type": str(row.get("type") or ""),
                "effective_date": str(row.get("effectiveDate") or ""),
                "rate": round(rate, 2) if rate is not None else round(avg30, 2) if avg30 is not None else None,
                "volume_billions": as_float(row.get("volumeInBillions")),
                "source": "NY Fed",
            })

    # US National Debt
    debt: dict[str, Any] | None = None
    debt_sample, _ = _call_sample(debt_doc, "treasury_debt_to_penny")
    if isinstance(debt_sample, dict):
        rows = _unwrap_list(debt_sample.get("data"))
        if rows and isinstance(rows[0], dict):
            latest = rows[0]
            total = as_float(latest.get("tot_pub_debt_out_amt"))
            public = as_float(latest.get("debt_held_public_amt"))
            intra = as_float(latest.get("intragov_hold_amt"))
            if total is not None:
                debt = {
                    "record_date": str(latest.get("record_date") or ""),
                    "total_usd": round(total, 2),
                    "total_trillions": round(total / 1e12, 3),
                    "public_trillions": round(public / 1e12, 3) if public is not None else None,
                    "intragov_trillions": round(intra / 1e12, 3) if intra is not None else None,
                    "source": "US Treasury Fiscal Data",
                }

    # BIS Policy & Effective Exchange Rate (latest CSV row)
    bis: list[dict] = []
    for doc, label_name in ((bis_policy_doc, "US Policy Rate (BIS)"), (bis_fx_doc, "US Effective FX Index (BIS)")):
        sample, _ = _call_sample(doc)
        if isinstance(sample, dict) and isinstance(sample.get("lines"), list) and len(sample["lines"]) >= 2:
            reader = csv.DictReader(io.StringIO("\n".join(str(ln) for ln in sample["lines"])))
            rows = list(reader)
            if rows:
                last = rows[-1]
                val = as_float(last.get("OBS_VALUE"))
                if val is not None:
                    bis.append({
                        "label": label_name,
                        "period": str(last.get("TIME_PERIOD") or ""),
                        "value": round(val, 2),
                        "source": "BIS",
                    })

    return {
        "btc": btc,
        "perps": perps,
        "yield_curve": yield_curve,
        "ref_rates": ref_rates,
        "national_debt": debt,
        "bis": bis,
    }


def _extract_macro_food_prices(fao_doc: dict | None, bigmac_doc: dict | None, disp_doc: dict | None) -> dict:
    # FAO Food Price Index
    fao_series: list[dict] = []
    fao_sample, _ = _call_sample(fao_doc, "fao_ffpi_csv")
    if isinstance(fao_sample, dict):
        for line in _unwrap_list(fao_sample.get("lines")):
            if not isinstance(line, str):
                continue
            parts = line.split(",")
            if len(parts) >= 7 and re.match(r"^\d{4}-\d{2}$", parts[0].strip()):
                val = as_float(parts[1])
                if val is not None:
                    fao_series.append({
                        "month": parts[0].strip(),
                        "food": round(val, 1),
                        "meat": as_float(parts[2]),
                        "dairy": as_float(parts[3]),
                        "cereals": as_float(parts[4]),
                        "oils": as_float(parts[5]),
                        "sugar": as_float(parts[6]),
                    })

    # Big Mac Index (latest snapshot date)
    bigmac: list[dict] = []
    bm_sample, _ = _call_sample(bigmac_doc, "big_mac_index")
    if isinstance(bm_sample, dict) and isinstance(bm_sample.get("lines"), list) and len(bm_sample["lines"]) > 1:
        reader = csv.DictReader(io.StringIO("\n".join(str(ln) for ln in bm_sample["lines"])))
        by_country: dict[str, dict] = {}
        for row in reader:
            name = str(row.get("name") or "").strip()
            dt = str(row.get("date") or "")
            usd_raw = as_float(row.get("USD_raw"))
            dollar_price = as_float(row.get("dollar_price"))
            if not name or usd_raw is None or dollar_price is None:
                continue
            prev = by_country.get(name)
            if prev is None or dt > prev["date"]:
                by_country[name] = {
                    "country": name,
                    "iso3": str(row.get("iso_a3") or ""),
                    "currency": str(row.get("currency_code") or ""),
                    "date": dt,
                    "dollar_price": round(dollar_price, 2),
                    "usd_valuation_pct": round(usd_raw * 100.0, 1),
                }
        bigmac = sorted(by_country.values(), key=lambda x: x["usd_valuation_pct"], reverse=True)

    # UNHCR Displacement
    displacement: dict[str, Any] | None = None
    disp_sample, _ = _call_sample(disp_doc, "unhcr_population")
    if isinstance(disp_sample, dict):
        items = _unwrap_list(disp_sample.get("items"))
        if items and isinstance(items[0], dict):
            row = items[0]
            displacement = {
                "year": row.get("year"),
                "refugees": int(as_float(row.get("refugees")) or 0),
                "asylum_seekers": int(as_float(row.get("asylum_seekers")) or 0),
                "idps": int(as_float(row.get("idps")) or 0),
                "source": "UNHCR",
            }

    return {
        "fao_latest": fao_series[-1] if fao_series else None,
        "fao_trend": fao_series[-18:],
        "bigmac_top": bigmac[:8],
        "bigmac_bottom": list(reversed(bigmac[-8:])) if len(bigmac) >= 8 else [],
        "displacement": displacement,
    }


def _extract_gps_jamming(doc: dict | None) -> dict:
    sample, _ = _call_sample(doc, "gpsjam_file")
    series: list[dict] = []
    if isinstance(sample, dict):
        rows = sample.get("lines") if (sample.get("complete") is True or not sample.get("tail")) else sample.get("tail")
        for line in _unwrap_list(rows):
            if not isinstance(line, str) or line.startswith("date"):
                continue
            parts = line.split(",")
            if len(parts) < 3:
                continue
            val = as_float(parts[2])
            if val is None:
                continue
            series.append({
                "date": parts[0].strip(),
                "suspect": parts[1].strip(),
                "bad_hexes": int(val),
            })
    recent = series[-60:]
    latest = recent[-1] if recent else None
    peak = max(recent, key=lambda r: r["bad_hexes"]) if recent else None
    return {
        "total_days": len(series),
        "latest": latest,
        "peak_60d": peak,
        "series": recent,
        "source": "GPSJAM",
    }


def _extract_climate_era5(doc: dict | None) -> dict | None:
    sample, _ = _call_sample(doc, "open_meteo_era5")
    if not isinstance(sample, dict):
        return None
    lat = as_float(sample.get("latitude"))
    lon = as_float(sample.get("longitude"))
    daily = sample.get("daily") if isinstance(sample.get("daily"), dict) else {}
    dates = _unwrap_list(daily.get("time"))
    tmax = _unwrap_list(daily.get("temperature_2m_max"))
    tmin = _unwrap_list(daily.get("temperature_2m_min"))
    precip = _unwrap_list(daily.get("precipitation_sum"))
    if lat is None or lon is None:
        return None
    points = []
    for i in range(min(len(dates), len(tmax))):
        points.append({
            "date": dates[i],
            "tmax": tmax[i],
            "tmin": tmin[i] if i < len(tmin) else None,
            "precip": precip[i] if i < len(precip) else None,
        })
    return {
        "lat": round(lat, 4),
        "lon": round(lon, 4),
        "elevation_m": sample.get("elevation"),
        "days": points[-14:],
        "source": "Open-Meteo ERA5",
    }


def _extract_news(snapshots: dict[str, dict]) -> list[dict]:
    items: list[dict] = []

    # BBC World RSS
    bbc_raw, _ = _call_sample(snapshots.get("ListFeedDigest"), "bbc_world_rss")
    items.extend(_parse_rss_or_atom(bbc_raw, "BBC World", "world", limit=25))

    # USNI Fleet Tracker RSS
    usni_raw, _ = _call_sample(snapshots.get("GetUSNIFleetReport"), "usni_fleet_tracker_rss")
    items.extend(_parse_rss_or_atom(usni_raw, "USNI Fleet Tracker", "defense", limit=18))

    # Carbon Brief RSS
    cb_raw, _ = _call_sample(snapshots.get("ListClimateNews"), "carbon_brief_feed")
    items.extend(_parse_rss_or_atom(cb_raw, "Carbon Brief", "climate", limit=15))

    # Techmeme RSS
    tm_raw, _ = _call_sample(snapshots.get("ListTechEvents"), "techmeme_rss")
    items.extend(_parse_rss_or_atom(tm_raw, "Techmeme", "tech", limit=18))

    # arXiv Papers Atom
    ax_raw, _ = _call_sample(snapshots.get("ListArxivPapers"), "arxiv_query")
    items.extend(_parse_rss_or_atom(ax_raw, "arXiv", "tech", limit=10))

    # SEC 8-K Atom
    sec_raw, _ = _call_sample(snapshots.get("ListMaterialEvents"), "sec_8k_current")
    items.extend(_parse_rss_or_atom(sec_raw, "SEC EDGAR 8-K", "markets", limit=16))

    # GDELT Economy articles
    gdelt_sample, _ = _call_sample(snapshots.get("ListNewsPool"), "gdelt_economy")
    if isinstance(gdelt_sample, dict):
        for art in _unwrap_list(gdelt_sample.get("articles"))[:25]:
            if not isinstance(art, dict) or not usable(art.get("title")):
                continue
            raw_dt = str(art.get("seendate") or "")
            iso_dt = ""
            if re.match(r"^\d{8}T\d{6}Z$", raw_dt):
                iso_dt = f"{raw_dt[0:4]}-{raw_dt[4:6]}-{raw_dt[6:8]}T{raw_dt[9:11]}:{raw_dt[11:13]}:{raw_dt[13:15]}Z"
            items.append({
                "title": str(art["title"]).strip(),
                "url": str(art.get("url") or "") if usable(art.get("url")) else "",
                "source": str(art.get("domain") or "GDELT DOC 2.0"),
                "category": "economy",
                "country": str(art.get("sourcecountry") or ""),
                "published_at": iso_dt or raw_dt,
                "published_hkt": format_hkt(iso_dt) if iso_dt else raw_dt,
                "summary": str(art.get("sourcecountry") or ""),
            })

    # Deduplicate by normalized title
    seen: set[str] = set()
    deduped: list[dict] = []
    for item in items:
        key = item["title"].strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


def _extract_china_intel(products: dict[str, dict]) -> dict:
    corridors: list[dict] = []
    signals: dict[str, Any] = {}
    nowcast: dict[str, Any] = {}

    c_doc = products.get("GetChinaCorridorControlTowers")
    if isinstance(c_doc, dict):
        res = c_doc.get("result") or {}
        if isinstance(res.get("payloadJson"), str):
            try:
                parsed = json.loads(res["payloadJson"])
                corridors = parsed.get("corridors") or []
            except json.JSONDecodeError:
                pass

    s_doc = products.get("GetChinaDecisionSignals")
    if isinstance(s_doc, dict):
        res = s_doc.get("result") or {}
        if isinstance(res.get("payloadJson"), str):
            try:
                signals = json.loads(res["payloadJson"])
            except json.JSONDecodeError:
                pass

    n_doc = products.get("GetChinaActivityNowcast")
    if isinstance(n_doc, dict):
        nowcast = {
            "status": n_doc.get("report_status") or n_doc.get("status") or "",
            "limitation": n_doc.get("limitation") or "",
            "result": n_doc.get("result") or {},
        }

    return {
        "corridors": corridors,
        "signals": signals,
        "nowcast": nowcast,
        "local_analogue": True,
    }


def _extract_ai_and_analogues(products: dict[str, dict]) -> dict:
    status_counts: dict[str, int] = {}
    for doc in products.values():
        if not isinstance(doc, dict):
            continue
        st = str(doc.get("report_status") or doc.get("status") or "unknown")
        status_counts[st] = status_counts.get(st, 0) + 1

    ai_doc = products.get("SummarizeArticle") or {}
    ai_res = ai_doc.get("result") or {}
    ai_configured = ai_res.get("status") not in {"needs_ai_config", None} and bool(ai_res.get("provider"))

    country_history = (products.get("GetCountryHistory") or {}).get("result") or {}
    macro_signals = (products.get("GetMacroSignals") or {}).get("result") or {}
    fear_greed = (products.get("GetFearGreedIndex") or {}).get("result") or {}

    return {
        "total_analogues": len(products),
        "status_counts": status_counts,
        "ai_configured": ai_configured,
        "ai_status": str(ai_res.get("status") or "needs_ai_config"),
        "ai_detail": str(ai_res.get("statusDetail") or "Configure config/ai.example.json or WM_AI_* env vars to enable AI briefs."),
        "country_history": country_history,
        "macro_signals": macro_signals,
        "fear_greed": fear_greed,
    }


def _load_run_documents(studio, run_id: str) -> dict[str, dict]:
    """Load raw JSON bodies from a stored studio run without modifying disk."""
    try:
        manifest = studio.manifest(run_id)
    except KeyError:
        return {}
    if manifest.get("origin") == "reference" and manifest.get("source_dir"):
        run_dir = studio._resolve(manifest["source_dir"])
    else:
        run_dir = studio.runs_dir / run_id / "operations"
    docs: dict[str, dict] = {}
    if not run_dir.is_dir():
        return docs
    for path in sorted(run_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            body = payload.get("body") if isinstance(payload.get("body"), dict) else payload
            docs[path.stem] = body
    return docs


def _safe_float(value) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        num = float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None
    return num if num == num else None


def _extract_air_quality(aq_doc: dict | None, alerts_doc: dict | None) -> list[dict]:
    """Extract geolocated OpenAQ v3 monitoring stations."""
    items: list[dict] = []
    sample, _ = _call_sample(aq_doc, "openaq_locations")
    results = _unwrap_list(sample.get("results") if isinstance(sample, dict) else sample)
    for row in results[:80]:
        if not isinstance(row, dict):
            continue
        coords = row.get("coordinates") or {}
        lat = _safe_float(coords.get("latitude"))
        lon = _safe_float(coords.get("longitude"))
        if lat is None or lon is None:
            continue
        country = row.get("country") or {}
        country_name = country.get("name") or country.get("code") or ""
        provider = (row.get("provider") or {}).get("name") or "OpenAQ"
        sensors = [str(s.get("name") or "") for s in _unwrap_list(row.get("sensors"))[:4] if isinstance(s, dict)]
        items.append({
            "id": str(row.get("id") or ""),
            "title": f"{row.get('name') or 'Station'} ({country_name})" if country_name else str(row.get("name") or "Station"),
            "name": str(row.get("name") or "Station"),
            "country": str(country_name),
            "provider": str(provider),
            "sensors": ", ".join(s for s in sensors if s),
            "lat": round(lat, 4),
            "lon": round(lon, 4),
            "severity": "elevated" if any("pm25" in s.lower() for s in sensors) else "normal",
            "source": "OpenAQ v3",
            "time_hkt": format_hkt((aq_doc or {}).get("retrieved_at")),
        })
    return items


def _extract_fires(firms_doc: dict | None, thermal_doc: dict | None) -> list[dict]:
    """Extract NASA FIRMS thermal/wildfire detections from CSV snapshots."""
    items: list[dict] = []
    seen: set[tuple[float, float, str]] = set()
    for doc in (firms_doc, thermal_doc):
        if not doc:
            continue
        for call in doc.get("calls") or []:
            if not call.get("ok"):
                continue
            sample = call.get("sample")
            lines: list[str] = []
            if isinstance(sample, str):
                lines = [ln.strip() for ln in sample.splitlines() if ln.strip()]
            elif isinstance(sample, dict) and isinstance(sample.get("lines"), list):
                lines = [str(ln).strip() for ln in sample["lines"] if str(ln).strip()]
            if len(lines) < 2 or "latitude" not in lines[0].lower():
                continue
            headers = [h.strip().lower() for h in lines[0].split(",")]
            for ln in lines[1:120]:
                parts = [p.strip() for p in ln.split(",")]
                if len(parts) < len(headers):
                    continue
                row = dict(zip(headers, parts))
                lat = _safe_float(row.get("latitude"))
                lon = _safe_float(row.get("longitude"))
                if lat is None or lon is None:
                    continue
                acq = f"{row.get('acq_date', '')} {row.get('acq_time', '')}".strip()
                key = (round(lat, 3), round(lon, 3), acq)
                if key in seen:
                    continue
                seen.add(key)
                frp = _safe_float(row.get("frp")) or 0.0
                conf = str(row.get("confidence") or "")
                sev = "critical" if frp >= 50 or conf.lower() in {"h", "high"} else "high" if frp >= 15 else "elevated"
                items.append({
                    "title": f"Thermal hotspot ({row.get('instrument') or 'VIIRS'}, FRP {frp:.1f} MW)",
                    "lat": round(lat, 4),
                    "lon": round(lon, 4),
                    "frp": round(frp, 1),
                    "confidence": conf,
                    "satellite": str(row.get("satellite") or ""),
                    "acq": acq,
                    "severity": sev,
                    "source": "NASA FIRMS",
                    "time_hkt": format_hkt(doc.get("retrieved_at")),
                })
    return items


def _extract_radar_outages(outages_doc: dict | None, anomalies_doc: dict | None) -> list[dict]:
    """Extract Cloudflare Radar outage and traffic-anomaly annotations."""
    items: list[dict] = []
    seen: set[str] = set()
    for doc, kind in ((outages_doc, "OUTAGE"), (anomalies_doc, "ANOMALY")):
        if not doc:
            continue
        sample, _ = _call_sample(doc)
        if not isinstance(sample, dict):
            continue
        res = sample.get("result") or {}
        anns = _unwrap_list(res.get("annotations") if isinstance(res, dict) else [])
        for ann in anns[:30]:
            if not isinstance(ann, dict):
                continue
            aid = str(ann.get("id") or "")
            if aid and aid in seen:
                continue
            if aid:
                seen.add(aid)
            entities = [str(e.get("entityName") or e.get("entityValue") or "") for e in _unwrap_list(ann.get("entities")) if isinstance(e, dict)]
            asns = [f"AS{a}" for a in _unwrap_list(ann.get("asns"))[:4]]
            items.append({
                "id": aid,
                "kind": kind,
                "description": str(ann.get("description") or "")[:240],
                "entities": ", ".join(e for e in entities if e)[:100] or ", ".join(asns),
                "start_hkt": format_hkt(ann.get("startDate")),
                "end_hkt": format_hkt(ann.get("endDate")),
                "source": "Cloudflare Radar",
            })
    return items


def _extract_keyed_markets(snapshots: dict[str, dict]) -> dict:
    """Extract CoinGecko token tables and Finnhub equity/index/sector quotes."""
    coingecko: list[dict] = []
    seen_cg: set[str] = set()
    cg_sources = (
        ("ListCryptoQuotes", "coingecko_majors", "Major"),
        ("ListStablecoinMarkets", "coingecko_stable", "Stablecoin"),
        ("ListDefiTokens", "coingecko_defi", "DeFi"),
        ("ListAiTokens", "coingecko_ai", "AI"),
        ("ListOtherTokens", None, "Alt"),
    )
    for op_id, label, category in cg_sources:
        doc = snapshots.get(op_id)
        if not doc:
            continue
        sample, _ = _call_sample(doc, label)
        for row in _unwrap_list(sample)[:10]:
            if not isinstance(row, dict) or not row.get("symbol"):
                continue
            sym = str(row.get("symbol") or "").upper()
            if sym in seen_cg:
                continue
            seen_cg.add(sym)
            coingecko.append({
                "symbol": sym,
                "name": str(row.get("name") or sym),
                "category": category,
                "price": _safe_float(row.get("current_price")),
                "change_24h": _safe_float(row.get("price_change_percentage_24h")),
                "market_cap": _safe_float(row.get("market_cap")),
                "volume_24h": _safe_float(row.get("total_volume")),
                "source": "CoinGecko",
            })

    equities: list[dict] = []
    eq_sources = (
        ("ListMarketQuotes", "Equity"),
        ("GetSectorSummary", "Sector ETF"),
        ("GetCountryStockIndex", "Index ETF"),
    )
    for op_id, kind in eq_sources:
        doc = snapshots.get(op_id)
        if not doc:
            continue
        for call in doc.get("calls") or []:
            if not call.get("ok"):
                continue
            s = call.get("sample")
            if not isinstance(s, dict) or s.get("c") is None:
                continue
            lbl = str(call.get("label") or op_id)
            sym = lbl.split("_")[-1].upper() if "_" in lbl else lbl.upper()
            equities.append({
                "symbol": sym,
                "kind": kind,
                "price": _safe_float(s.get("c")),
                "change": _safe_float(s.get("d")),
                "change_pct": _safe_float(s.get("dp")),
                "high": _safe_float(s.get("h")),
                "low": _safe_float(s.get("l")),
                "source": "Finnhub",
            })
    return {"coingecko": coingecko[:30], "equities": equities[:20]}


def _extract_keyed_macro_energy(snapshots: dict[str, dict]) -> dict:
    """Extract FRED/BLS series, EIA energy prices & storage, US Customs revenue, and Mauna Loa CO2."""
    fred: list[dict] = []
    seen_fred: set[str] = set()
    fred_labels = {
        "fred_GDP": ("US Real/Nominal GDP", "USD Bn"),
        "fred_UNRATE": ("US Unemployment Rate", "%"),
        "fred_CPIAUCSL": ("US CPI-U (All Urban)", "Index"),
        "fred_USPRIV": ("US Total Private Payrolls", "Thousands"),
        "fred_ECIALLCIV": ("US Employment Cost Index", "Index"),
    }
    for op_id in ("GetFredSeries", "GetFredSeriesBatch", "GetUsCpiMonthly", "GetBlsSeries"):
        doc = snapshots.get(op_id)
        if not doc:
            continue
        for call in doc.get("calls") or []:
            if not call.get("ok"):
                continue
            lbl = str(call.get("label") or "")
            if lbl in seen_fred:
                continue
            s = call.get("sample")
            if not isinstance(s, dict):
                continue
            obs = _unwrap_list(s.get("observations"))
            if not obs or not isinstance(obs[0], dict):
                continue
            seen_fred.add(lbl)
            name, unit = fred_labels.get(lbl, (lbl.replace("fred_", ""), ""))
            fred.append({
                "series": lbl.replace("fred_", ""),
                "name": name,
                "date": str(obs[0].get("date") or ""),
                "value": str(obs[0].get("value") or ""),
                "unit": unit,
                "source": "FRED",
            })

    energy: list[dict] = []
    for op_id, fallback_label in (
        ("GetEnergyPrices", "Brent Crude Spot"),
        ("GetCrudeInventories", "US Crude Stocks (ex-SPR)"),
        ("GetNatGasStorage", "US Lower-48 NatGas Storage"),
    ):
        doc = snapshots.get(op_id)
        if not doc:
            continue
        sample, _ = _call_sample(doc)
        if not isinstance(sample, dict):
            continue
        rows = _unwrap_list((sample.get("response") or {}).get("data"))
        if not rows or not isinstance(rows[0], dict):
            continue
        first = rows[0]
        cur_num = _safe_float(first.get("value"))
        prev_row = rows[1] if len(rows) > 1 and isinstance(rows[1], dict) else None
        prev_num = _safe_float(prev_row.get("value")) if prev_row else None
        delta = round(cur_num - prev_num, 2) if (cur_num is not None and prev_num is not None) else None
        delta_pct = round(((cur_num - prev_num) / prev_num) * 100.0, 2) if (cur_num is not None and prev_num not in (None, 0.0)) else None
        energy.append({
            "series": str(first.get("series") or op_id),
            "label": str(first.get("series-description") or fallback_label),
            "period": str(first.get("period") or ""),
            "value": str(first.get("value") or ""),
            "value_num": cur_num,
            "prev_period": str(prev_row.get("period") or "") if prev_row else "",
            "prev_value": str(prev_row.get("value") or "") if prev_row else "",
            "delta": delta,
            "delta_pct": delta_pct,
            "units": str(first.get("units") or ""),
            "source": "EIA v2",
        })
    agsi_doc = snapshots.get("GetEuGasStorage")
    if agsi_doc:
        s, _ = _call_sample(agsi_doc)
        if isinstance(s, dict):
            rows = _unwrap_list(s.get("data"))
            if rows and isinstance(rows[0], dict):
                energy.append({
                    "series": "AGSI_EU",
                    "label": "EU Underground Gas Storage",
                    "period": str(rows[0].get("gasDayStart") or s.get("gas_day") or ""),
                    "value": str(rows[0].get("full") or rows[0].get("gasInStorage") or ""),
                    "units": "% full" if rows[0].get("full") else "TWh",
                    "source": "GIE AGSI+",
                })

    customs = None
    cust_doc = snapshots.get("GetCustomsRevenue")
    if cust_doc:
        s, _ = _call_sample(cust_doc)
        rows = _unwrap_list(s.get("data") if isinstance(s, dict) else None)
        if rows and isinstance(rows[0], dict):
            r0 = rows[0]
            fytd_usd = _safe_float(r0.get("current_fytd_rcpt_outly_amt"))
            prior_fytd_usd = _safe_float(r0.get("prior_fytd_rcpt_outly_amt"))
            fytd_yoy_pct = (
                round(((fytd_usd - prior_fytd_usd) / prior_fytd_usd) * 100.0, 1)
                if (fytd_usd is not None and prior_fytd_usd not in (None, 0.0))
                else None
            )
            customs = {
                "date": str(r0.get("record_date") or ""),
                "label": str(r0.get("classification_desc") or "US Customs Duties"),
                "month_usd": _safe_float(r0.get("current_month_rcpt_outly_amt")),
                "fytd_usd": fytd_usd,
                "prior_fytd_usd": prior_fytd_usd,
                "fytd_yoy_pct": fytd_yoy_pct,
                "source": "US Treasury MTS",
            }

    co2 = None
    co2_doc = snapshots.get("GetCo2Monitoring")
    if co2_doc:
        s, _ = _call_sample(co2_doc)
        lines = s.get("lines") if isinstance(s, dict) else (s.splitlines() if isinstance(s, str) else [])
        data_lines = [str(ln).strip() for ln in (lines or []) if str(ln).strip() and not str(ln).lstrip().startswith("#") and not str(ln).lower().startswith("year")]
        if data_lines:
            parts = [p.strip() for p in data_lines[-1].split(",")]
            if len(parts) >= 4:
                co2 = {
                    "date": f"{parts[0]}-{parts[1].zfill(2)}",
                    "ppm": _safe_float(parts[3]),
                    "source": "NOAA GML Mauna Loa",
                }
    return {"fred": fred, "energy": energy, "customs": customs, "co2": co2}


def _extract_trade_and_sanctions(snapshots: dict[str, dict]) -> dict:
    """Extract WTO tariff indicators, UN Comtrade / WITS bilateral tariffs, and Trade.gov CSL sanctions."""
    wto: list[dict] = []
    seen_wto: set[str] = set()
    for op_id in ("GetTariffTrends", "GetTradeFlows", "GetTradeBarriers", "GetTradeRestrictions"):
        doc = snapshots.get(op_id)
        if not doc:
            continue
        s, _ = _call_sample(doc)
        for row in _unwrap_list(s)[:8]:
            if not isinstance(row, dict) or not row.get("code"):
                continue
            code = str(row["code"])
            if code in seen_wto:
                continue
            seen_wto.add(code)
            wto.append({
                "code": code,
                "name": str(row.get("name") or code),
                "category": str(row.get("categoryLabel") or row.get("categoryCode") or ""),
                "years": f"{row.get('startYear', '')}–{row.get('endYear', '')}".strip("–"),
                "unit": str(row.get("unitLabel") or ""),
                "source": "WTO API",
            })

    flows: list[dict] = []
    com_doc = snapshots.get("ListComtradeFlows")
    if com_doc:
        s, _ = _call_sample(com_doc)
        for row in _unwrap_list(s.get("data") if isinstance(s, dict) else None)[:6]:
            if not isinstance(row, dict):
                continue
            flows.append({
                "label": f"UN Comtrade {row.get('period') or ''} (Reporter {row.get('reporterCode')}, Flow {row.get('flowCode')})",
                "value": _safe_float(row.get("primaryValue") or row.get("cifvalue") or row.get("fobvalue")),
                "unit": "USD",
                "source": "UN Comtrade Plus",
            })
    wits_doc = snapshots.get("GetBilateralTariff")
    if wits_doc:
        s, _ = _call_sample(wits_doc)
        if isinstance(s, dict):
            dsets = _unwrap_list(s.get("dataSets"))
            if dsets and isinstance(dsets[0], dict):
                series = dsets[0].get("series") or {}
                if isinstance(series, dict):
                    for skey, sbody in list(series.items())[:3]:
                        obs = (sbody or {}).get("observations") or {}
                        for okey, oval in list(obs.items())[:1]:
                            if isinstance(oval, list) and oval:
                                flows.append({
                                    "label": f"WITS TRAINS Bilateral Tariff ({skey})",
                                    "value": _safe_float(oval[0]),
                                    "unit": "%",
                                    "source": "World Bank WITS",
                                })

    sanctions = None
    csl_doc = snapshots.get("LookupSanctionEntity")
    if csl_doc:
        s, _ = _call_sample(csl_doc)
        if isinstance(s, dict) and s.get("total") is not None:
            sanctions = {
                "total": int(s.get("total") or 0),
                "sources": [
                    {"name": str(x.get("value") or ""), "count": int(x.get("count") or 0)}
                    for x in _unwrap_list(s.get("sources"))[:8]
                    if isinstance(x, dict)
                ],
                "source": "Trade.gov CSL",
            }
    return {"wto": wto[:15], "flows": flows[:10], "sanctions": sanctions}


def _extract_tech_and_webcams(snapshots: dict[str, dict]) -> dict:
    """Extract GitHub trending repos, WHO outbreak headlines, and Windy live webcams."""
    repos: list[dict] = []
    gh_doc = snapshots.get("ListTrendingRepos")
    if gh_doc:
        s, _ = _call_sample(gh_doc)
        for item in _unwrap_list(s.get("items") if isinstance(s, dict) else None)[:12]:
            if not isinstance(item, dict):
                continue
            repos.append({
                "name": str(item.get("full_name") or item.get("name") or ""),
                "description": str(item.get("description") or "")[:160],
                "stars": int(item.get("stargazers_count") or 0),
                "language": str(item.get("language") or ""),
                "url": str(item.get("html_url") or ""),
                "source": "GitHub",
            })

    who_items: list[dict] = []
    who_doc = snapshots.get("ListDiseaseOutbreaks")
    if who_doc:
        s, _ = _call_sample(who_doc, "who_news_rss")
        raw = "\n".join(s.get("lines") or []) if isinstance(s, dict) and isinstance(s.get("lines"), list) else (s if isinstance(s, str) else "")
        if raw:
            who_items = _parse_rss_or_atom(raw, "WHO News", "health", limit=12)

    webcams: list[dict] = []
    wc_doc = snapshots.get("ListWebcams")
    if wc_doc:
        s, _ = _call_sample(wc_doc)
        for wc in _unwrap_list(s.get("webcams") if isinstance(s, dict) else None)[:12]:
            if not isinstance(wc, dict):
                continue
            webcams.append({
                "id": str(wc.get("webcamId") or ""),
                "title": str(wc.get("title") or "Webcam"),
                "views": int(wc.get("viewCount") or 0),
                "status": str(wc.get("status") or ""),
                "updated_hkt": format_hkt(wc.get("lastUpdatedOn")),
                "source": "Windy Webcams",
            })
    return {"repos": repos, "who": who_items, "webcams": webcams}


_COT_BENCHMARKS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("GOLD", "Metals", ("GOLD - COMMODITY EXCHANGE INC.",)),
    ("SILVER", "Metals", ("SILVER - COMMODITY EXCHANGE INC.", "SILVER - CHICAGO BOARD OF TRADE")),
    ("WTI CRUDE", "Energy", ("WTI-PHYSICAL - NEW YORK MERCANTILE EXCHANGE", "CRUDE OIL, LIGHT SWEET-WTI - ICE FUTURES EUROPE", "CRUDE OIL, LIGHT SWEET")),
    ("COPPER", "Metals", ("COPPER- #1 - COMMODITY EXCHANGE INC.", "COPPER-GRADE #1 - COMMODITY EXCHANGE INC.")),
    ("NAT GAS", "Energy", ("NAT GAS NYME - NEW YORK MERCANTILE EXCHANGE", "HENRY HUB - NEW YORK MERCANTILE EXCHANGE", "NAT GAS ICE LD1 - ICE FUTURES ENERGY DIV")),
    ("S&P 500 E-MINI", "Equities", ("E-MINI S&P 500 - CHICAGO MERCANTILE EXCHANGE", "E-MINI S&P 500 STOCK INDEX")),
    ("UST 10Y NOTE", "Rates", ("UST 10Y NOTE - CHICAGO BOARD OF TRADE", "ULTRA UST 10Y - CHICAGO BOARD OF TRADE")),
    ("EURO FX", "FX", ("EURO FX - CHICAGO MERCANTILE EXCHANGE",)),
    ("JAPANESE YEN", "FX", ("JAPANESE YEN - CHICAGO MERCANTILE EXCHANGE",)),
    ("BITCOIN (CME)", "Crypto", ("BITCOIN - CHICAGO MERCANTILE EXCHANGE",)),
)


def _extract_cot_positioning(cot_doc: dict | None, gold_doc: dict | None) -> dict:
    """Parse CFTC Legacy Futures Commitments of Traders CSV for major global benchmarks."""
    lines: list[str] = []
    for doc in (cot_doc, gold_doc):
        if not doc:
            continue
        sample, _ = _call_sample(doc, "cftc_cot")
        if isinstance(sample, dict) and isinstance(sample.get("lines"), list) and len(sample["lines"]) >= 2:
            lines = [str(ln) for ln in sample["lines"]]
            break
        if isinstance(sample, str) and "market_and_exchange_names" in sample:
            lines = sample.splitlines()
            break
    if len(lines) < 2:
        return {"contracts": [], "latest_report_date": "", "stale_warning": False, "source": "CFTC Socrata COT"}

    # Build lookup by normalized contract name keeping the newest report_date per market.
    by_market: dict[str, dict[str, Any]] = {}
    reader = csv.DictReader(io.StringIO("\n".join(lines)))
    for row in reader:
        if not isinstance(row, dict):
            continue
        mname = (row.get("market_and_exchange_names") or "").strip()
        rdate = (row.get("report_date_as_yyyy_mm_dd") or "").strip()[:10]
        if not mname or len(rdate) < 10:
            continue
        oi = _safe_float(row.get("open_interest_all"))
        nc_long = _safe_float(row.get("noncomm_positions_long_all"))
        nc_short = _safe_float(row.get("noncomm_positions_short_all"))
        c_long = _safe_float(row.get("comm_positions_long_all"))
        c_short = _safe_float(row.get("comm_positions_short_all"))
        if oi is None or nc_long is None or nc_short is None:
            continue
        key = mname.upper()
        prev = by_market.get(key)
        if prev is None or rdate > prev["report_date"]:
            spec_net = int(round(nc_long - nc_short))
            comm_net = int(round((c_long or 0.0) - (c_short or 0.0)))
            spec_pct = round((spec_net / oi) * 100.0, 1) if oi > 0 else 0.0
            by_market[key] = {
                "market": mname,
                "report_date": rdate,
                "open_interest": int(round(oi)),
                "noncomm_long": int(round(nc_long)),
                "noncomm_short": int(round(nc_short)),
                "spec_net": spec_net,
                "spec_net_pct_oi": spec_pct,
                "comm_net": comm_net,
            }

    contracts: list[dict] = []
    for label, asset_class, patterns in _COT_BENCHMARKS:
        chosen = None
        for pat in patterns:
            pat_u = pat.upper()
            if pat_u in by_market:
                chosen = by_market[pat_u]
                break
            for mk, entry in by_market.items():
                if pat_u in mk:
                    if chosen is None or entry["report_date"] > chosen["report_date"]:
                        chosen = entry
            if chosen is not None:
                break
        if chosen is not None:
            contracts.append({
                "label": label,
                "asset_class": asset_class,
                **chosen,
            })

    latest_date = max((c["report_date"] for c in contracts), default="")
    return {
        "contracts": contracts,
        "latest_report_date": latest_date,
        "stale_warning": bool(latest_date and latest_date < "2026-01-01"),
        "source": "CFTC Socrata COT",
    }


def _extract_ddos_targets(ddos_doc: dict | None) -> list[dict]:
    """Extract Cloudflare Radar L3 DDoS top target countries."""
    if not ddos_doc:
        return []
    sample, _ = _call_sample(ddos_doc, "radar_l3")
    if not isinstance(sample, dict):
        return []
    res = sample.get("result") if isinstance(sample.get("result"), dict) else {}
    top = _unwrap_list(res.get("top_0"))
    items: list[dict] = []
    for row in top[:12]:
        if not isinstance(row, dict):
            continue
        pct = _safe_float(row.get("value"))
        if pct is None:
            continue
        items.append({
            "rank": int(row.get("rank") or len(items) + 1),
            "alpha2": str(row.get("targetCountryAlpha2") or "").upper(),
            "country": str(row.get("targetCountryName") or ""),
            "share_pct": round(pct, 2),
            "source": "Cloudflare Radar (7d L3)",
        })
    items.sort(key=lambda x: (-x["share_pct"], x["rank"]))
    return items


def _extract_radar_summary_pairs(sample: Any, source_label: str) -> list[dict]:
    """Parse Cloudflare Radar summary_0 key->percentage dictionaries into sorted rows."""
    if not isinstance(sample, dict):
        return []
    res = sample.get("result") if isinstance(sample.get("result"), dict) else {}
    mapping = res.get("summary_0")
    if not isinstance(mapping, dict):
        for k, v in res.items():
            if k != "meta" and isinstance(v, dict):
                mapping = v
                break
    if not isinstance(mapping, dict):
        return []
    rows: list[dict] = []
    for k, v in mapping.items():
        pct = _safe_float(v)
        if pct is None:
            continue
        pretty = str(k).replace("_", " ").strip()
        if pretty.lower() in {"udp", "tcp", "icmp", "gre", "esp", "dns", "ntp", "ssdp", "cldap", "syn", "ack", "rst"}:
            pretty = pretty.upper()
        elif pretty.islower():
            pretty = pretty.title()
        rows.append({
            "key": str(k),
            "label": pretty,
            "share_pct": round(pct, 2),
            "source": source_label,
        })
    rows.sort(key=lambda r: -r["share_pct"])
    return rows


def _extract_ddos_details(ddos_doc: dict | None) -> dict:
    """Extract Cloudflare Radar L3 targets, L7 HTTP targets, and L3 protocol/vector summaries."""
    l3_targets = _extract_ddos_targets(ddos_doc)
    l7_targets: list[dict] = []
    l3_protocols: list[dict] = []
    l3_vectors: list[dict] = []
    if ddos_doc:
        s7, _ = _call_sample(ddos_doc, "radar_l7_target")
        if isinstance(s7, dict):
            res7 = s7.get("result") if isinstance(s7.get("result"), dict) else {}
            top7 = _unwrap_list(res7.get("top_0"))
            for row in top7[:12]:
                if not isinstance(row, dict):
                    continue
                pct = _safe_float(row.get("value"))
                if pct is None:
                    continue
                l7_targets.append({
                    "rank": int(row.get("rank") or len(l7_targets) + 1),
                    "alpha2": str(row.get("targetCountryAlpha2") or "").upper(),
                    "country": str(row.get("targetCountryName") or ""),
                    "share_pct": round(pct, 2),
                    "source": "Cloudflare Radar (7d L7 HTTP)",
                })
            l7_targets.sort(key=lambda x: (-x["share_pct"], x["rank"]))
        sp, _ = _call_sample(ddos_doc, "radar_l3_protocol")
        l3_protocols = _extract_radar_summary_pairs(sp, "Cloudflare Radar (7d L3 Protocol)")
        sv, _ = _call_sample(ddos_doc, "radar_l3_vector")
        l3_vectors = _extract_radar_summary_pairs(sv, "Cloudflare Radar (7d L3 Vector)")[:10]
    return {
        "l3_targets": l3_targets,
        "l7_targets": l7_targets,
        "l3_protocols": l3_protocols,
        "l3_vectors": l3_vectors,
    }


def _safe_public_url(value: Any) -> str:
    url = str(value or "").strip()
    if not url:
        return ""
    low = url.lower()
    if ".onion" in low or not (low.startswith("https://") or low.startswith("http://")):
        return ""
    return url


def _extract_hacking_intel(cyber_doc: dict | None, corporate: dict | None = None) -> dict:
    """Extract ransomware victims, Feodo botnet C2s, HKCERT alerts, breach news, and SEC 8-K Item 1.05."""
    ransomware: list[dict] = []
    group_counts: dict[str, int] = {}
    if cyber_doc:
        rv_raw, _ = _call_sample(cyber_doc, "ransomware_live")
        if isinstance(rv_raw, list):
            rv_objs = [x for x in rv_raw if isinstance(x, dict)]
        elif isinstance(rv_raw, str):
            rv_objs = _parse_complete_json_objects_from_array(rv_raw, None, limit=100)
        else:
            rv_objs = []
        for row in rv_objs:
            victim = str(row.get("victim") or row.get("post_title") or "").strip()
            group = str(row.get("group") or row.get("group_name") or "").strip()
            if not victim:
                continue
            if group:
                group_counts[group] = group_counts.get(group, 0) + 1
            country = str(row.get("country") or "").strip().upper()
            discovered = str(row.get("discovered") or row.get("attackdate") or "")
            ransomware.append({
                "victim": victim,
                "group": group or "Unknown",
                "country": country,
                "sector": str(row.get("activity") or "").strip(),
                "data_size": str(row.get("data_size") or "").strip(),
                "attack_date": str(row.get("attackdate") or "")[:10],
                "discovered_hkt": format_hkt(discovered) if discovered else "",
                "url": _safe_public_url(row.get("url")),
                "source": "ransomware.live",
            })

    top_groups = [
        {"group": g, "count": c}
        for g, c in sorted(group_counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))[:6]
    ]

    botnet_c2: list[dict] = []
    if cyber_doc:
        fc_raw, _ = _call_sample(cyber_doc, "abusech_feodo_c2")
        if isinstance(fc_raw, list):
            fc_objs = [x for x in fc_raw if isinstance(x, dict)]
        elif isinstance(fc_raw, str):
            fc_objs = _parse_complete_json_objects_from_array(fc_raw, None, limit=60)
        else:
            fc_objs = []
        for row in fc_objs:
            ip = str(row.get("ip_address") or "").strip()
            if not ip:
                continue
            status = str(row.get("status") or "unknown").lower()
            botnet_c2.append({
                "ip": ip,
                "port": row.get("port"),
                "malware": str(row.get("malware") or "Unknown"),
                "status": status,
                "country": str(row.get("country") or "").upper(),
                "as_name": str(row.get("as_name") or ""),
                "last_online": str(row.get("last_online") or ""),
                "severity": "critical" if status == "online" else "elevated",
                "source": "abuse.ch Feodo",
            })
        botnet_c2.sort(key=lambda r: (r["status"] != "online", r["last_online"] or ""), reverse=False)
        botnet_c2.sort(key=lambda r: 0 if r["status"] == "online" else 1)

    hkcert: list[dict] = []
    hk_notices: list[dict] = []
    breach_news: list[dict] = []
    if cyber_doc:
        hk_raw, _ = _call_sample(cyber_doc, "hkcert_alerts_rss")
        hkcert = _parse_rss_or_atom(hk_raw, "HKCERT", "cyber", limit=18)

        hk_cyber_re = re.compile(
            r"\b(cyber|cybersecurity|data breach|data leak|ransomware|phish|phishing|scam|fraudulent|bogus|hack|hacking|malware|ddos|pcpd|privacy commissioner)\b",
            re.I,
        )
        hksar_raw, _ = _call_sample(cyber_doc, "hksar_gov_press_rss")
        for item in _parse_rss_or_atom(hksar_raw, "HKSAR Gov", "cyber", limit=50):
            if hk_cyber_re.search(f"{item.get('title', '')} {item.get('summary', '')}"):
                item["agency"] = "HK Gov"
                hk_notices.append(item)

        hkma_raw, _ = _call_sample(cyber_doc, "hkma_press_rss")
        for item in _parse_rss_or_atom(hkma_raw, "HKMA", "cyber", limit=40):
            if hk_cyber_re.search(f"{item.get('title', '')} {item.get('summary', '')}"):
                item["agency"] = "HKMA"
                hk_notices.append(item)

        hkcert_news_raw, _ = _call_sample(cyber_doc, "hkcert_news_rss")
        for item in _parse_rss_or_atom(hkcert_news_raw, "HKCERT News", "cyber", limit=12):
            item["agency"] = "HKCERT"
            hk_notices.append(item)

        # Deduplicate HK notices and sort newest-first
        seen_hk: set[str] = set()
        dedup_hk: list[dict] = []
        for item in hk_notices:
            key = item["title"].strip().lower()
            if not key or key in seen_hk:
                continue
            seen_hk.add(key)
            dedup_hk.append(item)
        dedup_hk.sort(key=lambda it: _parse_pub_timestamp(it.get("published_at")), reverse=True)
        hk_notices = dedup_hk

        promo_re = re.compile(r"^\s*\[(virtual event|webinar|sponsored|partner)\b", re.I)
        for label, src_name in (
            ("bleepingcomputer_rss", "BleepingComputer"),
            ("thehackernews_rss", "The Hacker News"),
            ("darkreading_rss", "Dark Reading"),
            ("therecord_rss", "The Record"),
        ):
            raw_feed, _ = _call_sample(cyber_doc, label)
            for item in _parse_rss_or_atom(raw_feed, src_name, "cyber", limit=15):
                if promo_re.search(item.get("title", "")):
                    continue
                breach_news.append(item)

    # Deduplicate breach news by normalized title and sort newest-first so sources interleave
    seen_titles: set[str] = set()
    dedup_news: list[dict] = []
    for item in breach_news:
        key = item["title"].strip().lower()
        if not key or key in seen_titles:
            continue
        seen_titles.add(key)
        dedup_news.append(item)
    dedup_news.sort(key=lambda item: _parse_pub_timestamp(item.get("published_at")), reverse=True)

    sec_cyber_8k = [
        f for f in ((corporate or {}).get("filings_8k") or [])
        if "1.05" in (f.get("item_codes") or [])
    ]

    return {
        "ransomware": ransomware[:40],
        "ransomware_total": len(ransomware),
        "top_groups": top_groups,
        "botnet_c2": botnet_c2[:30],
        "botnet_online": sum(1 for c in botnet_c2 if c["status"] == "online"),
        "hkcert": hkcert,
        "hk_notices": hk_notices[:20],
        "breach_news": dedup_news[:40],
        "sec_cyber_8k": sec_cyber_8k,
    }


def _extract_ember_energy(ember_doc: dict | None) -> dict | None:
    """Extract multi-year US electricity generation mix from Ember Energy."""
    if not ember_doc:
        return None
    sample, _ = _call_sample(ember_doc, "ember_generation")
    rows = _unwrap_list(sample.get("data") if isinstance(sample, dict) else None)
    if not rows:
        return None
    entity = ""
    by_year: dict[str, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        yr = str(row.get("date") or "").strip()
        ser = str(row.get("series") or "").strip()
        if not yr or not ser:
            continue
        if not entity and row.get("entity"):
            entity = str(row["entity"])
        bucket = by_year.setdefault(yr, {"year": yr})
        twh = _safe_float(row.get("generation_twh"))
        pct = _safe_float(row.get("share_of_generation_pct"))
        low = ser.lower()
        if low == "demand":
            bucket["demand_twh"] = round(twh, 1) if twh is not None else None
        elif low == "total generation":
            bucket["total_twh"] = round(twh, 1) if twh is not None else None
        elif low == "clean":
            bucket["clean_twh"] = round(twh, 1) if twh is not None else None
            bucket["clean_pct"] = round(pct, 2) if pct is not None else None
        elif low == "fossil":
            bucket["fossil_twh"] = round(twh, 1) if twh is not None else None
            bucket["fossil_pct"] = round(pct, 2) if pct is not None else None
        elif low == "wind and solar":
            bucket["wind_solar_twh"] = round(twh, 1) if twh is not None else None
            bucket["wind_solar_pct"] = round(pct, 2) if pct is not None else None
        elif low == "renewables":
            bucket["renewables_twh"] = round(twh, 1) if twh is not None else None
            bucket["renewables_pct"] = round(pct, 2) if pct is not None else None
    years = [by_year[y] for y in sorted(by_year.keys())]
    if not years:
        return None
    demand_growth_pct = None
    if len(years) >= 2 and years[0].get("demand_twh") and years[-1].get("demand_twh"):
        d0, d1 = years[0]["demand_twh"], years[-1]["demand_twh"]
        if d0 > 0:
            demand_growth_pct = round(((d1 - d0) / d0) * 100.0, 2)
    return {
        "entity": entity or "United States",
        "years": years,
        "latest": years[-1],
        "demand_growth_pct": demand_growth_pct,
        "source": "Ember Energy API",
    }


def _extract_arctic_ice(ice_doc: dict | None) -> dict | None:
    """Compute NSIDC Arctic Sea Ice latest extent vs 1981-2010 daily climatology anomaly."""
    if not ice_doc:
        return None
    daily_sample, _ = _call_sample(ice_doc, "nsidc_arctic_extent_daily")
    clim_sample, _ = _call_sample(ice_doc, "nsidc_arctic_climatology")

    daily_lines: list[str] = []
    if isinstance(daily_sample, dict) and isinstance(daily_sample.get("lines"), list):
        daily_lines = [str(ln) for ln in daily_sample["lines"]]
    elif isinstance(daily_sample, str):
        daily_lines = daily_sample.splitlines()

    daily_points: list[dict] = []
    for ln in daily_lines:
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        yr, mo, dy = int(parts[0]), int(parts[1]), int(parts[2])
        ext = _safe_float(parts[3])
        if ext is None:
            continue
        daily_points.append({
            "year": yr,
            "month": mo,
            "day": dy,
            "date": f"{yr:04d}-{mo:02d}-{dy:02d}",
            "extent": round(ext, 3),
        })
    if not daily_points:
        return None

    latest = daily_points[-1]
    try:
        doy = date(latest["year"], latest["month"], latest["day"]).timetuple().tm_yday
    except ValueError:
        doy = 1

    clim_lines: list[str] = []
    if isinstance(clim_sample, str):
        clim_lines = clim_sample.splitlines()
    elif isinstance(clim_sample, dict) and isinstance(clim_sample.get("lines"), list):
        clim_lines = [str(ln) for ln in clim_sample["lines"]]

    baseline = None
    for ln in clim_lines:
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) >= 4 and parts[0].isdigit() and int(parts[0]) == doy:
            baseline = {
                "avg": _safe_float(parts[1]),
                "std": _safe_float(parts[2]),
                "p10": _safe_float(parts[3]),
                "p50": _safe_float(parts[5]) if len(parts) >= 6 else None,
            }
            break

    avg = baseline["avg"] if baseline else None
    std = baseline["std"] if baseline else None
    p10 = baseline["p10"] if baseline else None
    anomaly = round(latest["extent"] - avg, 3) if avg is not None else None
    sigma = round((latest["extent"] - avg) / std, 2) if (avg is not None and std not in (None, 0.0)) else None
    below_10th = bool(p10 is not None and latest["extent"] < p10)

    return {
        "date": latest["date"],
        "doy": doy,
        "extent_m_km2": latest["extent"],
        "baseline_m_km2": round(avg, 3) if avg is not None else None,
        "p10_m_km2": round(p10, 3) if p10 is not None else None,
        "anomaly_m_km2": anomaly,
        "sigma": sigma,
        "below_10th": below_10th,
        "trend": [{"date": p["date"][5:], "extent": p["extent"]} for p in daily_points[-30:]],
        "source": "NSIDC Sea Ice Index (1981–2010 baseline)",
    }


_HIGH_IMPACT_8K_ITEMS = {"1.01", "1.02", "1.03", "1.05", "2.01", "2.02", "2.06", "4.02", "5.01", "5.02"}


def _parse_sec_atom_entries(raw_xml: str) -> list[dict]:
    """Parse SEC EDGAR Atom feed entries cleanly even when truncated."""
    if not isinstance(raw_xml, str) or "<entry" not in raw_xml:
        return []
    entries: list[dict] = []
    for block in re.findall(r"<entry[^>]*>(.*?)</entry>", raw_xml, re.S):
        tm = re.search(r"<title[^>]*>(.*?)</title>", block, re.S)
        lm = re.search(r'<link[^>]+href="([^"]+)"', block)
        sm = re.search(r"<summary[^>]*>(.*?)</summary>", block, re.S)
        um = re.search(r"<updated[^>]*>(.*?)</updated>", block, re.S)
        title = _html.unescape(tm.group(1)).strip() if tm else ""
        if not title:
            continue
        summary_raw = _html.unescape(sm.group(1)) if sm else ""
        summary_clean = re.sub(r"<[^>]+>", " ", summary_raw)
        summary_clean = re.sub(r"\s+", " ", summary_clean).strip()
        acc_m = re.search(r"AccNo:\s*([0-9-]+)", summary_clean)
        filed_m = re.search(r"Filed:\s*(\d{4}-\d{2}-\d{2})", summary_clean)
        updated_raw = um.group(1).strip() if um else ""
        entries.append({
            "title": title,
            "url": _html.unescape(lm.group(1)).strip() if lm else "",
            "summary": summary_clean,
            "accession": acc_m.group(1) if acc_m else "",
            "filed": filed_m.group(1) if filed_m else updated_raw[:10],
            "updated_at": updated_raw,
            "updated_hkt": format_hkt(updated_raw) if updated_raw else "",
        })
    return entries


def _extract_corporate_radar(
    earn_doc: dict | None,
    ins_doc: dict | None,
    mat_doc: dict | None,
    sig_doc: dict | None,
) -> dict:
    """Extract Finnhub upcoming earnings, SEC Form 4 insider pairs, and SEC 8-K material events."""
    earnings: list[dict] = []
    if earn_doc:
        sample, _ = _call_sample(earn_doc, "finnhub_earnings")
        rows = _unwrap_list(sample.get("earningsCalendar") if isinstance(sample, dict) else sample)
        for row in rows:
            if not isinstance(row, dict) or not row.get("symbol"):
                continue
            rev_est = _safe_float(row.get("revenueEstimate"))
            eps_est = _safe_float(row.get("epsEstimate"))
            earnings.append({
                "symbol": str(row.get("symbol") or "").upper(),
                "date": str(row.get("date") or ""),
                "hour": str(row.get("hour") or "").upper(),
                "quarter": row.get("quarter"),
                "year": row.get("year"),
                "eps_est": round(eps_est, 2) if eps_est is not None else None,
                "eps_act": _safe_float(row.get("epsActual")),
                "rev_est": rev_est,
                "rev_act": _safe_float(row.get("revenueActual")),
                "has_est": rev_est is not None or eps_est is not None,
                "source": "Finnhub",
            })
        earnings.sort(key=lambda e: (not e["has_est"], -(e["rev_est"] or 0.0), e["date"], e["symbol"]))

    # Pair SEC Form 4 (Reporting) + (Issuer) entries sharing an Accession Number
    insiders: list[dict] = []
    if ins_doc:
        raw_ins, _ = _call_sample(ins_doc, "sec_form4_current")
        if isinstance(raw_ins, str):
            by_acc: dict[str, dict[str, Any]] = {}
            order: list[str] = []
            for ent in _parse_sec_atom_entries(raw_ins):
                acc = ent["accession"] or ent["title"]
                if acc not in by_acc:
                    by_acc[acc] = {
                        "accession": ent["accession"],
                        "reporter": "",
                        "issuer": "",
                        "filed": ent["filed"],
                        "updated_hkt": ent["updated_hkt"],
                        "url": ent["url"],
                        "source": "SEC EDGAR Form 4",
                    }
                    order.append(acc)
                rec = by_acc[acc]
                cleaned = re.sub(r"^4(?:/A)?\s*-\s*", "", ent["title"]).strip()
                cleaned_no_cik = re.sub(r"\s*\(\d{10}\)\s*\((Reporting|Issuer)\)\s*$", "", cleaned).strip()
                if "(Issuer)" in ent["title"]:
                    rec["issuer"] = cleaned_no_cik
                elif "(Reporting)" in ent["title"]:
                    rec["reporter"] = cleaned_no_cik
                elif not rec["reporter"]:
                    rec["reporter"] = cleaned_no_cik
            for acc in order:
                rec = by_acc[acc]
                if rec["reporter"] or rec["issuer"]:
                    insiders.append(rec)

    filings_8k: list[dict] = []
    for doc in (mat_doc, sig_doc):
        if not doc:
            continue
        raw_8k, _ = _call_sample(doc, "sec_8k_current")
        if isinstance(raw_8k, str):
            seen_acc: set[str] = set()
            for ent in _parse_sec_atom_entries(raw_8k):
                acc = ent["accession"] or ent["title"]
                if acc in seen_acc:
                    continue
                seen_acc.add(acc)
                company = re.sub(r"^8-K(?:/A)?\s*-\s*", "", ent["title"]).strip()
                company = re.sub(r"\s*\(\d{10}\)\s*\([^)]+\)\s*$", "", company).strip()
                item_matches = re.findall(r"Item\s+(\d+\.\d+):\s*([^|]+?)(?=\s*Item\s+\d+\.\d+:|$)", ent["summary"])
                codes = [m[0] for m in item_matches]
                descs = [f"Item {m[0]}: {m[1].strip()}" for m in item_matches]
                high_impact = any(c in _HIGH_IMPACT_8K_ITEMS for c in codes)
                filings_8k.append({
                    "company": company,
                    "accession": ent["accession"],
                    "filed": ent["filed"],
                    "updated_hkt": ent["updated_hkt"],
                    "item_codes": codes[:5],
                    "items": descs[:4],
                    "high_impact": high_impact,
                    "url": ent["url"],
                    "source": "SEC EDGAR 8-K",
                })
            if filings_8k:
                break
    filings_8k.sort(key=lambda f: (not f["high_impact"],))

    return {
        "earnings": earnings[:30],
        "earnings_total": len(earnings),
        "earnings_with_est": sum(1 for e in earnings if e["has_est"]),
        "insiders": insiders[:30],
        "filings_8k": filings_8k[:30],
        "high_impact_8k_count": sum(1 for f in filings_8k if f["high_impact"]),
    }


_APAC_ISO2 = {"HK", "TW", "CN", "JP", "KR", "KP", "SG", "PH", "VN", "TH", "MY", "ID", "AU", "NZ", "IN", "MM", "KH", "LA", "BN", "PG"}
_APAC_CHOKEPOINT_KEYS = ("malacca", "taiwan", "lombok", "sunda", "hormuz", "luzon", "south china", "korea", "tsugaru", "singapore")
_APAC_NEWS_KEYS = (
    "hong kong", "taiwan", "china", "chinese", "beijing", "south china sea", "indo-pacific",
    "japan", "tokyo", "korea", "pyongyang", "seoul", "philippines", "manila", "malacca",
    "singapore", "asean", "pacific", "australia", "usni", "7th fleet", "pla", "plan ",
)


def _in_apac_box(lat: float | None, lon: float | None) -> bool:
    return lat is not None and lon is not None and (-10.0 <= lat <= 55.0) and (95.0 <= lon <= 155.0)


def _extract_apac_watch(
    ddos_targets: list[dict],
    chokepoints: list[dict],
    earthquakes: list[dict],
    natural_events: list[dict],
    advisories: list[dict],
    military_flights: list[dict],
    gps_jamming: dict,
    news: list[dict],
    trade: dict,
    hacking: dict | None = None,
    ddos_details: dict | None = None,
) -> dict:
    """Build a focused Hong Kong / APAC Corridor Threat Watch composite from stored snapshots."""
    apac_ddos = [d for d in ddos_targets if d.get("alpha2") in _APAC_ISO2]
    hk_share = next((d["share_pct"] for d in ddos_targets if d.get("alpha2") == "HK"), None)
    tw_share = next((d["share_pct"] for d in ddos_targets if d.get("alpha2") == "TW"), None)
    apac_ddos_total = round(sum(d["share_pct"] for d in apac_ddos), 2)
    l7_targets = (ddos_details or {}).get("l7_targets") or []
    hk_l7_share = next((d["share_pct"] for d in l7_targets if d.get("alpha2") == "HK"), None)

    apac_quakes = [q for q in earthquakes if _in_apac_box(q.get("lat"), q.get("lon"))]
    apac_events = [e for e in natural_events if _in_apac_box(e.get("lat"), e.get("lon"))]
    apac_flights = [f for f in military_flights if _in_apac_box(f.get("lat"), f.get("lon"))]
    apac_chokepoints = [
        c for c in chokepoints
        if _in_apac_box(c.get("lat"), c.get("lon"))
        or any(k in str(c.get("name") or "").lower() for k in _APAC_CHOKEPOINT_KEYS)
    ]
    apac_advisories = [
        a for a in advisories
        if (a.get("iso2") in _APAC_ISO2 or _in_apac_box(a.get("lat"), a.get("lon")))
        and int(a.get("level") or 0) >= 2
    ]
    apac_news: list[dict] = []
    for n in news:
        src = str(n.get("source") or "").lower()
        title_low = str(n.get("title") or "").lower()
        if "usni" in src or "hkcert" in src or "hksar gov" in src or "hkma" in src or any(k in title_low for k in _APAC_NEWS_KEYS):
            apac_news.append(n)

    hkcert = ((hacking or {}).get("hkcert") or [])[:10]
    hk_notices = ((hacking or {}).get("hk_notices") or [])[:10]
    apac_ransomware = [
        r for r in ((hacking or {}).get("ransomware") or [])
        if r.get("country") in _APAC_ISO2
    ][:12]

    sanctions = (trade or {}).get("sanctions") or {}
    return {
        "hk_ddos_pct": hk_share,
        "hk_l7_ddos_pct": hk_l7_share,
        "tw_ddos_pct": tw_share,
        "apac_ddos_pct": apac_ddos_total,
        "apac_ddos": apac_ddos,
        "chokepoints": apac_chokepoints[:10],
        "earthquakes": apac_quakes[:15],
        "natural_events": apac_events[:12],
        "advisories": apac_advisories[:15],
        "flights": apac_flights[:12],
        "news": apac_news[:16],
        "hkcert": hkcert,
        "hk_notices": hk_notices,
        "apac_ransomware": apac_ransomware,
        "gps_latest": (gps_jamming or {}).get("latest"),
        "csl_total": sanctions.get("total"),
    }


_DIFF_OPS = (
    "ListCryptoQuotes",
    "ListMarketQuotes",
    "GetSectorSummary",
    "GetCountryStockIndex",
    "GetUsTreasuryParYieldCurve",
    "GetEnergyPrices",
    "GetCrudeInventories",
    "GetNatGasStorage",
    "ListEarthquakes",
    "ListNaturalEvents",
    "ListSecurityAdvisories",
    "ListCyberThreats",
    "ListInternetDdosAttacks",
    "ListPredictionMarkets",
)


def _load_selected_run_docs(studio, run_id: str, op_ids: tuple[str, ...]) -> dict[str, dict]:
    """Load only a small subset of operation JSON files from a run for fast cross-run diffing."""
    try:
        manifest = studio.manifest(run_id)
    except KeyError:
        return {}
    if manifest.get("origin") == "reference" and manifest.get("source_dir"):
        run_dir = studio._resolve(manifest["source_dir"])
    else:
        run_dir = studio.runs_dir / run_id / "operations"
    if not run_dir.is_dir():
        return {}
    docs: dict[str, dict] = {}
    for op_id in op_ids:
        path = run_dir / f"{op_id}.json"
        if not path.is_file():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            docs[op_id] = payload.get("body") if isinstance(payload.get("body"), dict) else payload
    return docs


def _parse_iso_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _build_single_diff(
    baseline_run: dict,
    base_docs: dict[str, dict],
    active_run_id: str,
    active_hkt: str,
    active_markets: dict,
    active_macro: dict,
    active_quakes: list[dict],
    active_events: list[dict],
    active_advisories: list[dict],
    active_cyber_meta: dict,
    active_ddos: list[dict],
    active_predictions: dict,
) -> dict:
    """Compute grounded numeric and item-level deltas between active run and one baseline run."""
    base_markets = _extract_markets(
        base_docs.get("ListCryptoQuotes"),
        None,
        base_docs.get("GetUsTreasuryParYieldCurve"),
        None,
        None,
        None,
        None,
    )
    base_keyed_m = _extract_keyed_markets(base_docs)
    base_keyed_mac = _extract_keyed_macro_energy(base_docs)
    base_quakes = _extract_earthquakes(base_docs.get("ListEarthquakes"))
    base_events = _extract_natural_events(base_docs.get("ListNaturalEvents"))
    base_adv = _extract_travel_advisories(base_docs.get("ListSecurityAdvisories"))
    _, base_cyber_meta = _extract_cisa_kev(base_docs.get("ListCyberThreats"))
    base_ddos = _extract_ddos_targets(base_docs.get("ListInternetDdosAttacks"))
    base_preds = _extract_prediction_markets(base_docs.get("ListPredictionMarkets"))

    metrics: list[dict] = []

    def add_metric(label: str, cur: float | None, prev: float | None, fmt: str = "num", unit: str = "") -> None:
        if cur is None and prev is None:
            return
        delta = round(cur - prev, 2) if (cur is not None and prev is not None) else None
        pct = round(((cur - prev) / abs(prev)) * 100.0, 2) if (cur is not None and prev not in (None, 0.0)) else None
        metrics.append({
            "label": label,
            "current": cur,
            "previous": prev,
            "delta": delta,
            "delta_pct": pct,
            "fmt": fmt,
            "unit": unit,
        })

    # Crypto & Equities
    cur_btc = (active_markets.get("btc") or {}).get("price")
    prev_btc = (base_markets.get("btc") or {}).get("price")
    add_metric("BTC / USD", cur_btc, prev_btc, fmt="usd")

    cur_eq = {e["symbol"]: e.get("price") for e in active_markets.get("equities") or []}
    prev_eq = {e["symbol"]: e.get("price") for e in base_keyed_m.get("equities") or []}
    for sym, label in (("SPY", "S&P 500 (SPY)"), ("QQQ", "Nasdaq 100 (QQQ)"), ("GLD", "Gold ETF (GLD)"), ("USO", "Oil ETF (USO)")):
        if sym in cur_eq or sym in prev_eq:
            add_metric(label, cur_eq.get(sym), prev_eq.get(sym), fmt="usd")

    # Rates & Energy
    cur_sp = (active_markets.get("yield_curve") or {}).get("spread_10y_2y")
    prev_sp = (base_markets.get("yield_curve") or {}).get("spread_10y_2y")
    add_metric("US 10Y–2Y Spread", cur_sp, prev_sp, fmt="pct", unit="pp")

    cur_en = {e["series"]: e.get("value_num") for e in active_macro.get("energy") or [] if e.get("value_num") is not None}
    prev_en = {e["series"]: e.get("value_num") for e in base_keyed_mac.get("energy") or [] if e.get("value_num") is not None}
    for ser, label, fmt, unit in (
        ("RBRTE", "Brent Crude Spot", "usd", "/bbl"),
        ("WCESTUS1", "US Crude Stocks", "int", " MBBL"),
        ("NW2_EPG0_SWO_R48_BCF", "US NatGas Storage", "int", " BCF"),
    ):
        if ser in cur_en or ser in prev_en:
            add_metric(label, cur_en.get(ser), prev_en.get(ser), fmt=fmt, unit=unit)

    # Threat & Cyber counters
    cur_l4 = sum(1 for a in active_advisories if a["level"] >= 4)
    prev_l4 = sum(1 for a in base_adv if a["level"] >= 4)
    add_metric("Level-4 Advisories", float(cur_l4), float(prev_l4), fmt="int")

    cur_m5 = sum(1 for q in active_quakes if q["mag"] >= 5.0)
    prev_m5 = sum(1 for q in base_quakes if q["mag"] >= 5.0)
    add_metric("M5.0+ Earthquakes", float(cur_m5), float(prev_m5), fmt="int")

    cur_red = sum(1 for e in active_events if str(e.get("alert_level", "")).lower() == "red")
    prev_red = sum(1 for e in base_events if str(e.get("alert_level", "")).lower() == "red")
    add_metric("GDACS Red Alerts", float(cur_red), float(prev_red), fmt="int")

    add_metric(
        "CISA KEV Total",
        _safe_float(active_cyber_meta.get("catalog_total")),
        _safe_float(base_cyber_meta.get("catalog_total")),
        fmt="int",
    )

    cur_hk = next((d["share_pct"] for d in active_ddos if d.get("alpha2") == "HK"), None)
    prev_hk = next((d["share_pct"] for d in base_ddos if d.get("alpha2") == "HK"), None)
    if cur_hk is not None or prev_hk is not None:
        add_metric("HK L3 DDoS Share", cur_hk, prev_hk, fmt="pct", unit="pp")

    # New M5.0+ earthquakes not in baseline
    prev_quake_keys = {(q.get("id") or q.get("place")) for q in base_quakes}
    new_quakes = [
        {"mag": q["mag"], "place": q["place"], "time_hkt": q.get("time_hkt", ""), "lat": q["lat"], "lon": q["lon"], "url": q.get("url", "")}
        for q in active_quakes
        if q["mag"] >= 5.0 and (q.get("id") or q.get("place")) not in prev_quake_keys
    ][:8]

    # Newly added or removed Level-4 advisories
    cur_l4_set = {a["country"] for a in active_advisories if a["level"] >= 4}
    prev_l4_set = {a["country"] for a in base_adv if a["level"] >= 4}
    advisory_changes = {
        "added_l4": sorted(cur_l4_set - prev_l4_set),
        "removed_l4": sorted(prev_l4_set - cur_l4_set),
    }

    # Polymarket probability movers (>= 1.5 percentage points)
    prev_pm = {m["question"]: m["yes_pct"] for m in base_preds.get("polymarket") or []}
    pm_movers: list[dict] = []
    for m in active_predictions.get("polymarket") or []:
        q = m["question"]
        if q in prev_pm:
            diff_pp = round(m["yes_pct"] - prev_pm[q], 1)
            if abs(diff_pp) >= 1.5:
                pm_movers.append({
                    "question": q,
                    "current_pct": m["yes_pct"],
                    "previous_pct": prev_pm[q],
                    "delta_pp": diff_pp,
                    "volume_usd": m.get("volume_usd", 0),
                    "url": m.get("url", ""),
                })
    pm_movers.sort(key=lambda x: abs(x["delta_pp"]), reverse=True)

    return {
        "active_run_id": active_run_id,
        "active_hkt": active_hkt,
        "baseline_run_id": baseline_run["id"],
        "baseline_title": baseline_run.get("title") or baseline_run["id"],
        "baseline_hkt": format_hkt(baseline_run.get("created_at")),
        "metrics": metrics,
        "new_quakes": new_quakes,
        "advisory_changes": advisory_changes,
        "pm_movers": pm_movers[:10],
    }


def _extract_cross_run_diff(
    studio,
    runs: list[dict],
    active_run_id: str | None,
    active_retrieved_at: str,
    active_markets: dict,
    active_macro: dict,
    active_quakes: list[dict],
    active_events: list[dict],
    active_advisories: list[dict],
    active_cyber_meta: dict,
    active_ddos: list[dict],
    active_predictions: dict,
) -> dict:
    """Compare the active run against both a recent prior run (>=30m earlier) and a multi-day baseline (>=24h earlier)."""
    if not active_run_id:
        return {"prior": None, "multi_day": None}
    active_meta = next((r for r in runs if r["id"] == active_run_id), None)
    active_dt = _parse_iso_dt((active_meta or {}).get("created_at") or active_retrieved_at)
    active_hkt = format_hkt(active_retrieved_at or (active_meta or {}).get("created_at"))

    candidates: list[tuple[dict, float]] = []
    for r in runs:
        rid = r["id"]
        if rid == active_run_id or rid == "repo-products-2026-12-12":
            continue
        if (r.get("operation_count") or 0) < 100:
            continue
        rdt = _parse_iso_dt(r.get("created_at"))
        if active_dt and rdt:
            age_min = (active_dt - rdt).total_seconds() / 60.0
            if age_min <= 0:
                continue
        else:
            age_min = 9999.0
        candidates.append((r, age_min))

    if not candidates:
        return {"prior": None, "multi_day": None}

    # Sort closest earlier run first
    candidates.sort(key=lambda pair: pair[1])
    prior_run = next((r for r, mins in candidates if mins >= 30.0), candidates[0][0])
    multi_day_run = next((r for r, mins in candidates if mins >= 1440.0 and r["id"] != prior_run["id"]), None)

    result: dict[str, Any] = {"prior": None, "multi_day": None}
    for slot, target in (("prior", prior_run), ("multi_day", multi_day_run)):
        if target is None:
            continue
        base_docs = _load_selected_run_docs(studio, target["id"], _DIFF_OPS)
        result[slot] = _build_single_diff(
            target,
            base_docs,
            active_run_id,
            active_hkt,
            active_markets,
            active_macro,
            active_quakes,
            active_events,
            active_advisories,
            active_cyber_meta,
            active_ddos,
            active_predictions,
        )
    return result


def _summarize_doc_preview(doc: dict) -> str:
    """Short human-readable summary of what a stored snapshot or analogue contains."""
    if doc.get("local_analogue") is True:
        return str(doc.get("summary") or doc.get("report_status") or "")[:120]
    calls = doc.get("calls") or []
    ok_calls = [c for c in calls if c.get("ok")]
    if ok_calls:
        c0 = ok_calls[0]
        sample = c0.get("sample")
        if isinstance(sample, list):
            return f"{len(sample)} items ({c0.get('label')})"
        if isinstance(sample, dict):
            for k in ("results", "items", "data", "features", "observations", "webcams", "annotations"):
                if isinstance(sample.get(k), list):
                    return f"{len(sample[k])} {k} ({c0.get('label')})"
            if sample.get("title"):
                return str(sample["title"])[:100]
            return f"{c0.get('bytes', 0):,}B JSON ({c0.get('label')})"
        if isinstance(sample, str):
            return f"{len(sample):,} chars ({c0.get('label')})"
        return f"HTTP {c0.get('status')} ({c0.get('label')})"
    if calls:
        errs = [f"HTTP {c.get('status') or 'err'}: {c.get('error') or ''}" for c in calls[:2]]
        return "; ".join(errs)[:120]
    return str(doc.get("detail") or doc.get("status") or "")[:120]


def _extract_collected_ops_index(
    snapshots: dict[str, dict],
    products: dict[str, dict],
    active_run_id: str | None,
    products_run_id: str | None,
    plans: list,
) -> list[dict]:
    """Return a searchable index of EVERY stored operation (collector + analogue) with 1-click drill-down."""
    by_id = {p.row.operation_id: p for p in plans}
    rows: list[dict] = []
    for op_id, doc in sorted(snapshots.items()):
        if doc.get("local_analogue") is True:
            continue
        plan = by_id.get(op_id)
        calls = doc.get("calls") or []
        http_codes = sorted({int(c["status"]) for c in calls if isinstance(c.get("status"), int)})
        rows.append({
            "operation_id": op_id,
            "service": plan.row.service if plan else "",
            "run_path": "collector",
            "run_id": active_run_id or "",
            "status": str(doc.get("status") or "unknown"),
            "source": str(doc.get("source_name") or (plan.row.alternative_name if plan else "")),
            "retrieved_hkt": format_hkt(doc.get("retrieved_at")),
            "http": ", ".join(str(c) for c in http_codes),
            "preview": _summarize_doc_preview(doc),
        })
    for op_id, doc in sorted(products.items()):
        plan = by_id.get(op_id)
        rows.append({
            "operation_id": op_id,
            "service": plan.row.service if plan else "",
            "run_path": "products",
            "run_id": products_run_id or "",
            "status": str(doc.get("report_status") or "implemented"),
            "source": "Local analogue",
            "retrieved_hkt": format_hkt(doc.get("generated_at")),
            "http": "local",
            "preview": _summarize_doc_preview(doc),
        })
    return rows


def _pick_default_runs(runs: list[dict]) -> tuple[str | None, str | None]:
    """Pick the best collector snapshot run and best local-products run."""
    collector_run = None
    products_run = None
    by_id = {r["id"]: r for r in runs}

    # Prefer latest completed user fetch run with >= 100 operations (full or fast set, not a 23-op slow-only run),
    # else retest-2026-12-12, else repo-collector
    for r in runs:
        if r.get("origin") == "fetch" and r.get("status") == "complete" and (r.get("operation_count") or 0) >= 100:
            collector_run = r["id"]
            break
    if collector_run is None:
        if "retest-2026-12-12" in by_id:
            collector_run = "retest-2026-12-12"
        elif "repo-collector-2026-12-10" in by_id:
            collector_run = "repo-collector-2026-12-10"
        elif runs:
            collector_run = runs[0]["id"]

    if "repo-products-2026-12-12" in by_id:
        products_run = "repo-products-2026-12-12"
    return collector_run, products_run


def build_dashboard(studio, *, run_id: str | None = None) -> dict:
    """Assemble the complete War-Room Dashboard payload from local stored runs."""
    runs = studio.list_runs()
    default_collector, default_products = _pick_default_runs(runs)
    active_run_id = run_id if (run_id and any(r["id"] == run_id for r in runs)) else default_collector

    snapshots: dict[str, dict] = {}
    if active_run_id:
        snapshots = _load_run_documents(studio, active_run_id)

    # Fall back to default collector snapshots only for partial user runs (< 50 ops),
    # keeping full historical runs (e.g. retest-2026-12-12, older live-* runs) pure.
    if active_run_id != default_collector and default_collector and len(snapshots) < 50:
        fallback = _load_run_documents(studio, default_collector)
        for op_id, doc in fallback.items():
            if op_id not in snapshots:
                snapshots[op_id] = doc

    products: dict[str, dict] = {}
    if default_products:
        products = _load_run_documents(studio, default_products)
    # Override with any product docs stored directly in the chosen run
    for op_id, doc in list(snapshots.items()):
        if doc.get("local_analogue") is True:
            products[op_id] = doc

    # Status counts across collector snapshots
    collector_counts: dict[str, int] = {}
    latest_retrieved = ""
    for op_id, doc in snapshots.items():
        if doc.get("local_analogue") is True:
            continue
        st = str(doc.get("status") or "unknown")
        collector_counts[st] = collector_counts.get(st, 0) + 1
        ret = str(doc.get("retrieved_at") or "")
        if ret > latest_retrieved:
            latest_retrieved = ret

    earthquakes = _extract_earthquakes(snapshots.get("ListEarthquakes"))
    natural_events = _extract_natural_events(snapshots.get("ListNaturalEvents"))
    chokepoints = _extract_chokepoints(snapshots.get("GetChokepointStatus"), products.get("GetChinaCorridorControlTowers"))
    advisories = _extract_travel_advisories(snapshots.get("ListSecurityAdvisories"))
    military_flights = _extract_military_flights(snapshots.get("ListMilitaryFlights"), snapshots.get("ListAircraftEmergencies"))
    radiation = _extract_radiation(snapshots.get("ListRadiationObservations"))
    airports = _extract_airports(snapshots.get("ListAirportDelays"))
    nav_warnings = _extract_navarea_warnings(snapshots.get("GetCableHealth"))
    satellites = _extract_satellites(snapshots.get("ListSatellites"))
    air_quality = _extract_air_quality(snapshots.get("ListAirQualityData"), snapshots.get("ListAirQualityAlerts"))
    fires = _extract_fires(snapshots.get("ListFireDetections"), snapshots.get("ListThermalEscalations"))
    cisa_kev, cyber_meta = _extract_cisa_kev(snapshots.get("ListCyberThreats"))
    services = _extract_service_statuses(snapshots.get("ListServiceStatuses"))
    radar_outages = _extract_radar_outages(snapshots.get("ListInternetOutages"), snapshots.get("ListInternetTrafficAnomalies"))
    ddos_details = _extract_ddos_details(snapshots.get("ListInternetDdosAttacks"))
    ddos_targets = ddos_details["l3_targets"]
    predictions = _extract_prediction_markets(snapshots.get("ListPredictionMarkets"))
    markets = _extract_markets(
        snapshots.get("ListCryptoQuotes"),
        snapshots.get("GetHyperliquidFlow"),
        snapshots.get("GetUsTreasuryParYieldCurve"),
        snapshots.get("GetUsInterestRates"),
        snapshots.get("GetNationalDebt"),
        snapshots.get("GetBisPolicyRates"),
        snapshots.get("GetBisExchangeRates"),
    )
    keyed_markets = _extract_keyed_markets(snapshots)
    markets["coingecko"] = keyed_markets["coingecko"]
    markets["equities"] = keyed_markets["equities"]
    markets["cot"] = _extract_cot_positioning(snapshots.get("GetCotPositioning"), snapshots.get("GetGoldIntelligence"))
    macro = _extract_macro_food_prices(
        snapshots.get("GetFaoFoodPriceIndex"),
        snapshots.get("ListBigMacPrices"),
        snapshots.get("GetDisplacementSummary"),
    )
    keyed_macro = _extract_keyed_macro_energy(snapshots)
    macro["fred"] = keyed_macro["fred"]
    macro["energy"] = keyed_macro["energy"]
    macro["customs"] = keyed_macro["customs"]
    macro["co2"] = keyed_macro["co2"]
    macro["ember"] = _extract_ember_energy(snapshots.get("GetCountryEnergyProfile"))
    macro["arctic_ice"] = _extract_arctic_ice(snapshots.get("GetOceanIceData"))
    trade = _extract_trade_and_sanctions(snapshots)
    tech_webcams = _extract_tech_and_webcams(snapshots)
    gps_jamming = _extract_gps_jamming(snapshots.get("ListGpsInterference"))
    climate_era5 = _extract_climate_era5(snapshots.get("ListClimateAnomalies"))
    news = _extract_news(snapshots)
    if tech_webcams["who"]:
        news = news + tech_webcams["who"]
    corporate = _extract_corporate_radar(
        snapshots.get("ListEarningsCalendar"),
        snapshots.get("GetInsiderTransactions"),
        snapshots.get("ListMaterialEvents"),
        snapshots.get("ListCompanySignals"),
    )
    hacking = _extract_hacking_intel(snapshots.get("ListCyberThreats"), corporate)
    if hacking["hk_notices"] or hacking["hkcert"] or hacking["breach_news"]:
        seen_news = {n["title"].strip().lower() for n in news if n.get("title")}
        for item in hacking["hk_notices"] + hacking["hkcert"] + hacking["breach_news"]:
            key = item["title"].strip().lower()
            if key and key not in seen_news:
                seen_news.add(key)
                news.append(item)
    apac_watch = _extract_apac_watch(
        ddos_targets,
        chokepoints,
        earthquakes,
        natural_events,
        advisories,
        military_flights,
        gps_jamming,
        news,
        trade,
        hacking=hacking,
        ddos_details=ddos_details,
    )
    cross_run_diff = _extract_cross_run_diff(
        studio,
        runs,
        active_run_id,
        latest_retrieved,
        markets,
        macro,
        earthquakes,
        natural_events,
        advisories,
        cyber_meta,
        ddos_targets,
        predictions,
    )
    china_intel = _extract_china_intel(products)
    ai_analogues = _extract_ai_and_analogues(products)
    collected_ops = _extract_collected_ops_index(snapshots, products, active_run_id, default_products, studio.plans)

    # Accurate remaining needs_key count relative to the active run's stored snapshots
    remaining_needs_key = sum(
        1
        for p in studio.plans
        if p.disposition == "needs_key" and (
            p.row.operation_id not in snapshots
            or str((snapshots.get(p.row.operation_id) or {}).get("status") or "") == "implemented_needs_key"
        )
    )

    # Transparent local posture indicator (explicitly labeled as local snapshot composite, NOT official DEFCON)
    lvl4_count = sum(1 for a in advisories if a["level"] >= 4)
    m6_quakes = sum(1 for q in earthquakes if q["mag"] >= 6.0)
    gdacs_red = sum(1 for e in natural_events if str(e.get("alert_level", "")).lower() == "red")
    degraded_svcs = sum(1 for s in services if s["indicator"] != "none")
    alert_score = min(100, lvl4_count * 2 + m6_quakes * 12 + gdacs_red * 15 + degraded_svcs * 8)
    posture_level = 2 if alert_score >= 75 else 3 if alert_score >= 45 else 4 if alert_score >= 20 else 5

    # Infrastructure catalog provenance (honest coverage for reference-only snapshots)
    infra_catalog = []
    for op_id, label in (
        ("ListMilitaryBases", "Military Bases (HIFLD)"),
        ("ListPipelines", "Oil & Gas Pipelines (GEM)"),
        ("ListStorageFacilities", "Storage Facilities (GEM)"),
        ("ListUkmtoIncidents", "UKMTO Maritime Warnings"),
        ("ListReservoirLevels", "ICESat-2 Water Levels (NASA CMR)"),
        ("ListSanctionsPressure", "OFAC Sanctions List"),
    ):
        doc = snapshots.get(op_id) or {}
        sample, call = _call_sample(doc)
        detail = ""
        if isinstance(sample, dict) and sample.get("title"):
            detail = str(sample["title"])
        elif isinstance(sample, str):
            detail = f"{len(sample):,} bytes stored"
        infra_catalog.append({
            "operation_id": op_id,
            "label": label,
            "status": str(doc.get("status") or "not_in_run"),
            "source": str(doc.get("source_name") or ""),
            "detail": detail or str(doc.get("detail") or ""),
            "retrieved_hkt": format_hkt(doc.get("retrieved_at")),
        })

    return {
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "generated_at_hkt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "worldmonitor_called": False,
        "local_dashboard": True,
        "active_run_id": active_run_id or "",
        "products_run_id": default_products or "",
        "snapshot_retrieved_at": latest_retrieved,
        "snapshot_retrieved_hkt": format_hkt(latest_retrieved),
        "runs": [
            {
                "id": r["id"],
                "title": r.get("title") or r["id"],
                "origin": r.get("origin") or "",
                "status": r.get("status") or "",
                "operation_count": r.get("operation_count") or 0,
                "created_hkt": format_hkt(r.get("created_at")),
            }
            for r in runs
        ],
        "posture": {
            "level": posture_level,
            "label": f"WATCH {posture_level}",
            "score": alert_score,
            "note": "Local composite of stored Level-4 advisories, M6+ earthquakes, GDACS Red alerts, and degraded services. Not an official DEFCON or WorldMonitor score.",
            "findings": {
                "level4_advisories": lvl4_count,
                "m6_earthquakes": m6_quakes,
                "gdacs_red": gdacs_red,
                "degraded_services": degraded_svcs,
                "cisa_kev_parsed": len(cisa_kev),
                "total_signals": lvl4_count + len(earthquakes) + len(natural_events) + len(chokepoints) + len(air_quality) + len(fires),
            },
        },
        "coverage": {
            "total_operations": len(studio.plans),
            "collector_counts": collector_counts,
            "fetched": collector_counts.get("fetched", 0),
            "needs_key": remaining_needs_key,
            "fetch_failed": collector_counts.get("fetch_failed", 0),
            "blocked": sum(1 for p in studio.plans if p.disposition == "blocked_by_terms"),
            "analogues": ai_analogues["total_analogues"],
        },
        "layers": {
            "advisories": [a for a in advisories if a["lat"] is not None and a["lon"] is not None],
            "chokepoints": chokepoints,
            "earthquakes": earthquakes,
            "naturalEvents": natural_events,
            "fires": fires,
            "airQuality": air_quality,
            "militaryFlights": military_flights,
            "airports": [a for a in airports if a["lat"] is not None and a["lon"] is not None],
            "cables": nav_warnings,
            "radiation": radiation,
            "satellites": satellites,
            "climate": [climate_era5] if climate_era5 else [],
        },
        "panels": {
            "diff": cross_run_diff,
            "apac": apac_watch,
            "corporate": corporate,
            "news": news,
            "advisories": advisories,
            "chokepoints": chokepoints,
            "earthquakes": earthquakes,
            "naturalEvents": natural_events,
            "fires": fires,
            "airQuality": air_quality,
            "markets": markets,
            "macro": macro,
            "trade": trade,
            "predictions": predictions,
            "cyber": {
                "kev": cisa_kev,
                "meta": cyber_meta,
                "services": services,
                "radar_outages": radar_outages,
                "ddos_targets": ddos_targets,
                "ddos_l7_targets": ddos_details["l7_targets"],
                "ddos_l3_protocols": ddos_details["l3_protocols"],
                "ddos_l3_vectors": ddos_details["l3_vectors"],
                "hacking": hacking,
            },
            "aviation": {
                "airports": airports,
                "flights": military_flights,
                "satellites": satellites,
                "gps_jamming": gps_jamming,
            },
            "tech": {
                "repos": tech_webcams["repos"],
                "webcams": tech_webcams["webcams"],
            },
            "radiation": radiation,
            "climate": climate_era5,
            "china": china_intel,
            "ai": ai_analogues,
            "infrastructure": infra_catalog,
            "collected_ops": collected_ops,
        },
    }

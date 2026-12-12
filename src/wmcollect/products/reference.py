"""Constants for local analogues.

Transit volumes are order-of-magnitude figures published by the EIA for
maritime chokepoints, stored here so the formulas stay explicit. Exposure
weights are this collector's qualitative shipping geography. Neither set is
a WorldMonitor weight, and neither is a licensed tanker or trade dataset.
"""

from __future__ import annotations

# kb/d of petroleum liquids. EIA public chokepoint descriptions, rounded.
# Cape and the Taiwan Strait are not given a crude-loss constant.
CHOKEPOINTS = (
    {
        "id": "hormuz",
        "label": "Strait of Hormuz",
        "aliases": ("strait of hormuz", "hormuz"),
        "oil_kbd": 20000,
        "oil_note": "EIA has described Hormuz oil flows at about 20 million barrels a day.",
    },
    {
        "id": "malacca",
        "label": "Strait of Malacca",
        "aliases": ("strait of malacca", "malacca"),
        "oil_kbd": 16000,
        "oil_note": "EIA has described Malacca oil flows at about 16 million barrels a day.",
    },
    {
        "id": "bab",
        "label": "Bab el-Mandeb",
        "aliases": ("bab el-mandeb", "bab al-mandab", "mandeb"),
        "oil_kbd": 8600,
        "oil_note": "EIA has described Bab el-Mandeb oil flows at about 8.6 million barrels a day.",
    },
    {
        "id": "suez",
        "label": "Suez Canal",
        "aliases": ("suez canal", "suez"),
        "oil_kbd": 9000,
        "oil_note": "EIA has described the Suez Canal and SUMED pipeline together at about 9 million barrels a day.",
    },
    {
        "id": "turkish",
        "label": "Turkish Straits",
        "aliases": ("turkish straits", "bosphorus", "bosporus", "dardanelles"),
        "oil_kbd": 3000,
        "oil_note": "EIA has described Turkish Straits oil flows at about 3 million barrels a day.",
    },
    {
        "id": "panama",
        "label": "Panama Canal",
        "aliases": ("panama canal", "panama"),
        "oil_kbd": 2000,
        "oil_note": "Petroleum flows through Panama are smaller than the oil straits above; 2 million barrels a day is this module's round constant.",
    },
    {
        "id": "danish",
        "label": "Danish Straits",
        "aliases": ("danish straits", "great belt"),
        "oil_kbd": 3000,
        "oil_note": "Round constant for the Danish Straits. Not a live measurement.",
    },
    {
        "id": "gibraltar",
        "label": "Strait of Gibraltar",
        "aliases": ("strait of gibraltar", "gibraltar"),
        "oil_kbd": 0,
        "oil_note": "No crude-loss constant is stored for Gibraltar.",
    },
    {
        "id": "taiwan",
        "label": "Taiwan Strait",
        "aliases": ("taiwan strait",),
        "oil_kbd": 0,
        "oil_note": "No crude-loss constant is stored for the Taiwan Strait.",
    },
    {
        "id": "cape",
        "label": "Cape of Good Hope",
        "aliases": ("cape of good hope",),
        "oil_kbd": 0,
        "oil_note": "The Cape is treated as a bypass, not as a primary crude-loss chokepoint.",
    },
)

BYPASSES = {
    "hormuz": (
        {"id": "cape-of-good-hope", "label": "Cape of Good Hope", "extraDays": 15, "waypointRisk": 0.35},
    ),
    "suez": (
        {"id": "cape-of-good-hope", "label": "Cape of Good Hope", "extraDays": 10, "waypointRisk": 0.30},
    ),
    "bab": (
        {"id": "cape-of-good-hope", "label": "Cape of Good Hope", "extraDays": 12, "waypointRisk": 0.32},
    ),
    "malacca": (
        {"id": "lombok", "label": "Lombok Strait", "extraDays": 3, "waypointRisk": 0.25},
        {"id": "sunda", "label": "Sunda Strait", "extraDays": 2, "waypointRisk": 0.28},
    ),
    "panama": (
        {"id": "cape-or-suez", "label": "Cape Horn or Suez", "extraDays": 12, "waypointRisk": 0.40},
    ),
    "turkish": (
        {"id": "no-deep-draft-bypass", "label": "No deep-draft bypass", "extraDays": None, "waypointRisk": 0.80},
    ),
    "taiwan": (
        {"id": "philippine-sea", "label": "East of Taiwan via the Philippine Sea", "extraDays": 2, "waypointRisk": 0.45},
    ),
    "danish": (
        {"id": "no-equivalent", "label": "No equivalent deep-draft bypass", "extraDays": None, "waypointRisk": 0.55},
    ),
    "gibraltar": (
        {"id": "no-equivalent", "label": "No equivalent Atlantic-Mediterranean bypass", "extraDays": None, "waypointRisk": 0.50},
    ),
    "cape": (),
}

# Qualitative share of that country's seaborne petroleum exposure, 0 to 1.
# These are not measured import coefficients.
EXPOSURE: dict[str, dict[str, float]] = {
    "JP": {"hormuz": 0.80, "malacca": 0.85, "taiwan": 0.25},
    "CN": {"hormuz": 0.45, "malacca": 0.70, "taiwan": 0.40, "bab": 0.10},
    "KR": {"hormuz": 0.70, "malacca": 0.80, "taiwan": 0.20},
    "IN": {"hormuz": 0.55, "bab": 0.20, "malacca": 0.25},
    "SG": {"malacca": 0.90},
    "TW": {"taiwan": 0.75, "malacca": 0.55},
    "AU": {"malacca": 0.30, "hormuz": 0.15},
    "DE": {"suez": 0.15, "bab": 0.10, "danish": 0.25, "gibraltar": 0.10},
    "FR": {"suez": 0.15, "gibraltar": 0.20},
    "GB": {"suez": 0.10, "gibraltar": 0.15},
    "IT": {"suez": 0.25, "turkish": 0.10, "gibraltar": 0.15},
    "ES": {"gibraltar": 0.30, "suez": 0.15},
    "NL": {"danish": 0.20, "suez": 0.10},
    "PL": {"danish": 0.15},
    "TR": {"turkish": 0.70, "suez": 0.15},
    "EG": {"suez": 0.60, "bab": 0.35},
    "SA": {"hormuz": 0.85, "bab": 0.20, "suez": 0.15},
    "AE": {"hormuz": 0.90},
    "QA": {"hormuz": 0.95},
    "IQ": {"hormuz": 0.40, "turkish": 0.20},
    "US": {"panama": 0.08, "hormuz": 0.05},
    "BR": {"panama": 0.05},
    "ZA": {"cape": 0.40, "bab": 0.10},
    "ID": {"malacca": 0.50},
    "MY": {"malacca": 0.70},
    "TH": {"malacca": 0.40},
    "VN": {"malacca": 0.45, "taiwan": 0.15},
    "PH": {"malacca": 0.35, "taiwan": 0.20},
    "GR": {"suez": 0.20, "turkish": 0.15},
}

COUNTRY_NAMES = {
    "JP": "Japan",
    "CN": "China",
    "KR": "South Korea",
    "IN": "India",
    "SG": "Singapore",
    "TW": "Taiwan",
    "AU": "Australia",
    "DE": "Germany",
    "FR": "France",
    "GB": "United Kingdom",
    "IT": "Italy",
    "ES": "Spain",
    "NL": "Netherlands",
    "PL": "Poland",
    "TR": "Turkey",
    "EG": "Egypt",
    "SA": "Saudi Arabia",
    "AE": "United Arab Emirates",
    "QA": "Qatar",
    "IQ": "Iraq",
    "US": "United States",
    "BR": "Brazil",
    "ZA": "South Africa",
    "ID": "Indonesia",
    "MY": "Malaysia",
    "TH": "Thailand",
    "VN": "Vietnam",
    "PH": "Philippines",
    "GR": "Greece",
}

NAME_TO_ISO = {}
for _iso, _name in COUNTRY_NAMES.items():
    NAME_TO_ISO[_name.lower()] = _iso
NAME_TO_ISO.update(
    {
        "usa": "US",
        "u.s.": "US",
        "u.s.a.": "US",
        "uk": "GB",
        "britain": "GB",
        "south korea": "KR",
        "republic of korea": "KR",
        "korea": "KR",
        "russia": "RU",
        "ukraine": "UA",
        "iran": "IR",
        "israel": "IL",
    }
)

REGIONS = {
    "middle-east": {"label": "Middle East", "countries": ("SA", "AE", "QA", "IQ", "EG", "TR")},
    "east-asia": {"label": "East Asia", "countries": ("CN", "JP", "KR", "TW")},
    "europe": {"label": "Europe", "countries": ("DE", "FR", "GB", "IT", "ES", "NL", "PL", "GR")},
    "americas": {"label": "Americas", "countries": ("US", "BR")},
}

# Collector category set for ClassifyEvent. WorldMonitor's unpublished list
# is not reproduced. Fourteen labels, plus the severity enum from the OpenAPI.
EVENT_CATEGORIES = (
    "military",
    "conflict",
    "terrorism",
    "cyber",
    "economic",
    "energy",
    "political",
    "diplomatic",
    "social",
    "disaster",
    "health",
    "infrastructure",
    "environmental",
    "other",
)

SEVERITIES = (
    "SEVERITY_LEVEL_UNSPECIFIED",
    "SEVERITY_LEVEL_LOW",
    "SEVERITY_LEVEL_MEDIUM",
    "SEVERITY_LEVEL_HIGH",
)

BLOCS = {
    "east-asia-sample": ("CN", "JP", "KR", "TW"),
    "gulf-sample": ("SA", "AE", "QA", "IQ"),
    "europe-sample": ("DE", "FR", "GB", "IT", "ES"),
}

# Our scenario catalog. Not WorldMonitor's template ids.
SCENARIOS = (
    {
        "id": "local-hormuz-closure",
        "title": "Local analogue: Hormuz petroleum disruption",
        "chokepointId": "hormuz",
        "defaultDisruptionPct": 50,
    },
    {
        "id": "local-suez-closure",
        "title": "Local analogue: Suez petroleum disruption",
        "chokepointId": "suez",
        "defaultDisruptionPct": 50,
    },
    {
        "id": "local-malacca-closure",
        "title": "Local analogue: Malacca petroleum disruption",
        "chokepointId": "malacca",
        "defaultDisruptionPct": 50,
    },
)

# Six FRED series for the local stress index. Equal weights. Not WorldMonitor's mix.
STRESS_SERIES = (
    {
        "id": "STLFSI4",
        "label": "St. Louis Fed Financial Stress Index",
        "weight": 1 / 6,
        "note": "score = clip(50 + 25 * value, 0, 100). Zero maps to 50.",
    },
    {
        "id": "VIXCLS",
        "label": "CBOE VIX",
        "weight": 1 / 6,
        "note": "score = clip((value - 12) / 28 * 100, 0, 100). 12 maps to 0 and 40 maps to 100.",
    },
    {
        "id": "BAMLH0A0HYM2",
        "label": "ICE BofA US high-yield OAS (percent)",
        "weight": 1 / 6,
        "note": "score = clip(value / 8 * 100, 0, 100).",
    },
    {
        "id": "BAMLC0A0CM",
        "label": "ICE BofA US corporate OAS (percent)",
        "weight": 1 / 6,
        "note": "score = clip(value / 3 * 100, 0, 100).",
    },
    {
        "id": "T10Y2Y",
        "label": "10-year minus 2-year Treasury spread",
        "weight": 1 / 6,
        "note": "score = clip((1.5 - value) / 3 * 100, 0, 100). A negative spread raises the score.",
    },
    {
        "id": "UNRATE",
        "label": "US unemployment rate",
        "weight": 1 / 6,
        "note": "score = clip((value - 3.5) / 6.5 * 100, 0, 100).",
    },
)

MACRO_RULES = (
    ("yield_curve", "T10Y2Y", "10y-2y Treasury spread", "BUY if spread > 0.25; CASH if spread < 0; otherwise UNKNOWN."),
    ("unemployment", "UNRATE", "Unemployment rate", "BUY if rate < 4.2; CASH if rate > 5.5; otherwise UNKNOWN."),
    ("vix", "VIXCLS", "VIX", "BUY if VIX < 18; CASH if VIX > 28; otherwise UNKNOWN."),
    ("high_yield", "BAMLH0A0HYM2", "High-yield OAS", "BUY if OAS < 4; CASH if OAS > 6; otherwise UNKNOWN."),
    ("financial_stress", "STLFSI4", "STLFSI4", "BUY if STLFSI4 < 0; CASH if STLFSI4 > 1; otherwise UNKNOWN."),
    ("inflation", "CPIAUCSL", "CPI-U level, year-over-year when two observations exist", "BUY if 1 <= yoy percent <= 3; CASH if yoy > 4 or yoy < 0; UNKNOWN if fewer than two observations."),
    ("claims", "ICSA", "Initial unemployment claims", "BUY if claims < 250000; CASH if claims > 350000; otherwise UNKNOWN."),
)

FIVE_FACTORS = ("food", "energy", "demographics", "technology", "defense")

RESILIENCE_DOMAINS = ("macro", "food", "hazard", "displacement")

STRUCTURAL_WEIGHT = 0.35
STRESS_WEIGHT = 0.65


def chokepoint_by_id(chokepoint_id: str) -> dict | None:
    key = (chokepoint_id or "").strip().lower()
    for item in CHOKEPOINTS:
        if item["id"] == key:
            return item
    return match_chokepoint(key)


def match_chokepoint(name: str) -> dict | None:
    lowered = (name or "").strip().lower()
    if not lowered:
        return None
    ranked = sorted(
        ((alias, item) for item in CHOKEPOINTS for alias in item["aliases"]),
        key=lambda pair: len(pair[0]),
        reverse=True,
    )
    for alias, item in ranked:
        if alias in lowered:
            return item
    return None


def country_name(iso2: str) -> str:
    return COUNTRY_NAMES.get((iso2 or "").upper(), iso2 or "")


def iso_from_name(name: str) -> str:
    return NAME_TO_ISO.get((name or "").strip().lower(), "")

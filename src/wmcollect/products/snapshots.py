"""Read collector snapshots into the warehouse. Truncated samples stay truncated.

The fetch path stores previews, omits keys, and replaces some strings with an
ellipsis. Values that are only an ellipsis are ignored. Counts use the
snapshot's ``length`` field when the preview is shorter than the sample.

A complete CSV sample keeps every stored line under ``lines``. A legacy
preview keeps a disconnected file head in ``lines`` and the recent window in
``tail``; only the tail is read, because the days between them were omitted.
A size cap can store an ArcGIS body as a cut-off JSON string. Complete
feature objects in that string are read. The unfinished object at the cut
is not completed.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from wmcollect.products.reference import iso_from_name, match_chokepoint
from wmcollect.products.store import Store

_ELLIPSIS = {"…", "...", "\u2026"}
_ARTICLE_OPS = {
    "ListNewsPool",
    "SearchGdeltDocuments",
    "ListCountryHeadlines",
    "SearchHeadlines",
    "ListAviationNews",
    "ListClimateNews",
    "SearchClaimHeadlines",
}


@dataclass
class IngestSummary:
    snapshot_ids: list[str] = field(default_factory=list)
    article_count: int = 0
    sample_headline: str = ""
    sample_url: str = ""
    chokepoints: list[str] = field(default_factory=list)
    retrieved_on: str = ""
    signals: dict[str, float] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


def load_snapshots(directory: str | Path) -> dict[str, dict]:
    root = Path(directory)
    found: dict[str, dict] = {}
    if not root.is_dir():
        return found
    for path in sorted(root.glob("*.json")):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if not isinstance(document, dict):
            continue
        operation_id = document.get("worldmonitor_operation_id") or path.stem
        found[str(operation_id)] = document
    return found


def usable(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str) and value.strip() in _ELLIPSIS:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def as_float(value) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str) and usable(value):
        try:
            return float(value.replace(",", ""))
        except ValueError:
            return None
    return None


def preview_items(node) -> list:
    if isinstance(node, dict) and isinstance(node.get("preview"), list):
        return [item for item in node["preview"] if isinstance(item, dict)]
    if isinstance(node, list):
        return [item for item in node if isinstance(item, dict)]
    return []


def sample_length(node) -> int:
    if isinstance(node, dict) and isinstance(node.get("length"), int):
        return node["length"]
    if isinstance(node, list):
        return len(node)
    return len(preview_items(node))


def ingest(store: Store, snapshots: dict[str, dict], *, now: str) -> IngestSummary:
    summary = IngestSummary()
    summary.snapshot_ids = sorted(snapshots)
    observed_on = _day(now)
    summary.retrieved_on = observed_on
    for operation_id, document in snapshots.items():
        retrieved = _day(str(document.get("retrieved_at") or now))
        if document.get("status") == "fetched":
            summary.retrieved_on = retrieved or summary.retrieved_on
        for call in document.get("calls") or []:
            if not isinstance(call, dict) or not call.get("ok"):
                continue
            _walk_call(store, summary, operation_id, call, retrieved or observed_on)
    _count_signals(store, summary, snapshots, observed_on)
    store.commit()
    return summary


def _walk_call(store: Store, summary: IngestSummary, operation_id: str, call: dict, observed_on: str) -> None:
    sample = call.get("sample")
    label = str(call.get("label") or operation_id)
    if operation_id in {"GetChokepointStatus", "GetChokepointHistory"}:
        _chokepoints(store, summary, sample, observed_on, label)
    if operation_id == "ListEarthquakes":
        _earthquakes(store, summary, sample, label)
    if operation_id in _ARTICLE_OPS or _looks_like_articles(sample):
        _articles(store, summary, sample, label)
    if operation_id == "ListWorldBankIndicators" or operation_id == "GetPopulationExposure":
        _world_bank(store, sample, label)
    if operation_id == "GetNationalDebt":
        _debt(store, sample, label)
    if operation_id == "GetConsumerPriceOverview":
        _fao(store, sample, label)
    if operation_id == "ListGpsInterference":
        _gps(store, sample, label)
    if operation_id == "ListCryptoQuotes":
        _crypto(store, sample, observed_on, label)
    if operation_id == "GetDisplacementSummary":
        _unhcr(store, sample, label)
    if operation_id == "ListMilitaryFlights":
        count = _flight_count(sample)
        if count is not None:
            store.add_observation("signal:military_flights", observed_on, count, label)
            summary.signals["military_flights"] = count
    if operation_id == "ListPredictionMarkets":
        _markets(store, summary, sample, label)


def _chokepoints(store: Store, summary: IngestSummary, sample, observed_on: str, source: str) -> None:
    sample, recovered = _stored_object(sample)
    if recovered:
        summary.notes.append(
            f"{source}: truncated JSON string; kept {recovered} complete feature objects and dropped the cut-off tail"
        )
    features = _find_key(sample, "features")
    for feature in preview_items(features):
        attributes = feature.get("attributes") if isinstance(feature.get("attributes"), dict) else feature
        name = attributes.get("portname") or attributes.get("name") or ""
        if not usable(name):
            continue
        meta = match_chokepoint(str(name))
        if not meta:
            summary.notes.append(f"unmapped chokepoint name {name}")
            continue
        day = str(attributes.get("date") or observed_on)
        tankers = as_float(attributes.get("n_tanker"))
        if tankers is None:
            continue
        store.add_observation(f"chokepoint:{meta['id']}:tankers", day, tankers, source, entity=meta["id"])
        if meta["id"] not in summary.chokepoints:
            summary.chokepoints.append(meta["id"])


def _earthquakes(store: Store, summary: IngestSummary, sample, source: str) -> None:
    features = _find_key(sample, "features")
    count = sample_length(features)
    store.add_observation("signal:earthquakes", _day_from_feature(features) or "unknown", count, source)
    for feature in preview_items(features):
        props = feature.get("properties") if isinstance(feature.get("properties"), dict) else {}
        mag = as_float(props.get("mag"))
        place = props.get("place") if usable(props.get("place")) else ""
        title = f"Earthquake M{mag} {place}".strip()
        when = _epoch_ms(props.get("time"))
        if mag is None:
            continue
        store.add_event(
            domain="disaster",
            title=title,
            summary=str(place),
            url=str(props.get("url") or "") if usable(props.get("url")) else "",
            occurred_at=when,
            source=source,
            category="disaster",
            country=_country_from_place(str(place)),
        )
        summary.article_count += 0
    summary.signals["earthquakes"] = float(count)


def _articles(store: Store, summary: IngestSummary, sample, source: str) -> None:
    articles = _find_key(sample, "articles")
    if articles is None:
        return
    for article in preview_items(articles):
        title = article.get("title")
        if not usable(title):
            continue
        url = article.get("url") if usable(article.get("url")) else ""
        country_name = article.get("sourcecountry") if usable(article.get("sourcecountry")) else ""
        when = _gdelt_date(str(article.get("seendate") or ""))
        store.add_event(
            domain="news",
            title=str(title),
            url=str(url),
            occurred_at=when,
            country=iso_from_name(str(country_name)),
            source=str(article.get("domain") or source),
            category="news",
            summary=str(country_name),
        )
        summary.article_count += 1
        if not summary.sample_headline:
            summary.sample_headline = str(title)
            summary.sample_url = str(url)


def _world_bank(store: Store, sample, source: str) -> None:
    rows = []
    if isinstance(sample, list):
        for part in sample:
            rows.extend(preview_items(part))
            if isinstance(part, dict) and "indicator" in part:
                rows.append(part)
    else:
        rows.extend(preview_items(sample))
    for row in rows:
        indicator = row.get("indicator") if isinstance(row.get("indicator"), dict) else {}
        series_id = indicator.get("id")
        value = as_float(row.get("value"))
        country = ""
        country_obj = row.get("country")
        if isinstance(country_obj, dict):
            country = str(country_obj.get("id") or "")
        year = str(row.get("date") or "")
        if not series_id or value is None or not year:
            continue
        store.add_observation(f"worldbank:{series_id}", year, value, source, entity=country)


def _debt(store: Store, sample, source: str) -> None:
    data = _find_key(sample, "data")
    for row in preview_items(data):
        value = as_float(row.get("tot_pub_debt_out_amt"))
        day = str(row.get("record_date") or "")
        if value is None or not day:
            continue
        store.add_observation("treasury:total_public_debt", day, value, source)


def _fao(store: Store, sample, source: str) -> None:
    if not isinstance(sample, dict):
        return
    lines = list(sample.get("lines") or []) + list(sample.get("tail") or [])
    latest: tuple[str, float] | None = None
    for line in lines:
        if not isinstance(line, str) or line.startswith("Date"):
            continue
        parts = line.split(",")
        if len(parts) < 2:
            continue
        day = parts[0].strip()
        value = as_float(parts[1])
        if value is None or not re.match(r"\d{4}-\d{2}", day):
            continue
        if latest is None or day > latest[0]:
            latest = (day, value)
    if latest:
        store.add_observation("fao:ffpi", latest[0], latest[1], source)


def _gps_rows(sample: dict) -> list:
    """Daily rows already stored on the sample.

    ``complete`` means ``lines`` is the file the collector kept, including a
    file that runs from the first stored day to the last. A preview that also
    has ``tail`` split the file and omitted the middle, so those ``lines``
    are not earlier days of the tail.
    """
    if sample.get("complete") is True or not sample.get("tail"):
        return list(sample.get("lines") or [])
    return list(sample.get("tail") or [])


def _gps(store: Store, sample, source: str) -> None:
    if not isinstance(sample, dict):
        return
    for line in _gps_rows(sample):
        if not isinstance(line, str) or line.startswith("date"):
            continue
        parts = line.split(",")
        if len(parts) < 3:
            continue
        value = as_float(parts[2])
        if value is None:
            continue
        store.add_observation("gps:bad_aircraft", parts[0].strip(), value, source)


def _crypto(store: Store, sample, observed_on: str, source: str) -> None:
    if not isinstance(sample, dict):
        return
    quotes = sample.get("quotes")
    if not isinstance(quotes, dict):
        return
    usd = quotes.get("USD") or quotes.get("usd")
    if not isinstance(usd, dict):
        return
    change = as_float(usd.get("market_cap_change_24h"))
    if change is None:
        change = as_float(usd.get("percent_change_24h"))
    if change is None:
        return
    store.add_observation("crypto:btc:market_cap_change_24h", observed_on, change, source)


def _unhcr(store: Store, sample, source: str) -> None:
    items = _find_key(sample, "items")
    for row in preview_items(items) if not isinstance(items, list) else [item for item in items if isinstance(item, dict)]:
        value = as_float(row.get("refugees"))
        year = str(row.get("year") or "")
        if value is None or not year:
            continue
        store.add_observation("unhcr:refugees", year, value, source, entity=str(row.get("coa_iso") or "world"))


def _markets(store: Store, summary: IngestSummary, sample, source: str) -> None:
    questions = []
    if isinstance(sample, list):
        questions.extend(preview_items(sample))
    elif isinstance(sample, dict):
        questions.extend(preview_items(sample.get("results")))
        if "question" in sample or "title" in sample:
            questions.append(sample)
        for value in sample.values():
            if isinstance(value, dict) and ("question" in value or "title" in value):
                questions.append(value)
            questions.extend(preview_items(value))
    for row in questions:
        title = _market_title(row)
        if title is None:
            continue
        probability = _probability(row)
        url = row.get("url") or ""
        if not usable(url) and usable(row.get("slug")):
            url = str(row.get("slug"))
        store.add_event(
            domain="market",
            title=str(title),
            url=str(url) if usable(url) else "",
            occurred_at=str(row.get("endDate") or row.get("published_at") or ""),
            source=source,
            category="prediction_market",
            summary="" if probability is None else f"probability={probability}",
        )
        if probability is not None:
            ident = str(row.get("id") or hashlib.sha256(str(title).encode("utf-8")).hexdigest()[:12])
            store.add_forecast(
                {
                    "id": f"mkt_{ident}",
                    "domain": "prediction_market",
                    "region": "",
                    "title": str(title),
                    "probability": probability,
                    "url": str(url) if usable(url) else "",
                    "created_at": str(row.get("published_at") or row.get("startDate") or ""),
                    "resolved": 0,
                    "outcome": None,
                }
            )


def _flight_count(sample) -> float | None:
    if not isinstance(sample, dict):
        return None
    aircraft = sample.get("ac")
    if aircraft is None:
        return None
    return float(sample_length(aircraft))


def _count_signals(store: Store, summary: IngestSummary, snapshots: dict[str, dict], observed_on: str) -> None:
    news = 0
    for operation_id in ("ListNewsPool", "SearchGdeltDocuments"):
        document = snapshots.get(operation_id) or {}
        for call in document.get("calls") or []:
            articles = _find_key(call.get("sample"), "articles")
            news += sample_length(articles) if articles is not None else 0
    if news:
        store.add_observation("signal:gdelt_articles", observed_on, news, "snapshots")
        summary.signals["gdelt_articles"] = float(news)
    gps = store.observations("gps:bad_aircraft")
    if gps:
        summary.signals["gps_bad_aircraft"] = gps[-1][1]
    china = 0
    for row in store.list_events(domain="news", limit=500):
        if "china" in row["title"].lower() or "chinese" in row["title"].lower():
            china += 1
    store.add_observation("proxy:china:headlines", observed_on, china, "snapshots")
    summary.signals["china_headlines"] = float(china)


def _market_title(row: dict) -> str | None:
    question = row.get("question")
    if isinstance(question, str) and usable(question):
        return question
    if isinstance(question, dict):
        nested = question.get("title") or question.get("question")
        if isinstance(nested, str) and usable(nested):
            return nested
    title = row.get("title")
    if isinstance(title, str) and usable(title):
        return title
    return None


def _probability(row: dict) -> float | None:
    for key in ("probability", "community_prediction", "q2"):
        value = as_float(row.get(key))
        if value is not None:
            return value / 100 if value > 1 else value
    prices = row.get("outcomePrices")
    parsed = None
    if isinstance(prices, str) and usable(prices):
        try:
            parsed = json.loads(prices)
        except json.JSONDecodeError:
            parsed = None
    elif isinstance(prices, list):
        parsed = prices
    if isinstance(parsed, list) and parsed:
        value = as_float(parsed[0])
        if value is not None:
            return value / 100 if value > 1 else value
    return None


def _stored_object(sample):
    """Return a dict or list, and how many feature objects were recovered from a cut-off string."""
    if not isinstance(sample, str):
        return sample, 0
    try:
        return json.loads(sample), 0
    except json.JSONDecodeError:
        features = _complete_objects_after(sample, '"features"')
        if not features:
            return None, 0
        return {"features": features}, len(features)


def _complete_objects_after(text: str, marker: str) -> list:
    idx = text.find(marker)
    if idx < 0:
        return []
    bracket = text.find("[", idx)
    if bracket < 0:
        return []
    decoder = json.JSONDecoder()
    position = bracket + 1
    found = []
    while position < len(text):
        while position < len(text) and text[position] in " \t\r\n,":
            position += 1
        if position >= len(text) or text[position] == "]":
            break
        try:
            obj, end = decoder.raw_decode(text, position)
        except json.JSONDecodeError:
            break
        if isinstance(obj, dict):
            found.append(obj)
        position = end
    return found


def _looks_like_articles(sample) -> bool:
    articles = _find_key(sample, "articles")
    return articles is not None


def _find_key(node, key: str):
    if isinstance(node, dict):
        if key in node:
            return node[key]
        for value in node.values():
            found = _find_key(value, key)
            if found is not None:
                return found
    if isinstance(node, list):
        for value in node:
            found = _find_key(value, key)
            if found is not None:
                return found
    return None


def _day(value: str) -> str:
    if not value:
        return ""
    return value[:10]


def _gdelt_date(value: str) -> str:
    match = re.match(r"(\d{4})(\d{2})(\d{2})T", value)
    if not match:
        return value
    return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"


def _epoch_ms(value) -> str:
    number = as_float(value)
    if number is None:
        return ""
    if number > 10_000_000_000:
        number = number / 1000
    try:
        return datetime.fromtimestamp(number, timezone.utc).date().isoformat()
    except (OverflowError, OSError, ValueError):
        return ""


def _day_from_feature(features) -> str:
    for feature in preview_items(features):
        props = feature.get("properties") if isinstance(feature.get("properties"), dict) else {}
        when = _epoch_ms(props.get("time"))
        if when:
            return when
    return ""


def _country_from_place(place: str) -> str:
    if "," not in place:
        return ""
    tail = place.split(",")[-1].strip()
    return iso_from_name(tail)

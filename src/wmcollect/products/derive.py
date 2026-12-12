"""Turn ingested snapshot rows into history the analogue handlers read."""

from __future__ import annotations

import re

from wmcollect.products.context import Context
from wmcollect.products.ops_rest import _macro_resilience
from wmcollect.products.reference import EXPOSURE, REGIONS, country_name


def derive(ctx: Context) -> None:
    _stories(ctx)
    _regimes(ctx)
    _countries(ctx)
    _alerts(ctx)
    ctx.store.commit()


def _stories(ctx: Context) -> None:
    groups: dict[str, list] = {}
    for row in ctx.store.list_events(domain="news", limit=500):
        key = re.sub(r"\s+", " ", row["title"].lower()).strip()
        groups.setdefault(key, []).append(row)
    for key, rows in groups.items():
        publishers = sorted({row["source"] for row in rows if row["source"]})
        label = "corroborated" if len(publishers) >= 2 else "singlePublisher"
        ctx.store.remember_story(key, label, publishers, rows[0]["title"], rows[0]["url"] or "", ctx.now)


def _regimes(ctx: Context) -> None:
    events = ctx.store.list_events(limit=500)
    for region_id, region in REGIONS.items():
        mentions = 0
        for iso2 in region["countries"]:
            name = country_name(iso2).lower()
            for row in events:
                if row["country"] == iso2 or (name and name in row["title"].lower()):
                    mentions += 1
        if mentions >= 3:
            label = "stressed"
        elif mentions >= 1:
            label = "watch"
        else:
            label = "quiet"
        ctx.store.record_regime(region_id, ctx.day, label, f"{mentions} stored events named countries in this region")


def _countries(ctx: Context) -> None:
    events = ctx.store.list_events(limit=500)
    for iso2 in sorted(set(EXPOSURE) | {"US"}):
        name = country_name(iso2).lower()
        mentions = 0
        for row in events:
            if row["country"] == iso2 or (name and name in row["title"].lower()):
                mentions += 1
        cii = min(100.0, mentions * 12.0)
        resilience = _macro_resilience(ctx, iso2)
        ctx.store.save_country_point(
            iso2,
            ctx.day,
            cii,
            resilience,
            {"mentions": mentions, "ciiRule": "12 points per matching stored event, capped at 100"},
        )


def _alerts(ctx: Context) -> None:
    points = [(day, value) for day, value in ctx.store.observations("gps:bad_aircraft") if day <= ctx.day]
    if len(points) >= 3:
        earlier = sorted(value for _, value in points[:-1])
        median = earlier[len(earlier) // 2]
        latest_day, latest = points[-1]
        if median and latest >= 1.5 * median:
            ctx.store.add_alert(
                f"gps:{latest_day}",
                f"GPS bad-aircraft count {latest:g} is at least 1.5 times the median of earlier stored days",
                "gps:bad_aircraft",
                ctx.now,
            )
    for row in ctx.store.list_events(domain="disaster", limit=50):
        title = row["title"]
        if "M" not in title:
            continue
        try:
            magnitude = float(title.split("M", 1)[1].split()[0])
        except (IndexError, ValueError):
            continue
        if magnitude >= 6:
            ctx.store.add_alert(f"quake:{row['id']}", title, "earthquake", ctx.now, row["url"] or "")

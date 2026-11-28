#!/usr/bin/env python3
"""Download our copy of the USGS earthquake catalog for each region.

Writes public/quakes/data/<region>.csv (one row per earthquake, oldest first)
and fetched.json (when the download was made).
The whole catalog is re-read every run, because USGS revises magnitudes and
locations of past events; a file is only replaced once its download finishes.

Standard library only.  Usage: fetch.py [region-id ...]
"""
import csv
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from regions import RADIUS_KM, REGIONS, START

API = "https://earthquake.usgs.gov/fdsnws/event/1/query"
OUT = Path(__file__).resolve().parents[2] / "public" / "quakes" / "data"
FIELDS = ["time", "latitude", "longitude", "depth", "mag", "magType", "id", "place"]
LIMIT = 20000  # USGS refuses queries that match more events than this


def query_url(region, start, end, fmt="csv"):
    return API + "?" + urllib.parse.urlencode({
        "format": fmt, "starttime": start, "endtime": end,
        "minmagnitude": region["min_mag"], "latitude": region["lat"],
        "longitude": region["lon"], "maxradiuskm": RADIUS_KM,
        "eventtype": "earthquake", "orderby": "time-asc",
    })


def get(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "quake-trends/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code == 400:  # too many events for one query
                raise
            err = e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            err = e
        time.sleep(5 * 2 ** attempt)
    raise RuntimeError(f"USGS did not answer: {err}")


def fetch_span(region, start, end):
    """Rows between two dates, splitting the span when USGS says it is too big."""
    try:
        rows = list(csv.DictReader(io.StringIO(get(query_url(region, start, end)))))
        if len(rows) < LIMIT:
            return rows
    except urllib.error.HTTPError:
        pass
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    if (b - a).days < 2:
        raise RuntimeError(f"more than {LIMIT} events in {start}..{end}")
    mid = (a + (b - a) // 2).isoformat()
    return fetch_span(region, start, mid) + fetch_span(region, mid, end)


def clean(row):
    try:
        mag = float(row["mag"])
        lat, lon = float(row["latitude"]), float(row["longitude"])
    except (TypeError, ValueError):
        return None
    depth = row["depth"]
    try:
        depth = f"{float(depth):.1f}"
    except (TypeError, ValueError):
        depth = ""
    return {"time": row["time"][:19] + "Z", "latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}",
            "depth": depth, "mag": f"{mag:.2f}", "magType": row["magType"], "id": row["id"],
            "place": row["place"]}


def main(ids):
    OUT.mkdir(parents=True, exist_ok=True)
    end = (datetime.now(timezone.utc).date() + timedelta(days=1)).isoformat()
    for region in REGIONS:
        if ids and region["id"] not in ids:
            continue
        seen, rows = set(), []
        y0 = int(START[:4])
        for y in range(y0, int(end[:4]) + 1, 10):
            a, b = max(START, f"{y}-01-01"), min(end, f"{y + 10}-01-01")
            for raw in fetch_span(region, a, b):
                row = clean(raw)
                if row and row["id"] not in seen:
                    seen.add(row["id"])
                    rows.append(row)
        rows.sort(key=lambda r: (r["time"], r["id"]))
        path = OUT / f"{region['id']}.csv"
        old = sum(1 for _ in open(path)) - 1 if path.exists() else 0
        if len(rows) < 0.9 * old:
            raise RuntimeError(f"{region['id']}: {len(rows)} rows, had {old}; keeping the old file")
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        tmp.replace(path)
        print(f"{region['id']}: {len(rows)} earthquakes, {rows[0]['time']} to {rows[-1]['time']}")
    if not ids:  # the analysis measures "the last 12 months" back from this moment
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
        (OUT / "fetched.json").write_text(json.dumps({"fetched": stamp}) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])

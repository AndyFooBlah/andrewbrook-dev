#!/usr/bin/env python3
"""Turn our copy of the catalog into the numbers behind /quakes/.

Reads public/quakes/data/<region>.csv, writes public/quakes/data/analysis.json.
Standard library only.  Methods are described on the page itself (the
"How this works" section) and in scripts/quakes/README.md.
"""
import csv
import json
import math
from bisect import bisect_left, bisect_right
from datetime import datetime, timedelta, timezone
from pathlib import Path

from regions import RADIUS_KM, REGIONS, START

DATA = Path(__file__).resolve().parents[2] / "public" / "quakes" / "data"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
MONTH = 365.25 / 12
Z95, Z997 = 1.959964, 2.967738        # two-sided 95% and 99.7%
Q95, Q997 = (0.025, 0.975), (0.0015, 0.9985)
RECENT_YEARS = 5                      # "the last few years" for notable sequences
SWARM_KM, SWARM_DAYS, SWARM_MIN = 5.0, 7.0, 5


# ---------- small statistics helpers ----------

def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def count_quantiles(mean, disp, qs):
    """Quantiles of a count with this mean; variance = disp * mean
    (Poisson when disp is 1, negative binomial when it is larger)."""
    if mean <= 0:
        return [0 for _ in qs]
    if disp > 1.02:
        r = mean / (disp - 1)
        p = r / (r + mean)
        logpmf = lambda k: (math.lgamma(k + r) - math.lgamma(r) - math.lgamma(k + 1)
                            + r * math.log(p) + k * math.log(1 - p))
    else:
        logpmf = lambda k: -mean + k * math.log(mean) - math.lgamma(k + 1)
    out, cum, k, todo = [], 0.0, 0, sorted(qs)
    while todo and k < 100000:
        cum += math.exp(logpmf(k))
        while todo and cum >= todo[0]:
            out.append(k)
            todo.pop(0)
        k += 1
    return out + [k] * len(todo)


def dispersion(counts):
    n = len(counts)
    mean = sum(counts) / n
    if n < 3 or mean == 0:
        return 1.0
    var = sum((c - mean) ** 2 for c in counts) / (n - 1)
    return max(1.0, var / mean)


def status_of(value, lo95, hi95, lo997, hi997):
    if value < lo997 or value > hi997:
        return "signal"
    if value < lo95 or value > hi95:
        return "unusual"
    return "noise"


def mann_kendall(ys):
    """Kendall trend test and Theil-Sen slope with confidence limits."""
    n = len(ys)
    s, slopes = 0, []
    for i in range(n - 1):
        for j in range(i + 1, n):
            d = ys[j] - ys[i]
            s += (d > 0) - (d < 0)
            slopes.append(d / (j - i))
    slopes.sort()
    ties = {}
    for y in ys:
        ties[y] = ties.get(y, 0) + 1
    var = (n * (n - 1) * (2 * n + 5) - sum(t * (t - 1) * (2 * t + 5) for t in ties.values())) / 18
    sd = math.sqrt(var) if var > 0 else 0
    z = 0 if sd == 0 or s == 0 else (s - (1 if s > 0 else -1)) / sd
    p = 2 * (1 - phi(abs(z)))
    med = slopes[len(slopes) // 2] if len(slopes) % 2 else (slopes[len(slopes) // 2 - 1] + slopes[len(slopes) // 2]) / 2

    def limits(zc):
        c = zc * sd
        lo = max(0, int(round((len(slopes) - c) / 2)) - 1)
        hi = min(len(slopes) - 1, int(round((len(slopes) + c) / 2)))
        return slopes[lo], slopes[hi]
    return {"slope": med, "p": p, "ci95": limits(Z95), "ci997": limits(Z997)}


def b_value(mags, mc):
    """Aki-Utsu maximum-likelihood b-value; magnitudes are reported to 0.01."""
    m = [x for x in mags if x >= mc]
    if len(m) < 30:
        return None
    b = math.log10(math.e) / (sum(m) / len(m) - (mc - 0.005))
    return {"b": b, "se": b / math.sqrt(len(m)), "n": len(m)}


# ---------- catalog ----------

def km(lat1, lon1, lat2, lon2):
    x = (lon2 - lon1) * math.cos(math.radians((lat1 + lat2) / 2))
    return 111.19 * math.hypot(lat2 - lat1, x)


def load(region):
    ev = []
    for r in csv.DictReader(open(DATA / f"{region['id']}.csv")):
        t = datetime.strptime(r["time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        ev.append({"t": (t - EPOCH).total_seconds() / 86400, "m": float(r["mag"]),
                   "lat": float(r["latitude"]), "lon": float(r["longitude"]),
                   "depth": float(r["depth"]) if r["depth"] else None,
                   "id": r["id"], "place": tidy_place(r["place"])})
    ev.sort(key=lambda e: e["t"])
    return ev


def tidy_place(p):
    p = p.strip()
    for a, b in ((", California", ", CA"), (", Washington", ", WA"), (", New Jersey", ", NJ"),
                 (", New York", ", NY"), (", Connecticut", ", CT"), (", Pennsylvania", ", PA")):
        p = p.replace(a, b)
    return " ".join(p.replace("km", " km").split())


def short_place(p):
    """'The 1989 Loma Prieta, CA Earthquake' -> 'Loma Prieta'; '5 km SW of Malibu, CA' -> 'Malibu'."""
    import re
    p = re.sub(r"^(The )?\d{4} ", "", p)
    p = re.sub(r",? ?earthquakes?.*$", "", p, flags=re.I)
    p = re.sub(r"^\d+ ?km [NSEW]* ?of ", "", p)
    return re.sub(r", [A-Z]{2}$", "", p).strip()


def gk_window(m):
    """Gardner & Knopoff (1974) aftershock window: km and days."""
    d = 10 ** (0.1238 * m + 0.983)
    t = 10 ** (0.032 * m + 2.7389) if m >= 6.5 else 10 ** (0.5409 * m - 0.547)
    return d, t


def decluster(ev):
    """Label every event with the sequence it belongs to.

    Step 1, Gardner-Knopoff: working from the largest earthquake down, every
    smaller earthquake inside its distance-and-time window joins its sequence.
    Step 2, swarms: what is left is chained together when neighbours are within
    SWARM_KM and SWARM_DAYS of each other; a chain of SWARM_MIN or more is one
    swarm.  Each sequence keeps its largest earthquake as the 'background' event.
    """
    n = len(ev)
    ts = [e["t"] for e in ev]
    root = [-1] * n                      # index of the sequence's largest event; -1 = is a root
    done = [False] * n
    for i in sorted(range(n), key=lambda i: (-ev[i]["m"], ev[i]["t"])):
        if root[i] != -1:
            continue
        done[i] = True
        d, t = gk_window(ev[i]["m"])
        for j in range(bisect_left(ts, ts[i] - t / 10), bisect_right(ts, ts[i] + t)):
            if j != i and root[j] == -1 and not done[j] and \
                    km(ev[i]["lat"], ev[i]["lon"], ev[j]["lat"], ev[j]["lon"]) <= d:
                root[j] = i
    survivors = [i for i in range(n) if root[i] == -1]
    parent = {i: i for i in survivors}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a_pos, a in enumerate(survivors):
        for b in survivors[a_pos + 1:]:
            if ts[b] - ts[a] > SWARM_DAYS:
                break
            if km(ev[a]["lat"], ev[a]["lon"], ev[b]["lat"], ev[b]["lon"]) <= SWARM_KM:
                parent[find(a)] = find(b)
    groups = {}
    for i in survivors:
        groups.setdefault(find(i), []).append(i)
    chained = set()
    for members in groups.values():
        if len(members) >= SWARM_MIN:
            top = max(members, key=lambda i: (ev[i]["m"], -ev[i]["t"]))
            chained.add(top)
            for i in members:
                if i != top:
                    root[i] = top
    for i in range(n):                   # followers of a merged root follow it to the new root
        if root[i] != -1 and root[root[i]] != -1:
            root[i] = root[root[i]]
    return root, chained


def sequences(ev, root, chained):
    members = {}
    for i, r in enumerate(root):
        members.setdefault(i if r == -1 else r, []).append(i)
    out = {}
    for r, idx in members.items():
        if len(idx) < 2:
            continue
        mags = sorted((ev[i]["m"] for i in idx), reverse=True)
        # A swarm has no dominant earthquake: its two largest are close in size.
        swarm = (len(idx) >= 8 and mags[0] - mags[1] < 0.5) or (r in chained and mags[0] - mags[1] < 1.0)
        out[r] = {"root": r, "n": len(idx), "n3": sum(1 for m in mags if m >= 3),
                  "start": ev[idx[0]]["t"], "end": ev[idx[-1]]["t"],
                  "mag": mags[0], "second": mags[1], "kind": "swarm" if swarm else "mainshock"}
    return out


# ---------- per-region analysis ----------

def analyse(region, now):
    ev = load(region)
    mc = region["min_mag"]
    root, chained = decluster(ev)
    seqs = sequences(ev, root, chained)
    bg = [r == -1 for r in root]
    ts = [e["t"] for e in ev]
    end = now
    start = (datetime.fromisoformat(START).replace(tzinfo=timezone.utc) - EPOCH).days
    first_complete = (datetime(region["complete_from"], 1, 1, tzinfo=timezone.utc) - EPOCH).days

    # Monthly bins counted back from the data date, so the newest bin is always whole.
    nbins = int((end - start) / MONTH)
    edge = lambda k: end - (nbins - k) * MONTH          # left edge of bin k
    thresholds = [mc, 3.0] if mc < 3 else [mc]
    monthly = {}
    for th in thresholds:
        raw, back = [0] * nbins, [0] * nbins
        for e, is_bg in zip(ev, bg):
            k = int((e["t"] - edge(0)) // MONTH)
            if e["m"] >= th and 0 <= k < nbins:
                raw[k] += 1
                back[k] += is_bg
        monthly[f"{th:g}"] = {"all": raw, "background": back}
    k0 = next(k for k in range(nbins) if edge(k) >= first_complete)
    k0 += (nbins - k0) % 12                             # whole 12-month blocks up to now

    def blocks(series, size):
        return [sum(series[k:k + size]) for k in range(nbins - size, k0 - 1, -size)][::-1]

    bands = {}
    for th, s in monthly.items():
        bands[th] = {}
        for size in (3, 12):
            c = blocks(s["background"], size)
            mean, disp = sum(c) / len(c), dispersion(c)
            lo95, hi95 = count_quantiles(mean, disp, Q95)
            lo997, hi997 = count_quantiles(mean, disp, Q997)
            bands[th][str(size)] = {"mean": mean, "dispersion": disp, "lo95": lo95, "hi95": hi95,
                                    "lo997": lo997, "hi997": hi997, "blocks": len(c)}
    annual = blocks(monthly[f"{mc:g}"]["background"], 12)
    annual_all = blocks(monthly[f"{mc:g}"]["all"], 12)
    years = len(annual)

    gauges = []

    def count_gauge(key, label, th, size, note):
        b = bands[f"{th:g}"][str(size)]
        if b["mean"] < 1:
            return
        v = sum(monthly[f"{th:g}"]["background"][-size:])
        gauges.append({"key": key, "label": label, "value": v, "expected": b["mean"],
                       "lo95": b["lo95"], "hi95": b["hi95"], "lo997": b["lo997"], "hi997": b["hi997"],
                       "status": status_of(v, b["lo95"], b["hi95"], b["lo997"], b["hi997"]),
                       "unit": "quakes", "digits": 0, "note": note})

    count_gauge("bg12", f"Background M{mc:g}+ quakes, last 12 months", mc, 12,
                f"Range from {bands[f'{mc:g}']['12']['blocks']} earlier 12-month periods.")
    count_gauge("bg3", f"Background M{mc:g}+ quakes, last 3 months", mc, 3,
                "Shorter window: reacts faster, and is noisier.")
    if mc < 3:
        count_gauge("bg12m3", "Background M3+ quakes, last 12 months", 3.0, 12,
                    "Larger quakes only, which the network has never missed.")

    # Trend in the yearly background count.
    trends = []
    for span in (years, 20, 10):
        if span > years or (span != years and span >= years):
            continue
        ys = annual[-span:]
        mean = sum(ys) / len(ys)
        if mean < 5:                      # too few quakes a year for a slope to mean anything
            continue
        mk = mann_kendall(ys)
        pct = lambda x: 100 * x / mean
        t = {"years": span, "slope": pct(mk["slope"]), "p": mk["p"],
             "lo95": pct(mk["ci95"][0]), "hi95": pct(mk["ci95"][1]),
             "lo997": pct(mk["ci997"][0]), "hi997": pct(mk["ci997"][1])}
        t["status"] = "signal" if t["lo997"] > 0 or t["hi997"] < 0 else \
            "unusual" if t["lo95"] > 0 or t["hi95"] < 0 else "noise"
        trends.append(t)
        gauges.append({"key": f"trend{span}", "label": f"Trend in yearly background count, last {span} years",
                       "value": t["slope"], "expected": 0, "lo95": t["lo95"],
                       "hi95": t["hi95"], "lo997": t["lo997"], "hi997": t["hi997"], "status": t["status"],
                       "unit": "% per year", "digits": 1, "kind": "interval",
                       "note": f"Theil-Sen slope with its uncertainty; Mann-Kendall p = {mk['p']:.2f}."})

    # Moderate quakes in the last five years, against the long-run rate.
    mm = region["moderate_mag"]
    span_days = years * 365.25
    n_mod_all = sum(1 for e, b in zip(ev, bg) if b and e["m"] >= mm and e["t"] > end - span_days)
    n_mod_5 = sum(1 for e, b in zip(ev, bg) if b and e["m"] >= mm and e["t"] > end - 5 * 365.25)
    exp5 = n_mod_all / years * 5
    if exp5 >= 1:
        lo95, hi95 = count_quantiles(exp5, 1, Q95)
        lo997, hi997 = count_quantiles(exp5, 1, Q997)
        gauges.append({"key": "moderate", "label": f"M{mm:g}+ quakes (aftershocks excluded), last 5 years",
                       "value": n_mod_5, "expected": exp5, "lo95": lo95, "hi95": hi95, "lo997": lo997,
                       "hi997": hi997, "status": status_of(n_mod_5, lo95, hi95, lo997, hi997),
                       "unit": "quakes", "digits": 0,
                       "note": f"Long-run rate is {n_mod_all / years:.1f} a year."})

    # Magnitudes: is the mix of small and large quakes changing?
    complete = [e for e in ev if e["t"] > end - span_days]
    long_b = b_value([e["m"] for e in complete], mc)
    b_periods = []
    for k in range(years // 5, 0, -1):
        a, z = end - k * 5 * 365.25, end - (k - 1) * 5 * 365.25
        bv = b_value([e["m"] for e in ev if a < e["t"] <= z], mc)
        b_periods.append({"from": a, "to": z, **(bv or {"b": None, "se": None, "n": sum(1 for e in ev if a < e["t"] <= z)})})
    recent_b = b_value([e["m"] for e in ev if e["t"] > end - 2 * 365.25], mc)
    # Noise band: how much the b-value has moved between earlier 24-month periods.
    past_b = []
    for k in range(years // 2, 1, -1):
        bv = b_value([e["m"] for e in ev if end - 2 * k * 365.25 < e["t"] <= end - 2 * (k - 1) * 365.25], mc)
        if bv:
            past_b.append(bv["b"])
    if recent_b and len(past_b) >= 8:
        centre = sum(past_b) / len(past_b)
        sd = math.sqrt(sum((x - centre) ** 2 for x in past_b) / (len(past_b) - 1))
        g = {"key": "b", "label": "Mix of small and large quakes (b-value), last 24 months", "value": recent_b["b"],
             "expected": centre, "lo95": centre - Z95 * sd, "hi95": centre + Z95 * sd,
             "lo997": centre - Z997 * sd, "hi997": centre + Z997 * sd, "unit": "", "digits": 2,
             "low_means": "more large quakes than usual", "high_means": "fewer large quakes than usual",
             "note": f"From {recent_b['n']} quakes; range from {len(past_b)} earlier 24-month periods. "
                     "Lower means relatively more large quakes."}
        g["status"] = status_of(g["value"], g["lo95"], g["hi95"], g["lo997"], g["hi997"])
        gauges.append(g)

    # Largest quake each year against what the long-run rate and b-value predict.
    # Fitted to background quakes only: a year's largest quake is nearly always a
    # mainshock, and aftershock-heavy years would otherwise inflate the rate.
    complete_bg = [e["m"] for e, b in zip(ev, bg) if b and e["t"] > end - span_days]
    bg_b = b_value(complete_bg, mc)
    rate = len(complete_bg) / years
    gr = None
    yearly_max = []
    for k in range(years, 0, -1):
        a, z = end - k * 365.25, end - (k - 1) * 365.25
        inside = [e for e in ev if a < e["t"] <= z]
        top = max(inside, key=lambda e: e["m"]) if inside else None
        yearly_max.append({"to": z, "mag": top["m"] if top else None, "place": top["place"] if top else None,
                           "t": top["t"] if top else None})
    if bg_b:
        b = bg_b["b"]
        max_q = lambda q: mc + math.log10(rate / -math.log(q)) / b     # quantile of a year's largest quake
        gr = {"b": b, "rate": rate, "median": max_q(0.5), "lo95": max_q(Q95[0]), "hi95": max_q(Q95[1]),
              "lo997": max_q(Q997[0]), "hi997": max_q(Q997[1])}
        v = yearly_max[-1]["mag"]
        if v is not None:
            gauges.append({"key": "max", "label": "Largest quake, last 12 months", "value": v,
                           "expected": gr["median"], "lo95": gr["lo95"], "hi95": gr["hi95"],
                           "lo997": gr["lo997"], "hi997": gr["hi997"], "unit": "magnitude", "digits": 1,
                           "prefix": "M", "status": status_of(v, gr["lo95"], gr["hi95"], gr["lo997"], gr["hi997"]),
                           "note": f"{yearly_max[-1]['place']}. Range from the long-run size distribution."})

    def every(m):
        """Average years between quakes at least this large, from the long-run fit."""
        return None if not gr else 1 / (gr["rate"] * 10 ** (-gr["b"] * (m - mc)))

    # Sequences worth a label: recent ones, and the M6+ of the last fifty years.
    def describe(e, i, seq):
        d, _ = gk_window(e["m"])
        after = [x for x in ev[i + 1:bisect_right(ts, e["t"] + 30)]
                 if km(e["lat"], e["lon"], x["lat"], x["lon"]) <= d]
        return {"id": e["id"], "t": e["t"], "mag": e["m"], "place": e["place"], "depth": e["depth"],
                "name": short_place(e["place"]),
                "lat": e["lat"], "lon": e["lon"],
                "kind": seq["kind"] if seq else "single", "n": seq["n"] if seq else 1,
                "days": (seq["end"] - seq["start"]) if seq else 0,
                "start": seq["start"] if seq else e["t"], "end": seq["end"] if seq else e["t"],
                "after30": len(after), "after30m3": sum(1 for x in after if x["m"] >= 3),
                "largest_after": max((x["m"] for x in after), default=None),
                "ongoing": end - e["t"] < 30, "every_years": every(e["m"])}

    year_max = sorted(y["mag"] for y in yearly_max if y["mag"] is not None)
    typical_max = year_max[len(year_max) // 2] if year_max else mc
    recent_from = end - RECENT_YEARS * 365.25
    notable = []
    for i, e in enumerate(ev):
        if root[i] != -1 or e["t"] < recent_from:
            continue
        seq = seqs.get(i)
        if e["m"] > typical_max or (seq and seq["n"] >= 10):
            notable.append(describe(e, i, seq))
    notable.sort(key=lambda s: (-s["mag"], -s["n"]))
    notable = sorted(notable[:8], key=lambda s: s["t"])
    big = [describe(e, i, seqs.get(i if root[i] == -1 else root[i]) if root[i] == -1 else None)
           for i, e in enumerate(ev) if e["m"] >= 6]
    top_i = max(range(len(ev)), key=lambda i: ev[i]["m"])
    largest = describe(ev[top_i], top_i, seqs.get(top_i))
    for s in notable + big + [largest]:
        s["energy_vs_largest"] = 10 ** (1.5 * (s["mag"] - largest["mag"]))

    # Points for the timeline: everything in the last few years, M3+ before that.
    # Busy regions keep only M3+ before that, so the page stays small.
    older_min = mc if len(ev) < 4000 else max(mc, 3.0)
    points = [[round(e["t"], 3), e["m"], 1 if b else 0, e["place"] if e["m"] >= 3.5 else ""]
              for e, b in zip(ev, bg) if e["t"] >= recent_from or e["m"] >= older_min]

    for g in gauges:
        if g["status"] != "noise":
            mid = 0 if g.get("kind") == "interval" else g["expected"]
            ref = (g["lo95"] + g["hi95"]) / 2 if g.get("kind") == "interval" else g["value"]
            g["direction"] = "high" if ref > mid else "low"
    order = {"noise": 0, "unusual": 1, "signal": 2}
    worst = max((g["status"] for g in gauges), key=order.get, default="noise")
    return {
        "id": region["id"], "name": region["name"], "centre": region["centre"],
        "lat": region["lat"], "lon": region["lon"], "min_mag": mc, "moderate_mag": mm,
        "complete_from": region["complete_from"], "events": len(ev),
        "last_event": ev[-1]["t"], "first_bin": edge(0), "bin_days": MONTH, "first_band_bin": k0,
        "monthly": monthly, "bands": bands, "annual": {"background": annual, "all": annual_all},
        "background_share": sum(bg) / len(bg),
        "trends": trends, "gauges": gauges, "status": worst,
        "b": {"long": long_b, "periods": b_periods, "recent": recent_b}, "gr": gr,
        "yearly_max": yearly_max, "notable": notable, "m6": big, "largest": largest,
        "points": points, "points_recent_from": recent_from, "points_older_min": older_min,
        "source": "https://earthquake.usgs.gov/fdsnws/event/1/query?" + "&".join([
            "format=csv", f"starttime={START}", f"minmagnitude={mc}", f"latitude={region['lat']}",
            f"longitude={region['lon']}", f"maxradiuskm={RADIUS_KM}", "eventtype=earthquake", "orderby=time-asc"]),
    }


def main():
    stamp = json.loads((DATA / "fetched.json").read_text())["fetched"]
    now = datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    now_days = (now - EPOCH).total_seconds() / 86400
    out = {"generated": now.strftime("%Y-%m-%dT%H:%MZ"), "now": now_days, "radius_km": RADIUS_KM,
           "start": START, "regions": [analyse(r, now_days) for r in REGIONS]}

    def rounded(o):
        if isinstance(o, float):
            return round(o, 4)
        if isinstance(o, dict):
            return {k: rounded(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [rounded(v) for v in o]
        return o
    path = DATA / "analysis.json"
    path.write_text(json.dumps(rounded(out), separators=(",", ":")) + "\n")
    for r in out["regions"]:
        print(f"{r['id']}: {r['events']} quakes, {r['background_share']:.0%} background, status {r['status']}")
        for g in r["gauges"]:
            print(f"   {g['status']:8s} {g['label']}: {g['value']:.2f}  (95%: {g['lo95']:.2f} to {g['hi95']:.2f})")
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

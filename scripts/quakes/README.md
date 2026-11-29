# Quakes: earthquake trends near four cities

Behind [/quakes/](https://andrewbrook.dev/quakes/), introduced by the post
[More alerts, not more earthquakes](https://andrewbrook.dev/writing/more-alerts-not-more-earthquakes/).

| File | What it does |
|---|---|
| `regions.py` | The four 100 km circles, and the magnitude and start year each is analysed from. |
| `fetch.py` | Downloads the USGS catalog for each circle to `public/quakes/data/<region>.csv`. |
| `analyze.py` | Reads those files and writes `public/quakes/data/analysis.json`, which the page draws. |

Both scripts use only the Python standard library.

```sh
python3 scripts/quakes/fetch.py      # about 10 seconds
python3 scripts/quakes/analyze.py    # about 1 second
```

`.github/workflows/quakes-refresh.yml` runs both every Monday, commits the
result and dispatches the deploy. Run it by hand from the Actions tab for an
immediate refresh. Everything under `public/quakes/data/` is generated: never
hand-edit it.

## Method, briefly

- **Sequences.** Gardner-Knopoff (1974) windows from the largest earthquake
  down, then leftover earthquakes within 5 km and 7 days of each other are
  chained, and a chain of five or more is a swarm. Each sequence keeps its
  largest earthquake; those plus the isolated earthquakes are the *background*.
- **Usual ranges.** Counts: negative binomial fitted to the same count in every
  earlier 12-month (or 3-month) block since `complete_from`. b-value: spread
  across earlier 24-month blocks. Largest quake: Gutenberg-Richter, fitted to
  background earthquakes.
- **Verdicts.** Inside the 95% range is noise, outside it is unusual, outside
  the 99.7% range is a signal. Trends are Theil-Sen slopes with Mann-Kendall
  confidence limits, and a signal only if the 99.7% limits exclude zero.

## Adding a region

Add an entry to `regions.py` and run both scripts. Check the catalog is
complete at `min_mag` from `complete_from` first: count earthquakes per
half-magnitude bin per five years and look for a floor that rises over time.
New York fails that test before 2001.

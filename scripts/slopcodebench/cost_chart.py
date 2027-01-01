#!/usr/bin/env python3
"""Draw the SlopCodeBench post's cost chart from the public repo's data.

Usage: cost_chart.py   (needs matplotlib, and slopcodebench-revisited checked
out next to this repo). Writes public/charts/slopcodebench-revisited/cost.svg.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT.parent / "slopcodebench-revisited/results/report/data.json"
OUT = ROOT / "public/charts/slopcodebench-revisited/cost.svg"
STAGES = 93
BLUE, ORANGE, INK = "#257de0", "#f47230", "#191919"
NAMES = {
    "Opus 5.6": "Opus 5.6", "Opus 5.5": "Opus 5.5", "Fable 5.2": "Fable 5.2",
    "GPT-6.3 Astra": "GPT-6.3 Astra", "Gemini 4 Neon": "Gemini 4 Neon",
    "Gemini Helium": "Gemini Helium", "DeepSeek V4.1 Flash": "DeepSeek (Sep)",
    "DeepSeek V4.1 Flash 1214": "DeepSeek (Dec)",
}


def rows():
    d = json.loads(DATA.read_text())
    found = {}
    for group in ("full", "prelim", "extra"):
        part = d[group]
        for r in part.values() if isinstance(part, dict) else part:
            if r["label"] in NAMES:
                found[r["label"]] = (NAMES[r["label"]], r["core"], r["cost_cp"])
    missing = set(NAMES) - set(found)
    assert not missing, f"not in data.json: {missing}"
    return sorted(found.values(), key=lambda r: r[2])   # dearest at the top


def main():
    plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "svg.fonttype": "none",
                         "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
                         "svg.hashsalt": "cost", "text.color": INK})
    data = rows()
    y = range(len(data))
    fig, axes = plt.subplots(1, 2, figsize=(4.7, 3.1), sharey=True, gridspec_kw={"wspace": 0.12})
    panels = ((1, BLUE, STAGES, f"Stages passing the\ncore tests, of {STAGES}", "{:.0f}"),
              (2, ORANGE, 5.6, "Cost per stage,\nat list price", "${:.2f}"))
    for ax, (col, color, top, title, fmt) in zip(axes, panels):
        vals = [r[col] for r in data]
        ax.barh(y, vals, height=0.62, color=color)
        for i, v in zip(y, vals):
            ax.text(v + top * 0.02, i, fmt.format(v), va="center")
        ax.set_xlim(0, top)
        ax.set_xticks([])
        ax.set_title(title, loc="left", fontsize=9.5, fontweight="bold")
        ax.spines[["top", "right", "bottom"]].set_visible(False)
        ax.spines["left"].set_color("#b3b3b3")
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(list(y), [r[0] for r in data])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", pad_inches=0.06, transparent=True, metadata={"Date": None})
    for r in reversed(data):
        print(f"{r[0]:16} {r[1]:3d}  ${r[2]:.2f}")


if __name__ == "__main__":
    main()

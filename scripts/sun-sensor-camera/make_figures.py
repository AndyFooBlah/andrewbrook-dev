"""Figures for the post "My sunlight sensor is a very slow camera".

Inputs
  site_map.csv   One row per patch of sky (5 degrees of direction by 2.5 degrees
                 of height): the sensor's best readings there as a share of
                 clear-sky sunlight (column T) and the number of readings (n).
  a phone panorama of the same yard (not kept in this repository; pass its
  path with --wide).

Outputs (into --out)
  sky-photo-arc.png      the panorama on the chart's axes, in boxes a quarter
                         the size of the sensor's (--fine sets the divisor)
  sky-two-cameras.png    the sensor's map above the panorama averaged into
                         the sensor's own boxes

The photograph itself is never written out. Both figures show it only inside
the part of the sky the sensor has readings for, which is the part the sun
crosses, and only as box averages. The ground, the house and the yard lie
outside that part and are left out.

A phone panorama is a cylinder unrolled: columns are evenly spaced in
direction, and a row's height above the horizon is atan((horizon_row - row) / f).
The panorama therefore needs three numbers: f (pixels per radian), the
direction of its left edge, and the row of the horizon. They were set from the
sun, which is in the frame, and from landmarks shared with a second panorama;
see README.md. The alignment is good to a few degrees, about one box.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

AZ_BIN, EL_BIN = 5.0, 2.5
SURFACE, TEXT, TEXT2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#cce3fd", "#84b9f3", "#338ced", "#1757ac", "#0e3d7e"])

# f: pixels per radian; az0: direction of the left edge (degrees east of north);
# horizon: row of the horizon. Values are for the 1999 px wide copy of the panorama.
CAL = {"f": 515.0, "az0": 73.6, "horizon": 780.0}

# The chart's frame, and how much finer than the sensor's boxes the photograph
# is shown in sky-photo-arc.png (4 means boxes 1.25 degrees by 0.625 degrees).
AZ_MIN, AZ_MAX, EL_MIN, EL_MAX = 60.0, 300.0, 7.5, 77.5
FINE = 4


def style() -> None:
    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
        "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 8,
        "axes.edgecolor": GRID, "axes.linewidth": 1.0, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.pad_inches": 0.15,
    })


def to_linear(srgb: np.ndarray) -> np.ndarray:
    c = srgb / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(lin: np.ndarray) -> np.ndarray:
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)


def sensor_boxes(site: pd.DataFrame) -> set[tuple[int, int]]:
    """The sensor's boxes, as (column, row) counted in whole boxes from zero degrees."""
    return {(round(a / AZ_BIN), round(e / EL_BIN)) for a, e in zip(site["az"], site["el"])}


def pano_boxes(path: Path, cal: dict, site: pd.DataFrame, k: int = 1) -> pd.DataFrame:
    """Average colour of the panorama in boxes 1/k the size of the sensor's.

    Only boxes that lie inside one of the sensor's boxes are returned, so the
    result never reaches outside the part of the sky the sun crosses. The
    average is taken in linear light. A box counts only if the panorama covers
    all of it.
    """
    img = to_linear(np.asarray(Image.open(path).convert("RGB")).astype(float))
    h, w, _ = img.shape
    az = cal["az0"] + np.degrees(np.arange(w) / cal["f"])
    el = np.degrees(np.arctan((cal["horizon"] - np.arange(h)) / cal["f"]))
    da, de = AZ_BIN / k, EL_BIN / k
    azb = np.floor(az / da).astype(int)
    elb = np.floor(el / de).astype(int)
    px = np.degrees(1.0 / cal["f"])  # one pixel, in degrees, at the horizon
    keep = sensor_boxes(site)
    rows = []
    for eb in np.unique(elb):
        if eb * de < el.min() - px or (eb + 1) * de > el.max() + px:
            continue
        cols = [ab for ab in np.unique(azb)
                if ab * da >= az.min() - px and (ab + 1) * da <= az.max() + px
                and (int(np.floor((ab + 0.5) * da / AZ_BIN)), int(np.floor((eb + 0.5) * de / EL_BIN))) in keep]
        if not cols:
            continue
        band = img[elb == eb].mean(axis=0)
        for ab in cols:
            rows.append((ab * da, eb * de, *to_srgb(band[azb == ab].mean(axis=0))))
    return pd.DataFrame(rows, columns=["az", "el", "r", "g", "b"])


def axes_common(ax) -> None:
    ax.set_xlim(AZ_MIN, AZ_MAX)
    ax.set_ylim(EL_MIN, EL_MAX)
    ax.set_xticks([60, 90, 120, 150, 180, 210, 240, 270, 300])
    ax.set_xticklabels(["60°", "E", "120°", "150°", "S", "210°", "240°", "W", "300°"])
    ax.set_yticks([10, 20, 30, 40, 50, 60, 70])


def draw_boxes(ax, az, el, colors, alpha=None):
    from matplotlib.collections import PolyCollection
    verts = [[(a, e), (a + AZ_BIN, e), (a + AZ_BIN, e + EL_BIN), (a, e + EL_BIN)] for a, e in zip(az, el)]
    pc = PolyCollection(verts, facecolors=colors, edgecolors=SURFACE, linewidths=0.4)
    if alpha is not None:
        pc.set_alpha(alpha)
    ax.add_collection(pc)
    return pc


def outline(ax, site: pd.DataFrame) -> None:
    """Edge of the part of the sky the sensor has readings for (where the sun goes)."""
    from matplotlib.collections import LineCollection
    key = sensor_boxes(site)
    segs = []
    for i, j in key:
        a, e = i * AZ_BIN, j * EL_BIN
        if (i - 1, j) not in key: segs.append([(a, e), (a, e + EL_BIN)])
        if (i + 1, j) not in key: segs.append([(a + AZ_BIN, e), (a + AZ_BIN, e + EL_BIN)])
        if (i, j - 1) not in key: segs.append([(a, e), (a + AZ_BIN, e)])
        if (i, j + 1) not in key: segs.append([(a, e + EL_BIN), (a + AZ_BIN, e + EL_BIN)])
    ax.add_collection(LineCollection(segs, colors=TEXT, linewidths=1.1, capstyle="projecting", zorder=5))


def figure_two_cameras(site: pd.DataFrame, cells: pd.DataFrame, out: Path) -> None:
    fig = plt.figure(figsize=(10.5, 7.6))
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 0.022], hspace=0.30, wspace=0.03)
    ax1 = fig.add_subplot(gs[0, 0]); cax = fig.add_subplot(gs[0, 1]); ax2 = fig.add_subplot(gs[1, 0])

    norm = mpl.colors.Normalize(0.2, 1.05)
    draw_boxes(ax1, site["az"], site["el"], SEQ(norm(site["T"].clip(0, 1.05))))
    axes_common(ax1)
    ax1.set_ylabel("Height of the sun above the horizon (°)")
    ax1.set_title("The sunlight sensor's picture: its best readings with the sun in each patch of sky, 2024 to 2026")
    cb = fig.colorbar(mpl.cm.ScalarMappable(norm, SEQ), cax=cax); cb.outline.set_visible(False)
    cb.set_label("Share of clear-sky sunlight\nthe sensor receives", color=TEXT2, fontsize=9)

    draw_boxes(ax2, cells["az"], cells["el"], cells[["r", "g", "b"]].to_numpy().clip(0, 1))
    outline(ax2, site)
    axes_common(ax2)
    ax2.set_xlabel("Direction")
    ax2.set_ylabel("Height above the horizon (°)")
    ax2.set_title("A phone's picture of the same sky, averaged into the same boxes (outline: where the sun goes)")
    fig.savefig(out)
    plt.close(fig)


def figure_photo_arc(site: pd.DataFrame, cells: pd.DataFrame, k: int, out: Path) -> None:
    """The photograph inside the sun's part of the sky, in boxes 1/k the sensor's size."""
    da, de = AZ_BIN / k, EL_BIN / k
    na, ne = round((AZ_MAX - AZ_MIN) / da), round((EL_MAX - EL_MIN) / de)
    rgba = np.zeros((ne, na, 4))
    i = np.round((cells["az"].to_numpy() - AZ_MIN) / da).astype(int)
    j = np.round((cells["el"].to_numpy() - EL_MIN) / de).astype(int)
    rgba[j, i, :3] = cells[["r", "g", "b"]].to_numpy().clip(0, 1)
    rgba[j, i, 3] = 1.0

    fig, ax = plt.subplots(figsize=(10.5, 4.0))
    ax.imshow(rgba, origin="lower", extent=(AZ_MIN, AZ_MAX, EL_MIN, EL_MAX), aspect="auto", interpolation="nearest")
    outline(ax, site)
    axes_common(ax)
    ax.set_xlabel("Direction")
    ax.set_ylabel("Height above the horizon (°)")
    ax.set_title("A phone's picture of the same sky, cut down to the part the sun crosses")
    fig.savefig(out)
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--site-map", type=Path, default=Path(__file__).with_name("site_map.csv"))
    p.add_argument("--wide", type=Path, required=True, help="the wide panorama, 1999 px wide")
    p.add_argument("--fine", type=int, default=FINE, help="how many times finer than the sensor's boxes to show the photo")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    style()
    site = pd.read_csv(a.site_map)
    same = pano_boxes(a.wide, CAL, site, 1)
    fine = pano_boxes(a.wide, CAL, site, a.fine)
    print("boxes: sensor", len(site), "photo at the same size", len(same), f"photo {a.fine}x finer", len(fine))
    figure_two_cameras(site, same, a.out / "sky-two-cameras.png")
    figure_photo_arc(site, fine, a.fine, a.out / "sky-photo-arc.png")


if __name__ == "__main__":
    main()

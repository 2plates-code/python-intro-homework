


"""visuals.py - matplotlib charts for the Countries Explorer (Option A extension).

Every plot function takes the parsed country dictionaries from countries.py
plus an output path, saves a PNG, and returns that path. Nothing is shown on
screen, so it works the same on any machine. Nothing here talks to the API.
"""

import os
from datetime import datetime

import matplotlib

matplotlib.use("Agg")  # write files only; no GUI window required
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from countries import population_density  # noqa: E402

OUTPUT_DIR = "charts"
DPI = 150
SOURCE_NOTE = "Source: REST Countries API (restcountries.com)"

# Colorblind-friendly palette (Okabe-Ito), one color per region.
REGION_COLORS = {
    "Africa": "#E69F00",
    "Americas": "#D55E00",
    "Asia": "#009E73",
    "Europe": "#0072B2",
    "Oceania": "#CC79A7",
    "Antarctic": "#56B4E9",
}
FALLBACK_COLOR = "#999999"


# ---------- Small helpers ----------

def region_color(region):
    """Return the chart color for a region name."""
    return REGION_COLORS.get(region, FALLBACK_COLOR)


def short_number(value):
    """Format a number compactly for axis ticks: 1500 -> '1.5K', 2e6 -> '2M'."""
    for threshold, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= threshold:
            return f"{value / threshold:g}{suffix}"
    return f"{value:g}"


def build_output_path(prefix, folder=OUTPUT_DIR, now=None):
    """
    Return a timestamped PNG path inside folder, creating the folder if needed.

    prefix -- start of the file name, e.g. 'comparison'
    now    -- optional datetime (handy for testing); defaults to the current time
    """
    os.makedirs(folder, exist_ok=True)
    stamp = (now or datetime.now()).strftime("%Y%m%d_%H%M%S")
    return os.path.join(folder, f"{prefix}_{stamp}.png")


def save_figure(fig, path):
    """Save a figure to path (creating its folder), close it, and return path."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    return path


def style_axis(ax):
    """Remove the clutter (top/right border) and add a light grid behind bars."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_axisbelow(True)


# ---------- Chart 1: side-by-side comparison ----------

def plot_country_comparison(countries, path, title=None, source_note=SOURCE_NOTE):
    """
    Compare countries on population, land area, and population density.

    Three horizontal-bar panels share the same country order (most populous
    first) so each country can be followed across panels. Bar color shows the
    country's region. Saves a PNG to path and returns path.
    """
    if len(countries) < 2:
        raise ValueError("Need at least two countries to compare.")

    ordered = sorted(countries, key=lambda c: c["population"], reverse=True)
    names = [c["name"] for c in ordered]
    colors = [region_color(c["region"]) for c in ordered]
    regions = sorted({c["region"] for c in ordered})

    panels = [
        ("Population (millions)",
         [c["population"] / 1e6 for c in ordered],
         lambda v: f"{v:,.1f}M"),
        ("Land area (thousand km²)",
         [c["area_km2"] / 1e3 for c in ordered],
         lambda v: f"{v:,.0f}k"),
        ("Population density (people per km²)",
         [population_density(c) for c in ordered],
         lambda v: f"{v:,.0f}"),
    ]

    positions = list(range(len(ordered)))[::-1]  # first country at the top
    fig, axes = plt.subplots(
        1, 3, figsize=(15, 0.65 * len(ordered) + 3.4), sharey=True
    )

    for ax, (label, values, fmt) in zip(axes, panels):
        bars = ax.barh(positions, values, color=colors, height=0.65)
        top = max(values) or 1
        ax.set_xlim(0, top * 1.25)  # headroom so value labels fit
        ax.set_xlabel(label, fontsize=11)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.xaxis.grid(True, alpha=0.3)
        style_axis(ax)
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_width() + top * 0.015,
                bar.get_y() + bar.get_height() / 2,
                fmt(value), va="center", fontsize=9,
            )

    axes[0].set_yticks(positions)
    axes[0].set_yticklabels(names, fontsize=11)

    if title is None:
        title = (f"Population, area and density: {len(ordered)} countries "
                 f"across {len(regions)} regions")
    fig.suptitle(title, fontsize=15, fontweight="bold")
    fig.legend(
        handles=[Patch(color=region_color(r), label=r) for r in regions],
        title="Region", loc="lower center", ncol=len(regions), frameon=False,
    )
    fig.text(0.99, 0.01, source_note, ha="right", va="bottom",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=[0, 0.09, 1, 0.94])
    return save_figure(fig, path)


# ---------- Chart 2: every country, population vs area ----------

def plot_population_vs_area(countries, path, highlight_names=None,
                            label_top=5, title=None, source_note=SOURCE_NOTE):
    """
    Scatter every country by land area (x) and population (y), colored by region.

    Both axes are logarithmic because values span several orders of magnitude.
    Countries in highlight_names are labeled; if none are given, the label_top
    most populous countries are labeled instead. Saves a PNG and returns path.
    """
    usable = [c for c in countries if c["population"] > 0 and c["area_km2"] > 0]
    if len(usable) < 2:
        raise ValueError("Not enough countries with population and area data.")

    if highlight_names:
        wanted = {n.lower() for n in highlight_names}
        labeled = [c for c in usable if c["name"].lower() in wanted]
    else:
        labeled = sorted(usable, key=lambda c: c["population"], reverse=True)[:label_top]

    fig, ax = plt.subplots(figsize=(11, 7))
    for region in sorted({c["region"] for c in usable}):
        group = [c for c in usable if c["region"] == region]
        ax.scatter(
            [c["area_km2"] for c in group],
            [c["population"] for c in group],
            s=45, alpha=0.75, color=region_color(region),
            edgecolor="white", linewidth=0.5, label=region,
        )

    for c in labeled:
        ax.annotate(
            c["name"], (c["area_km2"], c["population"]),
            xytext=(6, 5), textcoords="offset points", fontsize=9,
            fontweight="bold",
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda v, _: short_number(v)))
    ax.set_xlabel("Land area in km² (log scale)", fontsize=11)
    ax.set_ylabel("Population (log scale)", fontsize=11)
    ax.grid(True, which="major", alpha=0.3)
    style_axis(ax)
    ax.legend(title="Region", frameon=False, loc="upper left",
              bbox_to_anchor=(1.01, 1.0))

    ax.set_title(
        title or "Does a bigger country mean more people? Population vs area, by region",
        fontsize=14, fontweight="bold",
    )
    fig.text(0.99, 0.01, source_note, ha="right", va="bottom",
             fontsize=8, color="#666666")
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    return save_figure(fig, path)
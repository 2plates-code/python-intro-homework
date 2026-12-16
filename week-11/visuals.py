"""visuals.py - matplotlib chart for the Countries Explorer (Option A extension).

The plotting function only draws. It expects records that process_data() in
countries.py has already cleaned and ranked, so no filtering happens here.
"""

import os

import matplotlib

matplotlib.use("Agg")  # save to a file; no GUI window needed
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

OUTPUT_DIR = "charts"
SOURCE_NOTE = "Source: REST Countries API (restcountries.com)"

# Colorblind-friendly palette, one color per region.
REGION_COLORS = {
    "Africa": "#E69F00",
    "Americas": "#D55E00",
    "Asia": "#009E73",
    "Europe": "#0072B2",
    "Oceania": "#CC79A7",
    "Antarctic": "#56B4E9",
}
FALLBACK_COLOR = "#999999"


def region_color(region):
    """Return the bar color for a region name."""
    return REGION_COLORS.get(region, FALLBACK_COLOR)


def chart_path(filename, folder=OUTPUT_DIR):
    """Return the path for a chart file inside the output folder."""
    return os.path.join(folder, filename)


def plot_top_population(records, path, note=SOURCE_NOTE):
    """
    Draw a bar chart of the most populous countries and save it as a PNG.

    records -- list of dicts from process_data(), each with 'name', 'region',
               and 'population_millions'
    path    -- where to save the PNG (its folder is created if needed)
    note    -- small source line printed at the bottom of the chart

    Returns the path of the saved file.
    """
    if not records:
        raise ValueError("There is no data to chart.")

    labels = [r["name"] for r in records]
    values = [r["population_millions"] for r in records]
    colors = [region_color(r["region"]) for r in records]
    regions = sorted({r["region"] for r in records})

    try:
        plt.figure(figsize=(10, 6))
        bars = plt.bar(labels, values, color=colors)
        plt.bar_label(bars, labels=[f"{v:,.0f}M" for v in values], padding=3, fontsize=9)
        plt.xlabel("Country")
        plt.ylabel("Population (millions)")
        plt.title(f"Top {len(records)} Countries by Population")
        plt.xticks(rotation=45, ha="right")
        plt.grid(axis="y", alpha=0.3)
        plt.gca().set_axisbelow(True)
        plt.legend(
            handles=[Patch(color=region_color(r), label=r) for r in regions],
            title="Region",
        )
        plt.figtext(0.99, 0.005, note, ha="right", fontsize=8, color="#666666")
        plt.tight_layout(rect=[0, 0.03, 1, 1])

        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        plt.savefig(path, dpi=150)
    finally:
        plt.close()  # always release the figure, even if saving failed
    return path
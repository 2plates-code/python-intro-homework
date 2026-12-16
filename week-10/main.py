"""main.py - Countries CLI: look up, filter, rank, compare, and chart countries."""

import sys

from countries import (
    APIError,
    fetch_all_countries,
    filter_by_region,
    find_countries,
    get_regions,
    population_density,
    process_data,
    top_countries,
)

try:
    from visuals import chart_path, plot_top_population
    CHARTS_AVAILABLE = True
    CHARTS_IMPORT_ERROR = ""
except ImportError as import_error:  # matplotlib or visuals.py is unavailable
    CHARTS_AVAILABLE = False
    CHARTS_IMPORT_ERROR = str(import_error)

METRICS = {
    "population": ("population", "Population"),
    "area": ("area_km2", "Area (km²)"),
}


# ---------- Formatting (return strings, never print) ----------

def fmt_int(n):
    """Format a number with thousands separators and no decimals."""
    return f"{n:,.0f}"


def format_country(c):
    """Build a readable multi-line description of one country."""
    title = f"{c['flag']} {c['name']}".strip()
    return "\n".join([
        title,
        f"  Official name: {c['official_name']}",
        f"  Capital:       {c['capital']}",
        f"  Region:        {c['region']} ({c['subregion']})",
        f"  Population:    {fmt_int(c['population'])}",
        f"  Area:          {fmt_int(c['area_km2'])} km²",
        f"  Density:       {population_density(c):,.1f} people/km²",
    ])


def format_table(countries):
    """Build an aligned table of countries with rank, capital, population, area."""
    lines = [
        f"{'#':>3}  {'Country':<28}{'Capital':<20}{'Population':>16}{'Area (km²)':>14}",
        "-" * 81,
    ]
    for i, c in enumerate(countries, start=1):
        lines.append(
            f"{i:>3}  {c['name'][:27]:<28}{c['capital'][:19]:<20}"
            f"{fmt_int(c['population']):>16}{fmt_int(c['area_km2']):>14}"
        )
    return "\n".join(lines)


def format_comparison(a, b):
    """Build a side-by-side comparison; '*' marks the higher numeric value."""
    width = 26

    def cell(text, mark=" "):
        return f"{str(text)[:width - 3]}{mark}".rjust(width)

    lines = [
        f"{'':<14}{cell(a['name'])}{cell(b['name'])}",
        "-" * (14 + 2 * width),
        f"{'Capital':<14}{cell(a['capital'])}{cell(b['capital'])}",
        f"{'Region':<14}{cell(a['region'])}{cell(b['region'])}",
    ]
    numeric_rows = [
        ("Population", lambda c: c["population"], fmt_int),
        ("Area (km²)", lambda c: c["area_km2"], fmt_int),
        ("Density /km²", population_density, lambda v: f"{v:,.1f}"),
    ]
    for label, getter, fmt in numeric_rows:
        va, vb = getter(a), getter(b)
        mark_a = "*" if va > vb else " "
        mark_b = "*" if vb > va else " "
        lines.append(f"{label:<14}{cell(fmt(va), mark_a)}{cell(fmt(vb), mark_b)}")
    lines.append("\n* = higher value")
    return "\n".join(lines)


# ---------- Input helpers ----------

def ask(prompt):
    """Prompt the user and return stripped input."""
    return input(prompt).strip()


def parse_positive_int(text, maximum):
    """Return text as an int between 1 and maximum, or None if it isn't valid."""
    try:
        value = int(text)
    except ValueError:
        return None
    return value if 1 <= value <= maximum else None


def resolve_country(countries, text):
    """
    Match text to exactly one country.

    Returns (country, "") on success, or (None, problem_message) when the
    text matches nothing or is ambiguous.
    """
    matches = find_countries(countries, text)
    if not matches:
        return None, f"No country matches '{text}'. Check the spelling."
    exact = [c for c in matches if c["name"].lower() == text.lower()]
    if exact:
        return exact[0], ""
    if len(matches) == 1:
        return matches[0], ""
    shown = ", ".join(c["name"] for c in matches[:8])
    more = f" (+{len(matches) - 8} more)" if len(matches) > 8 else ""
    return None, f"'{text}' matches several countries: {shown}{more}. Please be more specific."


def pick_country(countries, prompt):
    """Ask until the user names exactly one country; None if they leave it blank."""
    while True:
        text = ask(prompt)
        if not text:
            return None
        country, problem = resolve_country(countries, text)
        if country:
            return country
        print(f"  {problem}")


# ---------- Menu actions ----------

def lookup_mode(countries):
    """Look up one country by name or 3-letter code."""
    c = pick_country(countries, "Country name or code (blank to go back): ")
    if c:
        print("\n" + format_country(c))


def region_mode(countries):
    """List every country in a region, largest population first."""
    print("Regions: " + ", ".join(get_regions(countries)))
    while True:
        text = ask("Region (blank to go back): ")
        if not text:
            return
        matches = filter_by_region(countries, text)
        if matches:
            break
        print(f"  No region called '{text}'. Try one from the list above.")

    ranked = top_countries(matches, "population", len(matches))
    total = sum(c["population"] for c in ranked)
    print(f"\n{len(ranked)} countries in {text.title()}, most populous first:\n")
    print(format_table(ranked))
    print(f"\nCombined population: {fmt_int(total)}")


def top_mode(countries):
    """Show the top N countries by population or area."""
    metric = ask("Rank by 'population' or 'area' (blank to go back): ").lower()
    if not metric:
        return
    if metric not in METRICS:
        print("  Please type 'population' or 'area'.")
        return

    n_text = ask("How many countries? (1-50, default 10): ")
    n = 10 if not n_text else parse_positive_int(n_text, maximum=50)
    if n is None:
        print("  Please enter a whole number from 1 to 50.")
        return

    key, label = METRICS[metric]
    print(f"\nTop {n} countries by {label}:\n")
    print(format_table(top_countries(countries, key, n)))


def compare_mode(countries):
    """Compare two countries side by side."""
    first = pick_country(countries, "First country (blank to go back): ")
    if not first:
        return
    second = pick_country(countries, "Second country (blank to go back): ")
    if not second:
        return
    print("\n" + format_comparison(first, second))


def chart_mode(countries):
    """Save a bar chart of the N most populous countries, colored by region."""
    if not CHARTS_AVAILABLE:
        print(f"  Charts are unavailable: {CHARTS_IMPORT_ERROR}")
        print("  If matplotlib is missing, run: python -m pip install -r requirements.txt")
        print("  If visuals.py is missing, put it in the same folder as main.py.")
        return

    n_text = ask("How many countries to chart? (2-20, default 10): ")
    n = 10 if not n_text else parse_positive_int(n_text, maximum=20)
    if n is None or n < 2:
        print("  Please enter a whole number from 2 to 20.")
        return

    records = process_data(countries, top_n=n)
    try:
        path = plot_top_population(
            records, chart_path(f"top_{n}_countries_population.png")
        )
    except (OSError, ValueError) as e:
        print(f"  Could not create the chart: {e}")
        return
    print(f"\nChart saved to {path}")


MENU = """
=== Countries Explorer ===
1. Look up a country
2. Browse a region
3. Top countries by population or area
4. Compare two countries
5. Chart: most populous countries
6. Quit
"""

ACTIONS = {
    "1": lookup_mode,
    "2": region_mode,
    "3": top_mode,
    "4": compare_mode,
    "5": chart_mode,
}


def load_data():
    """Fetch the country data once; return the list, or None on failure."""
    print("Loading country data...")
    try:
        countries = fetch_all_countries()
    except APIError as e:
        print(f"\nCould not load country data: {e}")
        return None
    if not countries:
        print("\nThe API returned no countries.")
        return None
    print(f"Loaded {len(countries)} countries.")
    return countries


def main():
    """Load the data, then run the menu loop until the user quits."""
    countries = load_data()
    if countries is None:
        sys.exit(1)

    while True:
        print(MENU)
        try:
            choice = ask("Choose an option (1-6): ")
            if choice == "6":
                break
            action = ACTIONS.get(choice)
            if action is None:
                print("  Please enter a number from 1 to 6.")
                continue
            print()
            action(countries)
        except (KeyboardInterrupt, EOFError):
            print()
            break
    print("Goodbye!")


if __name__ == "__main__":
    main()
# miniproject

import os
import sys

import requests

API_URL = "https://api.restcountries.com/countries/v5"
FIELDS = "names.common,capitals,region,population"
PAGE_SIZE = 100

# The API needs a key on every request. Set RESTCOUNTRIES_API_KEY to use your own;
# otherwise this falls back to the public demo key (which may return sample data).
API_KEY = os.environ.get("RESTCOUNTRIES_API_KEY", "rc_live_dbe2077814e2491aa59067e6a0de286b")


def get_capital(capitals):
    """Return the primary capital's name, or "N/A" if there isn't one."""
    if not capitals:
        return "N/A"
    for capital in capitals:
        if capital.get("attributes", {}).get("primary"):
            return capital.get("name", "N/A")
    return capitals[0].get("name", "N/A")


def parse_country(obj):
    """Turn one API object into a flat dict with name, capital, region, population."""
    return {
        "name": obj.get("names", {}).get("common", "N/A"),
        "capital": get_capital(obj.get("capitals")),
        "region": obj.get("region") or "N/A",
        "population": obj.get("population"),
    }


def fetch_all_countries():
    """Fetch every country, following pagination. Exits the program on failure."""
    headers = {"Authorization": f"Bearer {API_KEY}"}
    all_countries = []
    offset = 0
    more = True

    while more:
        params = {"response_fields": FIELDS, "limit": PAGE_SIZE, "offset": offset}
        try:
            response = requests.get(API_URL, headers=headers, params=params, timeout=10)
        except requests.exceptions.RequestException:
            print("Error: Could not reach the server. Check your connection and try again.")
            sys.exit(1)

        if response.status_code != 200:
            print(f"Error: Request failed with status code {response.status_code}.")
            if response.status_code in (401, 403):
                print("Check that your API key is valid (RESTCOUNTRIES_API_KEY).")
            sys.exit(1)

        try:
            data = response.json()["data"]
            objects = data["objects"]
            more = data["meta"]["more"]
        except (ValueError, KeyError, TypeError):
            print("Error: The server's response was not in the expected format.")
            sys.exit(1)

        all_countries.extend(parse_country(obj) for obj in objects)

        # Guard against an endless loop if the API says "more" but sends nothing.
        if not objects:
            break
        offset += PAGE_SIZE

    return all_countries


def format_population(population):
    if population is None:
        return "N/A"
    return f"{population:,}"


def print_country(country):
    print(
        f"{country['name']} — Capital: {country['capital']} | "
        f"Region: {country['region']} | "
        f"Population: {format_population(country['population'])}"
    )


def search_by_name(countries):
    term = input("Search: ").strip().lower()
    if not term:
        print("Please enter a search term.")
        return

    matches = [c for c in countries if term in c["name"].lower()]
    if not matches:
        print("No countries found.")
        return

    for country in matches:
        print_country(country)


def filter_by_region(countries):
    region = input("Region (e.g., Africa, Asia, Europe): ").strip().lower()
    if not region:
        print("Please enter a region.")
        return

    matches = [c for c in countries if c["region"].lower() == region]
    if not matches:
        regions = sorted({c["region"] for c in countries})
        print("No countries found. Available regions: " + ", ".join(regions))
        return

    # Largest population first; countries with no population data go last.
    matches.sort(key=lambda c: c["population"] or 0, reverse=True)
    for country in matches:
        print_country(country)


def main():
    countries = fetch_all_countries()
    print(f"Loaded {len(countries)} countries.")

    while True:
        print("\n=== Country Explorer ===")
        print("1. Search by name")
        print("2. Filter by region")
        print("3. Quit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            search_by_name(countries)
        elif choice == "2":
            filter_by_region(countries)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
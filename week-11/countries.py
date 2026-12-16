"""countries.py - fetch and parse data from the REST Countries v5 API.

This module never prints. It fetches, parses, and analyzes data, and raises
APIError with a friendly message when something goes wrong, so the caller
(main.py) decides what to show the user.
"""

import os

import requests

BASE_URL = "https://api.restcountries.com/countries/v5"
API_KEY_ENV_VAR = "COUNTRIES_API_KEY"
TIMEOUT = 10        # seconds
MAX_PAGE_SIZE = 100  # free-plan ceiling for `limit`
MAX_PAGES = 10       # safety cap so a pagination bug can never loop forever

DEFAULT_FIELDS = [
    "names.common",
    "names.official",
    "capitals",
    "region",
    "subregion",
    "population",
    "area.kilometers",
    "flag.emoji",
    "codes.alpha_3",
]

STATUS_MESSAGES = {
    400: "The request was malformed.",
    401: f"The API key is missing or invalid. Check {API_KEY_ENV_VAR}.",
    403: "Access denied. The account may be over its monthly request limit.",
    404: "Nothing was found at that address.",
    429: "Too many requests. Wait a few seconds and try again.",
}


class APIError(Exception):
    """Raised when the API request fails for any reason."""


# ---------- Fetching ----------

def get_api_key():
    """Read the API key from the environment; raise APIError if it is missing."""
    key = os.environ.get(API_KEY_ENV_VAR, "").strip()
    if not key:
        raise APIError(
            f"No API key found. Set the {API_KEY_ENV_VAR} environment variable "
            "(see the README for how)."
        )
    return key


def build_headers():
    """Build request headers, including the bearer token."""
    return {
        "Accept": "application/json",
        "Authorization": f"Bearer {get_api_key()}",
    }


def error_detail(response):
    """Pull the server's own error message out of a failed response, if any."""
    try:
        errors = response.json().get("errors") or []
        return errors[0].get("message", "") if errors else ""
    except (ValueError, AttributeError, IndexError):
        return ""


def fetch_json(endpoint="", params=None):
    """
    GET an endpoint under BASE_URL and return the decoded JSON (a dict).

    Raises APIError with a user-friendly message on any failure.
    """
    url = f"{BASE_URL}/{endpoint}" if endpoint else BASE_URL
    headers = build_headers()  # raises APIError if there is no key
    try:
        response = requests.get(url, headers=headers, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        body = response.json()
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code
        message = STATUS_MESSAGES.get(status, f"The server returned an error (HTTP {status}).")
        detail = error_detail(e.response)
        if detail:
            message += f" Server said: {detail}"
        raise APIError(message) from e
    except requests.exceptions.ConnectionError as e:
        raise APIError("Could not connect. Check your internet connection.") from e
    except requests.exceptions.Timeout as e:
        raise APIError("The request timed out. Try again later.") from e
    except ValueError as e:  # includes requests' JSON decode error
        raise APIError("The server sent back invalid data.") from e
    except requests.exceptions.RequestException as e:
        raise APIError(f"Request failed: {e}") from e

    if not isinstance(body, dict):
        raise APIError("The server sent back an unexpected response.")
    if body.get("errors"):
        first = body["errors"][0]
        message = first.get("message", "unknown error") if isinstance(first, dict) else str(first)
        raise APIError(f"The API reported an error: {message}")
    return body


def fetch_page(params):
    """Fetch one page of countries. Returns (raw_objects, meta)."""
    body = fetch_json("", params=params)
    data = body.get("data") or {}
    return data.get("objects") or [], data.get("meta") or {}


# ---------- Parsing ----------

def parse_country(raw):
    """Extract the relevant fields from one raw country dictionary."""
    names = raw.get("names") or {}
    capitals = raw.get("capitals") or []
    capital_names = [
        c.get("name") for c in capitals if isinstance(c, dict) and c.get("name")
    ]
    area = raw.get("area") or {}
    flag = raw.get("flag") or {}
    codes = raw.get("codes") or {}

    return {
        "name": names.get("common") or "Unknown",
        "official_name": names.get("official") or "N/A",
        "capital": ", ".join(capital_names) or "N/A",
        "region": raw.get("region") or "N/A",
        "subregion": raw.get("subregion") or "N/A",
        "population": raw.get("population") or 0,
        "area_km2": area.get("kilometers") or 0,
        "flag": flag.get("emoji") or "",
        "alpha3": codes.get("alpha_3") or "",
    }


def parse_countries(raw_list):
    """Turn a raw list of objects into a list of cleaned dictionaries."""
    if not isinstance(raw_list, list):
        return []
    return [parse_country(item) for item in raw_list if isinstance(item, dict)]


def fetch_all_countries(fields=None, page_size=MAX_PAGE_SIZE):
    """
    Fetch every country (a few paged requests) and return parsed dictionaries.

    fields    -- list of dot-paths to request; defaults to DEFAULT_FIELDS
    page_size -- records per request, clamped to 1..MAX_PAGE_SIZE
    """
    fields = fields or DEFAULT_FIELDS
    page_size = max(1, min(int(page_size), MAX_PAGE_SIZE))

    countries = []
    offset = 0
    for _ in range(MAX_PAGES):
        params = {
            "response_fields": ",".join(fields),
            "limit": page_size,
            "offset": offset,
        }
        objects, meta = fetch_page(params)
        countries.extend(parse_countries(objects))
        if not objects or not meta.get("more"):
            break
        offset += page_size
    return countries


# ---------- Local helpers (no network) ----------

def find_countries(countries, query):
    """Return countries whose common name contains query, or whose code matches."""
    q = str(query).strip().lower()
    if not q:
        return []
    return [
        c for c in countries
        if q in c["name"].lower() or q == c["alpha3"].lower()
    ]


def get_regions(countries):
    """Return a sorted list of the distinct regions present in the data."""
    return sorted({c["region"] for c in countries if c["region"] != "N/A"})


def filter_by_region(countries, region):
    """Return countries whose region or subregion equals the given text."""
    r = str(region).strip().lower()
    if not r:
        return []
    return [
        c for c in countries
        if c["region"].lower() == r or c["subregion"].lower() == r
    ]


def top_countries(countries, key, n=10):
    """Return the n countries with the largest value for key (e.g. 'population')."""
    return sorted(countries, key=lambda c: c.get(key) or 0, reverse=True)[:n]


def population_density(country):
    """People per square kilometre (0 if the area is unknown)."""
    area = country.get("area_km2") or 0
    return country.get("population", 0) / area if area else 0


# ---------- Preparing data for the chart ----------

def process_data(countries, top_n=10):
    """
    Clean and shape the parsed countries for charting.

    Drops records with no usable population, keeps the top_n most populous,
    and returns a list of dictionaries with just the fields the chart needs.
    All filtering and transformation happens here, not in the plotting code.
    """
    valid = [
        c for c in countries
        if isinstance(c.get("population"), (int, float)) and c["population"] > 0
    ]
    ranked = top_countries(valid, "population", top_n)
    return [
        {
            "name": c["name"],
            "region": c["region"],
            "population_millions": c["population"] / 1_000_000,
        }
        for c in ranked
    ]
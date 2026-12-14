"""pokemon.py - Phase 1: fetch and parse data from PokeAPI."""

import requests

BASE_URL = "https://pokeapi.co/api/v2"
TIMEOUT = 10  # seconds


class APIError(Exception):
    """Raised when the API request fails for any reason."""


def fetch_json(endpoint, params=None):
    """
    GET an endpoint under BASE_URL and return the decoded JSON.

    Raises APIError with a user-friendly message on any failure.
    """
    url = f"{BASE_URL}/{endpoint}"
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code
        if status == 404:
            raise APIError("Pokémon not found. Check the spelling.") from e
        raise APIError(f"The server returned an error (HTTP {status}).") from e
    except requests.exceptions.ConnectionError as e:
        raise APIError("Could not connect. Check your internet connection.") from e
    except requests.exceptions.Timeout as e:
        raise APIError("The request timed out. Try again later.") from e
    except requests.exceptions.RequestException as e:
        raise APIError(f"Request failed: {e}") from e
    except ValueError as e:
        raise APIError("The server sent back invalid data.") from e


def parse_pokemon(raw):
    """Extract the relevant fields from one raw Pokémon dictionary."""
    stats = {
        s.get("stat", {}).get("name", "unknown"): s.get("base_stat", 0)
        for s in raw.get("stats", [])
    }
    types = [t.get("type", {}).get("name", "?") for t in raw.get("types", [])]
    abilities = [a.get("ability", {}).get("name", "?")
                 for a in raw.get("abilities", [])]

    return {
        "id": raw.get("id", 0),
        "name": raw.get("name", "unknown"),
        "types": types,
        "abilities": abilities,
        "height_m": raw.get("height", 0) / 10,   # API gives decimetres
        "weight_kg": raw.get("weight", 0) / 10,  # API gives hectograms
        "stats": stats,  # e.g. {"hp": 45, "attack": 49, ...}
    }


def get_pokemon(name):
    """Fetch one Pokémon by name (or ID) and return a parsed dictionary."""
    cleaned = str(name).strip().lower()
    if not cleaned:
        raise APIError("Please enter a Pokémon name.")
    return parse_pokemon(fetch_json(f"pokemon/{cleaned}"))


def get_many_pokemon(names):
    """
    Fetch several Pokémon, one request each.

    Returns (pokemon_list, failed) where failed is a list of
    (name, error_message) tuples, so one bad name doesn't stop the rest.
    """
    pokemon_list, failed = [], []
    for name in names:
        try:
            pokemon_list.append(get_pokemon(name))
        except APIError as e:
            failed.append((name, str(e)))
    return pokemon_list, failed


def get_pokemon_names(limit=151, offset=0):
    """Fetch a page of Pokémon names (default: the original 151)."""
    data = fetch_json("pokemon", params={"limit": limit, "offset": offset})
    return [item.get("name") for item in data.get("results", []) if item.get("name")]

